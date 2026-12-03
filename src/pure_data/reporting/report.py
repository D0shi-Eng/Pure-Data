"""Generates reports/*.md and DATASET_INDEX.json strictly from manifests and observed files."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from pure_data.config import REPO_ROOT
from pure_data.provenance.manifest import now
from pure_data.provenance.registry import load_manifest
from pure_data.registry_data import all_sources


def human(n: int | None) -> str:
    if n is None:
        return "unknown"
    for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
        if abs(n) < 1024 or unit == "TiB":
            return f"{n:.1f} {unit}" if unit != "B" else f"{n} B"
        n /= 1024
    return str(n)


def _cell(x) -> str:
    return str(x).replace("|", "\\|").replace("\n", " ") if x is not None else "—"


def collect():
    return [(s, load_manifest(s)) for s in all_sources()]


def stats(rows) -> dict:
    ms = [m for _, m in rows]
    dl = Counter(m.download_status for m in ms)
    vf = Counter(m.verification_status for m in ms)
    return {
        "generated_at": now(),
        "sources_required": len(ms),
        "download_status": dict(dl),
        "verification_status": dict(vf),
        "sources_reachable": sum(1 for m in ms if m.download_status not in {"SOURCE_UNAVAILABLE", "PENDING"}),
        "sources_complete": dl.get("DOWNLOADED", 0) + dl.get("VERIFIED", 0),
        "sources_verified": vf.get("VERIFIED", 0),
        "sources_partial": dl.get("PARTIAL", 0),
        "sources_blocked": sum(dl.get(k, 0) for k in ("ACCESS_RESTRICTED", "LICENSE_RESTRICTED", "STORAGE_BLOCKED",
                                                         "SOURCE_UNAVAILABLE", "FAILED")),
        "files_downloaded": sum(m.downloaded_file_count or 0 for m in ms),
        "bytes_downloaded": sum(m.downloaded_bytes or 0 for m in ms),
        "bytes_expected_known": sum(m.expected_bytes or 0 for m in ms),
        "records_counted": sum(m.record_count or 0 for m in ms),
    }


def source_table(rows) -> str:
    out = ["| Source | Original URL | Revision | License | Expected Size | Actual Downloaded Size | Local Status | "
           "Verification Status | GitHub Status | Evidence |", "|---|---|---|---|---|---|---|---|---|---|"]
    for s, m in rows:
        rev = (m.revision or "—")
        rev = rev[:12] if len(rev) == 40 else rev[:40]
        ev = m.verification_evidence[-1] if m.verification_evidence else (m.known_limitations[-1] if m.known_limitations else "—")
        out.append("| " + " | ".join(_cell(x) for x in [
            f"`{s.source_id}`", s.source_url, rev, m.license, human(m.expected_bytes) if m.expected_bytes else "unknown",
            human(m.downloaded_bytes) if m.downloaded_bytes else "0", m.download_status, m.verification_status,
            m.publication_status, ev[:160]]) + " |")
    return "\n".join(out)


def write_reports(extra: dict | None = None) -> dict:
    rows = collect()
    st = stats(rows)
    if extra:
        st.update(extra)
    rep = REPO_ROOT / "reports"
    rep.mkdir(exist_ok=True)
    (rep / "stats.json").write_text(json.dumps(st, indent=2) + "\n")

    dl = ["# Download Report", "", f"Generated {st['generated_at']} from `manifests/*.json`.", "",
          f"- Sources required: **{st['sources_required']}**",
          f"- Download status: `{json.dumps(st['download_status'])}`",
          f"- Files downloaded: **{st['files_downloaded']:,}**",
          f"- Bytes downloaded: **{human(st['bytes_downloaded'])}** ({st['bytes_downloaded']:,} B)", "",
          "## Per-source table", "", source_table(rows), "", "## Known limitations per source", ""]
    for s, m in rows:
        if m.known_limitations:
            dl.append(f"### `{s.source_id}` — {m.download_status}")
            dl += [f"- {x}" for x in m.known_limitations]
            dl.append("")
    (rep / "DOWNLOAD_REPORT.md").write_text("\n".join(dl) + "\n")

    lic = Counter((m.license or "unknown") for _, m in rows)
    lr = ["# License Report", "", f"Generated {st['generated_at']}. Licences are as reported by the publisher "
          "(GitHub licence API / Hugging Face card metadata / site terms). `NOASSERTION`, `other` or "
          "`unspecified-on-card` require manual review before redistribution.", "",
          "| Licence | Sources |", "|---|---|"] + [f"| {_cell(k)} | {v} |" for k, v in lic.most_common()] + [
          "", "| Source | Licence | Licence URL | Redistribution allowed | Training use allowed |", "|---|---|---|---|---|"] + [
          f"| `{s.source_id}` | {_cell(m.license)} | {_cell(m.license_url)} | {_cell(m.redistribution_allowed)} | "
          f"{_cell(m.training_use_allowed)} |" for s, m in rows]
    (rep / "LICENSE_REPORT.md").write_text("\n".join(lr) + "\n")

    ir = ["# Integrity Report", "", "Integrity means the local bytes equal what the publisher served at the pinned "
          "revision. It does **not** mean the content is factually correct.", "",
          f"- Verification status: `{json.dumps(st['verification_status'])}`", "",
          "| Source | Verification | Evidence |", "|---|---|---|"]
    for s, m in rows:
        ir.append(f"| `{s.source_id}` | {m.verification_status} | {_cell('; '.join(m.verification_evidence)[:400])} |")
    (rep / "INTEGRITY_REPORT.md").write_text("\n".join(ir) + "\n")

    index = {"generated_at": st["generated_at"], "datasets": [
        {"source_id": s.source_id, "category": s.category, "destination": s.destination, "role": s.role,
         "provenance_type": m.provenance_type, "download_status": m.download_status,
         "verification_status": m.verification_status, "revision": m.revision, "license": m.license,
         "downloaded_bytes": m.downloaded_bytes, "record_count": m.record_count,
         "manifest": f"manifests/{s.source_id}.json"} for s, m in rows]}
    (REPO_ROOT / "DATASET_INDEX.json").write_text(json.dumps(index, indent=2, ensure_ascii=False) + "\n")
    return st
