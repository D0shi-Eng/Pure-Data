<p align="center"><img src="assets/banner.png" alt="Pure-Data banner" width="100%"></p>

<p align="center"><a href="README.md"><img src="https://img.shields.io/badge/lang-English-2563eb"></a> <a href="README_AR.md"><img src="https://img.shields.io/badge/%D8%A7%D9%84%D9%84%D8%BA%D8%A9-%D8%A7%D9%84%D8%B9%D8%B1%D8%A8%D9%8A%D8%A9-16a34a"></a> <img src="https://img.shields.io/badge/license-Apache--2.0%20(tooling)-6366f1"> <img src="https://img.shields.io/badge/sources-189-22d3ee"></p>

# Pure-Data

Pure-Data is a provenance-aware data platform that downloads, verifies, deduplicates, decontaminates and exports real data from 189 official sources across 13 categories for code, software engineering, AI agents, MCP, cybersecurity, mathematics and science.

> Status (from manifests, 2026-12-03 — work in progress): **36.4 GB** acquired locally (Tier 2). Verification is still running; see `reports/` once complete.

## Acquisition status
| Status | Sources |
|---|---|
| DOWNLOADED | 139 |
| FAILED | 27 |
| PARTIAL | 13 |
| ACCESS_RESTRICTED | 6 |
| LICENSE_RESTRICTED | 2 |
| STORAGE_BLOCKED | 2 |

## Sources per category
| Category | Sources | Downloaded |
|---|---|---|
| 01-real-source-code | 5 | 0 |
| 02-software-engineering | 8 | 4 |
| 03-language-documentation | 40 | 32 |
| 04-clean-code-architecture | 13 | 6 |
| 05-agent-training-datasets | 8 | 6 |
| 06-agent-frameworks | 10 | 9 |
| 07-mcp-tool-calling | 15 | 14 |
| 08-complex-systems | 18 | 18 |
| 09-cybersecurity | 12 | 9 |
| 10-mathematics-logic | 12 | 8 |
| 11-ai-ml-engineering | 19 | 16 |
| 12-scientific-general-knowledge | 14 | 2 |
| 13-evaluation-benchmarks | 15 | 15 |

## Quick start
```bash
pip install -e .
pure-data doctor
pure-data sources list --category 09-cybersecurity
pure-data download --source mitre-cwe
pure-data verify --source mitre-cwe
pure-data export --format all
pure-data status
```
Windows: `./scripts/pure-data.ps1 doctor`.

## Honesty rules
- No source is marked `DOWNLOADED` without a pinned revision and evidence (enforced by tests).
- Gated, blocked, oversize or licence-unclear sources keep an explicit status: `ACCESS_RESTRICTED`, `FAILED` (with the network/HTTP cause), `STORAGE_BLOCKED`, `LICENSE_RESTRICTED`.
- Evaluation data lives only under `evaluation/`; synthetic counterfactuals only under `counterfactual/`.
- Data stays in the local store; only tooling, manifests and licence-cleared small exports enter git.

See [SECURITY.md](SECURITY.md), [CONTRIBUTING.md](CONTRIBUTING.md), [ana-ecc/README.md](ana-ecc/README.md), `schemas/`.
