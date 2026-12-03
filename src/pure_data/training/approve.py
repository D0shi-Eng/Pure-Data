"""Approved training sets.

Input: normalized exports under ``staging/normalized/`` (and the CWE atom export). Raw data is never read or
modified here. Output: ``training/approved/<task>/...`` plus id-only quarantine ledgers in
``training/quarantine/``. A record enters an approved set only if

1. its source's licence verdict in ``config/licence_evidence.json`` is PROVEN and the record carries a licence;
2. it is not in the decontamination suspect list (``reports/decontamination/suspected.jsonl``);
3. its task ``instance_id`` is not an evaluation instance id (SWE-bench Verified, any flagged eval id);
4. it contains no secret-like string;
5. it is not an exact duplicate of an earlier record *with the same content and the same version*:
   records that differ in any field other than id/provenance/meta (value, conditions, input, version) are kept.

Processing is streaming (one record in memory), chunked with per-chunk checkpoints (resume after a crash
re-reads only finished chunks' digests), and incremental (an output is rebuilt only when its input sha256,
the policy fingerprint or the engine version changed).
"""
from __future__ import annotations

import gzip
import hashlib
import json
import os
import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Iterator

from pure_data.config import REPO_ROOT
from pure_data.normalization.atoms import validate_atom
from pure_data.provenance.manifest import now
from pure_data.security.secrets import scan_text
from pure_data.validation.checksums import sha256_file

ENGINE_VERSION = "2"
CHUNK = 20000
CHUNK_BYTES = 96 << 20     # chunks are also bounded by input bytes: one agent trajectory can be several MB
STAGING = Path("staging/normalized")
APPROVED = Path("training/approved")
QUARANTINE = Path("training/quarantine")
LICENCES = Path("config/licence_evidence.json")
SUSPECTS = Path("reports/decontamination/suspected.jsonl")
EVAL_IDS = Path("reports/decontamination/eval_instance_ids.txt")

# reasons (a record gets the first that applies)
LICENSE_UNPROVEN = "LICENSE_UNPROVEN"
EVAL_OVERLAP = "EVAL_OVERLAP_SUSPECTED"
EVAL_INSTANCE = "EVAL_INSTANCE_ID_MATCH"
SECRET = "SECRET_LIKE_STRING"
DUPLICATE = "EXACT_DUPLICATE_SAME_VERSION"
NOT_APPLICABLE = "NOT_APPLICABLE_TO_TASK"
INVALID_ATOM = "ATOM_NOT_ACTIVE_OR_INVALID"


@dataclass
class Job:
    name: str
    task: str                  # sft | agent | tool-calling | pretraining | knowledge-atoms | counterfactual
    source_id: str
    inp: str                   # repo-relative input
    out: str                   # path under training/approved/
    transform: str = "identity"
    note: str = ""


def _jobs() -> list[Job]:
    tr = STAGING / "training"
    j = [Job("commitpackft-chat", "sft", "commitpackft", f"{tr}/sft/commitpackft.chat.jsonl.gz",
             "sft/commitpackft.chat.jsonl.gz", note="chat `messages`; same data as the instruction view"),
         Job("commitpackft-instruction", "sft", "commitpackft", f"{tr}/sft/commitpackft.instruction.jsonl.gz",
             "sft/commitpackft.instruction.jsonl.gz", note="instruction/input/response view"),
         Job("swe-gym-openhands-sft", "agent", "swe-gym-openhands-sft",
             f"{tr}/agent-trajectories/swe-gym-openhands-sft.jsonl.gz", "agent/swe-gym-openhands-sft.jsonl.gz"),
         Job("nvidia-swe-hero", "agent", "nvidia-swe-hero", f"{tr}/agent-trajectories/nvidia-swe-hero.jsonl.gz",
             "agent/nvidia-swe-hero.jsonl.gz"),
         Job("nebius-swe-rebench-traj", "agent", "nebius-swe-rebench-traj",
             f"{tr}/agent-trajectories/nebius-swe-rebench-traj.jsonl.gz", "agent/nebius-swe-rebench-traj.jsonl.gz"),
         Job("nvidia-open-swe-traces", "tool-calling", "nvidia-open-swe-traces",
             f"{tr}/agent-trajectories/nvidia-open-swe-traces.jsonl.gz", "tool-calling/nvidia-open-swe-traces.jsonl.gz",
             "tool_calling", "records with a tool schema and assistant tool calls; also usable for agent training"),
         Job("swe-gym-sampled", "agent", "swe-gym-sampled", f"{tr}/agent-trajectories/swe-gym-sampled.jsonl.gz",
             "agent/swe-gym-sampled.jsonl.gz"),
         Job("swe-gym-verifier", "agent", "swe-gym-verifier", f"{tr}/agent-trajectories/swe-gym-verifier.jsonl.gz",
             "agent/swe-gym-verifier.jsonl.gz"),
         Job("mcp-registry-tools", "tool-calling", "mcp-registry", f"{tr}/tool-calling/mcp-registry.tools.jsonl.gz",
             "tool-calling/mcp-registry.tools.jsonl.gz"),
         Job("cwe-atoms", "knowledge-atoms", "mitre-cwe", "ana-ecc/knowledge-atoms/cwe.atoms.jsonl.gz",
             "knowledge-atoms/cwe.atoms.jsonl.gz", "atom_active"),
         Job("cwe-counterfactual", "counterfactual", "mitre-cwe", "ana-ecc/knowledge-atoms/cwe.atoms.jsonl.gz",
             "counterfactual/cwe.counterfactual.jsonl.gz", "cwe_counterfactual",
             "SYNTHETIC false claims (label=false), each linked to the real atom that refutes it"),
         Job("codata-atoms", "knowledge-atoms", "nist-codata", f"{STAGING}/ana-ecc/knowledge-atoms/codata.atoms.jsonl.gz",
             "knowledge-atoms/codata.atoms.jsonl.gz", "atom_active"),
         Job("codata-counterfactual", "counterfactual", "nist-codata",
             f"{tr}/counterfactual/codata.counterfactual.jsonl.gz", "counterfactual/codata.counterfactual.jsonl.gz")]
    for doc in ("cpython", "google-eng-practices", "google-styleguide", "mcp-spec", "opentelemetry-docs",
                "owasp-asvs", "owasp-cheatsheets", "rust-book", "rust-reference", "twelve-factor"):
        j.append(Job(doc, "pretraining", doc, f"{tr}/pretraining/{doc}.jsonl.gz", f"pretraining/{doc}.jsonl.gz",
                     note="documents for continued pre-training"))
    return j


JOBS = _jobs()


# ------------------------------------------------------------------ policy inputs
def licence_verdicts(root: Path = REPO_ROOT) -> dict:
    return json.loads((root / LICENCES).read_text())["sources"]


def suspects(root: Path = REPO_ROOT) -> dict[str, list]:
    out = {}
    p = root / SUSPECTS
    if p.exists():
        for line in p.open():
            r = json.loads(line)
            out[r["id"]] = r["hits"]
    return out


def eval_instance_ids(root: Path = REPO_ROOT) -> set[str]:
    p = root / EVAL_IDS
    return {x.strip() for x in p.read_text().splitlines() if x.strip()} if p.exists() else set()


_VERSION = re.compile(r"(?:^|/)(\d{4}-\d{2}-\d{2}|v?\d+\.\d+(?:\.\d+)?)(?:/|$)")


def version_key(rec: dict) -> str:
    """Version identity of a record: the source revision plus any version segment in its id/location
    (e.g. mcp-spec docs/2025-03-26/...). Identical text under two versions is NOT a duplicate."""
    prov = rec.get("provenance") or {}
    loc = f"{rec.get('id', '')}|{prov.get('location') or rec.get('source_location') or ''}"
    return f"{prov.get('revision') or rec.get('source_revision')}|{','.join(_VERSION.findall(loc))}"


def content_digest(rec: dict) -> bytes:
    """Digest of everything that carries meaning: all fields except id, provenance and repository meta."""
    body = {k: v for k, v in rec.items() if k not in ("id", "provenance", "meta", "atom_id", "sha256")}
    payload = json.dumps(body, sort_keys=True, ensure_ascii=False) + "\x00" + version_key(rec)
    return hashlib.blake2b(payload.encode(), digest_size=16).digest()


def record_licence(rec: dict) -> str | None:
    prov = rec.get("provenance") or {}
    return prov.get("license") or rec.get("source_license")


# ------------------------------------------------------------------ transforms
def _tool_calling(rec: dict) -> dict | None:
    tools = rec.get("tools") or []
    msgs = rec.get("messages") or []
    if not tools or not any(m.get("role") == "assistant" and m.get("tool_calls") for m in msgs):
        return None
    parsed = []
    for t in tools:
        parsed.append(json.loads(t) if isinstance(t, str) else t)
    return {"id": rec["id"], "format": "tool-calling", "tools": parsed, "messages": msgs,
            "instance_id": rec.get("instance_id"), "outcome": rec.get("outcome"),
            "authorship": rec.get("authorship"), "provenance": rec["provenance"]}


def _atom_active(rec: dict) -> dict | None:
    v = rec.get("verification") or {}
    if rec.get("status") != "active" or not v.get("source_verified") or not v.get("evidence") or validate_atom(rec):
        return None
    return rec


def _cwe_counterfactual_factory():
    """Counterfactuals from CWE `has_name` atoms: the claim pairs a CWE id with the name of a *different*
    weakness (deterministic choice). Label is false; the refuting atom is referenced. Synthetic by design."""
    names: list[tuple[str, str, str]] = []

    def collect(rec):
        if rec.get("relation") == "has_name" and rec.get("status") == "active":
            names.append((rec["subject"], rec["value"], rec["atom_id"]))

    def build(rec_iter):
        for r in rec_iter:
            collect(r)
        n = len(names)
        for i, (subj, name, aid) in enumerate(names):
            j = int.from_bytes(hashlib.sha256(f"cf|{aid}".encode()).digest()[:4], "big") % (n - 1)
            j = j if j < i else j + 1
            wrong = names[j][1]
            yield {"id": f"cf-{aid}", "kind": "counterfactual", "synthetic": True,
                   "claim": f"{subj} is named \"{wrong}\".", "label": False,
                   "correct_value": name, "counterfactual_value": wrong,
                   "perturbation": f"name of {names[j][0]} substituted",
                   "verifiable_against": aid,
                   "provenance": {"source_id": "mitre-cwe", "license": "CWE Terms of Use (MITRE)",
                                  "revision": None, "location": aid, "provenance_type": "machine-generated",
                                  "derived_from": "ana-ecc/knowledge-atoms/cwe.atoms.jsonl.gz"}}
    return build


# ------------------------------------------------------------------ engine
@dataclass
class Result:
    name: str
    task: str
    status: str               # BUILT | SKIPPED_UNCHANGED | QUARANTINED_LICENCE | MISSING_INPUT
    out: str | None = None
    records_in: int = 0
    records_out: int = 0
    excluded: dict = field(default_factory=dict)
    sha256: str | None = None
    bytes: int = 0
    input_sha256: str | None = None
    note: str = ""


def _fingerprint(job: Job, lic: dict, sus_ids: list[str], eval_ids: set[str], input_sha: str) -> str:
    h = hashlib.sha256()
    for part in (ENGINE_VERSION, job.transform, json.dumps(lic, sort_keys=True), input_sha,
                 "\n".join(sorted(sus_ids)), "\n".join(sorted(eval_ids))):
        h.update(part.encode())
        h.update(b"\x00")
    return h.hexdigest()


def _is_pointer(p: Path) -> bool:
    if p.stat().st_size > 200:
        return False
    return p.read_bytes().startswith(b"version https://git-lfs.github.com/spec/")


def _iter(path: Path) -> Iterator[dict]:
    for line in _lines(path):
        yield json.loads(line)


def _lines(path: Path) -> Iterator[str]:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        yield from fh


def run_job(job: Job, root: Path = REPO_ROOT, log: Callable = print, chunk: int = CHUNK,
            chunk_bytes: int = CHUNK_BYTES, _crash_after_chunks: int | None = None) -> Result:
    inp, out = root / job.inp, root / APPROVED / job.out
    lic_all = licence_verdicts(root)
    lic = lic_all.get(job.source_id, {"verdict": "UNPROVEN", "evidence": "no licence evidence recorded"})
    qdir = root / QUARANTINE
    qdir.mkdir(parents=True, exist_ok=True)
    if (not inp.exists() or _is_pointer(inp)) and lic.get("verdict") != "PROVEN":
        return Result(job.name, job.task, "QUARANTINED_LICENCE",
                      note=f"licence not proven ({lic.get('evidence', '')[:160]}); input also not in this checkout")
    if not inp.exists() or _is_pointer(inp):
        return Result(job.name, job.task, "MISSING_INPUT",
                      note="input not present in this checkout (Tier-2 store of an earlier session) or an LFS "
                           "pointer; regenerate with `pure-data export` then rerun `pure-data approve`")
    if lic.get("verdict") != "PROVEN":
        # whole input withheld; ledger lists ids only (data stays in staging, raw untouched)
        led = qdir / f"{job.name}.licence.ids.jsonl.gz"
        n = 0
        with gzip.open(led.with_name(led.name + ".tmp"), "wt", encoding="utf-8") as fh:
            for r in _iter(inp):
                fh.write(json.dumps({"id": r.get("id") or r.get("atom_id"), "reason": LICENSE_UNPROVEN}) + "\n")
                n += 1
        os.replace(led.with_name(led.name + ".tmp"), led)
        if out.exists():
            out.unlink()
        return Result(job.name, job.task, "QUARANTINED_LICENCE", None, n, 0, {LICENSE_UNPROVEN: n},
                      note=lic.get("evidence", ""))
    sus = suspects(root)
    ev_ids = eval_instance_ids(root) | {h["eval_id"] for hs in sus.values() for h in hs}
    input_sha = sha256_file(inp)
    sus_here = sorted(i for i in sus if i.split("/", 1)[0] == job.source_id)
    fp = _fingerprint(job, lic, sus_here, ev_ids, input_sha)
    state_p = root / APPROVED / "_state" / f"{job.name}.json"   # one file per job: no cross-process races
    prev = json.loads(state_p.read_text()) if state_p.exists() else None
    if prev and prev.get("fingerprint") == fp and out.exists() and sha256_file(out) == prev.get("sha256"):
        log(f"approve {job.name}: unchanged (checkpoint), skipped")
        return Result(**{**prev["result"], "status": "SKIPPED_UNCHANGED"})

    parts = root / APPROVED / ".parts" / job.name
    meta_p = parts / "_fingerprint"
    if parts.exists() and (not meta_p.exists() or meta_p.read_text() != fp):
        shutil.rmtree(parts)  # stale parts from another input/policy: never mixed
    parts.mkdir(parents=True, exist_ok=True)
    meta_p.write_text(fp)

    # raw lines are buffered (bounded by count and bytes); records are parsed one at a time in process_chunk
    if job.transform == "cwe_counterfactual":
        source_iter: Iterator[str] = (json.dumps(r, ensure_ascii=False)
                                      for r in _cwe_counterfactual_factory()(_iter(inp)))
    else:
        source_iter = _lines(inp)
    tf = {"tool_calling": _tool_calling, "atom_active": _atom_active}.get(job.transform, lambda r: r)

    seen: dict[bytes, str] = {}
    excluded: dict[str, int] = {}
    n_in = n_out = 0
    k = 0
    done_chunks = 0
    buf: list[str] = []
    buf_bytes = 0

    def chunk_paths(i):
        return parts / f"{i:05d}.jsonl.gz", parts / f"{i:05d}.quarantine.jsonl", parts / f"{i:05d}.done.json"

    def process_chunk(i, recs):
        nonlocal n_out
        data_p, q_p, done_p = chunk_paths(i)
        if done_p.exists():  # resume: replay digests of the finished chunk, do not rewrite it
            d = json.loads(done_p.read_text())
            for hexd, rid in d["digests"]:
                seen.setdefault(bytes.fromhex(hexd), rid)
            for kk, vv in d["excluded"].items():
                excluded[kk] = excluded.get(kk, 0) + vv
            n_out += d["out"]
            return
        loc_ex: dict[str, int] = {}
        digs = []
        tmp = data_p.with_name(data_p.name + ".tmp")
        with gzip.open(tmp, "wt", encoding="utf-8", compresslevel=6) as fh, q_p.open("w") as qh:
            for raw in recs:
                r = json.loads(raw)
                rid = r.get("id") or r.get("atom_id")
                reason, detail = None, None
                rec_lic = record_licence(r)
                if not rec_lic:
                    reason = LICENSE_UNPROVEN
                elif rid in sus:
                    reason, detail = EVAL_OVERLAP, sus[rid]
                elif r.get("instance_id") and r["instance_id"] in ev_ids:
                    reason, detail = EVAL_INSTANCE, r["instance_id"]
                else:
                    t = tf(r)
                    if t is None:
                        reason = NOT_APPLICABLE if job.transform == "tool_calling" else INVALID_ATOM
                    else:
                        line = json.dumps(t, ensure_ascii=False, default=str)
                        if scan_text(line):
                            reason = SECRET
                        else:
                            dg = content_digest(t)
                            if dg in seen:
                                reason, detail = DUPLICATE, seen[dg]
                            else:
                                seen[dg] = rid
                                digs.append([dg.hex(), rid])
                                fh.write(line + "\n")
                                loc_ex.setdefault("_out", 0)
                                loc_ex["_out"] += 1
                if reason:
                    loc_ex[reason] = loc_ex.get(reason, 0) + 1
                    qh.write(json.dumps({"id": rid, "reason": reason, "detail": detail}, ensure_ascii=False) + "\n")
        os.replace(tmp, data_p)
        out_n = loc_ex.pop("_out", 0)
        n_out += out_n
        for kk, vv in loc_ex.items():
            excluded[kk] = excluded.get(kk, 0) + vv
        done_p.write_text(json.dumps({"out": out_n, "excluded": loc_ex, "digests": digs}))

    for line in source_iter:
        n_in += 1
        buf.append(line)
        buf_bytes += len(line)
        if len(buf) >= chunk or buf_bytes >= chunk_bytes:
            process_chunk(k, buf)
            buf, buf_bytes = [], 0
            k += 1
            done_chunks += 1
            if _crash_after_chunks is not None and done_chunks >= _crash_after_chunks:
                raise RuntimeError("simulated crash")
    if buf:
        process_chunk(k, buf)
        k += 1

    # assemble: gzip members concatenate into one valid gzip stream
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp_out = out.with_name(out.name + ".tmp")
    led = qdir / f"{job.name}.ids.jsonl.gz"
    with tmp_out.open("wb") as fo:
        for i in range(k):
            with chunk_paths(i)[0].open("rb") as fi:
                shutil.copyfileobj(fi, fo, 1 << 20)
    with gzip.open(led.with_name(led.name + ".tmp"), "wt", encoding="utf-8") as lh:
        for i in range(k):
            with chunk_paths(i)[1].open() as qi:
                shutil.copyfileobj(qi, lh)
    os.replace(tmp_out, out)
    os.replace(led.with_name(led.name + ".tmp"), led)
    # verify assembled output before dropping parts
    n_check = sum(1 for _ in _iter(out))
    if n_check != n_out:
        raise RuntimeError(f"{job.name}: assembled {n_check} != written {n_out}")
    shutil.rmtree(parts)
    res = Result(job.name, job.task, "BUILT", str(APPROVED / job.out), n_in, n_out, dict(sorted(excluded.items())),
                 sha256_file(out), out.stat().st_size, input_sha, job.note)
    state = {"fingerprint": fp, "sha256": res.sha256, "built_at": now(), "result": res.__dict__}
    state_p.parent.mkdir(parents=True, exist_ok=True)
    tmp_state = state_p.with_name(state_p.name + ".tmp")
    tmp_state.write_text(json.dumps(state, indent=1, sort_keys=True))
    os.replace(tmp_state, state_p)
    log(f"approve {job.name}: {n_in} in -> {n_out} approved; excluded {excluded}")
    return res


def _run_one(args):
    name, root = args
    job = next(j for j in JOBS if j.name == name)
    return run_job(job, Path(root), log=lambda *a: print(*a, flush=True))


def run_all(root: Path = REPO_ROOT, names: list[str] | None = None, workers: int = 3) -> list[Result]:
    from concurrent.futures import ProcessPoolExecutor
    sel = [j.name for j in JOBS if not names or j.name in names]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        res = list(ex.map(_run_one, [(n, str(root)) for n in sel]))
    return res
