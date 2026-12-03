"""Per-source manifest model (the evidence record for every source)."""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path

STATUSES = ("PENDING", "DOWNLOADING", "DOWNLOADED", "VERIFIED", "PARTIAL", "ACCESS_RESTRICTED",
            "LICENSE_RESTRICTED", "STORAGE_BLOCKED", "SOURCE_UNAVAILABLE", "FAILED")


def now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


@dataclass
class Manifest:
    source_id: str
    source_name: str
    source_url: str
    resolved_url: str | None = None
    publisher: str | None = None
    category: str | None = None
    subcategory: str | None = None
    source_type: str | None = None
    provenance_type: str | None = None
    role: str | None = None
    license: str | None = None
    license_url: str | None = None
    redistribution_allowed: bool | None = None
    training_use_allowed: bool | None = None
    revision: str | None = None
    snapshot_date: str | None = None
    download_started_at: str | None = None
    download_completed_at: str | None = None
    expected_file_count: int | None = None
    downloaded_file_count: int | None = None
    expected_bytes: int | None = None
    downloaded_bytes: int | None = None
    record_count: int | None = None
    sha256_manifest: str | None = None
    local_path: str | None = None
    repository_path: str | None = None
    download_status: str = "PENDING"
    verification_status: str = "PENDING"
    publication_status: str = "PENDING"
    contains_synthetic_data: bool | None = None
    contains_evaluation_data: bool | None = None
    verification_evidence: list[str] = field(default_factory=list)
    known_limitations: list[str] = field(default_factory=list)

    def __post_init__(self):
        for s in (self.download_status, self.verification_status):
            if s not in STATUSES:
                raise ValueError(f"invalid status {s!r}")

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=2, ensure_ascii=False) + "\n"

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.to_json())

    @classmethod
    def load(cls, path: Path) -> "Manifest":
        return cls(**json.loads(path.read_text()))

    def add_evidence(self, text: str) -> None:
        if text not in self.verification_evidence:
            self.verification_evidence.append(text)

    def limit(self, text: str) -> None:
        if text not in self.known_limitations:
            self.known_limitations.append(text)
