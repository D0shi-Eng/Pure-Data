"""Process-pool workers for corpus-scale validation (module-level so they are picklable)."""
from __future__ import annotations

import json
from pathlib import Path

from pure_data.normalization.export import iter_jsonl
from pure_data.validation.dedup import record_digest

_IDX = None


def record_text(r: dict) -> str:
    """The content that identifies a training record, independent of ids/provenance."""
    for k in ("text", "response"):
        if isinstance(r.get(k), str):
            return (r.get("instruction") or "") + "\n" + r[k]
    if r.get("messages") is not None:
        return json.dumps(r["messages"], ensure_ascii=False, sort_keys=True)
    if r.get("fix"):
        return json.dumps([r.get("issue"), r.get("fix")], ensure_ascii=False, sort_keys=True)
    return json.dumps({k: v for k, v in r.items() if k not in ("id", "provenance")}, ensure_ascii=False, sort_keys=True)


def digest_file(path: str) -> tuple[str, int, list[bytes]]:
    """Stream one export; return digests in record order (16 B each: bounded memory)."""
    out = [record_digest(record_text(r)) for r in iter_jsonl(Path(path))]
    return path, len(out), out


def _init_index(items):
    global _IDX
    from pure_data.validation.decontam import ContaminationIndex, EvalItem
    _IDX = ContaminationIndex([EvalItem(i, t) for i, t in items])


def decontam_file(path: str) -> tuple[str, int, list[dict]]:
    n, flagged = 0, []
    for r in iter_jsonl(Path(path)):
        n += 1
        text = r.get("instruction") or r.get("text") or record_text(r)
        hits = _IDX.check(text[:50000])
        strong = [h for h in hits if h["method"] in ("exact", "minhash") or h["score"] >= 3]
        if strong:
            flagged.append({"id": r.get("id"), "hits": strong[:10]})
    return path, n, flagged
