"""Second-pass review of decontamination suspects.

Every suspect stays out of approved training whatever its class (quarantine is the default; clearing a record
needs a human decision recorded in ``reports/decontamination/cleared.jsonl``, which is empty). The review only
explains *how strong* the evidence is, so that the decision can be audited:

- SAME_INSTANCE      the training record's task ``instance_id`` equals the evaluation id it matched
- EXACT_OR_NEAR      exact normalised-text match or MinHash Jaccard >= 0.8
- SAME_REPO_OVERLAP  13-gram overlap with an evaluation task from the same repository as the training task
- STRONG_NGRAM       >= 20 shared 13-grams with one evaluation item
- WEAK_NGRAM         3-19 shared 13-grams (often shared boilerplate, still withheld)
"""
from __future__ import annotations

import gzip
import json
from collections import Counter, defaultdict
from pathlib import Path

from pure_data.config import REPO_ROOT

CLASSES = ("SAME_INSTANCE", "EXACT_OR_NEAR", "SAME_REPO_OVERLAP", "STRONG_NGRAM", "WEAK_NGRAM")


def repo_of(instance_id: str | None) -> str | None:
    """SWE-bench style ids: owner__repo-NUMBER (or -sha / _prN variants)."""
    if not instance_id or "__" not in instance_id:
        return None
    owner, rest = instance_id.split("__", 1)
    return f"{owner}/{rest.rsplit('-', 1)[0]}".lower()


def classify(instance_id: str | None, hits: list[dict]) -> str:
    if instance_id and any(h["eval_id"] == instance_id for h in hits):
        return "SAME_INSTANCE"
    if any(h["method"] in ("exact", "minhash") for h in hits):
        return "EXACT_OR_NEAR"
    r = repo_of(instance_id)
    if r and any(repo_of(h["eval_id"]) == r for h in hits):
        return "SAME_REPO_OVERLAP"
    if max((h["score"] for h in hits if h["method"].endswith("-gram")), default=0) >= 20:
        return "STRONG_NGRAM"
    return "WEAK_NGRAM"


def review(root: Path = REPO_ROOT, inputs: dict[str, Path] | None = None) -> dict:
    sus = [json.loads(x) for x in (root / "reports/decontamination/suspected.jsonl").open()]
    want = defaultdict(set)
    for s in sus:
        want[s["file"]].add(s["id"])
    inst: dict[str, str | None] = {}
    unread = []
    for f, ids in want.items():
        p = (inputs or {}).get(f) or root / "staging/normalized" / f
        if not p.exists() or p.stat().st_size < 200:
            unread.append(f)
            continue
        with gzip.open(p, "rt", encoding="utf-8") as fh:
            for line in fh:
                if not ids:
                    break
                # cheap prefilter: the id is near the start of each line
                head = line[:400]
                rid = next((i for i in ids if f'"{i}"' in head), None)
                if rid:
                    inst[rid] = json.loads(line).get("instance_id")
                    ids.discard(rid)
    cls = Counter()
    per_file = defaultdict(Counter)
    methods = Counter()
    rows = []
    for s in sus:
        c = classify(inst.get(s["id"]), s["hits"])
        cls[c] += 1
        per_file[s["file"]][c] += 1
        for h in s["hits"]:
            methods[h["method"]] += 1
        rows.append({"id": s["id"], "file": s["file"], "instance_id": inst.get(s["id"]), "class": c,
                     "decision": "QUARANTINED", "max_score": max(h["score"] for h in s["hits"]),
                     "eval_ids": sorted({h["eval_id"] for h in s["hits"]})[:10]})
    cleared_p = root / "reports/decontamination/cleared.jsonl"
    cleared = [json.loads(x) for x in cleared_p.open()] if cleared_p.exists() else []
    out = {"suspects": len(sus), "classes": {k: cls.get(k, 0) for k in CLASSES},
           "hit_methods": dict(methods), "per_file": {k: dict(v) for k, v in sorted(per_file.items())},
           "instance_id_resolved": sum(1 for v in inst.values() if v), "inputs_not_in_checkout": sorted(unread),
           "cleared_by_human_review": len(cleared), "decision": "all suspects withheld from training/approved",
           "note": __doc__.strip()}
    d = root / "reports/decontamination"
    (d / "review.json").write_text(json.dumps(out, indent=1))
    with (d / "review.jsonl").open("w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    if not cleared_p.exists():
        cleared_p.write_text("")
    return out
