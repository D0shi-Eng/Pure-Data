"""pure-data command line interface."""
from __future__ import annotations

import argparse
import json
import platform
import shutil
import subprocess
import sys

from pure_data.config import load_settings
from pure_data.provenance.registry import build_registry_file, load_manifest, select
from pure_data.registry_data import all_sources


def _selected(args):
    if getattr(args, "all", False) or not (args.source or args.category or args.kind):
        return select(all_sources(), kind=args.kind)
    return select(all_sources(), source=args.source, category=args.category, kind=args.kind)


def cmd_doctor(args, s):
    checks = {
        "os": f"{platform.system()} {platform.release()}",
        "python": sys.version.split()[0],
        "git": shutil.which("git") is not None,
        "git_lfs": subprocess.run(["git", "lfs", "version"], capture_output=True).returncode == 0,
        "store_root": str(s.store_root),
    }
    from pure_data.storage.paths import free_bytes
    checks["store_free_bytes"] = free_bytes(s.store_root)
    checks["store_free_ok"] = checks["store_free_bytes"] > s.min_free_bytes
    try:
        import pyarrow  # noqa: F401
        checks["pyarrow"] = True
    except ImportError:
        checks["pyarrow"] = False
    from pure_data.acquisition.http_client import HttpClient
    import os
    checks["hf_token"] = bool(os.environ.get(s.hf_token_env))
    checks["github_token"] = bool(os.environ.get(s.github_token_env))
    net = {}
    c = HttpClient(retries=0, timeout=15)
    for host in ["https://api.github.com", "https://huggingface.co/api/datasets?limit=1",
                 "https://dumps.wikimedia.org/", "https://data.gharchive.org/"]:
        try:
            net[host] = c.session.get(host, timeout=15).status_code
        except Exception as e:  # noqa: BLE001
            net[host] = f"error: {type(e).__name__}"
    checks["network"] = net
    print(json.dumps(checks, indent=2))
    return 0 if checks["git"] and checks["store_free_ok"] else 1


def cmd_sources(args, s):
    if args.action == "build":
        print(f"wrote DATA_SOURCES.json with {build_registry_file()} sources")
        return 0
    for src in _selected(args):
        m = load_manifest(src)
        print(f"{src.source_id:32} {src.kind:20} {m.download_status:18} {src.destination}")
    return 0


def cmd_download(args, s):
    from pure_data.acquisition.runner import Acquirer
    srcs = _selected(args)
    if args.only_status:
        srcs = [x for x in srcs if load_manifest(x).download_status in args.only_status]
    Acquirer(s).acquire_many(srcs)
    build_registry_file()
    return 0


def cmd_status(args, s):
    from collections import Counter
    ms = [load_manifest(x) for x in all_sources()]
    print(json.dumps({"sources": len(ms),
                      "download_status": Counter(m.download_status for m in ms),
                      "verification_status": Counter(m.verification_status for m in ms),
                      "downloaded_bytes": sum(m.downloaded_bytes or 0 for m in ms)}, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="pure-data", description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    def sel(sp):
        sp.add_argument("--all", action="store_true")
        sp.add_argument("--source")
        sp.add_argument("--category")
        sp.add_argument("--kind")

    sub.add_parser("doctor").set_defaults(fn=cmd_doctor)
    sp = sub.add_parser("sources"); sp.add_argument("action", nargs="?", default="list", choices=["list", "build"]); sel(sp)
    sp.set_defaults(fn=cmd_sources)
    for name in ("download", "resume"):
        sp = sub.add_parser(name); sel(sp)
        sp.add_argument("--only-status", nargs="*",
                        default=None if name == "download" else ["PENDING", "DOWNLOADING", "PARTIAL", "FAILED"])
        sp.set_defaults(fn=cmd_download)
    sub.add_parser("status").set_defaults(fn=cmd_status)
    _register_pipeline(sub, sel)
    return p


def _register_pipeline(sub, sel):
    try:
        from cli import pipeline_cmds
    except ImportError:
        return
    pipeline_cmds.register(sub, sel, _selected)


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    return args.fn(args, load_settings())


if __name__ == "__main__":
    raise SystemExit(main())
