"""Tier-1 publication policy derived from GitHub's documented limits, not an arbitrary size cap.

- Git blob hard limit 100 MB, warning at 50 MB  -> files <= 50 MB go to plain git.
- Git LFS (GitHub Free): 2 GB per file; 10 GiB storage + 10 GiB bandwidth / month included
  -> files in (50 MB, 2 GB] go to LFS while the LFS budget lasts.
- The LFS budget defaults to 6 GiB: well inside the included quota so no paid overage can be
  triggered, leaving headroom for clones and future versions.
- Files > 2 GB stay in Tier 2 (no splitting to dodge limits).
- Only licence-cleared exports are eligible at all.
"""
from __future__ import annotations

from dataclasses import dataclass

MB = 1024 * 1024
GIT_MAX = 50 * MB
LFS_MAX_FILE = 2000 * MB
LFS_BUDGET_DEFAULT = 6 * 1024 * MB


@dataclass
class Candidate:
    rel: str
    size: int
    licence_ok: bool
    canonical: bool  # True for .jsonl.gz (canonical); parquet copies are secondary


@dataclass
class Decision:
    rel: str
    size: int
    route: str   # "git" | "lfs" | "tier2"
    reason: str


def plan(cands: list[Candidate], lfs_budget: int = LFS_BUDGET_DEFAULT) -> list[Decision]:
    out: list[Decision] = []
    used = 0
    # canonical files first, then smaller first: maximises how many distinct datasets are published
    for c in sorted(cands, key=lambda c: (not c.canonical, c.size)):
        if not c.licence_ok:
            out.append(Decision(c.rel, c.size, "tier2", "licence not cleared for redistribution"))
        elif c.size <= GIT_MAX:
            out.append(Decision(c.rel, c.size, "git", "<= 50 MB (GitHub blob warning threshold)"))
        elif c.size > LFS_MAX_FILE:
            out.append(Decision(c.rel, c.size, "tier2", "> 2 GB Git LFS per-file limit (GitHub Free)"))
        elif used + c.size > lfs_budget:
            out.append(Decision(c.rel, c.size, "tier2",
                                f"LFS budget {lfs_budget // MB} MB would be exceeded (used {used // MB} MB)"))
        else:
            used += c.size
            out.append(Decision(c.rel, c.size, "lfs", "50 MB-2 GB: Git LFS within included quota"))
    return out
