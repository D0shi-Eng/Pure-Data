# GH Archive

- **Source ID:** `gh-archive`
- **Original URL:** https://www.gharchive.org/
- **Kind:** bulk-archive · **Role:** training · **Provenance:** human-authored
- **Revision:** `window:2024-01-01T00..23Z` · **Snapshot date:** 2026-12-03
- **Licence (publisher-reported):** unknown
- **Download status:** **DOWNLOADED** · **Verification:** **VERIFIED**
- **Files / bytes downloaded:** 24 / 1811820137
- **Scope:** pinned hourly window (see manifest snapshot_date)

## What is in this folder
This folder is the Tier-1 (GitHub) record for the source: this card and `manifest.json`.
The raw data lives in the Tier-2 local store at `<store_root>/datasets/02-software-engineering/commits/gh-archive/raw/`
(`raw/`, `normalized/`, `metadata/`, `reports/`, `checksums.sha256`), produced by
`pure-data download --source gh-archive` and checked by `pure-data verify --source gh-archive`.

## Verification evidence
- 24 files / 1811820137 bytes fetched on 2026-12-03T09:01:38+00:00; expected 24 files / None bytes
- 2026-12-03T09:50:45+00:00 integrity: 24 files hashed; 0 partial (.part) files present
- 2026-12-03T09:50:45+00:00 secret scan: 0 pattern hits (see reports/secret_scan.json in store)

## Known limitations
- Archive grows hourly since 2011; total several TB.
- Pinned window 2024-01-01 (24 hourly files) of an archive that grows hourly since 2011-02-12 (multi-TB total); everything outside the window is NOT downloaded.
