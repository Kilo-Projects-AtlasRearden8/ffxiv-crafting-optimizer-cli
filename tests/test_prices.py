"""Tests for the price fetcher using a purely local HTTP server."""

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from ffxiv_crafting_optimizer.prices import PriceFetcher


class _Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/price?"):
            from urllib.parse import parse_qs, urlparse

            item = parse_qs(urlparse(self.path).query).get("item", [""])[0]
            body = json.dumps({"price": {"Iron Ore": 400, "Coal": 150}.get(item, 0)}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()
    def log_message(self, *args):
        pass


def _start_server():
    server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


def test_fetch_from_endpoint():
    server = _start_server()
    port = server.server_address[1]
    try:
        fetcher = PriceFetcher([{"name": "local", "url": f"http://127.0.0.1:{port}"}])
        assert fetcher.fetch("Iron Ore") == 400
        assert fetcher.fetch("Coal") == 150
    finally:
        server.shutdown()


def test_endpoint_failure_returns_none():
    fetcher = PriceFetcher([{"name": "down", "url": "http://127.0.0.1:1"}] )
    assert fetcher.fetch("Iron Ore") is None
