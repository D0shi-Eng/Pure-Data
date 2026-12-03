"""Normalised file index for source-tree datasets (raw data is never modified)."""
from __future__ import annotations

import gzip
import hashlib
import json
import os
from pathlib import Path

from pure_data.classification.language import classify_topic, detect_language

MAX_INDEX_FILE = 20 * 1024 * 1024


def iter_tree(root: Path):
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root)
        if rel.parts and rel.parts[0] == ".git":
            continue
        if p.is_file() and not p.is_symlink():
            yield p, rel.as_posix()


def build_file_index(source_id: str, revision: str | None, src_root: Path, out: Path) -> dict:
    """Write normalized/files.jsonl.gz: one record per file with language, topic and sha256."""
    out.parent.mkdir(parents=True, exist_ok=True)
    stats = {"files": 0, "bytes": 0, "languages": {}, "topics": {}, "binary": 0, "utf8_errors": 0}
    tmp = out.with_name(out.name + ".tmp")
    with gzip.open(tmp, "wt") as fh:
        for p, rel in iter_tree(src_root):
            size = p.stat().st_size
            data = p.read_bytes() if size <= MAX_INDEX_FILE else None
            sha = hashlib.sha256(data).hexdigest() if data is not None else None
            binary = data is not None and b"\x00" in data[:8192]
            utf8 = None
            if data is not None and not binary:
                try:
                    data.decode("utf-8")
                    utf8 = True
                except UnicodeDecodeError:
                    utf8 = False
                    stats["utf8_errors"] += 1
            lang = detect_language(rel)
            topic = classify_topic(rel)
            rec = {"source_id": source_id, "revision": revision, "path": rel, "bytes": size, "sha256": sha,
                   "language": lang, "topic": topic, "binary": binary, "utf8": utf8}
            fh.write(json.dumps(rec) + "\n")
            stats["files"] += 1
            stats["bytes"] += size
            stats["binary"] += binary
            stats["languages"][lang or "unknown"] = stats["languages"].get(lang or "unknown", 0) + 1
            stats["topics"][topic] = stats["topics"].get(topic, 0) + 1
    os.replace(tmp, out)  # atomic: a crash or full disk never leaves a truncated index
    return stats


def read_index(path: Path):
    with gzip.open(path, "rt") as fh:
        for line in fh:
            yield json.loads(line)
