# Software Heritage Archive

- **Source ID:** `software-heritage`
- **Original URL:** https://archive.softwareheritage.org/
- **Kind:** public-api · **Role:** training · **Provenance:** human-authored
- **Revision:** `counters@2026-12-03T08:55:31+00:00` · **Snapshot date:** 2026-12-03
- **Licence (publisher-reported):** unknown
- **Download status:** **PARTIAL** · **Verification:** **PARTIAL**
- **Files / bytes downloaded:** 1 / 236
- **Scope:** continuously growing archive; only pinned objects can be captured

## What is in this folder
This folder is the Tier-1 (GitHub) record for the source: this card and `manifest.json`.
The raw data lives in the Tier-2 local store at `<store_root>/datasets/02-software-engineering/software-heritage/raw/`
(`raw/`, `normalized/`, `metadata/`, `reports/`, `checksums.sha256`), produced by
`pure-data download --source software-heritage` and checked by `pure-data verify --source software-heritage`.

## Verification evidence
- 1 files / 236 bytes fetched on 2026-12-03T08:55:31+00:00; expected None files / None bytes
- 2026-12-03T09:52:10+00:00 integrity: 1 files hashed; 0 partial (.part) files present
- 2026-12-03T09:52:10+00:00 secret scan: 0 pattern hits (see reports/secret_scan.json in store)

## Known limitations
- Used to resolve The Stack v2 blob IDs; rate-limited anonymous API.
- Only archive statistics captured. Bulk content requires the SWH S3/graph datasets or an authenticated API token; The Stack v2 blob resolution is blocked until bigcode ids are accessible.
