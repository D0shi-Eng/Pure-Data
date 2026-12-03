<p align="center"><img src="assets/banner.png" alt="Pure-Data" width="100%" /></p>

<p align="center">
  <a href="README.md">
    <img src="https://img.shields.io/badge/Language-English-0891b2?style=for-the-badge" alt="English" />
  </a>
  <a href="README_AR.md">
    <img src="https://img.shields.io/badge/اللغة-العربية-059669?style=for-the-badge" alt="العربية" />
  </a>
</p>

# Pure-Data

## 1. Project overview
Pure-Data is a structured, provenance-aware repository and data acquisition pipeline for original programming, software engineering, artificial intelligence, autonomous agents, mathematics, scientific knowledge, and language model training, with support for ANA-ECC addressable knowledge atoms.

## 2. Project vision
Original, verifiable data — every byte traceable to its publisher, revision and licence — as the foundation for training and evaluating language models and for ANA-ECC addressable knowledge atoms.

## 3. Why Pure-Data?
- No link-only catalogues: sources are actually downloaded, pinned and hashed.
- Honest status per source (`DOWNLOADED`, `PARTIAL`, `ACCESS_RESTRICTED`, `STORAGE_BLOCKED`, `FAILED` …) with the real cause.
- Training and evaluation data are physically separated; synthetic data is labelled and isolated.

## 4. Original data sources
189 official sources — the full list with URLs, revisions and licences is in [`DATA_SOURCES.json`](DATA_SOURCES.json), [`manifests/`](manifests/) and [`reports/FINAL_REPORT.md`](reports/FINAL_REPORT.md).

## 5. Dataset categories
| Category | Sources |
|---|---|
| `01-real-source-code` | 5 |
| `02-software-engineering` | 8 |
| `03-language-documentation` | 40 |
| `04-clean-code-architecture` | 13 |
| `05-agent-training-datasets` | 8 |
| `06-agent-frameworks` | 10 |
| `07-mcp-tool-calling` | 15 |
| `08-complex-systems` | 18 |
| `09-cybersecurity` | 12 |
| `10-mathematics-logic` | 12 |
| `11-ai-ml-engineering` | 19 |
| `12-scientific-general-knowledge` | 14 |
| `13-evaluation-benchmarks` | 15 |

## 6. Repository architecture
<p align="center"><img src="assets/architecture.svg" alt="architecture" width="90%" /></p>

`src/pure_data/` (acquisition, validation, security, normalization, provenance, training, publishing, reporting) · `src/cli/` · `manifests/` (one per source) · `staging/normalized/` (normalized exports, **not for training**) · `training/approved/` (the only training data) · `training/quarantine/` (id-only ledgers of withheld records) · `evaluation/` · `ana-ecc/` · `schemas/` · `reports/` · `tests/`.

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
Approved sets in `training/approved/`: `sft/` (chat + instruction), `agent/`, `tool-calling/`, `pretraining/`, `counterfactual/` (synthetic, label=false), `knowledge-atoms/`. JSONL(.gz) everywhere, Parquet for files ≤ 50 MB. LoRA and QLoRA use the SFT data unchanged (they differ in the model adapter, not in the data). Readiness was checked with a real tokenizer and real data-loader batches, no training: SFT PASS, LoRA PASS, QLoRA PASS, Counterfactual PASS, Tool-Calling PASS, Agent PASS, Knowledge-Atoms PASS, Continued-Pretraining PASS, ANA-ECC_v0.3 BLOCKED, ANA-ECC_v0.4 BLOCKED ([`reports/readiness.json`](reports/readiness.json)).

## 13. ANA-ECC compatibility
**Conformance with ANA-ECC v0.3/v0.4 is not claimed.** The papers were not available to the session that prepared the data, so none of the 21 required components (DBAM, K-DNA, KDAC, AADC, routing, verification rings, KEI …) is implemented; each is `BLOCKED_NO_SPEC` in [`ana-ecc/spec/requirements.json`](ana-ecc/spec/requirements.json), with the Pure-Data field that may correspond. Steps to unblock: [`ana-ecc/spec/README.md`](ana-ecc/spec/README.md).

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
pure-data approve                         # -> training/approved + training/quarantine (incremental, resumable)
pure-data decontam-review
pure-data readiness --tokenizer path/to/tokenizer.json
pure-data publish-repo && pure-data final-report
```
Windows: `./scripts/pure-data.ps1 doctor`. Gated Hugging Face datasets need `HF_TOKEN` in the environment.

## 16. Local data storage
Tier 1: this Git repository (tooling, manifests, licence-cleared exports; ≤50 MB in git, 50 MB–2 GB in Git LFS within the free quota). Tier 2: local store (`config/pure-data.toml` → `store_root`) holding raw/normalized data. Tier 3: external dataset hosting — not used without authorisation.

## 17. Evaluation datasets
Benchmarks (HumanEval, GSM8K, SWE-bench Verified, IFEval, …) are exported only under `evaluation/` and never mixed into `training/`.

## 18. Dataset contamination prevention
Every training export is checked against every evaluation item (exact, 13-gram, MinHash) and against the 500 SWE-bench Verified instance ids. 1049 flag entries (1047 unique record ids) were raised against 20108 eval items; **all are withheld** from `training/approved/` (review: [`reports/decontamination/review.json`](reports/decontamination/review.json)). Raw data is untouched.

## 19. Security and privacy
Secret scanning on raw data and exports (records with findings are dropped), safe archive extraction, no execution of third-party code. See [SECURITY.md](SECURITY.md).

## 20. Current dataset statistics
- Sources: **189** · complete: **145** · verified: **145**
- Downloaded: **35.6 GiB**
- Approved training records: **1445726** in `training/approved/` (withheld: EVAL_OVERLAP_SUSPECTED 482, EXACT_DUPLICATE_SAME_VERSION 30519, LICENSE_UNPROVEN 355)

## 21. Download and verification status
| Download status | Sources |
|---|---|
| DOWNLOADED | 145 |
| FAILED | 20 |
| PARTIAL | 13 |
| ACCESS_RESTRICTED | 7 |
| LICENSE_RESTRICTED | 2 |
| STORAGE_BLOCKED | 2 |

| Verification status | Sources |
|---|---|
| VERIFIED | 145 |
| FAILED | 20 |
| PARTIAL | 13 |
| ACCESS_RESTRICTED | 7 |
| LICENSE_RESTRICTED | 2 |
| STORAGE_BLOCKED | 2 |

## 22. Limitations
Gated datasets without a token, hosts blocked by the execution environment, datasets larger than local storage and sources without a redistribution licence are not complete; each case and its cause is in [`reports/FINAL_REPORT.md`](reports/FINAL_REPORT.md).

## 23. Contribution guidelines
See [CONTRIBUTING.md](CONTRIBUTING.md).

## 24. Citation information
```bibtex
@misc{pure_data,
  title  = {Pure-Data: a provenance-aware data acquisition pipeline},
  author = {D0shi-Eng},
  year   = {2026},
  url    = {https://github.com/D0shi-Eng/Pure-Data}
}
```
Cite the original publishers of any dataset you use (URLs in `DATA_SOURCES.json`).

## 25. Project ownership
Maintained by [D0shi-Eng](https://github.com/D0shi-Eng). Tooling licence: Apache-2.0 ([LICENSE](LICENSE), [NOTICE](NOTICE)).

## 26. Acknowledgments to original data publishers
All data belongs to its original publishers — the open-source projects, standards bodies, research groups and dataset authors listed in `DATA_SOURCES.json`. Pure-Data only mirrors, verifies and restructures it under their licences.
