"""Pipeline sub-commands for the pure-data CLI."""
from __future__ import annotations

import json
import os
import shutil
from pathlib import Path

from pure_data.config import REPO_ROOT, Settings
from pure_data.provenance.manifest import now
from pure_data.provenance.registry import build_registry_file, load_manifest, manifest_path
from pure_data.registry_data import all_sources
from pure_data.validation.checksums import sha256_file



def exports_root(s: Settings) -> Path:
    return s.store_root / "exports"


# ---------------------------------------------------------------- verify
def cmd_verify(args, s):
    from pure_data.validation.verify import verify_source
    for src in args._select(args):
        m = verify_source(load_manifest(src), scan_secrets=not args.no_secret_scan)
        m.save(manifest_path(src.source_id))
        print(f"[{m.verification_status:>17}] {src.source_id}")
    build_registry_file()
    return 0


# ------------------------------------------------------------- normalize
def _normalize_one(job: tuple[str, str | None, str, str]) -> tuple[str, dict]:
    from pure_data.normalization.index import build_file_index
    sid, rev, root, out = job
    st = build_file_index(sid, rev, Path(root), Path(out))
    st["revision"] = rev
    Path(out).with_name("stats.json").write_text(json.dumps(st, indent=1))
    return sid, st


def cmd_normalize(args, s):
    """Per-source file index, parallel across sources; a source is skipped when its index was built
    for the same pinned revision (checkpoint)."""
    from concurrent.futures import ProcessPoolExecutor, as_completed
    jobs = []
    for src in args._select(args):
        m = load_manifest(src)
        root = Path(m.local_path or "/x") / "source"
        if m.download_status not in {"DOWNLOADED", "PARTIAL"} or not root.exists():
            continue
        out = Path(m.local_path).parent / "normalized" / "files.jsonl.gz"
        stats = out.with_name("stats.json")
        if out.exists() and stats.exists() and json.loads(stats.read_text()).get("revision") == m.revision:
            continue
        if any(j[3] == str(out) for j in jobs):
            continue  # sources sharing one checkout (e.g. cpython/python-docs) share one index: build it once
        jobs.append((src.source_id, m.revision, str(root), str(out)))
    print(f"normalize: {len(jobs)} sources to index", flush=True)
    with ProcessPoolExecutor(max_workers=3) as ex:
        for fut in as_completed([ex.submit(_normalize_one, j) for j in jobs]):
            sid, st = fut.result()
            src = next(x for x in all_sources() if x.source_id == sid)
            m = load_manifest(src)
            m.add_evidence(f"{now()} normalized file index: {st['files']} files, {st['utf8_errors']} non-UTF-8 text files")
            m.record_count = st["files"] if m.record_count is None else m.record_count
            m.save(manifest_path(sid))
            top = sorted(st["languages"].items(), key=lambda kv: -kv[1])[:3]
            print(f"indexed {sid}: {st['files']} files, top languages {top}", flush=True)
    return 0


# ----------------------------------------------------------- deduplicate
def _training_exports(s) -> list[Path]:
    return sorted(p for p in (exports_root(s) / "training").rglob("*.jsonl.gz") if ".parts" not in str(p))


def cmd_deduplicate(args, s):
    """(1) file-level exact dups across raw sources (normalized index), (2) record-level exact dups
    within and across training exports (streamed, 16-byte digests, parallel), (3) MinHash-LSH
    near-duplicates over pretraining documents (vectorised)."""
    from concurrent.futures import ProcessPoolExecutor
    from pure_data.normalization.export import iter_jsonl
    from pure_data.normalization.index import read_index
    from pure_data.validation.dedup import exact_duplicates, near_duplicates
    from pure_data.validation.jobs import digest_file
    pairs = []
    for src in all_sources():
        m = load_manifest(src)
        idx = Path(m.local_path or "/x").parent / "normalized" / "files.jsonl.gz"
        if idx.exists():
            for r in read_index(idx):
                if r["sha256"] and r["bytes"] > 64 and not r["binary"]:
                    pairs.append((f"{src.source_id}:{r['path']}", r["sha256"]))
    groups = exact_duplicates(pairs)
    cross = {h: ks for h, ks in groups.items() if len({k.split(':', 1)[0] for k in ks}) > 1}
    # record level
    seen: dict[bytes, str] = {}
    per_file = {}
    files = [str(p) for p in _training_exports(s)]
    with ProcessPoolExecutor(max_workers=3) as ex:
        for path, n, digests in ex.map(digest_file, files):
            rel = str(Path(path).relative_to(exports_root(s)))
            within = across = 0
            local = set()
            for d in digests:
                if d in local:
                    within += 1
                elif d in seen and seen[d] != rel:
                    across += 1
                local.add(d)
                seen.setdefault(d, rel)
            per_file[rel] = {"records": n, "exact_dup_within_file": within, "exact_dup_of_earlier_export": across}
            print(f"dedup {rel}: {n} records, {within} within, {across} across", flush=True)
    docs = {}
    for f in sorted((exports_root(s) / "training" / "pretraining").glob("*.jsonl.gz")):
        for r in iter_jsonl(f):
            docs[r["id"]] = r["text"][:20000]
    near = near_duplicates(docs, 0.85) if docs else []
    out = REPO_ROOT / "reports" / "dedup"
    out.mkdir(parents=True, exist_ok=True)
    (out / "exact_cross_source_groups.json").write_text(json.dumps(
        dict(sorted(cross.items(), key=lambda kv: -len(kv[1]))[:2000]), indent=1))
    (out / "near_duplicate_documents.json").write_text(json.dumps(near, indent=1))
    (out / "record_level.json").write_text(json.dumps(per_file, indent=1))
    summary = {"generated_at": now(), "raw_text_files_indexed": len(pairs), "raw_exact_duplicate_groups": len(groups),
               "raw_redundant_file_copies": sum(len(k) - 1 for k in groups.values()),
               "raw_cross_source_groups": len(cross),
               "training_records": sum(v["records"] for v in per_file.values()),
               "training_unique_records": len(seen),
               "training_exact_dups_within": sum(v["exact_dup_within_file"] for v in per_file.values()),
               "training_exact_dups_across": sum(v["exact_dup_of_earlier_export"] for v in per_file.values()),
               "pretraining_documents_checked_near_dup": len(docs),
               "near_duplicate_pairs_jaccard_ge_0.85": len(near)}
    (out / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))
    return 0


# --------------------------------------------------------- decontaminate
def cmd_decontaminate(args, s):
    """Every training export vs every evaluation item (exact, 13-gram, MinHash), parallel per file."""
    from concurrent.futures import ProcessPoolExecutor
    from pure_data.normalization.export import iter_jsonl
    from pure_data.validation.jobs import _init_index, decontam_file
    items = []
    for f in sorted((exports_root(s) / "evaluation").rglob("items.jsonl.gz")):
        items += [(r["eval_id"], r["text"]) for r in iter_jsonl(f) if r.get("text")]
    if not items:
        print("no evaluation items exported yet; run `pure-data export` first")
        return 1
    report = REPO_ROOT / "reports" / "decontamination"
    report.mkdir(parents=True, exist_ok=True)
    summary = {"generated_at": now(), "eval_items": len(items),
               "methods": ["exact (normalised sha256)", "13-gram overlap >= 3", "MinHash jaccard >= 0.8"], "files": {}}
    files = [str(p) for p in _training_exports(s)]
    with (report / "suspected.jsonl").open("w") as sus, \
            ProcessPoolExecutor(max_workers=3, initializer=_init_index, initargs=(items,)) as ex:
        for path, n, flagged in ex.map(decontam_file, files):
            rel = str(Path(path).relative_to(exports_root(s)))
            for fl in flagged:
                sus.write(json.dumps({"file": rel, **fl}) + "\n")
            summary["files"][rel] = {"records": n, "flagged": len(flagged)}
            print(f"decontam {rel}: {len(flagged)}/{n} flagged", flush=True)
    summary["total_records"] = sum(v["records"] for v in summary["files"].values())
    summary["total_flagged"] = sum(v["flagged"] for v in summary["files"].values())
    (report / "summary.json").write_text(json.dumps(summary, indent=2))
    return 0


# ---------------------------------------------------------------- export
def cmd_export(args, s):
    from pure_data.normalization import export as ex
    root = exports_root(s)
    results = []
    fmt = args.format
    if fmt in ("all", "knowledge-atoms"):
        results.append(ex.export_cwe_atoms(root / "ana-ecc/knowledge-atoms/cwe.atoms.jsonl.gz"))
        results += ex.export_codata(root / "ana-ecc/knowledge-atoms/codata.atoms.jsonl.gz",
                                    root / "training/counterfactual/codata.counterfactual.jsonl.gz")
    if fmt in ("all", "jsonl"):
        results += ex.export_evaluation(root / "evaluation")
        results += ex.export_swe_gym_tasks(root / "datasets/02-software-engineering/software-patches/x")
        results.append(ex.export_commitpackft(root / "training/sft/commitpackft.instruction.jsonl.gz"))
        results += ex.export_trajectories(root / "training/agent-trajectories")
        results += ex.export_documents(root / "training/pretraining")
        results.append(ex.export_mcp_tools(root / "training/tool-calling/mcp-registry.tools.jsonl.gz"))
    if fmt in ("all", "chat"):
        src = root / "training/sft/commitpackft.instruction.jsonl.gz"
        chat = root / "training/sft/commitpackft.chat.jsonl.gz"
        if src.exists() and chat.exists() and chat.stat().st_mtime >= src.stat().st_mtime:
            results.append(ex.ExportResult("commitpackft-chat", str(chat), sum(1 for _ in ex.iter_jsonl(chat)), 0,
                                           "chat messages format (checkpoint: up to date)"))
        elif src.exists():
            w = ex.Writer(root / "training/sft/commitpackft.chat.jsonl.gz")
            for r in ex.iter_jsonl(src):
                c = ex.to_chat(r)
                if c:
                    w.write(c)
            w.close()
            results.append(ex.ExportResult("commitpackft-chat", str(w.path), w.n, w.excluded, "chat messages format"))
    if fmt in ("all", "parquet"):
        for f in sorted(p for p in root.rglob("*.jsonl.gz") if ".parts" not in str(p)):
            pq_out = f.with_name(f.name.replace(".jsonl.gz", ".parquet"))
            n = ex.to_parquet(f, pq_out)
            print(f"parquet {pq_out.name}: {n} rows", flush=True)
            results.append(ex.ExportResult(f"parquet:{f.name}", str(pq_out), n))
    prev = {}
    summ = root / "export_summary.json"
    if summ.exists():
        prev = {r["name"]: r for r in json.loads(summ.read_text())}
    for r in results:
        prev[r.name] = r.__dict__
        print(f"{r.name:40} {r.records:>9} records  excluded={r.excluded}  {r.note[:80]}")
    summ.parent.mkdir(parents=True, exist_ok=True)
    summ.write_text(json.dumps(list(prev.values()), indent=1))
    return 0


# ----------------------------------------------------------------- audit
def _audit_src(job):
    from pure_data.validation.audit import audit_source_dir
    sid, path = job
    return sid, audit_source_dir(Path(path))


def _audit_exp(job):
    from pure_data.validation.audit import audit_export
    path, known = job
    return path, audit_export(Path(path), known)


def cmd_licenses(args, s):
    """Fill licences the publisher API could not report, from the checkout's own LICENSE/COPYING file.
    Only sources with no licence are touched; unmatched texts stay NOASSERTION (manual review)."""
    from pure_data.acquisition.runner import REDISTRIBUTABLE
    from pure_data.licensing.detect import identify
    changed = 0
    for src in args._select(args):
        m = load_manifest(src)
        if m.license is not None or not m.local_path:
            continue
        root = Path(m.local_path) / "source"
        if not root.is_dir():
            continue
        spdx, evidence = identify(root)
        if evidence is None:
            continue
        m.license = spdx
        m.license_url = f"{m.resolved_url or m.original_url}#{evidence}"
        ok = spdx.split(" WITH ")[0].lower() in REDISTRIBUTABLE
        m.redistribution_allowed = True if ok else None
        m.training_use_allowed = True if ok else None
        m.add_evidence(f"{now()} licence {spdx} identified from local file {evidence} at revision {m.revision} "
                       f"(publisher API unavailable)")
        if spdx == "NOASSERTION":
            m.limit(f"{evidence} not matched to an SPDX licence; manual licence review required.")
        m.save(manifest_path(src.source_id))
        changed += 1
        print(f"{src.source_id}: {spdx} ({evidence})")
    print(f"licences recorded for {changed} sources")
    return 0


def cmd_audit(args, s):
    """Data-reality audit of Tier 2 raw data and exports; writes reports/audit.json."""
    from concurrent.futures import ProcessPoolExecutor
    known = {x.source_id for x in all_sources()}
    srcs = []
    for src in all_sources():
        m = load_manifest(src)
        if m.download_status in {"DOWNLOADED", "PARTIAL", "VERIFIED"}:
            srcs.append((src.source_id, str(Path(m.local_path or "/nonexistent").parent)))
    exps = [(str(p), known) for p in exports_root(s).rglob("*.jsonl.gz") if ".parts" not in str(p)]
    res = {"generated_at": now(), "sources": {}, "exports": {}}
    with ProcessPoolExecutor(max_workers=3) as ex:
        for sid, r in ex.map(_audit_src, srcs):
            m = load_manifest(next(x for x in all_sources() if x.source_id == sid))
            r["manifest_bytes"] = m.downloaded_bytes
            r["present"] = r["files"] > 0 and r["bytes_on_disk"] > 0
            res["sources"][sid] = r
        for path, r in ex.map(_audit_exp, exps):
            res["exports"][str(Path(path).relative_to(exports_root(s)))] = r
            print(f"audit {Path(path).name}: {r['records']} records gzip_ok={r['gzip_ok']} "
                  f"missing_prov={r['missing_provenance']} missing_rev={r['missing_revision']} "
                  f"missing_lic={r['missing_license']}", flush=True)
    S, E = res["sources"].values(), res["exports"].values()
    res["summary"] = {
        "sources_audited": len(res["sources"]), "sources_without_data": sum(not x["present"] for x in S),
        "raw_bytes_on_disk": sum(x["bytes_on_disk"] for x in S),
        "lfs_pointer_files_in_raw": sum(x["lfs_pointer_files"] for x in S),
        "exports_audited": len(res["exports"]), "exports_corrupt": sum(not x["gzip_ok"] for x in E),
        "export_records": sum(x["records"] for x in E),
        "records_missing_provenance": sum(x["missing_provenance"] for x in E),
        "records_missing_revision": sum(x["missing_revision"] for x in E),
        "records_missing_license": sum(x["missing_license"] for x in E)}
    (REPO_ROOT / "reports" / "audit.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res["summary"], indent=1))
    return 0


def cmd_verify_remote(args, s):
    """Check published files on the remote (blob sha / LFS oid + server presence), HEAD match, CI, tests."""
    import subprocess
    import sys
    from pure_data.publishing.remote import verify
    pub = json.loads((REPO_ROOT / "manifests" / "_publication.json").read_text())
    res = verify(args.branch, pub["files"])
    t = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"], cwd=REPO_ROOT,
                       capture_output=True, text=True)
    res["tests_local"] = (t.stdout.strip().splitlines() or ["?"])[-1]
    ci = subprocess.run(["gh", "api", f"repos/{args.repo}/actions/runs?head_sha={res['remote_head']}",
                         "--jq", ".workflow_runs[0].conclusion // .workflow_runs[0].status // \"none\""],
                        capture_output=True, text=True)
    res["ci"] = ci.stdout.strip() or f"unavailable: {ci.stderr.strip()[:120]}"
    res["all_ok"] = res["head_match"] and res["published_files"] == res["published_files_verified_remote"]
    (REPO_ROOT / "reports" / "remote_verification.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != "files"}, indent=1))
    return 0


def cmd_final_report(args, s):
    from pure_data.reporting.final import write_all
    write_all()
    print("wrote README.md, README_AR.md, reports/FINAL_REPORT.md")
    return 0


# ------------------------------------------------------------- readiness
def cmd_readiness(args, s):
    """Readiness of training/approved: full schema + isolation pass, real tokenizer, real data-loader batches.
    Does not train anything."""
    from pure_data.training.readiness_check import run
    res = run(Path(args.tokenizer))
    res["generated_at"] = now()
    if args.tokenizer_label:
        res["tokenizer"] = args.tokenizer_label
    (REPO_ROOT / "reports" / "readiness.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res["gates"], indent=1))
    return 0 if all(v == "PASS" for k, v in res["gates"].items() if not k.startswith("ANA-ECC")) else 1


def cmd_approve(args, s):
    """Build training/approved from staging exports: licence gate, decontamination quarantine,
    version-aware exact dedup. Incremental, checkpointed, resumable."""
    from pure_data.training.approve import run_all
    res = run_all(names=args.only or None, workers=args.workers)
    out = REPO_ROOT / "reports" / "approval.json"
    prev = json.loads(out.read_text()) if out.exists() else {"jobs": {}}
    for r in res:
        prev["jobs"][r.name] = r.__dict__
    prev["generated_at"] = now()
    out.write_text(json.dumps(prev, indent=1, sort_keys=True))
    for r in res:
        print(f"[{r.status:>19}] {r.name}: {r.records_in} -> {r.records_out} {r.excluded}")
    return 0


def cmd_decontam_review(args, s):
    from pure_data.validation.decontam_review import review
    r = review()
    print(json.dumps({k: v for k, v in r.items() if k != "note"}, indent=1))
    return 0


def cmd_publish_repo(args, s):
    from pure_data.publishing.repo_publish import apply, plan_repo
    pub = plan_repo(args.lfs_total_budget_mb * 1024 * 1024)
    apply(pub)
    print(json.dumps({k: v for k, v in pub.items() if k != "files"}, indent=1))
    return 0


# ---------------------------------------------------------------- report
def cmd_report(args, s):
    from pure_data.reporting.report import write_reports
    extra = {}
    summ = exports_root(s) / "export_summary.json"
    if summ.exists():
        extra["exports"] = json.loads(summ.read_text())
    st = write_reports(extra)
    build_registry_file()
    print(json.dumps({k: v for k, v in st.items() if k != "exports"}, indent=2))
    return 0


# --------------------------------------------------------------- publish
PUBLISHABLE_LICENSES = {"mit", "apache-2.0", "bsd-3-clause", "bsd-2-clause", "cc-by-4.0", "cc-by-sa-4.0",
                        "cc0-1.0", "cc-by-3.0", "psf-2.0", "other-psf", "mpl-2.0", "cwe terms of use (mitre)", "isc",
                        "nist (us government work)"}


def _export_source_licence(path: Path) -> tuple[str | None, str | None]:
    """Read the first record's provenance to find which source (and licence) an export derives from."""
    import gzip
    try:
        if path.suffix == ".parquet":
            import pyarrow.parquet as pq
            pf = pq.ParquetFile(path)  # read one row only: no full-table load
            rec = next(pf.iter_batches(batch_size=1)).to_pylist()[0] if pf.metadata.num_rows else {}
            prov = rec.get("provenance")
            prov = json.loads(prov) if isinstance(prov, str) else prov
            if prov is None and rec.get("source_id"):
                prov = {"source_id": rec["source_id"], "license": rec.get("source_license")}
        else:
            with gzip.open(path, "rt") as fh:
                rec = json.loads(fh.readline() or "{}")
            prov = rec.get("provenance") or {"source_id": rec.get("source_id"), "license": rec.get("source_license")}
    except Exception:  # noqa: BLE001
        return None, None
    sid = (prov or {}).get("source_id")
    if not sid:
        return None, None
    lic = rec.get("source_license") or load_manifest(next(x for x in all_sources() if x.source_id == sid)).license
    return sid, lic


def cmd_publish(args, s):
    """Tier 1: route licence-cleared exports to git or Git LFS by GitHub's documented limits
    (see pure_data.publishing.policy); everything else stays in Tier 2 with the reason recorded."""
    import subprocess
    from pure_data.publishing.policy import Candidate, plan
    root = exports_root(s)
    files = [f for f in root.rglob("*") if f.is_file() and ".parts" not in str(f)
             and (f.name.endswith(".jsonl.gz") or f.suffix == ".parquet")]
    cands, meta = [], {}
    for f in files:
        sid, lic = _export_source_licence(f)
        rel = str(f.relative_to(root))
        meta[rel] = (f, sid, lic)
        cands.append(Candidate(rel, f.stat().st_size, (lic or "").lower() in PUBLISHABLE_LICENSES,
                               f.name.endswith(".jsonl.gz")))
    budget = args.lfs_budget_mb * 1024 * 1024
    # Git LFS stores a second copy of every object under .git/lfs; never plan more than the disk can hold.
    free = shutil.disk_usage(REPO_ROOT).free - (1536 << 20)
    if free < budget:
        print(f"LFS budget capped by free disk: {free >> 20} MB (requested {args.lfs_budget_mb} MB)")
        budget = max(free, 0)
    decisions = plan(cands, budget)
    lfs_paths = []
    for d in decisions:
        f, sid, lic = meta[d.rel]
        dest = REPO_ROOT / d.rel
        if d.route == "tier2":
            if dest.exists():
                dest.unlink()
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists() or dest.stat().st_size != d.size or dest.stat().st_mtime < f.stat().st_mtime:
            if dest.exists():
                dest.unlink()
            try:
                os.link(f, dest)  # same filesystem: no second copy on disk (LFS keeps its own in .git/lfs)
            except OSError:
                shutil.copy2(f, dest)
        if d.route == "lfs":
            lfs_paths.append(d.rel)
    if lfs_paths:  # exact paths, not globs: nothing else is silently routed to LFS
        subprocess.run(["git", "lfs", "track", "--filename", *lfs_paths], cwd=REPO_ROOT, check=True,
                       capture_output=True)
    by_source: dict[str, set] = {}
    rows = []
    for d in decisions:
        f, sid, lic = meta[d.rel]
        rows.append({"file": d.rel, "bytes": d.size, "route": d.route, "reason": d.reason,
                     "source_id": sid, "license": lic,
                     "sha256": sha256_file(f) if d.route != "tier2" else None})
        if d.route != "tier2" and sid:
            by_source.setdefault(sid, set()).add(d.route)
    totals = {r: sum(x["bytes"] for x in rows if x["route"] == r) for r in ("git", "lfs", "tier2")}
    pub = {"generated_at": now(), "policy": "pure_data.publishing.policy", "lfs_budget_mb": args.lfs_budget_mb,
           "totals_bytes": totals, "files": rows}
    (REPO_ROOT / "manifests" / "_publication.json").write_text(json.dumps(pub, indent=1) + "\n")
    for src in all_sources():
        m = load_manifest(src)
        routes = by_source.get(src.source_id)
        m.publication_status = ("TIER1_LFS" if routes and "lfs" in routes else "TIER1_GIT" if routes else
                                "METADATA_ONLY" if m.download_status not in {"DOWNLOADED", "PARTIAL"}
                                else "TIER2_LOCAL_ONLY")
        m.save(manifest_path(src.source_id))
    _write_source_cards()
    print(json.dumps({k: sum(1 for x in rows if x["route"] == k) for k in totals} | {"bytes": totals}))
    return 0


def _write_source_cards():
    for src in all_sources():
        m = load_manifest(src)
        d = REPO_ROOT / src.destination / src.source_id
        d.mkdir(parents=True, exist_ok=True)
        (d / "manifest.json").write_text(m.to_json())
        lim = "\n".join(f"- {x}" for x in m.known_limitations) or "- none recorded"
        ev = "\n".join(f"- {x}" for x in m.verification_evidence) or "- none yet"
        (d / "README.md").write_text(f"""# {src.source_name}

- **Source ID:** `{src.source_id}`
- **Original URL:** {src.source_url}
- **Kind:** {src.kind} · **Role:** {src.role} · **Provenance:** {m.provenance_type}
- **Revision:** `{m.revision or 'not pinned yet'}` · **Snapshot date:** {m.snapshot_date or '—'}
- **Licence (publisher-reported):** {m.license or 'unknown'}
- **Download status:** **{m.download_status}** · **Verification:** **{m.verification_status}**
- **Files / bytes downloaded:** {m.downloaded_file_count or 0} / {m.downloaded_bytes or 0}
- **Scope:** {src.scope}

## What is in this folder
This folder is the Tier-1 (GitHub) record for the source: this card and `manifest.json`.
The raw data lives in the Tier-2 local store at `<store_root>/{src.destination}/{src.source_id}/raw/`
(`raw/`, `normalized/`, `metadata/`, `reports/`, `checksums.sha256`), produced by
`pure-data download --source {src.source_id}` and checked by `pure-data verify --source {src.source_id}`.

## Verification evidence
{ev}

## Known limitations
{lim}
""")
        (d / "README_AR.md").write_text(f"""<div dir="rtl">

# {src.source_name}

- **المعرّف:** `{src.source_id}`
- **الرابط الأصلي:** {src.source_url}
- **الإصدار المثبّت:** `{m.revision or 'غير مثبّت بعد'}`
- **الترخيص (كما يصرّح به الناشر):** {m.license or 'غير معروف'}
- **حالة التنزيل:** **{m.download_status}** · **حالة التحقق:** **{m.verification_status}**
- **الملفات / البايتات المنزّلة:** {m.downloaded_file_count or 0} / {m.downloaded_bytes or 0}

هذا المجلد هو السجل في GitHub (الطبقة الأولى): البطاقة و`manifest.json`.
البيانات الخام موجودة في المخزن المحلي (الطبقة الثانية) تحت
`<store_root>/{src.destination}/{src.source_id}/raw/`.
القيود والأدلة مفصّلة في `README.md` و`manifest.json`.

</div>
""")


def register(sub, sel, selector):
    def add(name, fn, extra=None):
        sp = sub.add_parser(name)
        sel(sp)
        if extra:
            extra(sp)
        sp.set_defaults(fn=fn, _select=selector)
        return sp

    add("verify", cmd_verify, lambda sp: sp.add_argument("--no-secret-scan", action="store_true"))
    add("normalize", cmd_normalize)
    add("deduplicate", cmd_deduplicate)
    add("decontaminate", cmd_decontaminate)
    add("export", cmd_export, lambda sp: sp.add_argument(
        "--format", default="all", choices=["all", "jsonl", "parquet", "knowledge-atoms", "chat"]))
    add("report", cmd_report)
    add("readiness", cmd_readiness, lambda sp: (sp.add_argument("--tokenizer", required=True,
                                                                help="path to a tokenizer.json (Hugging Face tokenizers)"),
                                                sp.add_argument("--tokenizer-label", default=None)))
    add("approve", cmd_approve, lambda sp: (sp.add_argument("--only", nargs="*"),
                                            sp.add_argument("--workers", type=int, default=2)))
    add("decontam-review", cmd_decontam_review)
    add("publish-repo", cmd_publish_repo, lambda sp: sp.add_argument("--lfs-total-budget-mb", type=int, default=6144))
    add("audit", cmd_audit)
    add("licenses", cmd_licenses)
    add("final-report", cmd_final_report)
    add("verify-remote", cmd_verify_remote, lambda sp: (sp.add_argument("--branch", default="claude/beautiful-ritchie-43w90p"),
                                                         sp.add_argument("--repo", default="D0shi-Eng/Pure-Data")))
    add("publish", cmd_publish, lambda sp: sp.add_argument(
        "--lfs-budget-mb", type=int, default=6144,
        help="hard cap for Git LFS bytes (GitHub Free includes 10 GiB storage/bandwidth)"))
