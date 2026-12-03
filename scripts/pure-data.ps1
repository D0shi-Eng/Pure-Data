<#
.SYNOPSIS
  Windows launcher for the Pure-Data CLI.
.EXAMPLE
  .\scripts\pure-data.ps1 doctor
  .\scripts\pure-data.ps1 download --category 09-cybersecurity
#>
param([Parameter(ValueFromRemainingArguments = $true)][string[]]$Args)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$venv = Join-Path $root '.venv'
if (-not (Test-Path $venv)) {
    python -m venv $venv
    & (Join-Path $venv 'Scripts\python.exe') -m pip install -e $root | Out-Null
}
& (Join-Path $venv 'Scripts\pure-data.exe') @Args
exit $LASTEXITCODE
