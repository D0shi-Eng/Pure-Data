# PubMed baseline

- **Source ID:** `pubmed`
- **Original URL:** https://pubmed.ncbi.nlm.nih.gov/download/
- **Kind:** bulk-archive · **Role:** training · **Provenance:** human-authored
- **Revision:** `baseline 26 (1334 files)` · **Snapshot date:** 2026-12-03
- **Licence (publisher-reported):** NLM terms (abstracts may be copyrighted)
- **Download status:** **PARTIAL** · **Verification:** **PARTIAL**
- **Files / bytes downloaded:** 60 / 1073975935
- **Scope:** annual baseline XML (~1,200 files)

## What is in this folder
This folder is the Tier-1 (GitHub) record for the source: this card and `manifest.json`.
The raw data lives in the Tier-2 local store at `<store_root>/datasets/15-scientific-knowledge/pubmed/raw/`
(`raw/`, `normalized/`, `metadata/`, `reports/`, `checksums.sha256`), produced by
`pure-data download --source pubmed` and checked by `pure-data verify --source pubmed`.

## Verification evidence
- 60 files / 1073975935 bytes fetched on 2026-12-03T08:55:59+00:00; expected 1334 files / None bytes
- 2026-12-03T09:51:30+00:00 integrity: 60 files hashed; 0 partial (.part) files present
- 2026-12-03T09:51:30+00:00 secret scan: 0 pattern hits (see reports/secret_scan.json in store)

## Known limitations
- Abstracts: NLM terms; abstracts may be copyrighted.
- 60 of 1334 baseline files downloaded (first files in order); remainder pending a larger quota.
