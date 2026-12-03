"""Verify Tier-1 publication on the remote, not on the local clone."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

from pure_data.config import REPO_ROOT
from pure_data.validation.checksums import sha256_file


def _git(*a: str) -> str:
    return subprocess.run(["git", *a], cwd=REPO_ROOT, capture_output=True, text=True, check=True).stdout


def lfs_batch_exists(objects: list[dict]) -> dict[str, bool]:
    """Ask the remote LFS server (batch API, download op) whether objects exist. Transfers no data."""
    if not objects:
        return {}
    url = _git("remote", "get-url", "origin").strip()
    req = json.dumps({"operation": "download", "transfers": ["basic"], "objects": objects})
    endpoint = url.rstrip("/") + ("" if url.endswith(".git") else ".git") + "/info/lfs/objects/batch"
    # git-lfs's own credential path: reuse `git lfs` env through curl with credential helper
    cred = subprocess.run(["git", "credential", "fill"], cwd=REPO_ROOT, input=f"url={url}\n\n",
                          capture_output=True, text=True).stdout
    kv = dict(l.split("=", 1) for l in cred.splitlines() if "=" in l)
    cmd = ["curl", "-sS", "-X", "POST", endpoint, "-H", "Accept: application/vnd.git-lfs+json",
           "-H", "Content-Type: application/vnd.git-lfs+json", "--data-binary", "@-"]
    if kv.get("password"):
        cmd[2:2] = ["-u", f"{kv.get('username', 'x')}:{kv['password']}"]
    out = subprocess.run(cmd, input=req, capture_output=True, text=True).stdout
    resp = json.loads(out or "{}")
    return {o["oid"]: "actions" in o and "error" not in o for o in resp.get("objects", [])}


def verify(branch: str, published: list[dict]) -> dict:
    _git("fetch", "-q", "origin", branch)
    remote_head = _git("rev-parse", f"origin/{branch}").strip()
    local_head = _git("rev-parse", "HEAD").strip()
    rows, lfs_objs = [], []
    for f in published:
        if f["route"] not in ("git", "lfs"):
            continue
        path = f["file"]
        ls = _git("ls-tree", f"origin/{branch}", "--", path).split()
        row = {"file": path, "route": f["route"], "present_in_remote_tree": bool(ls)}
        if ls:
            blob = ls[2]
            if f["route"] == "git":
                row["ok"] = blob == _git("hash-object", str(REPO_ROOT / path)).strip()
            else:
                ptr = _git("cat-file", "-p", blob)
                oid = next((l.split(":", 1)[1] for l in ptr.splitlines() if l.startswith("oid sha256:")), None)
                size = int(next((l.split()[1] for l in ptr.splitlines() if l.startswith("size ")), "0"))
                row.update({"oid": oid, "size": size, "oid_matches_local": oid == f.get("sha256")})
                lfs_objs.append({"oid": oid, "size": size})
        else:
            row["ok"] = False
        rows.append(row)
    exists = lfs_batch_exists(lfs_objs)
    for r in rows:
        if r["route"] == "lfs" and "oid" in r:
            r["on_lfs_server"] = exists.get(r["oid"], False)
            r["ok"] = r["oid_matches_local"] and r["on_lfs_server"]
    return {"branch": branch, "local_head": local_head, "remote_head": remote_head,
            "head_match": local_head == remote_head, "published_files": len(rows),
            "published_files_verified_remote": sum(1 for r in rows if r.get("ok")), "files": rows}
