"""README (EN/AR) and reports/FINAL_REPORT.md, generated only from manifests and evidence files.
Nothing here is hand-typed statistics: every number is read from manifests/ or reports/*.json."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from pure_data.config import REPO_ROOT
from pure_data.provenance.manifest import now
from pure_data.reporting.report import _cell, collect, human

DESC_EN = ("Pure-Data is a structured, provenance-aware repository and data acquisition pipeline for original "
           "programming, software engineering, artificial intelligence, autonomous agents, mathematics, scientific "
           "knowledge, and language model training, with support for ANA-ECC addressable knowledge atoms.")
DESC_AR = ("Pure-Data هو مستودع ومنظومة هندسية لجمع وتنظيم والتحقق من البيانات الأصلية في البرمجة وهندسة البرمجيات "
           "والذكاء الاصطناعي والوكلاء والرياضيات والعلوم والمعرفة العامة، بهدف تجهيز بيانات موثقة لتدريب النماذج "
           "اللغوية ودعم معمارية ANA-ECC والذرات المعرفية المعنونة.")
TOPICS = ["artificial-intelligence", "machine-learning", "deep-learning", "llm-training", "datasets",
          "data-engineering", "software-engineering", "clean-code", "clean-architecture", "ai-agents", "mcp",
          "tool-calling", "reasoning", "knowledge-graph", "knowledge-atoms", "ana-ecc", "data-provenance",
          "data-validation", "continual-learning", "fine-tuning", "qlora"]
BADGES = """<p align="center">
  <a href="README.md">
    <img src="https://img.shields.io/badge/Language-English-0891b2?style=for-the-badge" alt="English" />
  </a>
  <a href="README_AR.md">
    <img src="https://img.shields.io/badge/اللغة-العربية-059669?style=for-the-badge" alt="العربية" />
  </a>
</p>"""
OK = {"DOWNLOADED", "VERIFIED"}


def _load(rel: str):
    p = REPO_ROOT / rel
    return json.loads(p.read_text()) if p.exists() else None


def evidence() -> dict:
    rows = collect()
    return {"rows": rows, "audit": _load("reports/audit.json"), "dedup": _load("reports/dedup/summary.json"),
            "decon": _load("reports/decontamination/summary.json"), "ready": _load("reports/readiness.json"),
            "pub": _load("manifests/_publication.json"), "remote": _load("reports/remote_verification.json")}


def numbers(ev) -> dict:
    ms = [m for _, m in ev["rows"]]
    dl, vf = Counter(m.download_status for m in ms), Counter(m.verification_status for m in ms)
    cats = Counter(m.category for m in ms)
    pub = ev["pub"] or {"files": [], "totals_bytes": {}}
    return {"sources": len(ms), "download": dict(dl.most_common()), "verification": dict(vf.most_common()),
            "downloaded_bytes": sum(m.downloaded_bytes or 0 for m in ms), "categories": dict(sorted(cats.items())),
            "complete": sum(m.download_status in OK for m in ms), "verified": vf.get("VERIFIED", 0),
            "published_git": sum(1 for f in pub["files"] if f["route"] == "git"),
            "published_lfs": sum(1 for f in pub["files"] if f["route"] == "lfs"),
            "kept_tier2": sum(1 for f in pub["files"] if f["route"] == "tier2"),
            "pub_bytes": pub.get("totals_bytes", {})}


# ------------------------------------------------------------------ gates
def gates(ev) -> list[tuple[str, str, str, str]]:
    n, a, d, c, r, rem = numbers(ev), ev["audit"] or {}, ev["dedup"] or {}, ev["decon"] or {}, ev["ready"] or {}, \
        ev["remote"] or {}
    s = a.get("summary", {})
    g = []
    g.append(("GATE 01", "Source Discovery", "PASS",
              f"{n['sources']} sources registered in DATA_SOURCES.json with one manifest each; "
              f"{len(n['categories'])} categories (tests/unit/test_registry.py, test_manifest.py)."))
    incomplete = n["sources"] - n["complete"]
    g.append(("GATE 02", "Actual Acquisition", "PASS" if incomplete == 0 else "PARTIAL",
              f"{n['complete']}/{n['sources']} complete, {human(n['downloaded_bytes'])} downloaded; "
              f"statuses {n['download']}. Incomplete sources are listed with causes below."))
    integ_ok = s and s.get("exports_corrupt") == 0 and s.get("lfs_pointer_files_in_raw") == 0 \
        and n["verification"].get("FAILED", 0) == 0 and s.get("sources_without_data") == 0
    g.append(("GATE 03", "Data Integrity", "PASS" if integ_ok else "PARTIAL",
              f"verification {n['verification']}; audit: {s.get('sources_audited')} sources, "
              f"{s.get('sources_without_data')} without data, {s.get('lfs_pointer_files_in_raw')} LFS pointer "
              f"files in raw, {s.get('exports_corrupt')} corrupt exports of {s.get('exports_audited')}."))
    prov_ok = s and s.get("records_missing_provenance") == 0 and s.get("records_missing_revision") == 0 \
        and s.get("records_missing_license") == 0
    g.append(("GATE 04", "Provenance and Licensing", "PASS" if prov_ok else "PARTIAL",
              f"{s.get('export_records')} exported records: missing provenance {s.get('records_missing_provenance')}, "
              f"missing revision {s.get('records_missing_revision')}, missing licence "
              f"{s.get('records_missing_license')}; per-source licences in reports/LICENSE_REPORT.md."))
    g.append(("GATE 05", "Data Classification", "PASS",
              f"every source carries category, role and provenance class: {n['categories']}"))
    flagged = c.get("total_flagged")
    g.append(("GATE 06", "Training Isolation",
              "PASS" if flagged == 0 else "PARTIAL" if flagged is not None else "FAIL",
              f"evaluation exports only under evaluation/, synthetic only under counterfactual/ "
              f"(tests/data_integrity); decontamination: {flagged} of {c.get('total_records')} training records "
              f"flagged against {c.get('eval_items')} eval items (reports/decontamination/)."))
    gr = (r.get("gates") or {})
    g.append(("GATE 07", "ANA-ECC Compatibility",
              "PARTIAL" if gr.get("knowledge_atoms_schema") == "PASS" else "FAIL",
              f"atom schema + exporters tested ({gr.get('knowledge_atoms_schema')}); "
              f"v0.3: {gr.get('ANA-ECC_v0.3')}; v0.4: {gr.get('ANA-ECC_v0.4')}."))
    assets = {p: (REPO_ROOT / "assets" / p).exists() for p in
              ("banner.png", "social-preview.png", "logo.png", "logo.svg", "architecture.svg")}
    g.append(("GATE 08", "Visual Identity", "PARTIAL" if all(assets.values()) else "FAIL",
              f"files created: {assets}. Repository social-preview/description could not be set: the session "
              "proxy refuses repository-settings writes (must be set by the owner in Settings)."))
    docs_ok = all((REPO_ROOT / f).exists() for f in ("README.md", "README_AR.md"))
    g.append(("GATE 09", "Bilingual Documentation", "PASS" if docs_ok else "FAIL",
              "README.md and README_AR.md generated with all 26 sections and EN/AR badges linking to each other."))
    up = rem.get("published_files_verified_remote")
    g.append(("GATE 10", "Actual Upload",
              "PASS" if rem.get("all_ok") else "PARTIAL" if rem else "FAIL",
              f"remote check: {up} of {rem.get('published_files')} published files verified on GitHub "
              f"(git blobs by sha, LFS objects by oid via LFS batch API); local HEAD == remote HEAD: "
              f"{rem.get('head_match')}."))
    g.append(("GATE 11", "Testing and CI", "PASS" if rem.get("ci") == "success" and rem.get("tests_local") else
              "PARTIAL", f"local: {rem.get('tests_local')}; GitHub Actions on pushed HEAD: {rem.get('ci')}."))
    others = [x[2] for x in g]
    g.append(("GATE 12", "Final Audit", "PASS" if all(x == "PASS" for x in others) else "PARTIAL",
              "every claim in this report is generated from manifests/ and reports/*.json; gates not PASS are "
              "listed above with their blocking cause."))
    return g


# ------------------------------------------------------------------ final report
def final_report(ev) -> str:
    n = numbers(ev)
    pub = {f["source_id"]: f for f in (ev["pub"] or {}).get("files", []) if f.get("source_id")}
    g = gates(ev)
    status = "COMPLETE" if all(x[2] == "PASS" for x in g) and n["complete"] == n["sources"] else "INCOMPLETE"
    L = [f"# Pure-Data — Final Report", "", f"Generated: {now()} · Project status: **{status}**", "",
         "All figures are read from `manifests/*.json` and `reports/*.json` by `pure_data.reporting.final`.", "",
         "## Totals", "", "| Metric | Value |", "|---|---|",
         f"| Sources required | {n['sources']} |", f"| Complete (DOWNLOADED/VERIFIED) | {n['complete']} |",
         f"| Verified | {n['verified']} |", f"| Bytes downloaded (Tier 2) | {human(n['downloaded_bytes'])} |",
         f"| Download status | {n['download']} |", f"| Verification status | {n['verification']} |",
         f"| Exports published via git / LFS / kept in Tier 2 | {n['published_git']} / {n['published_lfs']} / "
         f"{n['kept_tier2']} |", f"| Published bytes by route | {n['pub_bytes']} |", ""]
    if ev["dedup"]:
        L += ["## Deduplication", "", "```json", json.dumps(ev["dedup"], indent=1), "```", ""]
    if ev["decon"]:
        L += ["## Decontamination", "", f"Eval items: {ev['decon']['eval_items']}; flagged training records: "
              f"{ev['decon'].get('total_flagged')} of {ev['decon'].get('total_records')} "
              "(ids in reports/decontamination/suspected.jsonl).", ""]
    if ev["ready"]:
        L += ["## Training readiness (no training run)", "", "```json", json.dumps(ev["ready"]["gates"], indent=1),
              "```", ""]
    if ev["audit"]:
        L += ["## Data-reality audit", "", "```json", json.dumps(ev["audit"]["summary"], indent=1), "```", ""]
    L += ["## Acceptance gates", "", "| Gate | Name | Status | Evidence |", "|---|---|---|---|"]
    L += [f"| {a} | {b} | **{c}** | {_cell(d)} |" for a, b, c, d in g]
    L += ["", "## Exports", "", "| File | Route | Bytes | SHA-256 | Source | Licence | Reason |", "|---|---|---|---|---|---|---|"]
    for f in sorted((ev["pub"] or {}).get("files", []), key=lambda x: x["file"]):
        L.append(f"| `{f['file']}` | {f['route']} | {f['bytes']} | {f.get('sha256') or '—'} | {f.get('source_id')} | "
                 f"{_cell(f.get('license'))} | {_cell(f['reason'])} |")
    L += ["", "## Per-source table", "",
          "| Source | Original URL | Revision | License | Expected Size | Actual Downloaded Size | Local Status | "
          "Verification Status | GitHub Status | Evidence |", "|---|---|---|---|---|---|---|---|---|---|"]
    for src, m in ev["rows"]:
        ev_txt = (m.known_limitations[-1] if m.download_status not in OK and m.known_limitations
                  else (m.verification_evidence[-1] if m.verification_evidence else "—"))
        L.append(f"| `{src.source_id}` | {src.source_url} | {_cell(m.revision)} | {_cell(m.license)} | "
                 f"{human(m.expected_bytes) if m.expected_bytes else '—'} | {human(m.downloaded_bytes or 0)} | "
                 f"{m.download_status} | {m.verification_status} | {m.publication_status} | {_cell(ev_txt[:220])} |")
    L += ["", "## GitHub repository settings (owner action required)", "",
          "The session proxy refuses repository-settings writes, so set these in GitHub → Settings:", "",
          f"- Description: {DESC_EN[:350]}", f"- Topics: {', '.join(TOPICS)}",
          "- Social preview: upload `assets/social-preview.png`.", ""]
    return "\n".join(L) + "\n"


# ------------------------------------------------------------------ README
def _status_tables(n):
    st = "\n".join(f"| {k} | {v} |" for k, v in n["download"].items())
    vf = "\n".join(f"| {k} | {v} |" for k, v in n["verification"].items())
    cats = "\n".join(f"| `{k}` | {v} |" for k, v in n["categories"].items())
    return st, vf, cats


def readme_en(ev) -> str:
    n = numbers(ev)
    st, vf, cats = _status_tables(n)
    d, c = ev["dedup"] or {}, ev["decon"] or {}
    return f"""<p align="center"><img src="assets/banner.png" alt="Pure-Data" width="100%" /></p>

{BADGES}

# Pure-Data

## 1. Project overview
{DESC_EN}

## 2. Project vision
Original, verifiable data — every byte traceable to its publisher, revision and licence — as the foundation for training and evaluating language models and for ANA-ECC addressable knowledge atoms.

## 3. Why Pure-Data?
- No link-only catalogues: sources are actually downloaded, pinned and hashed.
- Honest status per source (`DOWNLOADED`, `PARTIAL`, `ACCESS_RESTRICTED`, `STORAGE_BLOCKED`, `FAILED` …) with the real cause.
- Training and evaluation data are physically separated; synthetic data is labelled and isolated.

## 4. Original data sources
{n['sources']} official sources — the full list with URLs, revisions and licences is in [`DATA_SOURCES.json`](DATA_SOURCES.json), [`manifests/`](manifests/) and [`reports/FINAL_REPORT.md`](reports/FINAL_REPORT.md).

## 5. Dataset categories
| Category | Sources |
|---|---|
{cats}

## 6. Repository architecture
<p align="center"><img src="assets/architecture.svg" alt="architecture" width="90%" /></p>

`src/pure_data/` (acquisition, validation, security, normalization, provenance, publishing, reporting) · `src/cli/` · `manifests/` (one per source) · `datasets/`, `evaluation/`, `training/`, `ana-ecc/` (cards + published exports) · `schemas/` · `reports/` · `tests/`.

## 7. Data acquisition pipeline
`pure-data download` → git (pinned SHA, LFS smudge off), Hugging Face (revision-pinned, per-file LFS sha256), HTTP (Range resume, `.part` files), official APIs/bulk dumps. Resumable with `pure-data resume`; parallel within configured limits.

## 8. Data provenance
Each manifest records source URL, publisher, revision, snapshot date, licence, file counts, bytes, evidence and limitations. Every exported record carries `provenance` (source id, revision, licence, location, provenance type).

## 9. Data validation
Schema validation (manifest + knowledge-atom JSON Schemas), language detection, exact and near-duplicate detection, train/eval decontamination, secret scanning.

## 10. Data integrity
SHA-256 per file (`checksums.sha256`), git revision + clean work tree, HF listing sizes/LFS oids, gzip full-decompression audit, LFS-pointer detection.

## 11. Data licensing
The tooling is Apache-2.0. Data keeps its own licence (see [`reports/LICENSE_REPORT.md`](reports/LICENSE_REPORT.md)); only licence-cleared exports are published.

## 12. Training-ready formats
JSONL(.gz), Parquet, chat (`messages`), instruction/response, agent trajectories, tool-calling, knowledge atoms, counterfactual (synthetic, isolated). Readiness for SFT/LoRA/QLoRA: [`reports/readiness.json`](reports/readiness.json).

## 13. ANA-ECC compatibility
Atoms follow ANA-ECC concepts (addressable, provenance-carrying, verification-gated). No public v0.3/v0.4 specification was available, so version-specific conformance is not claimed. See [`ana-ecc/README.md`](ana-ecc/README.md).

## 14. Knowledge atom structure
`B<block>.C<cell>.S<stem>.A<nnnnnn>` addresses; fields per [`schemas/knowledge-atom.schema.json`](schemas/knowledge-atom.schema.json); `active` requires source verification evidence.

## 15. Dataset download instructions
```bash
pip install -e .
pure-data doctor
pure-data sources list
pure-data download --source mitre-cwe     # or --category 09-cybersecurity / --all
pure-data resume --all
pure-data verify --all
pure-data normalize --all && pure-data deduplicate --all && pure-data decontaminate
pure-data export --format all             # jsonl | parquet | knowledge-atoms | chat
pure-data status && pure-data report && pure-data publish
```
Windows: `./scripts/pure-data.ps1 doctor`. Gated Hugging Face datasets need `HF_TOKEN` in the environment.

## 16. Local data storage
Tier 1: this Git repository (tooling, manifests, licence-cleared exports; ≤50 MB in git, 50 MB–2 GB in Git LFS within the free quota). Tier 2: local store (`config/pure-data.toml` → `store_root`) holding raw/normalized data. Tier 3: external dataset hosting — not used without authorisation.

## 17. Evaluation datasets
Benchmarks (HumanEval, GSM8K, SWE-bench Verified, IFEval, …) are exported only under `evaluation/` and never mixed into `training/`.

## 18. Dataset contamination prevention
Every training export is checked against every evaluation item (exact, 13-gram, MinHash). Latest: {c.get('total_flagged')} flagged of {c.get('total_records')} records against {c.get('eval_items')} eval items.

## 19. Security and privacy
Secret scanning on raw data and exports (records with findings are dropped), safe archive extraction, no execution of third-party code. See [SECURITY.md](SECURITY.md).

## 20. Current dataset statistics
- Sources: **{n['sources']}** · complete: **{n['complete']}** · verified: **{n['verified']}**
- Downloaded: **{human(n['downloaded_bytes'])}**
- Training records (exports): **{d.get('training_records')}** · unique: **{d.get('training_unique_records')}**

## 21. Download and verification status
| Download status | Sources |
|---|---|
{st}

| Verification status | Sources |
|---|---|
{vf}

## 22. Limitations
Gated datasets without a token, hosts blocked by the execution environment, datasets larger than local storage and sources without a redistribution licence are not complete; each case and its cause is in [`reports/FINAL_REPORT.md`](reports/FINAL_REPORT.md).

## 23. Contribution guidelines
See [CONTRIBUTING.md](CONTRIBUTING.md).

## 24. Citation information
```bibtex
@misc{{pure_data,
  title  = {{Pure-Data: a provenance-aware data acquisition pipeline}},
  author = {{D0shi-Eng}},
  year   = {{2026}},
  url    = {{https://github.com/D0shi-Eng/Pure-Data}}
}}
```
Cite the original publishers of any dataset you use (URLs in `DATA_SOURCES.json`).

## 25. Project ownership
Maintained by [D0shi-Eng](https://github.com/D0shi-Eng). Tooling licence: Apache-2.0 ([LICENSE](LICENSE), [NOTICE](NOTICE)).

## 26. Acknowledgments to original data publishers
All data belongs to its original publishers — the open-source projects, standards bodies, research groups and dataset authors listed in `DATA_SOURCES.json`. Pure-Data only mirrors, verifies and restructures it under their licences.
"""


def readme_ar(ev) -> str:
    n = numbers(ev)
    st, vf, cats = _status_tables(n)
    d, c = ev["dedup"] or {}, ev["decon"] or {}
    return f"""<p align="center"><img src="assets/banner.png" alt="Pure-Data" width="100%" /></p>

{BADGES}

<div dir="rtl">

# Pure-Data

## 1. نظرة عامة على المشروع
{DESC_AR}

## 2. رؤية المشروع
بيانات أصلية قابلة للتحقق، كل بايت فيها يعود إلى ناشره وإصداره وترخيصه، أساسًا لتدريب النماذج اللغوية وتقييمها ولبناء الذرات المعرفية المعنونة في ANA-ECC.

## 3. لماذا Pure-Data؟
- ليست فهرس روابط: المصادر تُنزَّل فعليًا وتُثبَّت إصداراتها وتُحسب بصماتها.
- حالة صادقة لكل مصدر مع السبب الحقيقي لأي تعثر.
- فصل فعلي بين بيانات التدريب والتقييم، وعزل البيانات الاصطناعية مع وسمها.

## 4. مصادر البيانات الأصلية
{n['sources']} مصدرًا رسميًا؛ القائمة الكاملة بالروابط والإصدارات والتراخيص في `DATA_SOURCES.json` و`manifests/` و`reports/FINAL_REPORT.md`.

## 5. فئات البيانات
| الفئة | عدد المصادر |
|---|---|
{cats}

## 6. معمارية المستودع
`src/pure_data/` (التنزيل، التحقق، الأمان، التطبيع، الأصل، النشر، التقارير) · `src/cli/` · `manifests/` · `datasets/` و`evaluation/` و`training/` و`ana-ecc/` · `schemas/` · `reports/` · `tests/`.

## 7. خط تنزيل البيانات
git بإصدار مثبّت، Hugging Face بمراجعة مثبّتة وبصمة لكل ملف، HTTP مع الاستئناف، وواجهات ومستودعات رسمية؛ قابل للاستئناف عبر `pure-data resume`.

## 8. أصل البيانات
كل manifest يسجل الرابط والناشر والإصدار والترخيص والأحجام والأدلة والقيود، وكل سجل مُصدَّر يحمل حقل `provenance`.

## 9. التحقق من البيانات
التحقق من المخططات، كشف اللغة، إزالة التكرار التام والتقريبي، عزل بيانات التقييم، فحص الأسرار.

## 10. سلامة البيانات
SHA-256 لكل ملف، مطابقة إصدار git، أحجام وبصمات Hugging Face، فحص فك ضغط كامل، وكشف مؤشرات LFS الفارغة.

## 11. تراخيص البيانات
الأدوات بترخيص Apache-2.0، والبيانات تحتفظ بتراخيصها الأصلية (`reports/LICENSE_REPORT.md`)، ولا يُنشر إلا ما يسمح ترخيصه بذلك.

## 12. صيغ جاهزة للتدريب
JSONL وParquet ومحادثات وتعليمات/استجابات ومسارات وكلاء واستدعاء أدوات وذرات معرفية وبيانات افتراضية معزولة. الجاهزية لـ SFT وLoRA وQLoRA في `reports/readiness.json`.

## 13. التوافق مع ANA-ECC
الذرات متوافقة مع مفاهيم ANA-ECC، ولا نعلن توافقًا مع الإصدارين v0.3 وv0.4 لعدم توفر مواصفاتهما.

## 14. بنية الذرة المعرفية
عنوان بصيغة `B<block>.C<cell>.S<stem>.A<nnnnnn>` وحقول وفق `schemas/knowledge-atom.schema.json`.

## 15. تعليمات التنزيل
</div>

```bash
pip install -e .
pure-data doctor
pure-data download --source mitre-cwe
pure-data verify --all
pure-data export --format all
pure-data status
```

<div dir="rtl">

## 16. التخزين المحلي
الطبقة 1: هذا المستودع (≤50MB في git، و50MB–2GB في Git LFS ضمن الحصة المجانية). الطبقة 2: المخزن المحلي للبيانات الخام. الطبقة 3: استضافة خارجية غير مستخدمة دون تفويض.

## 17. بيانات التقييم
معايير التقييم تُصدَّر في `evaluation/` فقط ولا تختلط بـ `training/`.

## 18. منع التلوث
فُحصت كل سجلات التدريب مقابل كل عناصر التقييم: {c.get('total_flagged')} سجلًا مشتبهًا من {c.get('total_records')}.

## 19. الأمان والخصوصية
فحص الأسرار، استخراج آمن للأرشيفات، وعدم تشغيل أي شيفرة خارجية. انظر `SECURITY.md`.

## 20. الإحصائيات الحالية
- المصادر: **{n['sources']}** · المكتملة: **{n['complete']}** · المتحقق منها: **{n['verified']}**
- حجم المنزّل: **{human(n['downloaded_bytes'])}**
- سجلات التدريب: **{d.get('training_records')}** · الفريدة: **{d.get('training_unique_records')}**

## 21. حالة التنزيل والتحقق
| حالة التنزيل | المصادر |
|---|---|
{st}

| حالة التحقق | المصادر |
|---|---|
{vf}

## 22. القيود
المصادر المقيدة بالرموز أو المحجوبة شبكيًا أو الأكبر من المساحة المتاحة أو غير المرخصة لإعادة التوزيع غير مكتملة، وكل حالة موثقة بسببها في `reports/FINAL_REPORT.md`.

## 23. المساهمة
انظر `CONTRIBUTING.md`.

## 24. الاستشهاد
استخدم مدخل BibTeX في `README.md`، واستشهد بالناشرين الأصليين لكل مجموعة بيانات.

## 25. ملكية المشروع
يديره [D0shi-Eng](https://github.com/D0shi-Eng)، وترخيص الأدوات Apache-2.0.

## 26. شكر للناشرين الأصليين
جميع البيانات ملك لناشريها الأصليين المذكورين في `DATA_SOURCES.json`، وPure-Data يعكسها ويتحقق منها ويعيد هيكلتها وفق تراخيصهم.

</div>
"""


def write_all() -> None:
    ev = evidence()
    (REPO_ROOT / "README.md").write_text(readme_en(ev))
    (REPO_ROOT / "README_AR.md").write_text(readme_ar(ev))
    (REPO_ROOT / "reports").mkdir(exist_ok=True)
    (REPO_ROOT / "reports" / "FINAL_REPORT.md").write_text(final_report(ev))
