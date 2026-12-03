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


# Every pattern begins with a fixed literal. A C-speed substring test decides whether the regex has to
# run at all; measured on 81 MB of trajectory JSON this replaced 8 regex passes per line (9.3 s).
_LITERALS = {"aws_access_key": "AKIA", "github_token": "_", "github_fine_grained": "github_pat_", "hf_token": "hf_",
             "openai_key": "sk-", "slack_token": "xox", "google_api_key": "AIza", "private_key": "-----BEGIN"}
_GH_PREFIXES = ("ghp_", "gho_", "ghu_", "ghs_", "ghr_")


def scan_text(text: str, path: str = "<memory>") -> list[Finding]:
    out = []
    for kind, pat in PATTERNS.items():
        lit = _LITERALS[kind]
        if kind == "github_token":
            if not any(p in text for p in _GH_PREFIXES):
                continue
        elif lit not in text:
            continue
        for mt in pat.finditer(text):
            out.append(Finding(path, text.count("\n", 0, mt.start()) + 1, kind))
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
