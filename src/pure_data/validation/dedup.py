"""Exact (sha256) and near-duplicate (MinHash + LSH banding) detection."""
from __future__ import annotations

import hashlib
import re
from collections import defaultdict

_TOKEN = re.compile(r"\w+", re.UNICODE)
NUM_PERM = 64
BANDS = 16
_MASK = (1 << 61) - 1
_SEEDS = [int.from_bytes(hashlib.sha256(f"pd-{i}".encode()).digest()[:8], "big") | 1 for i in range(NUM_PERM)]
try:
    import numpy as _np
    _SEEDS_NP = _np.array(_SEEDS, dtype=_np.uint64)
except ImportError:  # pragma: no cover
    _SEEDS_NP = None


def shingles(text: str, k: int = 5) -> set[int]:
    toks = _TOKEN.findall(text.lower())
    if len(toks) < k:
        return ({int.from_bytes(hashlib.blake2b(" ".join(toks).encode(), digest_size=8).digest(), "big")}
                if toks else set())  # deterministic across processes (builtin hash() is salted)
    return {int.from_bytes(hashlib.blake2b(" ".join(toks[i:i + k]).encode(), digest_size=8).digest(), "big")
            for i in range(len(toks) - k + 1)}


def minhash(sh: set[int]) -> tuple[int, ...]:
    """Vectorised MinHash. uint64 multiply wraps mod 2**64; masking to 61 bits gives exactly the same
    value as Python's big-int ((x*a) ^ (a>>7)) & MASK, so signatures are unchanged (see tests)."""
    if not sh:
        return tuple([_MASK] * NUM_PERM)
    import numpy as np
    x = np.fromiter(sh, dtype=np.uint64, count=len(sh))
    a = _SEEDS_NP[:, None]
    with np.errstate(over="ignore"):
        v = ((x[None, :] * a) ^ (a >> np.uint64(7))) & np.uint64(_MASK)
    return tuple(int(t) for t in v.min(axis=1))


def minhash_reference(sh: set[int]) -> tuple[int, ...]:
    if not sh:
        return tuple([_MASK] * NUM_PERM)
    return tuple(min(((x * a) ^ (a >> 7)) & _MASK for x in sh) for a in _SEEDS)


def jaccard_est(a: tuple[int, ...], b: tuple[int, ...]) -> float:
    return sum(x == y for x, y in zip(a, b)) / NUM_PERM


def exact_duplicates(records: list[tuple[str, str]]) -> dict[str, list[str]]:
    """records = (key, sha256). Returns sha256 -> keys for groups with >1 member."""
    groups = defaultdict(list)
    for key, sha in records:
        if sha:
            groups[sha].append(key)
    return {h: ks for h, ks in groups.items() if len(ks) > 1}


def near_duplicates(docs: dict[str, str], threshold: float = 0.8) -> list[tuple[str, str, float]]:
    sigs = {k: minhash(shingles(v)) for k, v in docs.items()}
    rows = NUM_PERM // BANDS
    buckets = defaultdict(list)
    for k, s in sigs.items():
        for b in range(BANDS):
            buckets[(b, s[b * rows:(b + 1) * rows])].append(k)
    seen, out = set(), []
    for ks in buckets.values():
        for i in range(len(ks)):
            for j in range(i + 1, len(ks)):
                pair = tuple(sorted((ks[i], ks[j])))
                if pair in seen:
                    continue
                seen.add(pair)
                sim = jaccard_est(sigs[pair[0]], sigs[pair[1]])
                if sim >= threshold:
                    out.append((pair[0], pair[1], sim))
    return out


def record_digest(text: str) -> bytes:
    """16-byte content digest for record-level exact dedup (whitespace/case normalised)."""
    return hashlib.blake2b(" ".join(text.lower().split()).encode(), digest_size=16).digest()
