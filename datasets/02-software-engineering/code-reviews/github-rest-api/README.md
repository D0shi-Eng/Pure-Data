# GitHub REST API

- **Source ID:** `github-rest-api`
- **Original URL:** https://docs.github.com/en/rest
- **Kind:** public-api · **Role:** training · **Provenance:** human-authored
- **Revision:** `api-snapshot:fastapi/fastapi@2026-12-03T08:55:31+00:00` · **Snapshot date:** 2026-12-03
- **Licence (publisher-reported):** unknown
- **Download status:** **PARTIAL** · **Verification:** **PARTIAL**
- **Files / bytes downloaded:** 3 / 0
- **Scope:** pinned query window (issues/PRs/reviews of selected repos)

## What is in this folder
This folder is the Tier-1 (GitHub) record for the source: this card and `manifest.json`.
The raw data lives in the Tier-2 local store at `<store_root>/datasets/02-software-engineering/code-reviews/github-rest-api/raw/`
(`raw/`, `normalized/`, `metadata/`, `reports/`, `checksums.sha256`), produced by
`pure-data download --source github-rest-api` and checked by `pure-data verify --source github-rest-api`.

## Verification evidence
- 3 files / 0 bytes fetched on 2026-12-03T08:55:31+00:00; expected None files / None bytes
- 2026-12-03T09:52:10+00:00 integrity: 3 files hashed; 0 partial (.part) files present
- 2026-12-03T09:52:10+00:00 secret scan: 0 pattern hits (see reports/secret_scan.json in store)

## Known limitations
- Live service; rate limited.
- Pinned query window: newest 300 closed issues, 300 closed PRs and 300 review comments of fastapi/fastapi. The GitHub API is a live service, not a finite dataset.
- 3 errors; first: https://api.github.com/repos/fastapi/fastapi/issues?state=closed&per_page=100&page=1: HTTP 403
