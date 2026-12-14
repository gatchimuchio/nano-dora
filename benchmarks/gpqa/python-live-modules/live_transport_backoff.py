"""Benchmark transport only: honor each provider's HTTP rate limit across workers."""
from contextlib import contextmanager
from email.utils import parsedate_to_datetime
import fcntl
from pathlib import Path
import time
from urllib.error import HTTPError

DIRECTORY = Path(__file__).resolve().parent / "live-transport-state"


class ProviderCooldown(Exception):
    pass


@contextmanager
def _state(provider):
    DIRECTORY.mkdir(exist_ok=True)
    path = DIRECTORY / (provider.replace(":", "_") + ".until")
    with path.open("a+", encoding="ascii") as file:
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
