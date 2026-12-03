# Apache Kafka

- **Source ID:** `kafka`
- **Original URL:** https://github.com/apache/kafka
- **Kind:** git-repository · **Role:** training · **Provenance:** human-authored
- **Revision:** `40b07ebc9123ebf937761ab8ff5b4dec1716e6f6` · **Snapshot date:** 2026-12-03
- **Licence (publisher-reported):** Apache-2.0
- **Download status:** **DOWNLOADED** · **Verification:** **VERIFIED**
- **Files / bytes downloaded:** 7690 / 90447373
- **Scope:** source tree at pinned commit (shallow clone, depth=1)

## What is in this folder
This folder is the Tier-1 (GitHub) record for the source: this card and `manifest.json`.
The raw data lives in the Tier-2 local store at `<store_root>/datasets/05-complex-systems/kafka/raw/`
(`raw/`, `normalized/`, `metadata/`, `reports/`, `checksums.sha256`), produced by
`pure-data download --source kafka` and checked by `pure-data verify --source kafka`.

## Verification evidence
- git checkout HEAD == 40b07ebc9123ebf937761ab8ff5b4dec1716e6f6; 7690 tracked files; 7690 files on disk (90447373 bytes)
- 2026-12-03T09:34:43+00:00 integrity: git HEAD=40b07ebc9123ebf937761ab8ff5b4dec1716e6f6 expected=40b07ebc9123ebf937761ab8ff5b4dec1716e6f6; working tree clean vs commit tree
- 2026-12-03T09:34:48+00:00 secret scan: 4 pattern hits (see reports/secret_scan.json in store)
- 2026-12-03T10:08:20+00:00 normalized file index: 7690 files, 0 non-UTF-8 text files
- 2026-12-03T15:22:44+00:00 licence Apache-2.0 identified from local file LICENSE at revision 40b07ebc9123ebf937761ab8ff5b4dec1716e6f6 (publisher API unavailable)

## Known limitations
- GitHub metadata unavailable: https://api.github.com/repos/apache/kafka: HTTP 403
- 4 secret-like strings found upstream (often test fixtures); records containing them are excluded from training exports.
