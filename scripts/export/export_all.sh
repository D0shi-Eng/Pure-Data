#!/usr/bin/env bash
# Thin wrapper; see `pure-data --help`.
set -euo pipefail
exec pure-data export --format all "$@"
