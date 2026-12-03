# OpenJDK

- **Source ID:** `openjdk`
- **Original URL:** https://github.com/openjdk/jdk
- **Kind:** git-repository · **Role:** training · **Provenance:** human-authored
- **Revision:** `2c5d038a92f5684fdebaee10d18b74fa89f4c96f` · **Snapshot date:** 2026-12-03
- **Licence (publisher-reported):** GPL-2.0
- **Download status:** **DOWNLOADED** · **Verification:** **VERIFIED**
- **Files / bytes downloaded:** 72323 / 703537326
- **Scope:** source tree at pinned commit (shallow clone, depth=1)

## What is in this folder
This folder is the Tier-1 (GitHub) record for the source: this card and `manifest.json`.
The raw data lives in the Tier-2 local store at `<store_root>/datasets/01-programming/languages/java/openjdk/raw/`
(`raw/`, `normalized/`, `metadata/`, `reports/`, `checksums.sha256`), produced by
`pure-data download --source openjdk` and checked by `pure-data verify --source openjdk`.

## Verification evidence
- git checkout HEAD == 2c5d038a92f5684fdebaee10d18b74fa89f4c96f; 72323 tracked files; 72323 files on disk (703537326 bytes)
- 2026-12-03T09:26:35+00:00 integrity: git HEAD=2c5d038a92f5684fdebaee10d18b74fa89f4c96f expected=2c5d038a92f5684fdebaee10d18b74fa89f4c96f; working tree clean vs commit tree
- 2026-12-03T09:27:44+00:00 secret scan: 58 pattern hits (see reports/secret_scan.json in store)
- 2026-12-03T10:06:48+00:00 normalized file index: 72323 files, 37 non-UTF-8 text files
- 2026-12-03T15:22:44+00:00 licence GPL-2.0 identified from local file LICENSE at revision 2c5d038a92f5684fdebaee10d18b74fa89f4c96f (publisher API unavailable)

## Known limitations
- GitHub metadata unavailable: https://api.github.com/repos/openjdk/jdk: HTTP 403
- 58 secret-like strings found upstream (often test fixtures); records containing them are excluded from training exports.
