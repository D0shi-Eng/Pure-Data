# arXiv bulk data

- **Source ID:** `arxiv-bulk`
- **Original URL:** https://info.arxiv.org/help/bulk_data.html
- **Kind:** bulk-archive · **Role:** training · **Provenance:** human-authored
- **Revision:** `OAI-PMH set=cs from=2024-01-01 until=2024-01-02 (first page)` · **Snapshot date:** 2026-12-03
- **Licence (publisher-reported):** per-paper (metadata CC0)
- **Download status:** **PARTIAL** · **Verification:** **PARTIAL**
- **Files / bytes downloaded:** 1 / 1681431
- **Scope:** metadata via OAI-PMH; full text via requester-pays S3

## What is in this folder
This folder is the Tier-1 (GitHub) record for the source: this card and `manifest.json`.
The raw data lives in the Tier-2 local store at `<store_root>/datasets/15-scientific-knowledge/arxiv-bulk/raw/`
(`raw/`, `normalized/`, `metadata/`, `reports/`, `checksums.sha256`), produced by
`pure-data download --source arxiv-bulk` and checked by `pure-data verify --source arxiv-bulk`.

## Verification evidence
- 1 files / 1681431 bytes fetched on 2026-12-03T09:24:37+00:00; expected None files / None bytes
- 2026-12-03T09:50:56+00:00 integrity: 1 files hashed; 0 partial (.part) files present
- 2026-12-03T09:50:56+00:00 secret scan: 0 pattern hits (see reports/secret_scan.json in store)

## Known limitations
- Metadata only for a one-day cs window (first OAI page). Full texts live in requester-pays S3 (s3://arxiv) which needs a paid AWS account — not used.
