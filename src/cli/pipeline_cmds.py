"""Pipeline sub-commands for the pure-data CLI."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from pure_data.config import REPO_ROOT, Settings
from pure_data.provenance.manifest import now
from pure_data.provenance.registry import build_registry_file, load_manifest, manifest_path
from pure_data.registry_data import all_sources

TIER1_MAX_FILE = 90 * 1024 * 1024     # below GitHub's 100 MB hard limit
TIER1_MAX_TOTAL = 900 * 1024 * 1024   # keep the repository comfortably clonable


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
def cmd_normalize(args, s):
    from pure_data.normalization.index import build_file_index
    for src in args._select(args):
        m = load_manifest(src)
        root = Path(m.local_path or "/x") / "source"
        if m.download_status not in {"DOWNLOADED", "PARTIAL"} or not root.exists():
            continue
        out = Path(m.local_path).parent / "normalized" / "files.jsonl.gz"
        st = build_file_index(src.source_id, m.revision, root, out)
        (out.parent / "stats.json").write_text(json.dumps(st, indent=1))
        m.add_evidence(f"{now()} normalized file index: {st['files']} files, {st['utf8_errors']} non-UTF-8 text files")
        m.record_count = st["files"] if m.record_count is None else m.record_count
        m.save(manifest_path(src.source_id))
        top = sorted(st["languages"].items(), key=lambda kv: -kv[1])[:3]
        print(f"indexed {src.source_id}: {st['files']} files, top languages {top}")
    return 0


# ----------------------------------------------------------- deduplicate
def cmd_deduplicate(args, s):
    from pure_data.normalization.index import read_index
    from pure_data.validation.dedup import exact_duplicates, near_duplicates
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
    dup_files = sum(len(ks) - 1 for ks in groups.values())
    # Near-duplicates among exported documents (pretraining set).
    from pure_data.normalization.export import iter_jsonl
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
    summary = {"generated_at": now(), "text_files_indexed": len(pairs), "exact_duplicate_groups": len(groups),
               "redundant_file_copies": dup_files, "cross_source_groups": len(cross),
               "documents_checked_near_dup": len(docs), "near_duplicate_pairs_jaccard_ge_0.85": len(near)}
    (out / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))
    return 0


# --------------------------------------------------------- decontaminate
def cmd_decontaminate(args, s):
    from pure_data.normalization.export import iter_jsonl
    from pure_data.validation.decontam import ContaminationIndex, EvalItem
    items = []
    for f in sorted((exports_root(s) / "evaluation").rglob("items.jsonl.gz")):
        items += [EvalItem(r["eval_id"], r["text"]) for r in iter_jsonl(f) if r.get("text")]
    if not items:
        print("no evaluation items exported yet; run `pure-data export` first")
        return 1
    idx = ContaminationIndex(items)
    report = REPO_ROOT / "reports" / "decontamination"
    report.mkdir(parents=True, exist_ok=True)
    summary = {"generated_at": now(), "eval_items": len(items), "files": {}}
    with (report / "suspected.jsonl").open("w") as sus:
        for f in sorted((exports_root(s) / "training").rglob("*.jsonl.gz")):
            n = flagged = 0
            for r in iter_jsonl(f):
                n += 1
                text = r.get("text") or r.get("instruction") or json.dumps(r.get("messages") or r.get("issue") or "")[:50000]
                hits = idx.check(text)
                strong = [h for h in hits if h["method"] in ("exact", "minhash") or h["score"] >= 3]
                if strong:
                    flagged += 1
                    sus.write(json.dumps({"file": f.name, "id": r.get("id"), "hits": strong[:10]}) + "\n")
            summary["files"][str(f.relative_to(exports_root(s)))] = {"records": n, "flagged": flagged}
            print(f"{f.name}: {flagged}/{n} flagged")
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
        if src.exists():
            w = ex.Writer(root / "training/sft/commitpackft.chat.jsonl.gz")
            for r in ex.iter_jsonl(src):
                c = ex.to_chat(r)
                if c:
                    w.write(c)
            w.close()
            results.append(ex.ExportResult("commitpackft-chat", str(w.path), w.n, w.excluded, "chat messages format"))
    if fmt in ("all", "parquet"):
        for f in sorted(root.rglob("*.jsonl.gz")):
            if f.stat().st_size < 200 * 1024 * 1024:
                n = ex.to_parquet(f, f.with_name(f.name.replace(".jsonl.gz", ".parquet")))
                results.append(ex.ExportResult(f"parquet:{f.name}", str(f.with_suffix("")), n))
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
                        "cc0-1.0", "psf-2.0", "other-psf", "mpl-2.0", "cwe terms of use (mitre)", "isc",
                        "nist (us government work)"}


def _export_source_licence(path: Path) -> tuple[str | None, str | None]:
    """Read the first record's provenance to find which source (and licence) an export derives from."""
    import gzip
    try:
        if path.suffix == ".parquet":
            import pyarrow.parquet as pq
            t = pq.read_table(path).slice(0, 1).to_pylist()
            rec = t[0] if t else {}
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
    """Tier-1: copy exports that fit GitHub limits into the repo and write per-source cards."""
    root = exports_root(s)
    placed, skipped, total = [], [], 0
    for f in sorted(root.rglob("*"), key=lambda p: p.stat().st_size if p.is_file() else 0):
        if not f.is_file() or f.suffix not in {".gz", ".parquet"} or f.name.endswith(".jsonl.gz") and \
                f.with_name(f.name.replace(".jsonl.gz", ".parquet")).exists() and not args.include_jsonl:
            continue
        rel = f.relative_to(root)
        size = f.stat().st_size
        sid, lic = _export_source_licence(f)
        if (lic or "").lower() not in PUBLISHABLE_LICENSES:
            skipped.append({"file": str(rel), "bytes": size, "source_id": sid,
                            "reason": f"licence '{lic}' not cleared for redistribution in Tier 1"})
            continue
        if size > TIER1_MAX_FILE or total + size > TIER1_MAX_TOTAL:
            skipped.append({"file": str(rel), "bytes": size, "reason": "exceeds Tier-1 size policy"})
            continue
        dest = REPO_ROOT / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, dest)
        placed.append({"file": str(rel), "bytes": size})
        total += size
    pub = {"generated_at": now(), "tier1_bytes": total, "published": placed, "kept_in_tier2": skipped}
    (REPO_ROOT / "manifests" / "_publication.json").write_text(json.dumps(pub, indent=1) + "\n")
    _write_source_cards()
    for src in all_sources():
        m = load_manifest(src)
        m.publication_status = ("METADATA_ONLY" if m.download_status not in {"DOWNLOADED", "PARTIAL"}
                                else "TIER2_LOCAL_ONLY")
        m.save(manifest_path(src.source_id))
    print(f"published {len(placed)} files ({total} bytes); {len(skipped)} kept in Tier 2")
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
    add("publish", cmd_publish, lambda sp: sp.add_argument("--include-jsonl", action="store_true"))
