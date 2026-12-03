# DuckDB

- **Source ID:** `duckdb`
- **Original URL:** https://github.com/duckdb/duckdb
- **Kind:** git-repository · **Role:** training · **Provenance:** human-authored
- **Revision:** `686fa5b5cea0830e548167e45fb4de6a8db6251b` · **Snapshot date:** 2026-12-03
- **Licence (publisher-reported):** MIT
- **Download status:** **DOWNLOADED** · **Verification:** **VERIFIED**
- **Files / bytes downloaded:** 19007 / 290822427
- **Scope:** source tree at pinned commit (shallow clone, depth=1)

## What is in this folder
This folder is the Tier-1 (GitHub) record for the source: this card and `manifest.json`.
The raw data lives in the Tier-2 local store at `<store_root>/datasets/05-complex-systems/duckdb/raw/`
(`raw/`, `normalized/`, `metadata/`, `reports/`, `checksums.sha256`), produced by
`pure-data download --source duckdb` and checked by `pure-data verify --source duckdb`.

## Verification evidence
- git checkout HEAD == 686fa5b5cea0830e548167e45fb4de6a8db6251b; 19009 tracked files; 19007 files on disk (290822427 bytes)
- 2026-12-03T09:37:55+00:00 integrity: git HEAD=686fa5b5cea0830e548167e45fb4de6a8db6251b expected=686fa5b5cea0830e548167e45fb4de6a8db6251b; working tree clean vs commit tree
- 2026-12-03T09:38:04+00:00 secret scan: 3 pattern hits (see reports/secret_scan.json in store)
- 2026-12-03T10:08:44+00:00 normalized file index: 19007 files, 95 non-UTF-8 text files
- 2026-12-03T15:22:44+00:00 licence MIT identified from local file LICENSE at revision 686fa5b5cea0830e548167e45fb4de6a8db6251b (publisher API unavailable)

## Known limitations
- GitHub metadata unavailable: https://api.github.com/repos/duckdb/duckdb: HTTP 403
- 3 secret-like strings found upstream (often test fixtures); records containing them are excluded from training exports.
