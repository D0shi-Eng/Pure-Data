# RFC Editor (all RFCs)

- **Source ID:** `rfc-editor`
- **Original URL:** https://www.rfc-editor.org/
- **Kind:** bulk-archive · **Role:** training · **Provenance:** human-authored
- **Revision:** `rfc-index.xml sha256=7a7bd809a4159c35 (9877 entries)` · **Snapshot date:** 2026-12-03
- **Licence (publisher-reported):** IETF Trust Legal Provisions
- **Download status:** **DOWNLOADED** · **Verification:** **VERIFIED**
- **Files / bytes downloaded:** 9871 / 554864632
- **Scope:** rfc-index.xml + every published RFC .txt

## What is in this folder
This folder is the Tier-1 (GitHub) record for the source: this card and `manifest.json`.
The raw data lives in the Tier-2 local store at `<store_root>/datasets/15-scientific-knowledge/rfc-editor/raw/`
(`raw/`, `normalized/`, `metadata/`, `reports/`, `checksums.sha256`), produced by
`pure-data download --source rfc-editor` and checked by `pure-data verify --source rfc-editor`.

## Verification evidence
- 9871 files / 554864632 bytes fetched on 2026-12-03T09:26:42+00:00; expected 9871 files / None bytes
- 2026-12-03T09:51:39+00:00 integrity: 9871 files hashed; 0 partial (.part) files present
- 2026-12-03T09:52:10+00:00 secret scan: 96 pattern hits (see reports/secret_scan.json in store)

## Known limitations
- Scope: all 9870 RFCs listed with a TEXT format in rfc-index.xml.
- 96 secret-like strings found upstream (often test fixtures); records containing them are excluded from training exports.
