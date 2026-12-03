"""Training-readiness checks (no training is run).

SFT / LoRA / QLoRA consume the same supervised data; LoRA and QLoRA differ only in which weights are
trained and in quantisation, so their data gate is the SFT gate plus sequence-length budgets typical of
adapter fine-tuning (2k/4k/8k tokens). Token counts are ESTIMATES (chars / 4) because no tokenizer
model is downloaded; the report labels them as such.
"""
from __future__ import annotations

import json
from pathlib import Path

from pure_data.normalization.atoms import validate_atom
from pure_data.normalization.export import iter_jsonl

BUDGETS = (2048, 4096, 8192)
ROLES = {"system", "user", "assistant", "tool"}


def _est_tokens(text: str) -> int:
    return max(1, len(text) // 4)


def check_chat_file(path: Path, sample: int = 20000) -> dict:
    """Chat/SFT format: messages list, valid roles, last turn assistant, non-empty content."""
    n = bad = 0
    errs: dict[str, int] = {}
    lens = []
    for r in iter_jsonl(path):
        if n >= sample:
            break
        n += 1
        msgs = r.get("messages")
        problem = None
        if not isinstance(msgs, list) or not msgs:
            problem = "no messages"
        else:
            roles = [m.get("role") for m in msgs if isinstance(m, dict)]
            if any(x not in ROLES for x in roles):
                problem = "unknown role"
            elif "assistant" not in roles:
                problem = "no assistant turn"
            elif any(not (m.get("content") or m.get("tool_calls")) for m in msgs if isinstance(m, dict)):
                problem = "empty content"
        if problem:
            bad += 1
            errs[problem] = errs.get(problem, 0) + 1
        else:
            lens.append(_est_tokens(json.dumps(msgs, ensure_ascii=False)))
    return _summ(path, n, bad, errs, lens)


def check_instruction_file(path: Path, sample: int = 20000) -> dict:
    n = bad = 0
    errs: dict[str, int] = {}
    lens = []
    for r in iter_jsonl(path):
        if n >= sample:
            break
        n += 1
        if not (isinstance(r.get("instruction"), str) and r["instruction"].strip()):
            bad += 1; errs["empty instruction"] = errs.get("empty instruction", 0) + 1; continue
        if not isinstance(r.get("response"), str):
            bad += 1; errs["missing response"] = errs.get("missing response", 0) + 1; continue
        lens.append(_est_tokens(r["instruction"] + json.dumps(r.get("input"), ensure_ascii=False) + r["response"]))
    return _summ(path, n, bad, errs, lens)


def check_atoms_file(path: Path) -> dict:
    n = bad = 0
    errs: dict[str, int] = {}
    for r in iter_jsonl(path):
        n += 1
        e = validate_atom(r)
        if e:
            bad += 1
            for x in e:
                errs[x] = errs.get(x, 0) + 1
    return {"file": path.name, "checked": n, "invalid": bad, "errors": errs, "ready": n > 0 and bad == 0}


def _summ(path, n, bad, errs, lens):
    lens.sort()
    pct = (lambda q: lens[min(len(lens) - 1, int(q * len(lens)))] if lens else None)
    fit = {f"fits_{b}": round(sum(1 for x in lens if x <= b) / len(lens), 4) if lens else None for b in BUDGETS}
    return {"file": path.name, "checked": n, "invalid": bad, "errors": errs,
            "est_tokens_p50": pct(0.5), "est_tokens_p95": pct(0.95), **fit,
            "ready": n > 0 and bad / n < 0.01}
