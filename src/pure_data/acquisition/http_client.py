"""Resumable HTTP downloader: Range resume, exponential backoff, rate limiting, checksums."""
from __future__ import annotations

import hashlib
import time
from dataclasses import dataclass
from pathlib import Path

import requests

USER_AGENT = "pure-data/0.1 (+https://github.com/D0shi-Eng/Pure-Data)"


class DownloadError(RuntimeError):
    def __init__(self, msg: str, status: int | None = None, network_policy: bool = False):
        super().__init__(msg)
        self.status = status
        self.network_policy = network_policy


def _is_policy_block(exc: BaseException) -> bool:
    """True when a local egress proxy refused the tunnel (environment policy, not the publisher)."""
    return isinstance(exc, requests.exceptions.ProxyError) or "Tunnel connection failed" in str(exc)


@dataclass
class HttpClient:
    retries: int = 5
    backoff_base: float = 2.0
    timeout: int = 120
    rate_limit_bps: int = 0
    headers: dict | None = None
    session: requests.Session | None = None

    def __post_init__(self):
        self.session = self.session or requests.Session()
        self.session.headers["User-Agent"] = USER_AGENT
        if self.headers:
            self.session.headers.update(self.headers)

    def _sleep(self, attempt: int, resp: requests.Response | None = None) -> None:
        retry_after = resp.headers.get("Retry-After") if resp is not None else None
        delay = float(retry_after) if retry_after and retry_after.isdigit() else self.backoff_base ** attempt
        time.sleep(min(delay, 120))

    def get_json(self, url: str, **params):
        for attempt in range(self.retries + 1):
            try:
                r = self.session.get(url, params=params or None, timeout=self.timeout)
            except requests.RequestException as e:
                if _is_policy_block(e):
                    raise DownloadError(f"network policy blocked {url}", network_policy=True) from e
                if attempt == self.retries:
                    raise DownloadError(f"{url}: {e}") from e
                self._sleep(attempt)
                continue
            if r.status_code in (429, 500, 502, 503, 504) and attempt < self.retries:
                self._sleep(attempt, r)
                continue
            if r.status_code >= 400:
                raise DownloadError(f"{url}: HTTP {r.status_code}", r.status_code)
            return r.json()
        raise DownloadError(f"{url}: exhausted retries")

    def head_size(self, url: str) -> int | None:
        try:
            r = self.session.head(url, allow_redirects=True, timeout=self.timeout)
            return int(r.headers["Content-Length"]) if r.ok and "Content-Length" in r.headers else None
        except (requests.RequestException, ValueError):
            return None

    def download(self, url: str, dest: Path, expected_size: int | None = None,
                 expected_sha256: str | None = None) -> Path:
        """Download url to dest. Resumes from dest.part; final file appears only when complete."""
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists() and (expected_size is None or dest.stat().st_size == expected_size):
            if expected_sha256 is None or _sha(dest) == expected_sha256:
                return dest
        part = dest.with_name(dest.name + ".part")
        for attempt in range(self.retries + 1):
            have = part.stat().st_size if part.exists() else 0
            hdrs = {"Range": f"bytes={have}-"} if have else {}
            try:
                with self.session.get(url, headers=hdrs, stream=True, timeout=self.timeout,
                                      allow_redirects=True) as r:
                    if r.status_code == 416 and expected_size and have >= expected_size:
                        break
                    if r.status_code in (401, 403, 404, 410):
                        raise DownloadError(f"{url}: HTTP {r.status_code}", r.status_code)
                    if r.status_code in (429,) or r.status_code >= 500:
                        raise requests.HTTPError(f"HTTP {r.status_code}", response=r)
                    r.raise_for_status()
                    mode = "ab" if have and r.status_code == 206 else "wb"
                    start = time.monotonic()
                    written = 0
                    with part.open(mode) as fh:
                        for chunk in r.iter_content(1 << 20):
                            fh.write(chunk)
                            written += len(chunk)
                            if self.rate_limit_bps:
                                ahead = written / self.rate_limit_bps - (time.monotonic() - start)
                                if ahead > 0:
                                    time.sleep(ahead)
                break
            except DownloadError:
                raise
            except (requests.RequestException, OSError) as e:
                if _is_policy_block(e):
                    host = requests.utils.urlparse(url).hostname
                    raise DownloadError(f"network policy blocked host {host} (egress proxy refused tunnel)",
                                        network_policy=True) from e
                if attempt == self.retries:
                    raise DownloadError(f"{url}: {e}") from e
                self._sleep(attempt)
        size = part.stat().st_size
        if expected_size is not None and size != expected_size:
            raise DownloadError(f"{url}: size {size} != expected {expected_size} (partial kept at {part.name})")
        if expected_sha256 and _sha(part) != expected_sha256:
            part.unlink()
            raise DownloadError(f"{url}: sha256 mismatch")
        part.replace(dest)
        return dest


def _sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()
