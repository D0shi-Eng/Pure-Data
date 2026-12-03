"""Lightweight secret / sensitive-data scanner (regex based, no network)."""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

PATTERNS: dict[str, re.Pattern] = {
    "aws_access_key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "github_token": re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b"),
    "github_fine_grained": re.compile(r"\bgithub_pat_[A-Za-z0-9_]{60,}\b"),
    "hf_token": re.compile(r"\bhf_[A-Za-z0-9]{34,}\b"),
    "openai_key": re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{32,}\b"),
    "slack_token": re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"),
    "google_api_key": re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b"),
    "private_key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----"),
}
TEXT_EXT = {".py", ".md", ".txt", ".json", ".jsonl", ".yaml", ".yml", ".toml", ".js", ".ts",
            ".rs", ".go", ".java", ".c", ".h", ".cpp", ".sh", ".ps1", ".env", ".cfg", ".ini", ".xml", ".csv"}
MAX_SCAN = 5 * 1024 * 1024


@dataclass(frozen=True)
class Finding:
    path: str
    line: int
    kind: str


def scan_text(text: str, path: str = "<memory>") -> list[Finding]:
    out = []
    for no, line in enumerate(text.splitlines(), 1):
        for kind, pat in PATTERNS.items():
            if pat.search(line):
                out.append(Finding(path, no, kind))
    return out


def scan_tree(root: Path, exclude_dirs: set[str] | None = None) -> list[Finding]:
    exclude_dirs = exclude_dirs or {".git", "node_modules", "__pycache__"}
    findings: list[Finding] = []
    for p in root.rglob("*"):
        if not p.is_file() or p.is_symlink() or set(p.relative_to(root).parts) & exclude_dirs:
            continue
        if p.suffix.lower() not in TEXT_EXT or p.stat().st_size > MAX_SCAN:
            continue
        try:
            findings += scan_text(p.read_text(errors="ignore"), str(p.relative_to(root)))
        except OSError:
            continue
    return findings
