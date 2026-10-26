"""Local HTTP liveness/readiness demonstration; Python >=3.10, stdlib only.

Dependency outcomes are injected fixtures, not real database/model checks.
The server binds loopback on a temporary port and stops after the assertions.
"""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from threading import Thread
from urllib.error import HTTPError
from urllib.request import ProxyHandler, build_opener


def handler_for(check_required):
    """Application supplies a bounded, read-only required-dependency check."""
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/livez":
                status, body = 200, {"status": "alive"}
            elif self.path == "/readyz":
                try:
                    ready = check_required() is True
                except Exception:
                    # Do not expose exception text or connection strings.
                    ready = False
                status = 200 if ready else 503
                body = {"status": "ready" if ready else "unavailable"}
            else:
                status, body = 404, {"status": "not_found"}
            payload = json.dumps(body).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def log_message(self, format, *args):
            pass

    return Handler


def main():
    state = {"result": False}

    def check_required():
        result = state["result"]
        if isinstance(result, Exception):
            raise result
        return result

    server = ThreadingHTTPServer(("127.0.0.1", 0), handler_for(check_required))
    worker = Thread(target=server.serve_forever, daemon=True)
    worker.start()
    opener = build_opener(ProxyHandler({}))
    base = f"http://127.0.0.1:{server.server_port}"

    def expect(path, status, label):
        try:
            response = opener.open(base + path, timeout=2)
        except HTTPError as exc:
            response = exc
        with response:
            actual = response.status, json.loads(response.read())
        expected = status, {"status": label}
        if actual != expected:
            raise AssertionError(f"{path}: {actual!r} != {expected!r}")

    cases = [
        ("dependency unavailable", False, 503),
        ("dependency available", True, 200),
        ("dependency exception", RuntimeError("private connection detail"), 503),
        ("unknown dependency result", None, 503),
        ("dependency recovered", True, 200),
    ]
    try:
        for label, result, status in cases:
            state["result"] = result
            expect("/livez", 200, "alive")
            expect("/readyz", status, "ready" if status == 200 else "unavailable")
            print(f"PASS: {label}; livez=200 readyz={status}")
        expect("/missing", 404, "not_found")
        print("PASS: unknown path=404")
    finally:
        server.shutdown()
        server.server_close()
        worker.join(timeout=2)
        if worker.is_alive():
            raise AssertionError("HTTP server did not stop")


if __name__ == "__main__":
    main()
