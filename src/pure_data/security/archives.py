"""Safe archive extraction: blocks path traversal, absolute paths, links and zip bombs."""
from __future__ import annotations

import tarfile
import zipfile
from pathlib import Path

from pure_data.storage.paths import UnsafePathError, safe_join

MAX_TOTAL = 50 * 1024**3
MAX_RATIO = 200


def _check(dest: Path, name: str) -> Path:
    if name.startswith(("/", "\\")) or ":" in name.split("/")[0]:
        raise UnsafePathError(f"absolute member path: {name}")
    return safe_join(dest, name)


def extract(archive: Path, dest: Path) -> int:
    dest.mkdir(parents=True, exist_ok=True)
    if zipfile.is_zipfile(archive):
        with zipfile.ZipFile(archive) as zf:
            infos = zf.infolist()
            total = sum(i.file_size for i in infos)
            packed = max(1, sum(i.compress_size for i in infos))
            if total > MAX_TOTAL or total / packed > MAX_RATIO:
                raise UnsafePathError(f"suspicious expansion ratio in {archive.name}")
            for i in infos:
                _check(dest, i.filename)
            zf.extractall(dest)
            return len(infos)
    with tarfile.open(archive) as tf:
        members = tf.getmembers()
        for m in members:
            _check(dest, m.name)
            if m.issym() or m.islnk() or m.isdev():
                raise UnsafePathError(f"link/device member refused: {m.name}")
        tf.extractall(dest, filter="data")
        return len(members)
