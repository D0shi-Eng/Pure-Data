"""Canonical list of every data source required by the Pure-Data brief.

This module is the single place where sources are declared. `DATA_SOURCES.json`
is generated from it (``pure-data sources build``) and then enriched with real,
observed facts (revisions, sizes, licenses reported by the publisher API).

Nothing here states a size, a revision or a license as fact: those fields are
filled only by the acquisition layer from what the source itself reports.
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict

# Source kinds understood by the acquisition layer.
HF = "huggingface-dataset"
GIT = "git-repository"
HTTP = "http-file"
WEB = "website"          # documentation site; mirrored via its official git source when one exists
API = "public-api"       # continuously growing service; only a pinned window can be captured
ARCHIVE = "bulk-archive"  # very large dump with an official bulk mechanism


@dataclass(frozen=True)
class Source:
    source_id: str
    source_name: str
    source_url: str
    kind: str
    category: str
    destination: str
    role: str = "training"            # training | evaluation | reference
    locator: str | None = None        # owner/repo for git & HF, direct URL for HTTP
    subcategory: str | None = None
    provenance_type: str = "human-authored"
    scope: str = "full"               # what "complete" means for this source
    notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


def _gh(sid, name, url, cat, dest, sub=None, role="training", prov="human-authored", notes=None):
    locator = url.removeprefix("https://github.com/").split("/tree/")[0].rstrip("/")
    return Source(sid, name, url, GIT, cat, dest, role, locator, sub, prov,
                  "source tree at pinned commit (shallow clone, depth=1)", notes or [])


def _hf(sid, name, url, cat, dest, sub=None, role="training", prov="human-authored", notes=None):
    locator = url.removeprefix("https://huggingface.co/datasets/").rstrip("/")
    return Source(sid, name, url, HF, cat, dest, role, locator, sub, prov,
                  "all files of the dataset repository at pinned revision", notes or [])


def _web(sid, name, url, cat, dest, sub=None, role="reference", notes=None, locator=None, kind=WEB):
    return Source(sid, name, url, kind, cat, dest, role, locator, sub, "official-structured",
                  "official documentation site; mirrored only where licence permits", notes or [])


C01 = "01-real-source-code"
C02 = "02-software-engineering"
C03 = "03-language-documentation"
C04 = "04-clean-code-architecture"
C05 = "05-agent-training-datasets"
C06 = "06-agent-frameworks"
C07 = "07-mcp-tool-calling"
C08 = "08-complex-systems"
C09 = "09-cybersecurity"
C10 = "10-mathematics-logic"
C11 = "11-ai-ml-engineering"
C12 = "12-scientific-general-knowledge"
C13 = "13-evaluation-benchmarks"

CODE = "datasets/01-programming/code-corpora"
LANG = "datasets/01-programming/languages"
SE = "datasets/02-software-engineering"
AGT = "datasets/06-ai-agents/trajectories"
FW = "datasets/06-ai-agents/frameworks"

_STACK_NOTE = ("Gated dataset: requires accepting BigCode terms on Hugging Face and an "
               "authenticated token. v2 rows hold Software Heritage blob IDs, not file contents.")

SOURCES: list[Source] = [
    # ---------------- CATEGORY 01 -----------------
    _hf("the-stack-v2", "The Stack v2", "https://huggingface.co/datasets/bigcode/the-stack-v2", C01, CODE, "ids-only", notes=[_STACK_NOTE]),
    _hf("the-stack-v2-dedup", "The Stack v2 Dedup", "https://huggingface.co/datasets/bigcode/the-stack-v2-dedup", C01, CODE, "ids-only", notes=[_STACK_NOTE]),
    _hf("the-stack-v2-smol", "The Stack v2 Smol (train-smol-ids)", "https://huggingface.co/datasets/bigcode/the-stack-v2-train-smol-ids", C01, CODE, "ids-only", notes=[_STACK_NOTE]),
    _hf("the-stack-v2-full", "The Stack v2 Full (train-full-ids)", "https://huggingface.co/datasets/bigcode/the-stack-v2-train-full-ids", C01, CODE, "ids-only", notes=[_STACK_NOTE]),
    _hf("the-stack-dedup-v1", "The Stack Dedup v1", "https://huggingface.co/datasets/bigcode/the-stack-dedup", C01, CODE, "full-content",
        notes=["Gated dataset; contains file contents (unlike v2)."]),

    # ---------------- CATEGORY 02 -----------------
    _hf("commitpack", "CommitPack", "https://huggingface.co/datasets/bigcode/commitpack", C02, f"{SE}/commits"),
    _hf("commitpackft", "CommitPackFT", "https://huggingface.co/datasets/bigcode/commitpackft", C02, f"{SE}/commits"),
    _gh("codesearchnet", "CodeSearchNet", "https://github.com/github/CodeSearchNet", C02, SE, "code-docstring",
        notes=["The GitHub repo holds tooling; the corpus zips were hosted on S3 (s3.amazonaws.com/code-search-net) which GitHub archived."]),
    _hf("swe-gym", "SWE-Gym", "https://huggingface.co/datasets/SWE-Gym/SWE-Gym", C02, f"{SE}/bug-reports", "real-issues"),
    Source("software-heritage", "Software Heritage Archive", "https://archive.softwareheritage.org/", API, C02, SE, "training",
           "https://archive.softwareheritage.org/api/1/", "archive", "human-authored",
           "continuously growing archive; only pinned objects can be captured", ["Used to resolve The Stack v2 blob IDs; rate-limited anonymous API."]),
    Source("gh-archive", "GH Archive", "https://www.gharchive.org/", ARCHIVE, C02, f"{SE}/commits", "training",
           "https://data.gharchive.org/{date}-{hour}.json.gz", "event-stream", "human-authored",
           "pinned hourly window (see manifest snapshot_date)", ["Archive grows hourly since 2011; total several TB."]),
    Source("github-rest-api", "GitHub REST API", "https://docs.github.com/en/rest", API, C02, f"{SE}/code-reviews", "training",
           "https://api.github.com", "api", "human-authored",
           "pinned query window (issues/PRs/reviews of selected repos)", ["Live service; rate limited."]),
    Source("stackexchange-dumps", "Stack Exchange Data Dumps", "https://archive.org/details/stackexchange", ARCHIVE, C02, SE, "training",
           "stackexchange", "q-and-a", "human-authored",
           "all 7z files of the pinned archive.org item", ["CC BY-SA; requires attribution."]),

    # ---------------- CATEGORY 03 -----------------
    _web("python-docs", "Python documentation", "https://docs.python.org/3/", C03, f"{LANG}/python", notes=["Mirrored via cpython/Doc."], locator="python/cpython"),
    _gh("cpython", "CPython (incl. Doc/)", "https://github.com/python/cpython", C03, f"{LANG}/python"),
    _web("rust-docs", "Rust documentation", "https://doc.rust-lang.org/", C03, f"{LANG}/rust", locator="rust-lang/rust"),
    _gh("rust", "Rust compiler & std", "https://github.com/rust-lang/rust", C03, f"{LANG}/rust"),
    _web("rust-book-site", "The Rust Book (site)", "https://doc.rust-lang.org/book/", C03, f"{LANG}/rust", locator="rust-lang/book"),
    _gh("rust-book", "The Rust Book", "https://github.com/rust-lang/book", C03, f"{LANG}/rust"),
    _web("rust-reference-site", "Rust Reference (site)", "https://doc.rust-lang.org/reference/", C03, f"{LANG}/rust", locator="rust-lang/reference"),
    _gh("rust-reference", "Rust Reference", "https://github.com/rust-lang/reference", C03, f"{LANG}/rust"),
    _web("mdn-js", "MDN JavaScript", "https://developer.mozilla.org/en-US/docs/Web/JavaScript", C03, f"{LANG}/javascript", locator="mdn/content"),
    _gh("mdn-content", "MDN content", "https://github.com/mdn/content", C03, f"{LANG}/javascript"),
    _web("typescript-docs", "TypeScript docs", "https://www.typescriptlang.org/docs/", C03, f"{LANG}/typescript", locator="microsoft/TypeScript-Website"),
    _gh("typescript-website", "TypeScript-Website", "https://github.com/microsoft/TypeScript-Website", C03, f"{LANG}/typescript"),
    _web("go-docs", "Go documentation", "https://go.dev/doc/", C03, f"{LANG}/go", locator="golang/go"),
    _gh("golang", "Go", "https://github.com/golang/go", C03, f"{LANG}/go"),
    _web("cppreference", "cppreference", "https://en.cppreference.com/", C03, f"{LANG}/cpp", notes=["CC BY-SA 3.0 / GFDL; offline archive published by the site."]),
    _web("wg21-papers", "WG21 papers", "https://www.open-std.org/jtc1/sc22/wg21/docs/papers/", C03, f"{LANG}/cpp", notes=["Each paper carries its own copyright; ISO terms apply."]),
    _web("csharp-docs", "C# docs", "https://learn.microsoft.com/en-us/dotnet/csharp/", C03, f"{LANG}/csharp", locator="dotnet/docs"),
    _gh("dotnet-docs", "dotnet/docs", "https://github.com/dotnet/docs", C03, f"{LANG}/csharp"),
    _web("java-docs", "Java documentation", "https://docs.oracle.com/en/java/", C03, f"{LANG}/java", notes=["Oracle copyright; not redistributable. OpenJDK sources used instead."]),
    _gh("openjdk", "OpenJDK", "https://github.com/openjdk/jdk", C03, f"{LANG}/java"),
    _web("kotlin-docs", "Kotlin docs", "https://kotlinlang.org/docs/home.html", C03, f"{LANG}/kotlin", locator="JetBrains/kotlin-web-site"),
    _gh("kotlin", "Kotlin", "https://github.com/JetBrains/kotlin", C03, f"{LANG}/kotlin"),
    _web("swift-docs", "Swift documentation", "https://www.swift.org/documentation/", C03, f"{LANG}/swift"),
    _gh("swift", "Swift", "https://github.com/swiftlang/swift", C03, f"{LANG}/swift"),
    _web("php-docs", "PHP manual", "https://www.php.net/docs.php", C03, f"{LANG}/php", locator="php/doc-en"),
    _gh("php-doc-en", "PHP doc-en", "https://github.com/php/doc-en", C03, f"{LANG}/php"),
    _web("ruby-docs", "Ruby documentation", "https://www.ruby-lang.org/en/documentation/", C03, f"{LANG}/ruby", locator="ruby/ruby"),
    _gh("ruby", "Ruby", "https://github.com/ruby/ruby", C03, f"{LANG}/ruby"),
    _web("lua-docs", "Lua documentation", "https://www.lua.org/docs.html", C03, f"{LANG}/lua", locator="lua/lua",
         notes=["www.lua.org is blocked by the session egress policy; the reference manual source (manual/manual.of) "
                "is taken from the Lua team's official repository mirror github.com/lua/lua."]),
    _gh("lua", "Lua", "https://github.com/lua/lua", C03, f"{LANG}/lua"),
    _web("dart-docs", "Dart guides", "https://dart.dev/guides", C03, f"{LANG}/dart", locator="dart-lang/site-www"),
    _gh("dart-sdk", "Dart SDK", "https://github.com/dart-lang/sdk", C03, f"{LANG}/dart"),
    _web("zig-docs", "Zig documentation", "https://ziglang.org/documentation/", C03, f"{LANG}/zig", locator="ziglang/zig"),
    _gh("zig", "Zig", "https://github.com/ziglang/zig", C03, f"{LANG}/zig"),
    _web("powershell-docs", "PowerShell docs", "https://learn.microsoft.com/en-us/powershell/", C03, f"{LANG}/powershell", locator="MicrosoftDocs/PowerShell-Docs"),
    _gh("powershell", "PowerShell", "https://github.com/PowerShell/PowerShell", C03, f"{LANG}/powershell"),
    _web("bash-manual", "Bash manual", "https://www.gnu.org/software/bash/manual/", C03, f"{LANG}/bash"),
    Source("bash-source", "Bash source (GNU release)", "https://www.gnu.org/software/bash/", ARCHIVE, C03, f"{LANG}/bash", "training",
           "https://ftp.gnu.org/gnu/bash/", None, "human-authored", "latest official release tarball, GPG-verified",
           ["Savannah git (git.savannah.gnu.org) refused by this environment's proxy; the GNU FTP release is the "
            "official alternative channel."]),
    _web("wasm-spec-site", "WebAssembly spec (site)", "https://webassembly.github.io/spec/", C03, f"{LANG}/webassembly", locator="WebAssembly/spec"),
    _gh("wasm-spec", "WebAssembly spec", "https://github.com/WebAssembly/spec", C03, f"{LANG}/webassembly"),

    # ---------------- CATEGORY 04 -----------------
    _gh("google-eng-practices", "Google Engineering Practices", "https://github.com/google/eng-practices", C04, "datasets/03-clean-code"),
    _gh("google-styleguide", "Google Style Guides", "https://github.com/google/styleguide", C04, "datasets/03-clean-code"),
    _gh("azure-architecture-center", "Microsoft Architecture Center", "https://github.com/MicrosoftDocs/architecture-center", C04, "datasets/04-clean-architecture",
        notes=["Official source repo of learn.microsoft.com/azure/architecture.",
               "Channels tried 2026-12-03: git clone (GitHub: repo outside this session's GitHub scope), "
               "codeload.github.com tarball (HTTP 403 from proxy), learn.microsoft.com (egress proxy refused). "
               "Crawling the rendered site is not done by policy; blocked until the repo is granted to the session."]),
    _web("aws-architecture-center", "AWS Architecture Center", "https://aws.amazon.com/architecture/", C04, "datasets/04-clean-architecture", notes=["AWS site terms: no bulk redistribution licence."]),
    _web("aws-builders-library", "AWS Builders' Library", "https://aws.amazon.com/builders-library/", C04, "datasets/05-complex-systems", notes=["AWS site terms: no bulk redistribution licence."]),
    _web("google-sre-books", "Google SRE Books", "https://sre.google/books/", C04, "datasets/05-complex-systems", notes=["Free to read online; publisher (O'Reilly) copyright, CC BY-NC-ND for some editions."]),
    _web("sei-cmu", "Software Engineering Institute", "https://www.sei.cmu.edu/", C04, "datasets/04-clean-architecture", notes=["Per-document terms."]),
    _web("martin-fowler", "martinfowler.com", "https://martinfowler.com/", C04, "datasets/04-clean-architecture", notes=["All rights reserved by author."]),
    _gh("adr-github", "Architecture Decision Records", "https://github.com/adr/adr.github.io", C04, "datasets/04-clean-architecture"),
    _web("c4-model", "C4 model", "https://c4model.com/", C04, "datasets/04-clean-architecture", notes=["CC BY 4.0 per site footer (verify)."]),
    _gh("twelve-factor", "The Twelve-Factor App", "https://github.com/heroku/12factor", C04, "datasets/04-clean-architecture", notes=["Official source of 12factor.net."]),
    _gh("opentelemetry-docs", "OpenTelemetry docs", "https://github.com/open-telemetry/opentelemetry.io", C04, "datasets/05-complex-systems"),
    _gh("reactive-manifesto", "Reactive Manifesto", "https://github.com/reactivemanifesto/reactivemanifesto", C04, "datasets/05-complex-systems"),

    # ---------------- CATEGORY 05 -----------------
    _hf("swe-gym-raw", "SWE-Gym Raw", "https://huggingface.co/datasets/SWE-Gym/SWE-Gym-Raw", C05, AGT, "real-issues"),
    _hf("swe-gym-openhands-sft", "SWE-Gym OpenHands SFT Trajectories", "https://huggingface.co/datasets/SWE-Gym/OpenHands-SFT-Trajectories", C05, AGT, "ai-trajectories", prov="machine-generated"),
    _hf("swe-gym-sampled", "SWE-Gym OpenHands Sampled Trajectories", "https://huggingface.co/datasets/SWE-Gym/OpenHands-Sampled-Trajectories", C05, AGT, "ai-trajectories", prov="machine-generated"),
    _hf("swe-gym-verifier", "SWE-Gym OpenHands Verifier Trajectories", "https://huggingface.co/datasets/SWE-Gym/OpenHands-Verifier-Trajectories", C05, AGT, "verification", prov="machine-generated"),
    _hf("nvidia-swe-hero", "NVIDIA SWE-Hero OpenHands trajectories", "https://huggingface.co/datasets/nvidia/SWE-Hero-openhands-trajectories", C05, AGT, "ai-trajectories", prov="machine-generated"),
    _hf("nvidia-open-swe-traces", "NVIDIA Open-SWE-Traces", "https://huggingface.co/datasets/nvidia/Open-SWE-Traces", C05, AGT, "ai-trajectories", prov="machine-generated"),
    _hf("nebius-swe-rebench-traj", "Nebius SWE-rebench OpenHands trajectories", "https://huggingface.co/datasets/nebius/SWE-rebench-openhands-trajectories", C05, AGT, "ai-trajectories", prov="machine-generated"),
    _hf("gair-openswe", "GAIR OpenSWE", "https://huggingface.co/datasets/GAIR/OpenSWE", C05, AGT, "ai-trajectories", prov="mixed"),

    # ---------------- CATEGORY 06 -----------------
    *[_gh(sid, name, url, C06, FW) for sid, name, url in [
        ("openhands", "OpenHands", "https://github.com/All-Hands-AI/OpenHands"),
        ("swe-agent", "SWE-agent", "https://github.com/SWE-agent/SWE-agent"),
        ("openai-agents-python", "OpenAI Agents SDK", "https://github.com/openai/openai-agents-python"),
        ("autogen", "Microsoft AutoGen", "https://github.com/microsoft/autogen"),
        ("semantic-kernel", "Microsoft Semantic Kernel", "https://github.com/microsoft/semantic-kernel"),
        ("langgraph", "LangGraph", "https://github.com/langchain-ai/langgraph"),
        ("crewai", "CrewAI", "https://github.com/crewAIInc/crewAI"),
        ("smolagents", "Hugging Face smolagents", "https://github.com/huggingface/smolagents"),
        ("letta", "Letta", "https://github.com/letta-ai/letta"),
        ("pydantic-ai", "Pydantic AI", "https://github.com/pydantic/pydantic-ai"),
    ]],

    # ---------------- CATEGORY 07 -----------------
    _web("mcp-spec-site", "MCP Specification (site)", "https://modelcontextprotocol.io/specification/", C07, "datasets/07-mcp", locator="modelcontextprotocol/modelcontextprotocol"),
    *[_gh(sid, name, url, C07, dest) for sid, name, url, dest in [
        ("mcp-spec", "MCP specification source", "https://github.com/modelcontextprotocol/modelcontextprotocol", "datasets/07-mcp"),
        ("mcp-python-sdk", "MCP Python SDK", "https://github.com/modelcontextprotocol/python-sdk", "datasets/07-mcp"),
        ("mcp-typescript-sdk", "MCP TypeScript SDK", "https://github.com/modelcontextprotocol/typescript-sdk", "datasets/07-mcp"),
        ("mcp-rust-sdk", "MCP Rust SDK", "https://github.com/modelcontextprotocol/rust-sdk", "datasets/07-mcp"),
        ("mcp-servers", "MCP reference servers", "https://github.com/modelcontextprotocol/servers", "datasets/07-mcp"),
        ("mcp-inspector", "MCP Inspector", "https://github.com/modelcontextprotocol/inspector", "datasets/07-mcp"),
        ("openapi-spec", "OpenAPI Specification", "https://github.com/OAI/OpenAPI-Specification", "datasets/08-tool-calling"),
        ("asyncapi-spec", "AsyncAPI Specification", "https://github.com/asyncapi/spec", "datasets/08-tool-calling"),
        ("protobuf", "Protocol Buffers", "https://github.com/protocolbuffers/protobuf", "datasets/08-tool-calling"),
    ]],
    Source("mcp-registry", "MCP Registry", "https://registry.modelcontextprotocol.io/", API, C07, "datasets/07-mcp", "training",
           "https://registry.modelcontextprotocol.io/v0/servers", "tool-discovery", "human-authored", "pinned API snapshot", []),
    _web("json-schema", "JSON Schema", "https://json-schema.org/", C07, "datasets/08-tool-calling", locator="json-schema-org/json-schema-spec"),
    _gh("json-schema-spec", "JSON Schema spec source", "https://github.com/json-schema-org/json-schema-spec", C07, "datasets/08-tool-calling"),
    _web("json-rpc", "JSON-RPC 2.0 specification", "https://www.jsonrpc.org/specification", C07, "datasets/08-tool-calling", kind=HTTP, locator="https://www.jsonrpc.org/specification"),
    _web("grpc-docs", "gRPC docs", "https://grpc.io/docs/", C07, "datasets/08-tool-calling", locator="grpc/grpc.io"),

    # ---------------- CATEGORY 08 -----------------
    *[_gh(sid, name, url, C08, dest) for sid, name, url, dest in [
        ("linux", "Linux kernel", "https://github.com/torvalds/linux", "datasets/14-infrastructure"),
        ("kubernetes", "Kubernetes", "https://github.com/kubernetes/kubernetes", "datasets/14-infrastructure"),
        ("moby", "Docker Moby", "https://github.com/moby/moby", "datasets/14-infrastructure"),
        ("postgres", "PostgreSQL", "https://github.com/postgres/postgres", "datasets/05-complex-systems"),
        ("sqlite", "SQLite", "https://github.com/sqlite/sqlite", "datasets/05-complex-systems"),
        ("valkey", "Valkey", "https://github.com/valkey-io/valkey", "datasets/05-complex-systems"),
        ("tokio", "Tokio", "https://github.com/tokio-rs/tokio", "datasets/05-complex-systems"),
        ("tauri", "Tauri", "https://github.com/tauri-apps/tauri", "datasets/05-complex-systems"),
        ("fastapi", "FastAPI", "https://github.com/fastapi/fastapi", "datasets/05-complex-systems"),
        ("nginx", "NGINX", "https://github.com/nginx/nginx", "datasets/14-infrastructure"),
        ("kafka", "Apache Kafka", "https://github.com/apache/kafka", "datasets/05-complex-systems"),
        ("etcd", "etcd", "https://github.com/etcd-io/etcd", "datasets/05-complex-systems"),
        ("prometheus", "Prometheus", "https://github.com/prometheus/prometheus", "datasets/14-infrastructure"),
        ("grafana", "Grafana", "https://github.com/grafana/grafana", "datasets/14-infrastructure"),
        ("llvm", "LLVM", "https://github.com/llvm/llvm-project", "datasets/05-complex-systems"),
        ("arrow", "Apache Arrow", "https://github.com/apache/arrow", "datasets/05-complex-systems"),
        ("duckdb", "DuckDB", "https://github.com/duckdb/duckdb", "datasets/05-complex-systems"),
        ("polars", "Polars", "https://github.com/pola-rs/polars", "datasets/05-complex-systems"),
    ]],

    # ---------------- CATEGORY 09 -----------------
    _web("owasp-cheatsheets-site", "OWASP Cheat Sheets (site)", "https://cheatsheetseries.owasp.org/", C09, "datasets/09-cybersecurity", locator="OWASP/CheatSheetSeries"),
    _gh("owasp-cheatsheets", "OWASP Cheat Sheet Series", "https://github.com/OWASP/CheatSheetSeries", C09, "datasets/09-cybersecurity"),
    _web("owasp-asvs-site", "OWASP ASVS (site)", "https://asvs.owasp.org/", C09, "datasets/09-cybersecurity", locator="OWASP/ASVS"),
    _gh("owasp-asvs", "OWASP ASVS", "https://github.com/OWASP/ASVS", C09, "datasets/09-cybersecurity"),
    _web("owasp-devguide-site", "OWASP Developer Guide (site)", "https://devguide.owasp.org/", C09, "datasets/09-cybersecurity", locator="OWASP/www-project-developer-guide"),
    _gh("owasp-devguide", "OWASP Developer Guide", "https://github.com/OWASP/www-project-developer-guide", C09, "datasets/09-cybersecurity"),
    Source("mitre-cwe", "MITRE CWE (XML)", "https://cwe.mitre.org/data/downloads.html", HTTP, C09, "datasets/09-cybersecurity", "training",
           "https://cwe.mitre.org/data/xml/cwec_latest.xml.zip", "vulnerability-classification", "official-structured", "latest full CWE XML", []),
    _web("nist-ssdf", "NIST SSDF (SP 800-218)", "https://csrc.nist.gov/projects/ssdf", C09, "datasets/09-cybersecurity", notes=["US Gov work, public domain in the US."]),
    _web("cisa-secure-by-design", "CISA Secure by Design", "https://www.cisa.gov/securebydesign", C09, "datasets/09-cybersecurity"),
    _web("sei-cert", "SEI CERT Secure Coding", "https://wiki.sei.cmu.edu/confluence/display/seccode", C09, "datasets/09-cybersecurity", notes=["CMU copyright; read-only wiki."]),
    _web("openssf", "OpenSSF", "https://openssf.org/", C09, "datasets/09-cybersecurity", locator="ossf/wg-best-practices-os-developers"),
    _gh("openssf-best-practices", "OpenSSF best practices WG (guides)", "https://github.com/ossf/wg-best-practices-os-developers", C09, "datasets/09-cybersecurity"),

    # ---------------- CATEGORY 10 -----------------
    *[_gh(sid, name, url, C10, dest, prov="machine-verified" if sid in {"mathlib4", "metamath-set-mm"} else "human-authored") for sid, name, url, dest in [
        ("mathlib4", "Lean Mathlib4", "https://github.com/leanprover-community/mathlib4", "datasets/10-mathematics"),
        ("metamath-set-mm", "Metamath set.mm", "https://github.com/metamath/set.mm", "datasets/10-mathematics"),
        ("lean4", "Lean 4", "https://github.com/leanprover/lean4", "datasets/11-logic-reasoning"),
        ("rocq", "Rocq Prover", "https://github.com/rocq-prover/rocq", "datasets/11-logic-reasoning"),
        ("sympy", "SymPy", "https://github.com/sympy/sympy", "datasets/10-mathematics"),
        ("z3", "Z3", "https://github.com/Z3Prover/z3", "datasets/11-logic-reasoning"),
    ]],
    Source("isabelle-afp", "Isabelle Archive of Formal Proofs", "https://www.isa-afp.org/", GIT, C10, "datasets/11-logic-reasoning", "training",
           "isabelle-prover/mirror-afp-devel", None, "machine-verified",
           "AFP development repository at pinned commit (official isabelle-prover mirror, shallow clone)",
           ["www.isa-afp.org is blocked by the session egress policy; the official isabelle-prover GitHub mirror of "
            "the AFP repository is used. Licences are per entry (BSD-3-Clause or LGPL-2.1, see each entry's ROOT/LICENSE)."]),
    _hf("proof-pile", "Proof Pile", "https://huggingface.co/datasets/hoskinson-center/proof-pile", C10, "datasets/10-mathematics"),
    _hf("numinamath-1.5", "NuminaMath 1.5", "https://huggingface.co/datasets/project-numina/NuminaMath-1.5", C10, "datasets/10-mathematics", prov="mixed"),
    _hf("numinamath-lean", "NuminaMath LEAN", "https://huggingface.co/datasets/AI-MO/NuminaMath-LEAN", C10, "datasets/10-mathematics", prov="mixed"),
    _web("mit-ocw", "MIT OpenCourseWare", "https://ocw.mit.edu/", C10, "datasets/10-mathematics", notes=["CC BY-NC-SA 4.0: non-commercial."]),
    _web("nist-dlmf", "NIST DLMF", "https://dlmf.nist.gov/", C10, "datasets/10-mathematics", notes=["NIST copyright notice restricts reproduction."]),

    # ---------------- CATEGORY 11 -----------------
    *[_gh(sid, name, url, C11, "datasets/13-ai-engineering") for sid, name, url in [
        ("pytorch", "PyTorch", "https://github.com/pytorch/pytorch"),
        ("transformers", "HF Transformers", "https://github.com/huggingface/transformers"),
        ("peft", "PEFT", "https://github.com/huggingface/peft"),
        ("trl", "TRL", "https://github.com/huggingface/trl"),
        ("accelerate", "Accelerate", "https://github.com/huggingface/accelerate"),
        ("unsloth", "Unsloth", "https://github.com/unslothai/unsloth"),
        ("deepspeed", "DeepSpeed", "https://github.com/microsoft/DeepSpeed"),
        ("llama-cpp", "llama.cpp", "https://github.com/ggml-org/llama.cpp"),
        ("vllm", "vLLM", "https://github.com/vllm-project/vllm"),
        ("sglang", "SGLang", "https://github.com/sgl-project/sglang"),
        ("triton", "Triton", "https://github.com/triton-lang/triton"),
        ("bitsandbytes", "bitsandbytes", "https://github.com/bitsandbytes-foundation/bitsandbytes"),
        ("cutlass", "NVIDIA CUTLASS", "https://github.com/NVIDIA/cutlass"),
        ("megatron-lm", "NVIDIA Megatron-LM", "https://github.com/NVIDIA/Megatron-LM"),
    ]],
    Source("onnxruntime", "ONNX Runtime", "https://github.com/microsoft/onnxruntime", ARCHIVE, C11, "datasets/13-ai-engineering",
           "training", "https://pypi.org/pypi/onnxruntime/json", None, "human-authored",
           "official PyPI release (wheel; sha256 from PyPI)",
           ["The session's anonymous git lane refuses github.com/microsoft/onnxruntime (git asks for credentials, "
            "2026-12-03) and api.github.com returns 403; PyPI is the official alternative distribution channel. "
            "A wheel holds the Python API sources plus compiled libraries, not the full C++ tree."]),
    _web("nvidia-cuda-docs", "NVIDIA CUDA docs", "https://docs.nvidia.com/cuda/", C11, "datasets/13-ai-engineering", notes=["NVIDIA copyright; not redistributable."]),
    _web("hf-learn", "Hugging Face Learn", "https://huggingface.co/learn", C11, "datasets/13-ai-engineering", locator="huggingface/course"),
    _gh("hf-course", "Hugging Face course (source of HF Learn)", "https://github.com/huggingface/course", C11, "datasets/13-ai-engineering"),
    _web("stanford-cs229", "Stanford CS229", "https://cs229.stanford.edu/", C11, "datasets/13-ai-engineering", notes=["Stanford copyright; no redistribution licence."]),

    # ---------------- CATEGORY 12 -----------------
    Source("wikidata-dumps", "Wikidata dumps", "https://www.wikidata.org/wiki/Wikidata:Database_download", ARCHIVE, C12, "datasets/16-general-knowledge", "training",
           "https://dumps.wikimedia.org/wikidatawiki/entities/", "knowledge-graph", "human-authored", "latest-all.json.bz2 (≈100+ GB)", ["CC0."]),
    Source("wikipedia-dumps", "Wikipedia dumps", "https://dumps.wikimedia.org/", ARCHIVE, C12, "datasets/16-general-knowledge", "training",
           "https://dumps.wikimedia.org/{wiki}/latest/{wiki}-latest-pages-articles.xml.bz2", "encyclopedia", "human-authored",
           "pages-articles dumps of pinned wikis", ["CC BY-SA 4.0 / GFDL."]),
    Source("arxiv-bulk", "arXiv bulk data", "https://info.arxiv.org/help/bulk_data.html", ARCHIVE, C12, "datasets/15-scientific-knowledge", "training",
           "s3://arxiv/ (requester pays) + OAI-PMH metadata", "academic-metadata", "human-authored",
           "metadata via OAI-PMH; full text via requester-pays S3", ["Full texts have per-paper licences."]),
    Source("pubmed", "PubMed baseline", "https://pubmed.ncbi.nlm.nih.gov/download/", ARCHIVE, C12, "datasets/15-scientific-knowledge", "training",
           "https://ftp.ncbi.nlm.nih.gov/pubmed/baseline/", "abstracts", "human-authored", "annual baseline XML (~1,200 files)", ["Abstracts: NLM terms; abstracts may be copyrighted."]),
    Source("europe-pmc", "Europe PMC open access", "https://europepmc.org/downloads", ARCHIVE, C12, "datasets/15-scientific-knowledge", "training",
           "https://www.ebi.ac.uk/europepmc/webservices/rest/search", "full-text", "human-authored", "OA subset", ["Per-article licences (CC BY, CC BY-NC, ...)."]),
    Source("openalex", "OpenAlex snapshot", "https://docs.openalex.org/download-all-data/openalex-snapshot", ARCHIVE, C12, "datasets/15-scientific-knowledge", "training",
           "s3://openalex", "academic-metadata", "official-structured", "full snapshot (~300+ GB compressed)", ["CC0. Metadata only, NOT paper full texts."]),
    Source("nist-codata", "NIST CODATA constants", "https://physics.nist.gov/cuu/Constants/", HTTP, C12, "datasets/15-scientific-knowledge", "training",
           "https://physics.nist.gov/cuu/Constants/Table/allascii.txt", "scientific-constants", "official-structured", "full ASCII constants table", []),
    _web("nasa-open-data", "NASA Open Data", "https://data.nasa.gov/", C12, "datasets/15-scientific-knowledge", notes=["Catalogue of thousands of datasets with individual terms."]),
    Source("nasa-ntrs", "NASA Technical Reports Server", "https://ntrs.nasa.gov/", API, C12, "datasets/15-scientific-knowledge", "training",
           "https://ntrs.nasa.gov/api/citations/search", "technical-reports", "human-authored", "pinned API query", []),
    _web("cern-open-data", "CERN Open Data", "https://opendata.cern.ch/", C12, "datasets/15-scientific-knowledge",
         locator="cernopendata/opendata.cern.ch",
         notes=["Petabyte-scale; CC0 for most records.", "opendata.cern.ch is blocked by the session egress policy; "
                "the portal's official source repository (record metadata fixtures) is used instead."]),
    _web("openstax", "OpenStax", "https://openstax.org/subjects", C12, "datasets/15-scientific-knowledge", notes=["CC BY 4.0 textbooks."]),
    Source("project-gutenberg", "Project Gutenberg", "https://www.gutenberg.org/", ARCHIVE, C12, "datasets/16-general-knowledge", "training",
           "https://www.gutenberg.org/cache/epub/feeds/", "books", "human-authored", "catalogue + mirrored texts", ["Public domain in US; trademark licence on headers."]),
    Source("rfc-editor", "RFC Editor (all RFCs)", "https://www.rfc-editor.org/", ARCHIVE, C12, "datasets/15-scientific-knowledge", "training",
           "https://www.rfc-editor.org/rfc-index.xml", "internet-protocols", "human-authored", "rfc-index.xml + every published RFC .txt", ["IETF Trust legal provisions."]),
    _web("w3c-standards", "W3C Technical Reports", "https://www.w3.org/TR/", C12, "datasets/15-scientific-knowledge", notes=["W3C Document License."]),

    # ---------------- CATEGORY 13 (evaluation only) -----------------
    *[_gh(sid, name, url, C13, f"evaluation/{dest}", role="evaluation") for sid, name, url, dest in [
        ("humaneval", "HumanEval", "https://github.com/openai/human-eval", "coding"),
        ("evalplus", "EvalPlus", "https://github.com/evalplus/evalplus", "coding"),
        ("livecodebench", "LiveCodeBench", "https://github.com/LiveCodeBench/LiveCodeBench", "coding"),
        ("swe-bench", "SWE-bench", "https://github.com/SWE-bench/SWE-bench", "software-engineering"),
        ("terminal-bench", "Terminal-Bench", "https://github.com/laude-institute/terminal-bench", "agents"),
        ("agentbench", "AgentBench", "https://github.com/THUDM/AgentBench", "agents"),
        ("mmlu", "MMLU", "https://github.com/hendrycks/test", "general-knowledge"),
        ("mmlu-pro", "MMLU-Pro", "https://github.com/TIGER-AI-Lab/MMLU-Pro", "general-knowledge"),
        ("gsm8k", "GSM8K", "https://github.com/openai/grade-school-math", "mathematics"),
        ("math-hendrycks", "MATH", "https://github.com/hendrycks/math", "mathematics"),
        ("gpqa", "GPQA", "https://github.com/idavidrein/gpqa", "reasoning"),
        ("lm-eval-harness", "LM Evaluation Harness", "https://github.com/EleutherAI/lm-evaluation-harness", "reasoning"),
    ]],
    _hf("swe-bench-verified", "SWE-bench Verified", "https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified", C13, "evaluation/software-engineering", role="evaluation"),
    Source("bfcl", "Berkeley Function Calling Leaderboard", "https://gorilla.cs.berkeley.edu/leaderboard", GIT, C13, "evaluation/tool-calling", "evaluation",
           "ShishirPatil/gorilla", None, "mixed", "source tree at pinned commit (BFCL data lives in berkeley-function-call-leaderboard/)", []),
    Source("ifeval", "IFEval", "https://github.com/google-research/google-research/tree/master/instruction_following_eval", GIT, C13, "evaluation/reasoning", "evaluation",
           "google-research/google-research", None, "human-authored", "sparse checkout of instruction_following_eval/ at pinned commit",
           ["Monorepo: only the instruction_following_eval subdirectory is in scope."]),
]


def all_sources() -> list[Source]:
    ids = [s.source_id for s in SOURCES]
    dupes = {i for i in ids if ids.count(i) > 1}
    if dupes:
        raise ValueError(f"duplicate source ids: {sorted(dupes)}")
    return list(SOURCES)
