"""Readiness of the approved training sets — checked, not assumed. No model is trained.

For every file in ``training/approved/``:

1. **Schema**: every record is validated against ``schemas/training/<format>.schema.json`` (knowledge atoms
   against ``schemas/knowledge-atom.schema.json``) — a full pass, not a sample.
2. **Isolation**: no record id is a decontamination suspect and no ``instance_id`` is an evaluation instance id;
   every record carries a licence (full pass).
3. **Tool calls** (tool-calling/agent): every assistant tool call names a declared tool (when tools are declared)
   and its ``arguments`` parse as JSON; declared ``input_schema`` objects are valid JSON Schemas.
4. **Tokenizer**: a deterministic sample is rendered with the ChatML template and tokenized with a real
   tokenizer (``tokenizer.json``); special tokens must map to single ids; length quantiles are reported against
   common ``max_seq_len`` values for SFT / LoRA / QLoRA.
5. **Data loader**: the file is opened with Hugging Face ``datasets`` (streaming JSON loader) and real batches
   are collated into ``input_ids`` / ``attention_mask`` / ``labels`` arrays (labels = -100 outside assistant
   turns); shapes, dtypes and the presence of supervised tokens are asserted.
"""
from __future__ import annotations

import gzip
import json
from pathlib import Path

import numpy as np

from pure_data.config import REPO_ROOT
from pure_data.training.approve import APPROVED, eval_instance_ids, suspects

FORMAT_BY_TASK = {"sft": None, "agent": "agent", "tool-calling": "tool-calling", "pretraining": "document",
                  "counterfactual": "counterfactual", "knowledge-atoms": "atom"}
IM_START, IM_END = "<|im_start|>", "<|im_end|>"


def _schema(fmt: str, root: Path):
    from jsonschema import Draft202012Validator
    p = root / ("schemas/knowledge-atom.schema.json" if fmt == "atom" else f"schemas/training/{fmt}.schema.json")
    s = json.loads(p.read_text())
    Draft202012Validator.check_schema(s)
    return Draft202012Validator(s)


def fmt_of(path: Path, rec: dict) -> str:
    parts = path.parts
    task = parts[parts.index("approved") + 1]
    if task == "sft":
        return "instruction" if rec.get("format") == "instruction" else "chat"
    return FORMAT_BY_TASK[task]


def render(rec: dict, fmt: str) -> list[tuple[str, bool]]:
    """Render to ChatML segments: (text, supervised?). Assistant turns are supervised."""
    if fmt == "instruction":
        inp = rec["input"]
        user = f"{rec['instruction']}\n\nFile: {inp.get('file')}\n```\n{inp.get('code')}\n```"
        return [(f"{IM_START}user\n{user}{IM_END}\n{IM_START}assistant\n", False), (rec["response"] + IM_END, True)]
    if fmt in ("chat", "agent", "tool-calling"):
        segs = []
        if fmt == "tool-calling":
            segs.append((f"{IM_START}system\n# Tools\n{json.dumps(rec['tools'], ensure_ascii=False)}{IM_END}\n", False))
        for m in rec["messages"]:
            body = m.get("content") or ""
            if m.get("tool_calls"):
                body += "".join(f"\n<tool_call>{json.dumps(tc.get('function', tc), ensure_ascii=False)}</tool_call>"
                                for tc in m["tool_calls"])
            head = f"{IM_START}{m['role']}\n"
            if m["role"] == "assistant":
                segs += [(head, False), (body + IM_END, True), ("\n", False)]
            else:
                segs.append((head + body + IM_END + "\n", False))
        return segs
    if fmt == "document":
        return [(rec["text"], True)]
    if fmt == "counterfactual":
        return [(f"{IM_START}user\nTrue or false: {rec['claim']}{IM_END}\n{IM_START}assistant\n", False),
                (f"false. Correct: {json.dumps(rec['correct_value'], ensure_ascii=False)}{IM_END}", True)]
    if fmt == "atom":
        return [(f"{IM_START}user\n{rec['subject']} {rec['relation']}?{IM_END}\n{IM_START}assistant\n", False),
                (f"{json.dumps(rec['value'], ensure_ascii=False)}{IM_END}", True)]
    raise ValueError(fmt)


def encode(tok, rec: dict, fmt: str, max_len: int) -> tuple[list[int], list[int]]:
    ids, labels = [], []
    for text, sup in render(rec, fmt):
        e = tok.encode(text, add_special_tokens=False).ids
        ids += e
        labels += e if sup else [-100] * len(e)
    return ids[:max_len], labels[:max_len]


def collate(rows: list[tuple[list[int], list[int]]], pad_id: int) -> dict[str, np.ndarray]:
    L = max(len(i) for i, _ in rows)
    input_ids = np.full((len(rows), L), pad_id, dtype=np.int64)
    attn = np.zeros((len(rows), L), dtype=np.int64)
    labels = np.full((len(rows), L), -100, dtype=np.int64)
    for r, (i, lab) in enumerate(rows):
        input_ids[r, :len(i)] = i
        attn[r, :len(i)] = 1
        labels[r, :len(lab)] = lab
    return {"input_ids": input_ids, "attention_mask": attn, "labels": labels}


def _tool_checks(rec: dict, fmt: str) -> list[str]:
    errs = []
    declared = None
    if fmt == "tool-calling":
        from jsonschema import Draft202012Validator
        declared = set()
        for t in rec["tools"]:
            declared.add(t["name"])
            sch = t.get("input_schema") or t.get("parameters")
            if sch is not None:
                try:
                    Draft202012Validator.check_schema(sch)
                except Exception as e:  # noqa: BLE001
                    errs.append(f"invalid tool schema {t['name']}: {str(e)[:80]}")
    for m in rec.get("messages") or []:
        for tc in m.get("tool_calls") or []:
            fn = tc.get("function") or {}
            if declared is not None and fn.get("name") not in declared:
                errs.append(f"undeclared tool {fn.get('name')}")
            a = fn.get("arguments")
            if isinstance(a, str):
                try:
                    json.loads(a)
                except ValueError:
                    errs.append("tool arguments not JSON")
    return errs


def check_file(path: Path, tok, root: Path = REPO_ROOT, sample_every: int = 50, sample_cap: int = 2000,
               batch_size: int = 8, max_len: int = 32768) -> dict:
    sus = set(suspects(root))
    ev = eval_instance_ids(root) | {h["eval_id"] for hs in suspects(root).values() for h in hs}
    validators, n, schema_err, iso_err, tool_err, no_lic = {}, 0, 0, 0, 0, 0
    examples, lens, sup_tokens = [], [], []
    fmt0 = None
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        for line in fh:
            rec = json.loads(line)
            fmt = fmt_of(path, rec)
            fmt0 = fmt0 or fmt
            v = validators.get(fmt) or validators.setdefault(fmt, _schema(fmt, root))
            errs = list(v.iter_errors(rec))
            if errs:
                schema_err += 1
                if len(examples) < 5:
                    examples.append(f"{rec.get('id') or rec.get('atom_id')}: {errs[0].message[:120]}")
            rid = rec.get("id") or rec.get("atom_id")
            if rid in sus or (rec.get("instance_id") and rec["instance_id"] in ev):
                iso_err += 1
            if not ((rec.get("provenance") or {}).get("license") or rec.get("source_license")):
                no_lic += 1
            if fmt in ("agent", "tool-calling", "chat"):
                te = _tool_checks(rec, fmt)
                if te:
                    tool_err += 1
                    if len(examples) < 5:
                        examples.append(f"{rid}: {te[0]}")
            if n % sample_every == 0 and len(lens) < sample_cap and not errs:
                ids, labels = encode(tok, rec, fmt, 10 ** 9)
                lens.append(len(ids))
                sup_tokens.append(sum(1 for x in labels if x != -100))
            n += 1
    # real data loader + collation
    import datasets
    datasets.disable_progress_bars()
    ds = datasets.load_dataset("json", data_files=str(path), split="train", streaming=True)
    pad = tok.token_to_id("<|endoftext|>")
    batches, rows, loader_err = 0, [], None
    try:
        for rec in ds:
            rows.append(encode(tok, rec, fmt_of(path, rec), max_len))
            if len(rows) == batch_size:
                b = collate(rows, pad)
                assert b["input_ids"].shape == b["labels"].shape == b["attention_mask"].shape
                assert b["input_ids"].dtype == np.int64 and (b["attention_mask"].sum(1) > 0).all()
                assert ((b["labels"] != -100).sum(1) > 0).all(), "a row has no supervised token"
                batches += 1
                rows = []
                if batches >= 4:
                    break
    except Exception as e:  # noqa: BLE001
        loader_err = f"{type(e).__name__}: {str(e)[:200]}"
    q = np.percentile(lens, [50, 90, 99, 100]).tolist() if lens else []
    over = {k: round(float(np.mean(np.array(lens) > k)), 4) for k in (2048, 4096, 8192, 32768)} if lens else {}
    ok = (n > 0 and schema_err == 0 and iso_err == 0 and no_lic == 0 and tool_err == 0 and loader_err is None
          and batches >= 1 and (not sup_tokens or min(sup_tokens) > 0))
    return {"file": str(path.relative_to(root)), "format": fmt0, "records": n, "schema_errors": schema_err,
            "isolation_violations": iso_err, "records_without_licence": no_lic, "tool_call_errors": tool_err,
            "examples": examples, "tokenized_sample": len(lens),
            "tokens_p50_p90_p99_max": [int(x) for x in q], "share_longer_than": over,
            "min_supervised_tokens_in_sample": min(sup_tokens) if sup_tokens else None,
            "loader": "datasets.load_dataset('json', streaming=True)", "batches_collated": batches,
            "batch_size": batch_size, "loader_error": loader_err, "ready": ok}


def run(tokenizer_path: Path, root: Path = REPO_ROOT, files: list[Path] | None = None, log=print) -> dict:
    from tokenizers import Tokenizer
    tok = Tokenizer.from_file(str(tokenizer_path))
    for sp in (IM_START, IM_END, "<|endoftext|>"):
        assert tok.token_to_id(sp) is not None, f"tokenizer lacks {sp}"
        assert len(tok.encode(sp, add_special_tokens=False).ids) == 1, f"{sp} is not a single token"
    files = files or sorted(p for p in (root / APPROVED).rglob("*.jsonl.gz") if ".parts" not in p.parts)
    files = [f for f in files if ".parts" not in f.parts]
    res = []
    for f in files:
        if f.stat().st_size < 200 and f.read_bytes().startswith(b"version https://git-lfs"):
            res.append({"file": str(f.relative_to(root)), "ready": False, "loader_error": "LFS pointer, no content"})
            continue
        r = check_file(f, tok, root)
        log(f"readiness {r['file']}: records={r['records']} schema_err={r['schema_errors']} "
            f"iso={r['isolation_violations']} tool_err={r['tool_call_errors']} batches={r['batches_collated']} "
            f"ready={r['ready']}")
        res.append(r)
    by_task: dict[str, list[bool]] = {}
    for r in res:
        fp = Path(r["file"]).parts
        task = fp[fp.index("approved") + 1]
        by_task.setdefault(task, []).append(r["ready"])

    def gate(*tasks):
        vals = [v for t in tasks for v in by_task.get(t, [])]
        return "PASS" if vals and all(vals) else ("FAIL" if vals else "NO_DATA")
    gates = {"SFT": gate("sft"), "LoRA": gate("sft"), "QLoRA": gate("sft"),
             "Counterfactual": gate("counterfactual"), "Tool-Calling": gate("tool-calling"),
             "Agent": gate("agent"), "Knowledge-Atoms": gate("knowledge-atoms"),
             "Continued-Pretraining": gate("pretraining"),
             "ANA-ECC_v0.3": "BLOCKED: specification not available to this session (ana-ecc/spec/README.md)",
             "ANA-ECC_v0.4": "BLOCKED: specification not available to this session (ana-ecc/spec/README.md)"}
    return {"tokenizer": str(tokenizer_path.name), "note": __doc__.strip().splitlines()[0], "files": res,
            "gates": gates}
