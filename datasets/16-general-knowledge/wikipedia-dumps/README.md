# Wikipedia dumps

- **Source ID:** `wikipedia-dumps`
- **Original URL:** https://dumps.wikimedia.org/
- **Kind:** bulk-archive · **Role:** training · **Provenance:** human-authored
- **Revision:** `latest pages-articles of simplewiki,arwiki,enwiki` · **Snapshot date:** 2026-12-03
- **Licence (publisher-reported):** CC-BY-SA-4.0 AND GFDL-1.3
- **Download status:** **PARTIAL** · **Verification:** **PARTIAL**
- **Files / bytes downloaded:** 1 / 362253974
- **Scope:** pages-articles dumps of pinned wikis

## What is in this folder
This folder is the Tier-1 (GitHub) record for the source: this card and `manifest.json`.
The raw data lives in the Tier-2 local store at `<store_root>/datasets/16-general-knowledge/wikipedia-dumps/raw/`
(`raw/`, `normalized/`, `metadata/`, `reports/`, `checksums.sha256`), produced by
`pure-data download --source wikipedia-dumps` and checked by `pure-data verify --source wikipedia-dumps`.

## Verification evidence
- 1 files / 362253974 bytes fetched on 2026-12-03T09:02:13+00:00; expected 3 files / 28311199958 bytes
- 2026-12-03T09:50:56+00:00 integrity: 1 files hashed; 0 partial (.part) files present
- 2026-12-03T09:50:56+00:00 secret scan: 0 pattern hits (see reports/secret_scan.json in store)

## Known limitations
- CC BY-SA 4.0 / GFDL.
- Scope = pages-articles for simplewiki, arwiki, enwiki; wikis whose dump exceeds the remaining per-source quota are left for a later run (sizes recorded).
