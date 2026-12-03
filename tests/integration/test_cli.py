import json
import subprocess
import sys


def run(*args):
    return subprocess.run([sys.executable, "-m", "cli.main", *args], capture_output=True, text=True, timeout=120)


def test_help():
    r = run("--help")
    assert r.returncode == 0
    for cmd in ("doctor", "sources", "download", "resume", "verify", "normalize", "deduplicate",
                "decontaminate", "export", "status", "report", "publish"):
        assert cmd in r.stdout


def test_sources_list_filters_by_category():
    r = run("sources", "list", "--category", "09-cybersecurity")
    assert r.returncode == 0 and "mitre-cwe" in r.stdout


def test_status_is_json():
    r = run("status")
    assert r.returncode == 0
    d = json.loads(r.stdout[r.stdout.index("{"):])
    assert d["sources"] >= 180
