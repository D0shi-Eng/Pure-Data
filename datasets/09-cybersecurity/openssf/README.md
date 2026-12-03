# OpenSSF

- **Source ID:** `openssf`
- **Original URL:** https://openssf.org/
- **Kind:** website · **Role:** reference · **Provenance:** official-structured
- **Revision:** `fdf719cac71693512c76b5587d427b8d6a926638` · **Snapshot date:** 2026-12-03
- **Licence (publisher-reported):** unknown
- **Download status:** **DOWNLOADED** · **Verification:** **VERIFIED**
- **Files / bytes downloaded:** 0 / 0
- **Scope:** official documentation site; mirrored only where licence permits

## What is in this folder
This folder is the Tier-1 (GitHub) record for the source: this card and `manifest.json`.
The raw data lives in the Tier-2 local store at `<store_root>/datasets/09-cybersecurity/openssf/raw/`
(`raw/`, `normalized/`, `metadata/`, `reports/`, `checksums.sha256`), produced by
`pure-data download --source openssf` and checked by `pure-data verify --source openssf`.

## Verification evidence
- Content held by git source openssf-best-practices at revision fdf719cac71693512c76b5587d427b8d6a926638.
- 2026-12-03T09:53:35+00:00 integrity: git HEAD=fdf719cac71693512c76b5587d427b8d6a926638 expected=fdf719cac71693512c76b5587d427b8d6a926638; working tree clean vs commit tree
- 2026-12-03T09:53:36+00:00 secret scan: 0 pattern hits (see reports/secret_scan.json in store)
- 2026-12-03T10:08:44+00:00 normalized file index: 766 files, 0 non-UTF-8 text files

## Known limitations
- site unreachable: HTTPSConnectionPool(host='openssf.org', port=443): Max retries exceeded with url: / (Caused by ProxyError('Unable to connect to proxy', OSError('Tunnel connection failed: 403 Forbidden (agent proxy: no rule or network setting allows this host)')))
- Not crawled: content is acquired from its official source repository ossf/wg-best-practices-os-developers (see the git source with that locator) to avoid duplicates.
- site blocked by this environment's egress network policy (not a publisher outage): HTTPSConnectionPool(host='openssf.org', port=443): Max retries exceeded with url: / (Caused by ProxyError('Unable to connect to proxy', OSError('Tunnel connection failed: 403 Forbidden (agent proxy: n
