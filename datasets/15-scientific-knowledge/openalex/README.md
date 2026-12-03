# OpenAlex snapshot

- **Source ID:** `openalex`
- **Original URL:** https://docs.openalex.org/download-all-data/openalex-snapshot
- **Kind:** bulk-archive · **Role:** training · **Provenance:** official-structured
- **Revision:** `not pinned yet` · **Snapshot date:** 2026-12-03
- **Licence (publisher-reported):** CC0-1.0
- **Download status:** **STORAGE_BLOCKED** · **Verification:** **STORAGE_BLOCKED**
- **Files / bytes downloaded:** 0 / 0
- **Scope:** full snapshot (~300+ GB compressed)

## What is in this folder
This folder is the Tier-1 (GitHub) record for the source: this card and `manifest.json`.
The raw data lives in the Tier-2 local store at `<store_root>/datasets/15-scientific-knowledge/openalex/raw/`
(`raw/`, `normalized/`, `metadata/`, `reports/`, `checksums.sha256`), produced by
`pure-data download --source openalex` and checked by `pure-data verify --source openalex`.

## Verification evidence
- none yet

## Known limitations
- CC0. Metadata only, NOT paper full texts.
- Snapshot is served from s3://openalex (≈330 GB gz / >1.6 TB uncompressed per OpenAlex docs); exceeds this store and the S3 host is not in the network allowlist. Metadata only, not full texts.
