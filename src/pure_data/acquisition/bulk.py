"""Strategies for continuously-growing archives and live APIs.

Each strategy captures a *pinned, explicitly bounded* window and records the real
size of the remainder, so the manifest never implies the whole archive was fetched.
"""
from __future__ import annotations

import gzip
import json
import re
from datetime import date
from pathlib import Path

from pure_data.acquisition.http_client import DownloadError
from pure_data.provenance.manifest import Manifest, now
from pure_data.registry_data import Source
from pure_data.validation.checksums import sha256_file


def acquire(acq, src: Source, m: Manifest) -> None:
    fn = STRATEGIES.get(src.source_id)
    if fn is None:
        m.download_status = "PENDING"
        m.limit("No acquisition strategy implemented yet.")
        return
    m.snapshot_date = date.today().isoformat()
    m.download_status = "DOWNLOADING"
    m.known_limitations, m.verification_evidence = [], []  # each run states its own scope and evidence
    fn(acq, src, m)
    m.download_completed_at = now()


def _fetch_listed(acq, m: Manifest, items: list[tuple[str, str, int | None]], dest: Path,
                  budget: int) -> tuple[int, int, list[str]]:
    """items = (url, relative name, size). Downloads in order until budget. Returns (files, bytes, errors)."""
    n = b = 0
    errors = []
    for url, name, size in items:
        if size and b + size > budget:
            continue
        try:
            p = acq.http.download(url, dest / name, expected_size=size)
            n += 1
            b += p.stat().st_size
        except DownloadError as e:
            errors.append(str(e))
            if e.status in (401, 403) or e.network_policy:
                break
    return n, b, errors


def _finish(m: Manifest, n: int, b: int, expected_n: int | None, expected_b: int | None,
            errors: list[str], scope_note: str) -> None:
    m.downloaded_file_count, m.downloaded_bytes = n, b
    m.expected_file_count, m.expected_bytes = expected_n, expected_b
    m.add_evidence(f"{n} files / {b} bytes fetched on {now()}; expected {expected_n} files / {expected_b} bytes")
    m.limit(scope_note)
    if errors:
        m.limit(f"{len(errors)} errors; first: {errors[0][:200]}")
    if n == 0:
        m.download_status = "FAILED" if errors else "STORAGE_BLOCKED"
    elif expected_n is not None and n >= expected_n and not errors:
        m.download_status = "DOWNLOADED"
    else:
        m.download_status = "PARTIAL"


# ----------------------------------------------------------------- strategies
def gh_archive(acq, src, m):
    day = "2024-01-01"  # pinned window: one full UTC day
    items = [(f"https://data.gharchive.org/{day}-{h}.json.gz", f"{day}-{h}.json.gz", None) for h in range(24)]
    n, b, err = _fetch_listed(acq, m, items, acq.raw_dir(src), acq.s.per_source_quota_bytes)
    m.revision = f"window:{day}T00..23Z"
    events = 0
    for p in sorted(acq.raw_dir(src).glob("*.json.gz")):
        with gzip.open(p, "rt", errors="ignore") as fh:
            events += sum(1 for _ in fh)
    m.record_count = events
    _finish(m, n, b, 24, None, err, f"Pinned window {day} (24 hourly files) of an archive that grows hourly "
            "since 2011-02-12 (multi-TB total); everything outside the window is NOT downloaded.")


def software_heritage(acq, src, m):
    d = acq.http.get_json("https://archive.softwareheritage.org/api/1/stat/counters/")
    out = acq.raw_dir(src) / "stat_counters.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(d, indent=2))
    m.revision = f"counters@{now()}"
    m.record_count = d.get("content")
    _finish(m, 1, out.stat().st_size, None, None, [],
            "Only archive statistics captured. Bulk content requires the SWH S3/graph datasets or an "
            "authenticated API token; The Stack v2 blob resolution is blocked until bigcode ids are accessible.")


def github_rest_api(acq, src, m):
    repo = "fastapi/fastapi"
    dest = acq.raw_dir(src)
    dest.mkdir(parents=True, exist_ok=True)
    files = b = 0
    err = []
    for kind, path in [("issues", "issues?state=closed&per_page=100&page={p}"),
                       ("pulls", "pulls?state=closed&per_page=100&page={p}"),
                       ("review-comments", "pulls/comments?per_page=100&page={p}")]:
        rows = []
        for page in (1, 2, 3):
            try:
                rows += acq.gh.get_json(f"https://api.github.com/repos/{repo}/" + path.format(p=page))
            except DownloadError as e:
                err.append(str(e))
                break
        out = dest / f"{kind}.jsonl"
        out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
        files += 1
        b += out.stat().st_size
    m.revision = f"api-snapshot:{repo}@{now()}"
    m.record_count = sum(1 for p in dest.glob("*.jsonl") for _ in p.open())
    _finish(m, files, b, None, None, err, f"Pinned query window: newest 300 closed issues, 300 closed PRs and "
            f"300 review comments of {repo}. The GitHub API is a live service, not a finite dataset.")


def stackexchange(acq, src, m):
    meta = acq.http.get_json("https://archive.org/metadata/stackexchange")
    files = [f for f in meta.get("files", []) if f["name"].endswith(".7z")]
    total = sum(int(f.get("size", 0)) for f in files)
    m.revision = f"archive.org item stackexchange, updated {meta.get('metadata', {}).get('publicdate') or meta.get('item_last_updated')}"
    m.license = "CC-BY-SA-4.0"
    m.license_url = "https://stackoverflow.com/help/licensing"
    m.redistribution_allowed = True
    m.training_use_allowed = None
    (acq.raw_dir(src).parent / "metadata").mkdir(parents=True, exist_ok=True)
    (acq.raw_dir(src).parent / "metadata" / "remote_files.json").write_text(json.dumps(files, indent=1))
    # smallest site dumps first so the budget covers as many complete communities as possible
    items = [(f"https://archive.org/download/stackexchange/{f['name']}", f["name"], int(f["size"]))
             for f in sorted(files, key=lambda f: int(f.get("size", 0)))]
    n, b, err = _fetch_listed(acq, m, items, acq.raw_dir(src), acq.s.per_source_quota_bytes)
    _finish(m, n, b, len(files), total, err, "Complete per-site 7z archives downloaded smallest-first within the "
            "per-source quota; remaining sites listed in metadata/remote_files.json.")


def wikidata(acq, src, m):
    url = "https://dumps.wikimedia.org/wikidatawiki/entities/latest-all.json.bz2"
    size = acq.http.head_size(url)
    m.expected_bytes, m.expected_file_count, m.license = size, 1, "CC0-1.0"
    m.redistribution_allowed = m.training_use_allowed = True
    m.revision = "latest-all (rolling weekly)"
    if size and size > acq.s.per_source_quota_bytes:
        m.download_status = "STORAGE_BLOCKED"
        m.limit(f"latest-all.json.bz2 is {size} bytes (> quota); resume on a store with that much free space "
                "plus ~10x for decompression.")
        return
    n, b, err = _fetch_listed(acq, m, [(url, "latest-all.json.bz2", size)], acq.raw_dir(src), size or 0)
    _finish(m, n, b, 1, size, err, "Full Wikidata JSON dump.")


def wikipedia(acq, src, m):
    wikis = ["simplewiki", "arwiki", "enwiki"]
    items = []
    for w in wikis:
        u = f"https://dumps.wikimedia.org/{w}/latest/{w}-latest-pages-articles.xml.bz2"
        items.append((u, f"{w}-latest-pages-articles.xml.bz2", acq.http.head_size(u)))
    m.license, m.redistribution_allowed, m.training_use_allowed = "CC-BY-SA-4.0 AND GFDL-1.3", True, True
    m.revision = "latest pages-articles of " + ",".join(wikis)
    n, b, err = _fetch_listed(acq, m, items, acq.raw_dir(src), acq.s.per_source_quota_bytes)
    _finish(m, n, b, len(items), sum(s or 0 for *_, s in items), err,
            "Scope = pages-articles for simplewiki, arwiki, enwiki; wikis whose dump exceeds the remaining "
            "per-source quota are left for a later run (sizes recorded).")


def arxiv(acq, src, m):
    dest = acq.raw_dir(src)
    dest.mkdir(parents=True, exist_ok=True)
    url = "https://oaipmh.arxiv.org/oai?verb=ListRecords&metadataPrefix=arXiv&set=cs&from=2024-01-01&until=2024-01-02"
    n = b = 0
    err = []
    try:
        r = acq.http.session.get(url, timeout=acq.s.timeout_sec)
        r.raise_for_status()
        p = dest / "oai_cs_2024-01-01.xml"
        p.write_bytes(r.content)
        n, b = 1, len(r.content)
        m.record_count = len(re.findall(rb"<record>", r.content))
    except Exception as e:  # noqa: BLE001
        err.append(str(e))
    m.revision = "OAI-PMH set=cs from=2024-01-01 until=2024-01-02 (first page)"
    m.license = "per-paper (metadata CC0)"
    _finish(m, n, b, None, None, err, "Metadata only for a one-day cs window (first OAI page). Full texts live in "
            "requester-pays S3 (s3://arxiv) which needs a paid AWS account — not used.")


def pubmed(acq, src, m):
    base = "https://ftp.ncbi.nlm.nih.gov/pubmed/baseline/"
    html = acq.http.session.get(base, timeout=acq.s.timeout_sec).text
    names = sorted(set(re.findall(r'href="(pubmed\d+n\d+\.xml\.gz)"', html)))
    m.revision = f"baseline {names[0][6:8] if names else '?'} ({len(names)} files)"
    m.license, m.license_url = "NLM terms (abstracts may be copyrighted)", "https://www.nlm.nih.gov/databases/download/terms_and_conditions.html"
    budget = min(acq.s.per_source_quota_bytes, 2 * 1024**3)
    items = [(base + nm, nm, None) for nm in names[:60]]
    n, b, err = _fetch_listed(acq, m, items, acq.raw_dir(src), budget)
    _finish(m, n, b, len(names), None, err, f"{n} of {len(names)} baseline files downloaded (first files in order); "
            "remainder pending a larger quota.")


def europe_pmc(acq, src, m):
    """Open-access metadata + licence per article via the official Europe PMC REST API (cursor paging)."""
    base = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
    dest = acq.raw_dir(src); dest.mkdir(parents=True, exist_ok=True)
    cursor, n, b, total, err = "*", 0, 0, None, []
    m.license = "per-article (CC BY / CC BY-NC / ... recorded per record)"
    for page in range(20):
        try:
            d = acq.http.get_json(base, query="OPEN_ACCESS:y AND HAS_FT:y AND LICENSE:\"cc by\"", format="json",
                                  resultType="core", pageSize=1000, cursorMark=cursor)
        except Exception as e:  # noqa: BLE001
            err.append(str(e)); break
        total = d.get("hitCount")
        body = json.dumps(d.get("resultList", {}).get("result", []), ensure_ascii=False).encode()
        (dest / f"page_{page:03d}.json").write_bytes(body)
        n += 1; b += len(body)
        nxt = d.get("nextCursorMark")
        if not nxt or nxt == cursor:
            break
        cursor = nxt
    m.record_count = n * 1000 if n else 0
    m.revision = f"REST search snapshot {date.today().isoformat()} (hitCount={total})"
    _finish(m, n, b, None, None, err, f"Scope: first {n} pages x 1000 CC-BY open-access core records (metadata, "
            f"abstracts, licence) of {total} matching; full-text XML per article not bulk-fetched yet.")


def rfc(acq, src, m):
    """rfc-index.xml + each published RFC as .txt from the official per-document URLs (bulk tar was retired;
    rsync is not reachable from this environment)."""
    from concurrent.futures import ThreadPoolExecutor
    dest = acq.raw_dir(src); dest.mkdir(parents=True, exist_ok=True)
    idx = acq.http.download("https://www.rfc-editor.org/rfc-index.xml", dest / "rfc-index.xml")
    xml = idx.read_text("utf-8")
    entries = re.findall(r"<rfc-entry>\s*<doc-id>RFC(\d+)</doc-id>(.*?)</rfc-entry>", xml, re.S)
    nums = [int(k) for k, body in entries if "<file-format>TXT<" in body]
    m.revision = f"rfc-index.xml sha256={_sha_file(idx)[:16]} ({len(entries)} entries)"
    m.license, m.license_url = "IETF Trust Legal Provisions", "https://trustee.ietf.org/license-info"
    err: list[str] = []
    def get(nr):
        try:
            p = acq.http.download(f"https://www.rfc-editor.org/rfc/rfc{nr}.txt", dest / "txt" / f"rfc{nr}.txt")
            return p.stat().st_size
        except Exception as e:  # noqa: BLE001
            err.append(f"rfc{nr}: {e}"); return 0
    with ThreadPoolExecutor(8) as ex:
        sizes = list(ex.map(get, nums))
    got = sum(1 for x in sizes if x)
    _finish(m, got + 1, sum(sizes) + idx.stat().st_size, len(nums) + 1, None, err[:20],
            f"Scope: all {len(nums)} RFCs listed with a TEXT format in rfc-index.xml.")


def gnu_bash(acq, src, m):
    """Latest official GNU Bash release from ftp.gnu.org, verified with its detached GPG signature
    against the GNU keyring published on the same server; safely extracted for indexing."""
    import subprocess
    import tempfile
    from pure_data.security.archives import extract
    base = "https://ftp.gnu.org/gnu/bash/"
    html = acq.http.session.get(base, timeout=acq.s.timeout_sec).text
    versions = sorted(set(re.findall(r'href="(bash-(\d+)\.(\d+)\.tar\.gz)"', html)), key=lambda t: (int(t[1]), int(t[2])))
    name = versions[-1][0]
    dest = acq.raw_dir(src); dest.mkdir(parents=True, exist_ok=True)
    tgz = acq.http.download(base + name, dest / name)
    sig = acq.http.download(base + name + ".sig", dest / (name + ".sig"))
    ring = acq.http.download("https://ftp.gnu.org/gnu/gnu-keyring.gpg", dest / "gnu-keyring.gpg")
    with tempfile.TemporaryDirectory() as home:
        r = subprocess.run(["gpg", "--homedir", home, "--no-default-keyring", "--keyring", str(ring),
                            "--verify", str(sig), str(tgz)], capture_output=True, text=True)
    good = r.returncode == 0 and "Good signature" in r.stderr
    m.add_evidence(f"gpg --verify {sig.name}: {'Good signature' if good else 'FAILED'}; "
                   + " ".join(l.strip() for l in r.stderr.splitlines() if "signature" in l or "using" in l)[:300])
    m.revision = f"{name[:-7]} sha256={_sha_file(tgz)}"
    m.license, m.license_url = "GPL-3.0-or-later", "https://www.gnu.org/licenses/gpl-3.0.html"
    m.redistribution_allowed = m.training_use_allowed = True
    if not good:
        _finish(m, 0, 0, 1, None, ["GPG signature verification failed"], "Release not trusted; not extracted.")
        return
    n = extract(tgz, dest / "src")
    b = tgz.stat().st_size + sig.stat().st_size
    _finish(m, 3, b, 3, None, [], f"Scope: latest release {name} (+ .sig, GNU keyring); {n} archive members "
            "safely extracted to raw/src for indexing.")


def pypi_release(acq, src, m):
    """Latest official release from PyPI JSON API; file sha256 checked against PyPI's published digest."""
    import zipfile
    meta = acq.http.get_json(src.locator)
    info = meta["info"]
    files = [u for u in meta["urls"] if u["packagetype"] == "sdist"] or \
            [u for u in meta["urls"] if "manylinux" in u["filename"] and "x86_64" in u["filename"]
             and "-cp312-" in u["filename"]]
    f = files[0]
    dest = acq.raw_dir(src); dest.mkdir(parents=True, exist_ok=True)
    (dest / "pypi_release.json").write_text(json.dumps(meta, indent=1))
    p = acq.http.download(f["url"], dest / f["filename"], f["size"], f["digests"]["sha256"])
    m.add_evidence(f"{f['filename']} sha256 {f['digests']['sha256']} matches PyPI digest ({f['size']} bytes)")
    m.revision = f"{info['name']}=={info['version']} ({f['filename']})"
    m.license = info.get("license_expression") or info.get("license") or "NOASSERTION"
    m.redistribution_allowed = m.training_use_allowed = "MIT" in m.license
    py = 0
    if f["filename"].endswith(".whl"):
        with zipfile.ZipFile(p) as z:
            for name in z.namelist():
                if name.endswith(".py") and ".." not in name:
                    (dest / "py" / name).parent.mkdir(parents=True, exist_ok=True)
                    (dest / "py" / name).write_bytes(z.read(name)); py += 1
    _finish(m, 2, p.stat().st_size, 2, f["size"], [], f"Scope: {f['filename']} from PyPI; {py} Python source files "
            "extracted to raw/py. Full C++ source not obtainable through permitted channels in this session.")
    m.download_status = "PARTIAL"  # binary distribution + Python sources, not the full repository


def _sha_file(p):
    import hashlib
    h = hashlib.sha256(p.read_bytes()); return h.hexdigest()


def openalex(acq, src, m):
    m.license, m.redistribution_allowed, m.training_use_allowed = "CC0-1.0", True, True
    m.download_status = "STORAGE_BLOCKED"
    m.limit("Snapshot is served from s3://openalex (≈330 GB gz / >1.6 TB uncompressed per OpenAlex docs); "
            "exceeds this store and the S3 host is not in the network allowlist. Metadata only, not full texts.")


def gutenberg(acq, src, m):
    items = [("https://www.gutenberg.org/cache/epub/feeds/pg_catalog.csv.gz", "pg_catalog.csv.gz", None)]
    n, b, err = _fetch_listed(acq, m, items, acq.raw_dir(src), acq.s.per_source_quota_bytes)
    m.revision = f"catalog@{date.today()}"
    m.license = "Public domain in the USA (per-book); Project Gutenberg trademark licence"
    if n:
        with gzip.open(acq.raw_dir(src) / "pg_catalog.csv.gz", "rt", errors="ignore") as fh:
            m.record_count = sum(1 for _ in fh) - 1
    _finish(m, n, b, None, None, err, "Catalogue only. Gutenberg forbids automated crawling of www.gutenberg.org; "
            "book texts must be taken from an official mirror (rsync) — not done here.")


def nasa_ntrs(acq, src, m):
    dest = acq.raw_dir(src)
    dest.mkdir(parents=True, exist_ok=True)
    err = []
    n = b = 0
    try:
        d = acq.http.get_json("https://ntrs.nasa.gov/api/citations/search", q="distributed systems", page={"size": 100})
    except DownloadError as e:
        err.append(str(e))
        d = None
    if d:
        p = dest / "search_distributed-systems.json"
        p.write_text(json.dumps(d))
        n, b = 1, p.stat().st_size
        m.record_count = len(d.get("results", []))
    m.revision = f"api-snapshot@{now()}"
    _finish(m, n, b, None, None, err, "Pinned query window only (search 'distributed systems').")


def mcp_registry(acq, src, m):
    dest = acq.raw_dir(src)
    dest.mkdir(parents=True, exist_ok=True)
    rows, cursor, err = [], None, []
    # follow nextCursor to the end (the former 50-page cap truncated the listing at 5,000 entries)
    for _ in range(100000):
        try:
            d = acq.http.get_json(src.locator, **({"cursor": cursor} if cursor else {}), limit=100)
        except DownloadError as e:
            err.append(str(e))
            break
        rows += d.get("servers", [])
        cursor = (d.get("metadata") or {}).get("nextCursor") or (d.get("metadata") or {}).get("next_cursor")
        if not cursor:
            break
    n = b = 0
    if rows:
        p = dest / "servers.jsonl"
        p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
        n, b = 1, p.stat().st_size
    m.record_count = len(rows)
    m.revision = f"api-snapshot@{now()}"
    complete = rows and not cursor and not err
    _finish(m, n, b, 1 if complete else None, None, err,
            "Snapshot of the live registry listing" + ("" if complete else " (pagination incomplete)") + ".")


STRATEGIES = {
    "gh-archive": gh_archive, "software-heritage": software_heritage, "github-rest-api": github_rest_api,
    "stackexchange-dumps": stackexchange, "wikidata-dumps": wikidata, "wikipedia-dumps": wikipedia,
    "arxiv-bulk": arxiv, "pubmed": pubmed, "europe-pmc": europe_pmc, "openalex": openalex,
    "project-gutenberg": gutenberg, "rfc-editor": rfc, "bash-source": gnu_bash, "onnxruntime": pypi_release, "nasa-ntrs": nasa_ntrs, "mcp-registry": mcp_registry,
}
