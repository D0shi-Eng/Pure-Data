"""Builds DATA_SOURCES.json and resolves manifest locations."""
from __future__ import annotations

import json
from pathlib import Path

from pure_data.config import REPO_ROOT
from pure_data.provenance.manifest import Manifest
from pure_data.registry_data import Source, all_sources

MANIFEST_DIR = REPO_ROOT / "manifests"


def manifest_path(source_id: str) -> Path:
    return MANIFEST_DIR / f"{source_id}.json"


def load_manifest(src: Source) -> Manifest:
    p = manifest_path(src.source_id)
    if p.exists():
        return Manifest.load(p)
    return Manifest(source_id=src.source_id, source_name=src.source_name, source_url=src.source_url,
                    category=src.category, subcategory=src.subcategory, source_type=src.kind,
                    provenance_type=src.provenance_type, role=src.role,
                    repository_path=src.destination,
                    contains_evaluation_data=src.role == "evaluation",
                    contains_synthetic_data=True if src.provenance_type == "machine-generated" else None,
                    known_limitations=list(src.notes))


def select(sources: list[Source], *, source: str | None = None, category: str | None = None,
           kind: str | None = None) -> list[Source]:
    out = sources
    if source:
        out = [s for s in out if s.source_id == source]
        if not out:
            raise KeyError(f"unknown source id: {source}")
    if category:
        out = [s for s in out if category in s.category or category in s.destination]
    if kind:
        out = [s for s in out if s.kind == kind]
    return out


def build_registry_file(path: Path | None = None) -> int:
    path = path or REPO_ROOT / "DATA_SOURCES.json"
    entries = []
    for s in all_sources():
        m = load_manifest(s)
        d = s.to_dict()
        d.update({k: getattr(m, k) for k in ("license", "revision", "snapshot_date", "download_status",
                                              "verification_status", "downloaded_bytes", "expected_bytes",
                                              "downloaded_file_count", "record_count")})
        d["manifest"] = f"manifests/{s.source_id}.json"
        entries.append(d)
    path.write_text(json.dumps({"schema": "pure-data/sources@1", "count": len(entries), "sources": entries},
                               indent=2, ensure_ascii=False) + "\n")
    return len(entries)
