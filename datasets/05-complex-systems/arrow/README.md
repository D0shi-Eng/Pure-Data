# Apache Arrow

- **Source ID:** `arrow`
- **Original URL:** https://github.com/apache/arrow
- **Kind:** git-repository · **Role:** training · **Provenance:** human-authored
- **Revision:** `7d57d681f2b37103f9983a2eb7e35755de1d8950` · **Snapshot date:** 2026-12-03
- **Licence (publisher-reported):** Apache-2.0
- **Download status:** **DOWNLOADED** · **Verification:** **VERIFIED**
- **Files / bytes downloaded:** 5346 / 66444315
- **Scope:** source tree at pinned commit (shallow clone, depth=1)

## What is in this folder
This folder is the Tier-1 (GitHub) record for the source: this card and `manifest.json`.
The raw data lives in the Tier-2 local store at `<store_root>/datasets/05-complex-systems/arrow/raw/`
(`raw/`, `normalized/`, `metadata/`, `reports/`, `checksums.sha256`), produced by
`pure-data download --source arrow` and checked by `pure-data verify --source arrow`.

## Verification evidence
- git checkout HEAD == 7d57d681f2b37103f9983a2eb7e35755de1d8950; 5351 tracked files; 5346 files on disk (66444315 bytes)
- 2026-12-03T09:37:51+00:00 integrity: git HEAD=7d57d681f2b37103f9983a2eb7e35755de1d8950 expected=7d57d681f2b37103f9983a2eb7e35755de1d8950; working tree clean vs commit tree
- 2026-12-03T09:37:53+00:00 secret scan: 1 pattern hits (see reports/secret_scan.json in store)
- 2026-12-03T10:08:33+00:00 normalized file index: 5346 files, 0 non-UTF-8 text files
- 2026-12-03T15:22:44+00:00 licence Apache-2.0 identified from local file LICENSE.txt at revision 7d57d681f2b37103f9983a2eb7e35755de1d8950 (publisher API unavailable)

## Known limitations
- GitHub metadata unavailable: https://api.github.com/repos/apache/arrow: HTTP 403
- Contains git submodules; submodule contents are NOT fetched (separate upstreams).
- 1 secret-like strings found upstream (often test fixtures); records containing them are excluded from training exports.
