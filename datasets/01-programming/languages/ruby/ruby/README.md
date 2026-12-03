# Ruby

- **Source ID:** `ruby`
- **Original URL:** https://github.com/ruby/ruby
- **Kind:** git-repository · **Role:** training · **Provenance:** human-authored
- **Revision:** `75078c9cc813acc3e097cde5614e37455c775ca4` · **Snapshot date:** 2026-12-03
- **Licence (publisher-reported):** Ruby
- **Download status:** **DOWNLOADED** · **Verification:** **VERIFIED**
- **Files / bytes downloaded:** 11960 / 78579105
- **Scope:** source tree at pinned commit (shallow clone, depth=1)

## What is in this folder
This folder is the Tier-1 (GitHub) record for the source: this card and `manifest.json`.
The raw data lives in the Tier-2 local store at `<store_root>/datasets/01-programming/languages/ruby/ruby/raw/`
(`raw/`, `normalized/`, `metadata/`, `reports/`, `checksums.sha256`), produced by
`pure-data download --source ruby` and checked by `pure-data verify --source ruby`.

## Verification evidence
- git checkout HEAD == 75078c9cc813acc3e097cde5614e37455c775ca4; 11960 tracked files; 11960 files on disk (78579105 bytes)
- 2026-12-03T09:28:44+00:00 integrity: git HEAD=75078c9cc813acc3e097cde5614e37455c775ca4 expected=75078c9cc813acc3e097cde5614e37455c775ca4; working tree clean vs commit tree
- 2026-12-03T09:28:46+00:00 secret scan: 8 pattern hits (see reports/secret_scan.json in store)
- 2026-12-03T10:06:43+00:00 normalized file index: 11960 files, 31 non-UTF-8 text files
- 2026-12-03T15:22:44+00:00 licence Ruby identified from local file COPYING at revision 75078c9cc813acc3e097cde5614e37455c775ca4 (publisher API unavailable)

## Known limitations
- GitHub metadata unavailable: https://api.github.com/repos/ruby/ruby: HTTP 403
- 8 secret-like strings found upstream (often test fixtures); records containing them are excluded from training exports.
