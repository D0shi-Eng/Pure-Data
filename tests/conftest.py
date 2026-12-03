import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

PAYLOAD = bytes(range(256)) * 4096  # 1 MiB deterministic body


class RangeHandler(BaseHTTPRequestHandler):
    fail_after: int | None = None  # bytes before connection drop (first request only)
    calls = 0

    def log_message(self, *a):
        pass

    def do_GET(self):
        type(self).calls += 1
        if self.path.startswith("/missing"):
            self.send_response(404); self.end_headers(); return
        start = 0
        rng = self.headers.get("Range")
        if rng:
            start = int(rng.split("=")[1].split("-")[0])
            self.send_response(206)
            self.send_header("Content-Range", f"bytes {start}-{len(PAYLOAD)-1}/{len(PAYLOAD)}")
        else:
            self.send_response(200)
        body = PAYLOAD[start:]
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        cut = type(self).fail_after
        if cut is not None and type(self).calls == 1:
            self.wfile.write(body[:cut]); self.wfile.flush()
            self.connection.close()
            return
        self.wfile.write(body)


@pytest.fixture
def http_server():
    RangeHandler.calls = 0
    RangeHandler.fail_after = None
    srv = ThreadingHTTPServer(("127.0.0.1", 0), RangeHandler)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    yield f"http://127.0.0.1:{srv.server_address[1]}", RangeHandler
    srv.shutdown()


@pytest.fixture(autouse=True)
def _no_proxy(monkeypatch):
    for k in ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("NO_PROXY", "127.0.0.1,localhost")
