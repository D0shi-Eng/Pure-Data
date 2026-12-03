"""Runtime configuration (config/pure-data.toml + PURE_DATA_* environment overrides)."""
from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass, field, fields
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


@dataclass
class Settings:
    store_root: Path = REPO_ROOT.parent / "pure-data-store"   # Tier 2: full local store (not in git)
    max_concurrent_downloads: int = 4
    rate_limit_bytes_per_sec: int = 0          # 0 = unlimited
    disk_quota_bytes: int = 45 * 1024**3       # whole store
    per_source_quota_bytes: int = 4 * 1024**3  # files beyond this are left for a later run → PARTIAL
    min_free_bytes: int = 8 * 1024**3
    retries: int = 5
    backoff_base_sec: float = 2.0
    timeout_sec: int = 120
    verify_checksums: bool = True
    allowed_licenses: list[str] = field(default_factory=list)  # empty = record only, do not filter
    hf_token_env: str = "HF_TOKEN"
    github_token_env: str = "GITHUB_TOKEN"

    @property
    def repo_root(self) -> Path:
        return REPO_ROOT


def load_settings(path: Path | None = None) -> Settings:
    path = path or REPO_ROOT / "config" / "pure-data.toml"
    s = Settings()
    data = tomllib.loads(path.read_text()) if path.exists() else {}
    for f in fields(Settings):
        env = os.environ.get(f"PURE_DATA_{f.name.upper()}")
        val = env if env is not None else data.get(f.name)
        if val is None:
            continue
        cur = getattr(s, f.name)
        if isinstance(cur, Path):
            val = Path(val).expanduser()
        elif isinstance(cur, bool):
            val = str(val).lower() in {"1", "true", "yes"} if isinstance(val, str) else bool(val)
        elif isinstance(cur, int):
            val = int(val)
        elif isinstance(cur, float):
            val = float(val)
        setattr(s, f.name, val)
    return s
