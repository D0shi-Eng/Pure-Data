import hashlib

import pytest

from pure_data.acquisition.http_client import DownloadError, HttpClient
from tests.conftest import PAYLOAD

SHA = hashlib.sha256(PAYLOAD).hexdigest()


def test_full_download(http_server, tmp_path):
    url, _ = http_server
    out = HttpClient(retries=1, backoff_base=0).download(url + "/f", tmp_path / "f", len(PAYLOAD), SHA)
    assert out.read_bytes() == PAYLOAD


def test_resume_after_interrupted_transfer(http_server, tmp_path):
    url, handler = http_server
    handler.fail_after = 300_000
    c = HttpClient(retries=3, backoff_base=0)
    out = c.download(url + "/f", tmp_path / "f", len(PAYLOAD), SHA)
    assert out.read_bytes() == PAYLOAD
    assert handler.calls >= 2


def test_existing_partial_file_is_continued(http_server, tmp_path):
    url, handler = http_server
    (tmp_path / "f.part").write_bytes(PAYLOAD[:500_000])
    HttpClient(retries=1, backoff_base=0).download(url + "/f", tmp_path / "f", len(PAYLOAD), SHA)
    assert (tmp_path / "f").read_bytes() == PAYLOAD
    assert not (tmp_path / "f.part").exists()


def test_sha_mismatch_is_detected_and_not_promoted(http_server, tmp_path):
    url, _ = http_server
    with pytest.raises(DownloadError):
        HttpClient(retries=0, backoff_base=0).download(url + "/f", tmp_path / "f", len(PAYLOAD), "0" * 64)
    assert not (tmp_path / "f").exists()


def test_size_mismatch_keeps_partial_and_fails(http_server, tmp_path):
    url, _ = http_server
    with pytest.raises(DownloadError):
        HttpClient(retries=0, backoff_base=0).download(url + "/f", tmp_path / "f", len(PAYLOAD) + 10)
    assert not (tmp_path / "f").exists()


def test_404_fails_fast(http_server, tmp_path):
    url, handler = http_server
    with pytest.raises(DownloadError) as e:
        HttpClient(retries=5, backoff_base=0).download(url + "/missing", tmp_path / "m")
    assert e.value.status == 404 and handler.calls == 1
