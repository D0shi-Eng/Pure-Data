"""Training/evaluation decontamination: exact-hash, 13-gram overlap and MinHash similarity."""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass

from pure_data.validation.dedup import BANDS, NUM_PERM, jaccard_est, minhash, shingles

_ROWS = NUM_PERM // BANDS

_WS = re.compile(r"\s+")
_TOK = re.compile(r"\w+")
N = 13


def norm(text: str) -> str:
    return _WS.sub(" ", text.strip().lower())


def ngrams(text: str, n: int = N) -> set[str]:
    t = _TOK.findall(text.lower())
    return {" ".join(t[i:i + n]) for i in range(len(t) - n + 1)}


@dataclass
class EvalItem:
    eval_id: str
    text: str


class ContaminationIndex:
    def __init__(self, items: list[EvalItem]):
        self.items = {i.eval_id: i for i in items}
        self.exact = {hashlib.sha256(norm(i.text).encode()).hexdigest(): i.eval_id for i in items}
        self.grams: dict[str, set[str]] = {}
        for i in items:
            for g in ngrams(i.text):
                self.grams.setdefault(g, set()).add(i.eval_id)
        self.sigs = {i.eval_id: minhash(shingles(i.text)) for i in items if len(i.text) > 200}
        # LSH banding: candidates share at least one band; at J=0.8 recall is 1-(1-0.8**4)**16 > 0.999.
        # Candidates are then verified with the full signature, so precision is unchanged.
        self.bands: dict[tuple, list[str]] = {}
        for eid, sig in self.sigs.items():
            for b in range(BANDS):
                self.bands.setdefault((b, sig[b * _ROWS:(b + 1) * _ROWS]), []).append(eid)

    def check(self, text: str, near_threshold: float = 0.8) -> list[dict]:
        hits = []
        h = hashlib.sha256(norm(text).encode()).hexdigest()
        if h in self.exact:
            hits.append({"method": "exact", "eval_id": self.exact[h], "score": 1.0})
        overlap: dict[str, int] = {}
        for g in ngrams(text):
            for eid in self.grams.get(g, ()):
                overlap[eid] = overlap.get(eid, 0) + 1
        for eid, c in overlap.items():
            hits.append({"method": f"{N}-gram", "eval_id": eid, "score": c})
        if len(text) > 200 and self.sigs:
            sig = minhash(shingles(text))
            cands = {e for b in range(BANDS) for e in self.bands.get((b, sig[b * _ROWS:(b + 1) * _ROWS]), ())}
            for eid in cands:
                sim = jaccard_est(sig, self.sigs[eid])
                if sim >= near_threshold:
                    hits.append({"method": "minhash", "eval_id": eid, "score": round(sim, 3)})
        return hits
