"""Programming-language detection by extension / filename, and topic classification of docs."""
from __future__ import annotations

from pathlib import PurePosixPath

EXT = {
    ".py": "Python", ".pyi": "Python", ".rs": "Rust", ".js": "JavaScript", ".mjs": "JavaScript", ".cjs": "JavaScript",
    ".ts": "TypeScript", ".tsx": "TypeScript", ".jsx": "JavaScript", ".go": "Go", ".c": "C", ".h": "C",
    ".cc": "C++", ".cpp": "C++", ".cxx": "C++", ".hpp": "C++", ".hh": "C++", ".cs": "C#", ".java": "Java",
    ".kt": "Kotlin", ".kts": "Kotlin", ".swift": "Swift", ".php": "PHP", ".rb": "Ruby", ".lua": "Lua",
    ".dart": "Dart", ".zig": "Zig", ".ps1": "PowerShell", ".psm1": "PowerShell", ".sh": "Shell", ".bash": "Shell",
    ".wat": "WebAssembly", ".wast": "WebAssembly", ".lean": "Lean", ".v": "Coq/Rocq", ".thy": "Isabelle",
    ".mm": "Metamath", ".sql": "SQL", ".scala": "Scala", ".m": "Objective-C", ".r": "R", ".jl": "Julia",
    ".cu": "CUDA", ".cuh": "CUDA", ".proto": "Protocol Buffers", ".md": "Markdown", ".rst": "reStructuredText",
    ".adoc": "AsciiDoc", ".tex": "TeX", ".xml": "XML", ".json": "JSON", ".yaml": "YAML", ".yml": "YAML",
    ".toml": "TOML", ".html": "HTML", ".css": "CSS", ".ml": "OCaml", ".hs": "Haskell", ".ex": "Elixir",
}
NAMES = {"Makefile": "Makefile", "Dockerfile": "Dockerfile", "CMakeLists.txt": "CMake", "BUILD": "Bazel"}
DOC_LANGS = {"Markdown", "reStructuredText", "AsciiDoc", "TeX", "HTML"}

# Ordered keyword → topic rules applied to the lower-cased path (first match wins).
TOPICS = [
    ("test", "testing"), ("spec", "language-specification"), ("bench", "performance"),
    ("perf", "performance"), ("security", "security"), ("crypto", "security"), ("auth", "security"),
    ("async", "asynchronous-programming"), ("concurren", "concurrency"), ("thread", "concurrency"),
    ("sync", "concurrency"), ("alloc", "memory-management"), ("memory", "memory-management"), ("gc", "memory-management"),
    ("error", "error-handling"), ("exception", "error-handling"), ("debug", "debugging"),
    ("build", "build-systems"), ("cmake", "build-systems"), ("example", "real-code-examples"),
    ("tutorial", "documentation"), ("doc", "documentation"), ("lib", "standard-libraries"), ("std", "standard-libraries"),
    ("algorithm", "algorithms"), ("sort", "algorithms"), ("collections", "data-structures"),
    ("grammar", "syntax"), ("syntax", "syntax"), ("parser", "syntax"), ("style", "best-practices"),
    ("guide", "best-practices"),
]


def detect_language(path: str) -> str | None:
    p = PurePosixPath(path)
    return NAMES.get(p.name) or EXT.get(p.suffix.lower())


def classify_topic(path: str) -> str:
    low = path.lower()
    for key, topic in TOPICS:
        if key in low:
            return topic
    lang = detect_language(path)
    return "documentation" if lang in DOC_LANGS else "source-code"
