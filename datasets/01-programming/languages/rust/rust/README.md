# Rust compiler & std

- **Source ID:** `rust`
- **Original URL:** https://github.com/rust-lang/rust
- **Kind:** git-repository · **Role:** training · **Provenance:** human-authored
- **Revision:** `a8e6cff860164451493592a5cd65861d84a47218` · **Snapshot date:** 2026-12-03
- **Licence (publisher-reported):** Apache-2.0
- **Download status:** **DOWNLOADED** · **Verification:** **VERIFIED**
- **Files / bytes downloaded:** 65092 / 233325041
- **Scope:** source tree at pinned commit (shallow clone, depth=1)

## What is in this folder
This folder is the Tier-1 (GitHub) record for the source: this card and `manifest.json`.
The raw data lives in the Tier-2 local store at `<store_root>/datasets/01-programming/languages/rust/rust/raw/`
(`raw/`, `normalized/`, `metadata/`, `reports/`, `checksums.sha256`), produced by
`pure-data download --source rust` and checked by `pure-data verify --source rust`.

## Verification evidence
- git checkout HEAD == a8e6cff860164451493592a5cd65861d84a47218; 65108 tracked files; 65092 files on disk (233325041 bytes)
- 2026-12-03T09:24:58+00:00 integrity: git HEAD=a8e6cff860164451493592a5cd65861d84a47218 expected=a8e6cff860164451493592a5cd65861d84a47218; working tree clean vs commit tree
- 2026-12-03T09:25:35+00:00 secret scan: 7 pattern hits (see reports/secret_scan.json in store)
- 2026-12-03T10:05:46+00:00 normalized file index: 65092 files, 3 non-UTF-8 text files
- 2026-12-03T15:22:44+00:00 licence Apache-2.0 identified from local file COPYRIGHT at revision a8e6cff860164451493592a5cd65861d84a47218 (publisher API unavailable)

## Known limitations
- GitHub metadata unavailable: https://api.github.com/repos/rust-lang/rust: HTTP 403
- Contains git submodules; submodule contents are NOT fetched (separate upstreams).
- 7 secret-like strings found upstream (often test fixtures); records containing them are excluded from training exports.
