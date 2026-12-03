# Security Policy

## Reporting
Report vulnerabilities privately through GitHub Security Advisories on this repository ("Report a vulnerability"). Do not open public issues for secrets found in mirrored data.

## Data handling guarantees
- Every acquired source is scanned for credentials (AWS keys, GitHub/Slack/OpenAI/HF tokens, private keys, generic high-entropy assignments). Findings are written to the source's local `reports/secret_scan.json` with **redacted** previews; exporters drop records that contain a finding.
- Archives are extracted with path-traversal, absolute-path, link/device and expansion-ratio (zip-bomb) checks.
- Third-party code in mirrored repositories is **never executed** by this tool: repositories are fetched with `GIT_LFS_SKIP_SMUDGE=1`, no hooks, no builds.
- No credentials are stored in this repository. Tokens are read only from environment variables (`HF_TOKEN`, `GITHUB_TOKEN`).
