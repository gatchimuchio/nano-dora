"""Live-reference transport: serialize provider requests and honor rate limits across workers."""
from contextlib import contextmanager
from collections import OrderedDict
import json
import threading
from email.utils import parsedate_to_datetime
import fcntl
import os
from pathlib import Path
import re
import stat
import tempfile
import time
from urllib.error import HTTPError
from urllib.parse import urlsplit, parse_qsl

# Inference may run from a read-only, root-owned program directory. Keep
# shared cooldown state outside the code tree, private to the worker uid.
DIRECTORY = Path(os.environ.get(
    "NANODORA_GPQA_TRANSPORT_DIR",
    str(Path(tempfile.gettempdir()) / f"nanodora-gpqa-live-{os.getuid()}"),
))


# Public Crossref list queries: at most one request per second and one
# concurrent request (provider policy updated 21 July 2026).
# https://community.crossref.org/t/refining-rest-api-limits-for-improved-stability-and-reliability/16137
# MediaWiki recommends serial requests across all callers of its API:
# https://www.mediawiki.org/wiki/API:Etiquette/en
_MIN_INTERVAL = {"Crossref": 1.1, "EuropePMC": 0.25, "Wikipedia:en": 0.25}
_CACHE_COUNT = 64
_CACHE_BYTES = 8 * 1024 * 1024


class ProviderCooldown(Exception):
    pass


@contextmanager
def _state(provider, suffix="until"):
    if not re.fullmatch(r"[A-Za-z0-9_:-]+", provider):
        raise ValueError("invalid provider name")
    DIRECTORY.mkdir(mode=0o700, exist_ok=True)
    info = DIRECTORY.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise PermissionError("cooldown directory must be a private worker-owned directory")
    if suffix not in {"until", "pace"}:
        raise ValueError("invalid state suffix")
    path = DIRECTORY / (provider.replace(":", "_") + "." + suffix)
    fd = os.open(path, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "r+", encoding="ascii") as file:
        info = os.fstat(file.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
            raise PermissionError("cooldown file must be private and worker-owned")
        fcntl.flock(file.fileno(), fcntl.LOCK_EX)
        file.seek(0)
        yield file


def _read(file):
    value = file.read().strip()
    return float(value) if value else 0.0


def _wait_until(header):
    now = time.time()
    if header:
        try:
            interval = float(header)
        except ValueError:
            try:
                return max(now + 1, parsedate_to_datetime(header).timestamp())
            except (TypeError, ValueError, OverflowError):
                interval = 120
        return now + max(1, interval)
    return now + 120


def wrap(fetch, provider, observe=None):
    # Closure lifetime is one scientific request. It never shares facts or
    # predictions between questions. Cache only successful GET JSON payloads;
    # preserve exact URL and all headers. Failed calls are never cached.
    cache = OrderedDict()
    cache_bytes = 0
    lock = threading.Lock()

    def metric(key):
        if observe is not None:
            observe(key)

    def lookup(key):
        with lock:
            if key not in cache:
                return None, False
            contents = cache[key]
            cache.move_to_end(key)
        metric("request_cache_hit")
        return json.loads(contents), True

    def remember(key, result):
        nonlocal cache_bytes
        try:
            contents = json.dumps(result, ensure_ascii=False, allow_nan=False).encode("utf-8")
        except (ValueError, TypeError, OverflowError, RecursionError):
            return
        if len(contents) > _CACHE_BYTES:
            return
        with lock:
            old = cache.pop(key, None)
            if old is not None:
                cache_bytes -= len(old)
            cache[key] = contents
            cache_bytes += len(contents)
            while len(cache) > _CACHE_COUNT or cache_bytes > _CACHE_BYTES:
                _, value = cache.popitem(last=False)
                cache_bytes -= len(value)

    def request(url, headers, timeout):
        if provider.startswith("Wikipedia:"):
            parts = urlsplit(str(url))
            if (parts.scheme == "https" and (parts.hostname or "").endswith(".wikipedia.org")
                    and parts.path == "/w/api.php"
                    and not any(k == "maxlag" for k, _ in parse_qsl(parts.query))):
                url = parts._replace(query=parts.query + ("&" if parts.query else "") + "maxlag=5").geturl()
        key = (str(url), tuple(sorted((str(k), str(v)) for k, v in (headers or {}).items())))
        cached, found = lookup(key)
        if found:
            return cached
        # The pace-file lock is held through the HTTP call, not just while
        # recording a reservation. A separate cooldown file retains the
        # server's Retry-After. Different providers can proceed concurrently.
        with _state(provider, "pace") as pace:
            cached, found = lookup(key)
            if found:
                return cached
            with _state(provider) as cooldown:
                until = _read(cooldown)
            now = time.time()
            if until > now:
                metric("cooldown_skip")
                raise ProviderCooldown("remote HTTP 429 backoff active")
            wait = max(0.0, _read(pace) - now)
            if wait:
                metric("paced_wait")
                time.sleep(wait)
            # Write the timestamp before issuing the call so that a worker
            # failure cannot cause a burst of requests.
            start = time.time()
            pace.seek(0)
            pace.truncate()
            pace.write(str(start + _MIN_INTERVAL.get(provider, 0.25)))
            pace.flush()
            metric("network_request")
            try:
                result = fetch(url, headers, timeout)
            except HTTPError as error:
                if error.code == 429:
                    next_time = _wait_until(error.headers.get("Retry-After") if error.headers is not None else None)
                    with _state(provider) as cooldown:
                        until = max(next_time, _read(cooldown))
                        cooldown.seek(0)
                        cooldown.truncate()
                        cooldown.write(str(until))
                    metric("http_429")
                raise
            finally:
                # Completion is an observed upper bound on the actual start.
                # Persist a conservative minimum interval even if the worker
                # was preempted after reserving the original timestamp.
                pace.seek(0)
                pace.truncate()
                pace.write(str(time.time() + _MIN_INTERVAL.get(provider, 0.25)))
                pace.flush()
            if isinstance(result, dict) and ("error" in result or "errors" in result):
                error = result.get("error")
                if provider.startswith("Wikipedia:") and isinstance(error, dict) and error.get("code") == "maxlag":
                    try:
                        delay = max(5., float(error.get("lag", 5.)))
                    except (ValueError, TypeError):
                        delay = 5.
                    with _state(provider) as cooldown:
                        until = max(time.time() + delay, _read(cooldown))
                        cooldown.seek(0); cooldown.truncate(); cooldown.write(str(until))
                    metric("maxlag")
                # An API-level error is not a successful reference observation.
                return result
            remember(key, result)
            return result
    return request
