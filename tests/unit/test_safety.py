import io
import tarfile
import zipfile

import pytest

from pure_data.security.archives import extract
from pure_data.security.secrets import scan_text
from pure_data.storage.paths import UnsafePathError, safe_join


@pytest.mark.parametrize("bad", ["../etc/passwd", "a/../../b", "/abs/path"])
def test_safe_join_blocks_traversal(tmp_path, bad):
    with pytest.raises(UnsafePathError):
        safe_join(tmp_path, bad)


def test_safe_join_allows_nested(tmp_path):
    assert safe_join(tmp_path, "a/b.txt") == tmp_path / "a" / "b.txt"


def test_zip_traversal_refused(tmp_path):
    z = tmp_path / "evil.zip"
    with zipfile.ZipFile(z, "w") as zf:
        zf.writestr("../../escape.txt", "x")
    with pytest.raises(UnsafePathError):
        extract(z, tmp_path / "out")
    assert not (tmp_path / "escape.txt").exists()


def test_zip_bomb_refused(tmp_path):
    z = tmp_path / "bomb.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("zeros", b"\0" * (20 * 1024 * 1024))
    with pytest.raises(UnsafePathError):
        extract(z, tmp_path / "out")


def test_tar_symlink_refused(tmp_path):
    t = tmp_path / "link.tar"
    with tarfile.open(t, "w") as tf:
        info = tarfile.TarInfo("lnk"); info.type = tarfile.SYMTYPE; info.linkname = "/etc/passwd"
        tf.addfile(info)
    with pytest.raises(UnsafePathError):
        extract(t, tmp_path / "out")


def test_safe_tar_extracts(tmp_path):
    t = tmp_path / "ok.tar"
    with tarfile.open(t, "w") as tf:
        data = b"hello"
        info = tarfile.TarInfo("d/f.txt"); info.size = len(data)
        tf.addfile(info, io.BytesIO(data))
    assert extract(t, tmp_path / "out") == 1
    assert (tmp_path / "out/d/f.txt").read_bytes() == b"hello"


def test_secret_patterns_detected():
    fake = "AKIA" + "ABCDEFGHIJKLMNOP"
    gh = "ghp_" + "a" * 36
    pem = "-----BEGIN " + "RSA PRIVATE KEY-----"
    kinds = {f.kind for f in scan_text(f"{fake}\n{gh}\n{pem}\n")}
    assert len(kinds) >= 3


def test_clean_text_has_no_findings():
    assert scan_text("def add(a, b):\n    return a + b\n") == []
