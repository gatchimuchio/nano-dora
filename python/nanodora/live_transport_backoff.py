"""Live-reference transport only: honor each provider's HTTP rate limit across workers."""
from contextlib import contextmanager
from email.utils import parsedate_to_datetime
import fcntl
import os
from pathlib import Path
import re
import stat
import tempfile
import time
from urllib.error import HTTPError

# Inference may run from a read-only, root-owned program directory. Keep
# shared cooldown state outside the code tree, private to the worker uid.
DIRECTORY = Path(os.environ.get(
    "NANODORA_GPQA_TRANSPORT_DIR",
    str(Path(tempfile.gettempdir()) / f"nanodora-gpqa-live-{os.getuid()}"),
))


class ProviderCooldown(Exception):
    pass


@contextmanager
def _state(provider):
    if not re.fullmatch(r"[A-Za-z0-9_:-]+", provider):
        raise ValueError("invalid provider name")
    DIRECTORY.mkdir(mode=0o700, exist_ok=True)
    info = DIRECTORY.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise PermissionError("cooldown directory must be a private worker-owned directory")
    path = DIRECTORY / (provider.replace(":", "_") + ".until")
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


def wrap(fetch, provider):
    def request(url, headers, timeout):
        with _state(provider) as file:
            until = _read(file)
        if until > time.time():
            raise ProviderCooldown("remote HTTP 429 backoff active")
        try:
            return fetch(url, headers, timeout)
        except HTTPError as error:
            if error.code == 429:
                next_time = _wait_until(error.headers.get("Retry-After") if error.headers is not None else None)
                with _state(provider) as file:
                    until = max(next_time, _read(file))
                    file.seek(0)
                    file.truncate()
                    file.write(str(until))
            raise
    return request
