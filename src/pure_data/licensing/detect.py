"""Identify a repository licence from its own LICENSE/COPYING file (local evidence, no network).

Used when the publisher API is unreachable. Matching is on distinctive phrases of each licence
text; anything not matched is reported as NOASSERTION rather than guessed."""
from __future__ import annotations

import re
from pathlib import Path

# Order matters: more specific texts first.
_RULES: list[tuple[str, tuple[str, ...]]] = [
    ("AGPL-3.0", ("gnu affero general public license", "version 3")),
    ("LGPL-3.0", ("gnu lesser general public license", "version 3")),
    ("LGPL-2.1", ("gnu lesser general public license", "version 2.1")),
    ("GPL-3.0", ("gnu general public license", "version 3, 29 june 2007")),
    ("GPL-2.0", ("gnu general public license", "version 2, june 1991")),
    ("Apache-2.0", ("apache license", "version 2.0")),
    ("CC-BY-3.0", ("creative commons legal code", "attribution 3.0 unported")),
    ("PostgreSQL", ("postgresql global development group", "permission to use, copy, modify, and distribute this software")),
    ("Ruby", ("ruby is copyrighted free software", "2-clause bsdl")),
    ("blessing", ("sqlite is public domain",)),
    ("MPL-2.0", ("mozilla public license", "version 2.0")),
    ("EPL-2.0", ("eclipse public license", "v 2.0")),
    ("PSF-2.0", ("python software foundation license",)),
    ("CC-BY-SA-4.0", ("attribution-sharealike 4.0 international",)),
    ("CC-BY-4.0", ("attribution 4.0 international",)),
    ("CC0-1.0", ("cc0 1.0 universal",)),
    ("CC0-1.0", ("creativecommons.org/publicdomain/zero/1.0",)),
    ("Unlicense", ("this is free and unencumbered software released into the public domain",)),
    ("BSL-1.0", ("boost software license - version 1.0",)),
    ("ISC", ("permission to use, copy, modify, and/or distribute this software for any purpose",)),
    ("BSD-3-Clause", ("redistribution and use in source and binary forms", "neither the name")),
    ("BSD-2-Clause", ("redistribution and use in source and binary forms",)),
    ("MIT", ("permission is hereby granted, free of charge",)),
    ("Zlib", ("this software is provided 'as-is', without any express or implied",)),
]
_NAMES = re.compile(r"^(licen[cs]e|copying|copyright)([.-].*)?$", re.I)
_WS = re.compile(r"\s+")


def licence_files(root: Path) -> list[Path]:
    return sorted(p for p in root.iterdir() if p.is_file() and _NAMES.match(p.name)) if root.is_dir() else []


_SPDX = re.compile(r"SPDX-License-Identifier:\s*([A-Za-z0-9.+-]+(?: WITH [A-Za-z0-9.+-]+)?)")


def identify_text(text: str) -> str | None:
    m = _SPDX.search(text[:2000])
    if m:
        return m.group(1)
    t = _WS.sub(" ", text.lower())
    for spdx, phrases in _RULES:
        if all(p in t for p in phrases):
            return spdx
    return None


def identify(root: Path) -> tuple[str, str | None]:
    """Return (spdx-or-NOASSERTION, relative evidence file)."""
    for f in licence_files(root):
        spdx = identify_text(f.read_text(encoding="utf-8", errors="replace")[:200_000])
        if spdx:
            return spdx, f.name
    files = licence_files(root)
    return "NOASSERTION", files[0].name if files else None
