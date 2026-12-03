"""Training/evaluation exporters.

Every exported record carries `provenance`: source id, revision, licence, location inside the
source, and provenance type. Exporters only restructure original records; they never invent
content. The one exception, counterfactual examples, is written to `training/counterfactual/`
and labelled machine-generated.

All exports are written under ``<store>/exports/<repo-relative path>``; ``pure-data publish``
copies the ones that fit Tier-1 (GitHub) limits into the repository.
"""
from __future__ import annotations

import csv
import hashlib
import os
import shutil
from concurrent.futures import ProcessPoolExecutor, as_completed
import glob
import gzip
import io
import json
import random
import re
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable, Iterator

from pure_data.normalization.atoms import Atom, AtomAllocator, Verification, validate_atom
from pure_data.provenance.manifest import Manifest
from pure_data.provenance.registry import load_manifest
from pure_data.registry_data import all_sources
from pure_data.security.secrets import scan_text


@dataclass
class ExportResult:
    name: str
    path: str
    records: int
    excluded: int = 0
    note: str = ""


def _src(source_id: str):
    return next(s for s in all_sources() if s.source_id == source_id)


def _prov(m: Manifest, location: str | None) -> dict:
    return {"source_id": m.source_id, "source_url": m.source_url, "revision": m.revision,
            "license": m.license, "location": location, "provenance_type": m.provenance_type}


def _raw(m: Manifest) -> Path:
    return Path(m.local_path or "/nonexistent")


def _ready(m: Manifest) -> bool:
    return m.download_status in {"DOWNLOADED", "PARTIAL", "VERIFIED"} and _raw(m).exists()


class Writer:
    """JSONL(.gz) writer that drops records containing secret-like strings."""

    def __init__(self, path: Path):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        # level 6: measured 2x faster than the default 9 for ~5% larger output
        self.tmp = path.with_name(path.name + ".tmp")  # final name appears only on close(): no partial outputs
        self.fh = (gzip.open(self.tmp, "wt", encoding="utf-8", compresslevel=6) if path.suffix == ".gz"
                   else self.tmp.open("w", encoding="utf-8"))
        self.n = self.excluded = 0

    def write(self, rec: dict) -> None:
        line = json.dumps(rec, ensure_ascii=False, default=str)
        if scan_text(line):
            self.excluded += 1
            return
        self.fh.write(line + "\n")
        self.n += 1

    def close(self) -> None:
        self.fh.close()
        os.replace(self.tmp, self.path)


def _parquet_rows(pattern: str) -> Iterator[tuple[str, dict]]:
    import pyarrow.parquet as pq
    for f in sorted(glob.glob(pattern, recursive=True)):
        pf = pq.ParquetFile(f)
        for batch in pf.iter_batches(batch_size=64):  # trajectory rows can be MBs each: bound RAM
            for row in batch.to_pylist():
                yield f, row


# ------------------------------------------------------------------ knowledge atoms
def export_cwe_atoms(out: Path, zip_path: Path | None = None) -> ExportResult:
    """Each atom keeps the XML attributes that qualify it: a Related_Weakness edge is qualified by its view
    (View_ID) and ordinal, a mitigation by its id, phases and strategy. Without them, edges that differ only by
    view would look like duplicates. Atoms whose content gained such conditions carry version=2."""
    m = load_manifest(_src("mitre-cwe"))
    zips = [zip_path] if zip_path else (sorted(_raw(m).glob("*.zip")) if _ready(m) else [])
    if not zips:
        return ExportResult("cwe-atoms", str(out), 0, note="mitre-cwe not downloaded")
    with zipfile.ZipFile(zips[0]) as zf:
        name = next(n for n in zf.namelist() if n.endswith(".xml"))
        xml = zf.read(name)
    import xml.etree.ElementTree as ET
    root = ET.fromstring(xml)
    ns = {"c": root.tag.split("}")[0].strip("{")}
    version = root.get("Version")
    alloc = AtomAllocator("B09", 1)
    w = Writer(out)
    ev = [f"sha256 of {zips[0].name} = {m.sha256_manifest}", f"CWE catalog version {version}"]
    for wk in root.iterfind(".//c:Weakness", ns):
        cid = f"CWE-{wk.get('ID')}"
        loc = f"{name}#Weakness[@ID={wk.get('ID')}]"
        desc = (wk.findtext("c:Description", default="", namespaces=ns) or "").strip()
        facts = [("definition", 1, "has_name", wk.get("Name"), []),
                 ("definition", 1, "has_description", desc, []),
                 ("fact", 2, "has_abstraction", wk.get("Abstraction"), []),
                 ("fact", 2, "has_status", wk.get("Status"), [])]
        for rel in wk.iterfind(".//c:Related_Weakness", ns):
            cond = [f"view=CWE-{rel.get('View_ID')}"] + ([f"ordinal={rel.get('Ordinal')}"] if rel.get("Ordinal") else []) \
                + ([f"chain=CWE-{rel.get('Chain_ID')}"] if rel.get("Chain_ID") else [])
            facts.append(("relation", 3, rel.get("Nature"), f"CWE-{rel.get('CWE_ID')}", cond))
        for mit in wk.iterfind(".//c:Mitigation", ns):
            text = " ".join(" ".join("".join(d.itertext()).split()) for d in mit.iterfind("c:Description", ns))
            if text:
                cond = ([f"mitigation_id={mit.get('Mitigation_ID')}"] if mit.get("Mitigation_ID") else []) + \
                    [f"phase={p.text.strip()}" for p in mit.iterfind("c:Phase", ns) if p.text] + \
                    [f"strategy={x.text.strip()}" for x in mit.iterfind("c:Strategy", ns) if x.text] + \
                    [f"effectiveness={x.text.strip()}" for x in mit.iterfind("c:Effectiveness", ns) if x.text]
                facts.append(("procedure", 4, "has_mitigation", text, cond))
        for kt, stem, relation, value, cond in facts:
            if not value:
                continue
            a = Atom(alloc.next(stem), "cybersecurity", "cwe", f"stem-{stem:02d}", kt, cid, relation, value,
                     m.source_id, m.resolved_url or m.source_url, m.revision, "CWE Terms of Use (MITRE)", loc,
                     "official-structured", conditions=cond, verification=Verification(True, False, None, ev),
                     confidence=None, version=2 if cond else 1, status="active").seal()
            d = a.to_dict()
            assert not validate_atom(d), validate_atom(d)
            w.write(d)
    w.close()
    return ExportResult("cwe-atoms", str(out), w.n, w.excluded,
                        f"CWE {version}; atoms are exact transcriptions of the XML (source_verified=true).")


_CODATA_LINE = re.compile(r"^(?P<q>.+?)\s{2,}(?P<v>[-+]?[\d. ]+(?:e[-+]?\d+)?(?:\.\.\.)?)\s{2,}"
                          r"(?P<u>\(exact\)|[\d. ]+(?:e[-+]?\d+)?)\s*(?P<unit>.*)$")


def parse_codata(text: str) -> list[dict]:
    rows, started = [], False
    for line in text.splitlines():
        if line.startswith("---"):
            started = True
            continue
        if not started or not line.strip():
            continue
        mm = _CODATA_LINE.match(line.rstrip())
        if mm:
            rows.append({"quantity": mm["q"].strip(), "value": mm["v"].replace(" ", ""),
                         "uncertainty": mm["u"].replace(" ", ""), "unit": mm["unit"].strip() or None})
    return rows


def export_codata(atoms_out: Path, cf_out: Path) -> list[ExportResult]:
    m = load_manifest(_src("nist-codata"))
    f = _raw(m) / "allascii.txt"
    if not (_ready(m) and f.exists()):
        return [ExportResult("codata-atoms", str(atoms_out), 0, note="nist-codata not downloaded")]
    text = f.read_text(errors="replace")
    head = "\n".join(text.splitlines()[:12])
    edition = (re.search(r"(20\d\d) CODATA", head) or [None, None])[1]
    rows = parse_codata(text)
    alloc = AtomAllocator("B15", 1)
    w = Writer(atoms_out)
    ev = [f"sha256 of allascii.txt = {m.sha256_manifest}", f"CODATA {edition} adjustment (NIST)"]
    atoms = []
    for i, r in enumerate(rows):
        a = Atom(alloc.next(1), "science", "physical-constants", "stem-01", "constant", r["quantity"], "has_value",
                 {"value": r["value"], "uncertainty": r["uncertainty"], "unit": r["unit"]}, m.source_id,
                 m.resolved_url or m.source_url, m.revision, "NIST (US Government work)", f"allascii.txt#row{i + 1}",
                 "official-structured", conditions=[f"CODATA {edition} recommended value"],
                 verification=Verification(True, False, None, ev), status="active").seal()
        atoms.append(a)
        w.write(a.to_dict())
    w.close()
    # Counterfactuals: deterministic, verifiable perturbations of real constants (synthetic by design).
    rng = random.Random(20261203)
    cw = Writer(cf_out)
    for a in atoms:
        v = a.value["value"].replace("...", "")
        try:
            num = float(v)
        except ValueError:
            continue
        if num == 0:
            continue
        factor = rng.choice([10.0, 0.1, 1.01, 0.99, 2.0])
        wrong = f"{num * factor:.10g}"
        cw.write({"id": f"cf-{a.atom_id}", "kind": "counterfactual", "synthetic": True,
                  "claim": f"The CODATA {edition} value of '{a.subject}' is {wrong} {a.value['unit'] or ''}".strip(),
                  "label": False, "correct_value": a.value, "perturbation": f"x{factor}",
                  "verifiable_against": a.atom_id, "provenance": {**_prov(m, a.source_location),
                                                                  "provenance_type": "machine-generated"}})
    cw.close()
    return [ExportResult("codata-atoms", str(atoms_out), w.n, w.excluded, f"CODATA {edition}: {len(rows)} constants"),
            ExportResult("codata-counterfactual", str(cf_out), cw.n, cw.excluded,
                         "SYNTHETIC: each record is a false claim derived from a real constant, label=false, "
                         "linked to the atom that refutes it.")]


# ------------------------------------------------------------- software engineering
# ------------------------------------------------- chunked, checkpointed, parallel exports
EXPORT_VERSION = "3"


def _parquet_file_rows(f: Path) -> Iterator[dict]:
    import pyarrow.parquet as pq
    for batch in pq.ParquetFile(f).iter_batches(batch_size=64):
        yield from batch.to_pylist()


def _swe_task(sid: str, f: Path) -> Iterator[dict]:
    m = load_manifest(_src(sid))
    for row in _parquet_file_rows(f):
        yield {"id": row["instance_id"], "repo": row["repo"], "base_commit": row["base_commit"],
               "issue": {"problem_statement": row["problem_statement"], "hints": row.get("hints_text"),
                         "issue_numbers": row.get("issue_numbers"), "created_at": row.get("created_at")},
               "fix": {"patch": row["patch"], "authored_by": "human (merged upstream PR)",
                       "pull_number": row.get("pull_number")},
               "tests": {"test_patch": row["test_patch"], "FAIL_TO_PASS": row.get("FAIL_TO_PASS"),
                         "PASS_TO_PASS": row.get("PASS_TO_PASS"), "executed_by_pure_data": False},
               "provenance": _prov(m, f.name)}


def _commitpackft(sid: str, f: Path) -> Iterator[dict]:
    m = load_manifest(_src(sid))
    root = _raw(m)
    with f.open(encoding="utf-8", errors="replace") as fh:
        for i, line in enumerate(fh):
            r = json.loads(line)
            yield {"id": f"commitpackft/{f.parent.name}/{i}", "format": "instruction",
                   "instruction": r["message"].strip(),
                   "input": {"file": r["old_file"], "language": r.get("lang") or f.parent.name,
                             "code": r["old_contents"]},
                   "response": r["new_contents"],
                   "meta": {"commit": r["commit"], "repos": r["repos"], "subject": r.get("subject")},
                   "provenance": {**_prov(m, f"{f.relative_to(root)}:{i + 1}"), "row_license": r.get("license")}}


def _traj_class(resolved, evidence: str | None) -> str:
    if resolved is True and evidence:
        return "verified-success"
    if resolved is False:
        return "failed"
    return "unverified"


TRAJ_FIELDS: dict[str, Callable[[dict], tuple]] = {
    "swe-gym-openhands-sft": lambda r: (None, r["messages"], None, True, "dataset split 'success' (not re-executed)"),
    "swe-gym-sampled": lambda r: (r["instance_id"], r["messages"], r.get("tools"), r["resolved"],
                                  "test_result.report.resolved" if r.get("test_result") else None),
    "swe-gym-verifier": lambda r: (None, r["messages"], None, r["resolved"], "resolved label from dataset"),
    "nvidia-swe-hero": lambda r: (r["instance_id"], r["trajectory"], None, None, None),
    "nvidia-open-swe-traces": lambda r: (r["instance_id"], r["messages"], r.get("tools"), r.get("resolved"),
                                         "resolved field from dataset" if r.get("resolved") is not None else None),
    "nebius-swe-rebench-traj": lambda r: (r.get("instance_id"), r.get("trajectory") or r.get("messages"),
                                          r.get("tools"), r.get("resolved"),
                                          "resolved field from dataset" if r.get("resolved") is not None else None),
}


def _trajectory_qualified(sid: str, f: Path) -> Iterator[dict]:
    """Same as _trajectory, but ids include the subset directory (shard names repeat across subsets)."""
    m = load_manifest(_src(sid))
    sub = f.parent.relative_to(_raw(m)).as_posix()
    for rec in _trajectory(sid, f):
        rec["id"] = f"{sid}/{sub}/{f.stem}/{rec['id'].rsplit('/', 1)[1]}"
        yield rec


def _trajectory(sid: str, f: Path) -> Iterator[dict]:
    m = load_manifest(_src(sid))
    fn = TRAJ_FIELDS[sid]
    for i, row in enumerate(_parquet_file_rows(f)):
        iid, msgs, tools, resolved, ev = fn(row)
        if isinstance(msgs, str):
            try:
                msgs = json.loads(msgs)
            except json.JSONDecodeError:
                msgs = [{"role": "raw", "content": msgs}]
        cls = "verification-label" if sid == "swe-gym-verifier" else _traj_class(resolved, ev)
        yield {"id": f"{sid}/{f.stem}/{i}", "format": "agent-trajectory", "instance_id": iid, "messages": msgs,
               "tools": tools, "outcome": {"resolved": resolved, "evidence": ev, "class": cls},
               "authorship": {"task": "human (real GitHub issue)", "trajectory": "AI-generated"},
               "provenance": {**_prov(m, f.name), "provenance_type": "machine-generated"}}


CHUNK_FUNCS = {"swe-task": _swe_task, "commitpackft": _commitpackft, "trajectory": _trajectory,
               "trajectory-q": _trajectory_qualified}
# Kinds whose output changed after first release; the salt invalidates only their checkpoints.
KIND_SALT = {"trajectory-q": "q1"}


def _fingerprint(f: Path, kind: str = "") -> str:
    st = f.stat()
    salt = KIND_SALT.get(kind)
    return f"{EXPORT_VERSION}|{f}|{st.st_size}|{int(st.st_mtime)}" + (f"|{salt}" if salt else "")


def _write_chunk(job: tuple[str, str, str, str]) -> tuple[str, int, int, dict]:
    """Worker: stream one input file into one gzip part; atomic rename marks it complete."""
    kind, sid, inp, part = job
    w = Writer(Path(part))
    counts: dict[str, int] = {}
    for rec in CHUNK_FUNCS[kind](sid, Path(inp)):
        before = w.n
        w.write(rec)
        cls = (rec.get("outcome") or {}).get("class")
        if cls and w.n > before:  # count only records actually written (not secret-excluded ones)
            counts[cls] = counts.get(cls, 0) + 1
    w.close()
    return inp, w.n, w.excluded, counts


def chunked_export(name: str, kind: str, sid: str, out: Path, inputs: list[Path], note: str,
                   workers: int = 3, log=print) -> ExportResult:
    """Incremental export: one part per input file, checkpointed in state.json, resumable, parallel;
    the final file is the byte-concatenation of gzip parts (a valid multi-member gzip stream)."""
    parts_dir = out.parent / f".{out.name}.parts"
    parts_dir.mkdir(parents=True, exist_ok=True)
    state_p = parts_dir / "state.json"
    state = json.loads(state_p.read_text()) if state_p.exists() else {}
    order_fps = [_fingerprint(f, kind) for f in inputs]
    sig = hashlib.sha256("".join(order_fps).encode()).hexdigest()
    if out.exists() and state.get("_assembled") == sig:  # whole output already built from these exact inputs
        log(f"{name}: up to date (checkpoint), {len(inputs)} chunks")
        for leftover in parts_dir.glob("part-*.jsonl.gz"):
            leftover.unlink()
        return _result(name, out, [state[fp] for fp in order_fps], note)
    jobs, order = [], []
    for k, f in enumerate(inputs):
        fp = _fingerprint(f, kind)
        part = parts_dir / f"part-{k:05d}.jsonl.gz"
        order.append((fp, part))
        if state.get(fp, {}).get("part") == str(part) and part.exists():
            continue
        jobs.append((kind, sid, str(f), str(part)))
    log(f"{name}: {len(inputs)} chunks, {len(inputs) - len(jobs)} already done, {len(jobs)} to process")
    if jobs:
        failures = []
        with ProcessPoolExecutor(max_workers=min(workers, len(jobs))) as ex:
            futs = {ex.submit(_write_chunk, j): j for j in jobs}
            for fut in as_completed(futs):
                j = futs[fut]
                try:
                    inp, n, excl, counts = fut.result()
                except Exception as e:  # noqa: BLE001 - keep checkpointing the chunks that did succeed
                    failures.append(f"{Path(j[2]).name}: {e}")
                    log(f"  {name}: chunk {Path(j[2]).name} FAILED: {e}")
                    continue
                state[_fingerprint(Path(inp), kind)] = {"part": j[3], "records": n, "excluded": excl, "counts": counts}
                tmp = state_p.with_suffix(".tmp")
                tmp.write_text(json.dumps(state, indent=1))
                os.replace(tmp, state_p)  # checkpoint after every finished chunk
                log(f"  {name}: chunk {Path(inp).name} done ({n} records)")
        if failures:
            raise RuntimeError(f"{name}: {len(failures)} chunk(s) failed, others checkpointed: {failures[:3]}")
    live = [state[fp] for fp, _ in order]
    # Low-peak assembly: drop the stale output first (parts are checkpointed, so this is recoverable),
    # then append each part and delete it immediately: peak extra disk ~= one part, not 2x the dataset.
    expected = sum(part.stat().st_size for _, part in order)
    if out.exists():
        out.unlink()
    tmp = out.with_name(out.name + ".tmp")
    with tmp.open("wb") as dst:
        for _, part in order:
            with part.open("rb") as src:
                shutil.copyfileobj(src, dst, 8 << 20)
            dst.flush()
            part.unlink()
    if tmp.stat().st_size != expected:
        raise OSError(f"assembly size mismatch for {out}: {tmp.stat().st_size} != {expected}")
    os.replace(tmp, out)
    state["_assembled"] = sig
    state_p.write_text(json.dumps(state, indent=1))
    return _result(name, out, live, note)


def _result(name: str, out: Path, live: list[dict], note: str) -> ExportResult:
    counts: dict[str, int] = {}
    for v in live:
        for c, n in v["counts"].items():
            counts[c] = counts.get(c, 0) + n
    return ExportResult(name, str(out), sum(v["records"] for v in live), sum(v["excluded"] for v in live),
                        (json.dumps(counts) + " " if counts else "") + note)


def export_swe_gym_tasks(out: Path, log=print) -> list[ExportResult]:
    res = []
    for sid in ("swe-gym", "swe-gym-raw"):
        m = load_manifest(_src(sid))
        if not _ready(m):
            res.append(ExportResult(sid, "", 0, note="not downloaded")); continue
        inputs = sorted(_raw(m).glob("**/*.parquet"))
        res.append(chunked_export(sid, "swe-task", sid, out.with_name(f"{sid}.linked.jsonl.gz"), inputs,
                                  "issue → human fix → regression tests (linked).", log=log))
    return res


def export_commitpackft(out: Path, log=print) -> ExportResult:
    m = load_manifest(_src("commitpackft"))
    if not _ready(m):
        return ExportResult("commitpackft-sft", str(out), 0, note="not downloaded")
    inputs = sorted(_raw(m).glob("data/*/data.jsonl"), key=lambda p: -p.stat().st_size)  # big first: better packing
    return chunked_export("commitpackft-sft", "commitpackft", "commitpackft", out, inputs,
                          "Real commits: message=instruction, old file=input, new file=response.", log=log)


def export_trajectories(out_dir: Path, log=print) -> list[ExportResult]:
    res = []
    for sid in TRAJ_FIELDS:
        m = load_manifest(_src(sid))
        if not _ready(m):
            res.append(ExportResult(sid, "", 0, note="not downloaded")); continue
        inputs = sorted(_raw(m).glob("**/*.parquet"))
        stems = [f.name for f in inputs]
        kind = "trajectory-q" if len(stems) != len(set(stems)) else "trajectory"
        res.append(chunked_export(sid, kind, sid, out_dir / f"{sid}.jsonl.gz", inputs,
                                  "AI-generated trajectories on real tasks.", log=log))
    return res


# ------------------------------------------------------------------- documents
DOC_SETS = {
    "owasp-cheatsheets": ["cheatsheets/*.md"],
    "cpython": ["Doc/**/*.rst"],
    "rust-book": ["src/*.md"],
    "rust-reference": ["src/**/*.md"],
    "google-eng-practices": ["**/*.md"],
    "google-styleguide": ["*.md", "*.html"],
    "mcp-spec": ["docs/**/*.md", "docs/**/*.mdx"],
    "owasp-asvs": ["5.0/en/*.md"],
    "twelve-factor": ["content/en/*.md"],
    "opentelemetry-docs": ["content/en/docs/concepts/**/*.md"],
}


def export_documents(out_dir: Path) -> list[ExportResult]:
    res = []
    for sid, globs in DOC_SETS.items():
        m = load_manifest(_src(sid))
        root = _raw(m) / "source"
        if not (_ready(m) and root.exists()):
            res.append(ExportResult(sid, "", 0, note="not downloaded"))
            continue
        p = out_dir / f"{sid}.jsonl.gz"
        w = Writer(p)
        seen = set()
        for g in globs:
            for f in sorted(root.glob(g)):
                if f in seen or not f.is_file():
                    continue
                seen.add(f)
                text = f.read_text(encoding="utf-8", errors="replace")
                if len(text.strip()) < 200:
                    continue
                w.write({"id": f"{sid}/{f.relative_to(root).as_posix()}", "format": "document", "text": text,
                         "provenance": _prov(m, f.relative_to(root).as_posix())})
        w.close()
        res.append(ExportResult(sid, str(p), w.n, w.excluded, "full original documents (pretraining)."))
    return res


# ------------------------------------------------------------------ tool calling
def export_mcp_tools(out: Path) -> ExportResult:
    m = load_manifest(_src("mcp-registry"))
    f = _raw(m) / "servers.jsonl"
    if not (_ready(m) and f.exists()):
        return ExportResult("mcp-registry-tools", str(out), 0, note="mcp-registry not downloaded")
    w = Writer(out)
    for i, line in enumerate(f.read_text().splitlines()):
        r = json.loads(line)
        srv = r.get("server", r)
        w.write({"id": f"mcp-registry/{srv.get('name', i)}", "format": "tool-discovery",
                 "server": {k: srv.get(k) for k in ("name", "description", "version", "repository", "packages", "remotes")},
                 "provenance": _prov(m, f"servers.jsonl:{i + 1}")})
    w.close()
    return ExportResult("mcp-registry-tools", str(out), w.n, w.excluded, "MCP server discovery records.")


# ------------------------------------------------------------------ evaluation
def _eval_items_humaneval(m: Manifest):
    for f in (_raw(m) / "source").glob("data/HumanEval.jsonl.gz"):
        with gzip.open(f, "rt") as fh:
            for line in fh:
                r = json.loads(line)
                yield r["task_id"], r["prompt"], r, f"data/{f.name}"


def _eval_items_gsm8k(m: Manifest):
    for f in sorted((_raw(m) / "source").glob("grade_school_math/data/*.jsonl")):
        for i, line in enumerate(f.read_text().splitlines()):
            r = json.loads(line)
            yield f"gsm8k/{f.stem}/{i}", r["question"], r, f"grade_school_math/data/{f.name}:{i + 1}"


def _eval_items_swebv(m: Manifest):
    for f, r in _parquet_rows(str(_raw(m) / "**/*.parquet")):
        yield r["instance_id"], r["problem_statement"], {k: r[k] for k in r if k != "patch"} | {"patch": r.get("patch")}, Path(f).name


def _eval_items_ifeval(m: Manifest):
    for f in (_raw(m) / "source").glob("instruction_following_eval/data/input_data.jsonl"):
        for i, line in enumerate(f.read_text().splitlines()):
            r = json.loads(line)
            yield f"ifeval/{r['key']}", r["prompt"], r, f"instruction_following_eval/data/input_data.jsonl:{i + 1}"


def _eval_items_mmlu_pro(m: Manifest):
    return iter(())


EVALS = {"humaneval": ("coding", _eval_items_humaneval), "gsm8k": ("mathematics", _eval_items_gsm8k),
         "swe-bench-verified": ("software-engineering", _eval_items_swebv), "ifeval": ("reasoning", _eval_items_ifeval)}


def export_evaluation(eval_root: Path) -> list[ExportResult]:
    res = []
    for sid, (cat, fn) in EVALS.items():
        m = load_manifest(_src(sid))
        if not _ready(m):
            res.append(ExportResult(sid, "", 0, note="not downloaded"))
            continue
        p = eval_root / cat / sid / "normalized" / "items.jsonl.gz"
        w = Writer(p)
        for eid, text, rec, loc in fn(m):
            w.write({"eval_id": eid, "text": text, "record": rec, "split": "evaluation-only",
                     "provenance": _prov(m, loc)})
        w.close()
        res.append(ExportResult(sid, str(p), w.n, w.excluded, "EVALUATION ONLY — never mixed into training/."))
    return res


def iter_jsonl(path: Path) -> Iterable[dict]:
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as fh:
        for line in fh:
            yield json.loads(line)


def to_parquet(jsonl: Path, out: Path, batch: int = 2000, max_batch_bytes: int = 64 << 20) -> int:
    """Stream a JSONL(.gz) export into Parquet in bounded batches. Column set is fixed from the first batch;
    nested values are JSON strings; keys first seen later go into `_extra` (lossless)."""
    import pyarrow as pa
    import pyarrow.parquet as pq
    if out.exists() and out.stat().st_mtime >= jsonl.stat().st_mtime:
        return pq.ParquetFile(out).metadata.num_rows  # checkpoint: already converted from this input
    def cell(v):
        return None if v is None else (json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else str(v))
    tmp = out.with_name(out.name + ".tmp")
    out.parent.mkdir(parents=True, exist_ok=True)
    writer = keys = None
    buf: list[dict] = []
    n = 0
    def flush():
        nonlocal writer, keys
        if not buf:
            return
        if keys is None:
            keys = sorted({k for r in buf for k in r})
        cols = {k: [cell(r.get(k)) for r in buf] for k in keys}
        cols["_extra"] = [cell({k: v for k, v in r.items() if k not in keys} or None) for r in buf]
        table = pa.table(cols, schema=pa.schema([(k, pa.string()) for k in cols]))
        if writer is None:
            writer = pq.ParquetWriter(tmp, table.schema, compression="zstd")
        writer.write_table(table)
        buf.clear()
    opener = gzip.open if jsonl.suffix == ".gz" else open
    buffered = 0
    with opener(jsonl, "rt", encoding="utf-8") as fh:
        for line in fh:
            buf.append(json.loads(line)); n += 1
            buffered += len(line)
            # bound RAM by bytes, not rows: one agent trajectory can be several MB
            if len(buf) >= batch or buffered >= max_batch_bytes:
                flush()
                buffered = 0
    flush()
    if writer is None:
        return 0
    writer.close()
    os.replace(tmp, out)
    return n


def to_chat(rec: dict) -> dict | None:
    """Instruction record -> chat messages format (same provenance)."""
    if rec.get("format") != "instruction":
        return None
    inp = rec["input"]
    return {"id": rec["id"], "messages": [
        {"role": "user", "content": f"{rec['instruction']}\n\nFile: {inp['file']}\n```{inp['language'].lower()}\n{inp['code']}\n```"},
        {"role": "assistant", "content": rec["response"]}], "provenance": rec["provenance"]}


def write_csv_summary(results: list[ExportResult], out: Path) -> None:
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["name", "path", "records", "excluded_secret_hits", "note"])
    for r in results:
        w.writerow([r.name, r.path, r.records, r.excluded, r.note])
    out.write_text(buf.getvalue())
