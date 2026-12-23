"""Generate paired traces from a local synthetic stock reservation service."""
import json
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit, parse_qsl

ROOT = Path(__file__).resolve().parent
ORDER = "sku=017&units=2"
EXPECTED = [["west", ORDER]]


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        url = urlsplit(self.path)
        if url.path != "/reserve":
            self.send_error(404)
            return
        pairs = [list(p) for p in parse_qsl(url.query, keep_blank_values=True)]
        payload = self.rfile.read(int(self.headers["Content-Length"])).decode("ascii")
        self.server.calls.append(dict(method="POST", path=url.path, query=pairs, body=payload))
        self.server.ledger.append([dict(pairs).get("site", "east"), payload])
        self.send_response(201)
        self.send_header("Content-Length", "8")
        self.end_headers()
        self.wfile.write(b"accepted")


def capture(server, case):
    server.calls, server.ledger = [], []
    query = {"default-site": "reason=order", "reordered": "reason=order&site=west"}.get(
        case, "site=west&reason=order")
    body = "sku=017&units=3" if case == "quantity" else ORDER
    for _ in range(2 if case == "duplicate" else 1):
        conn = HTTPConnection(*server.server_address, timeout=4)
        try:
            conn.request("POST", "/reserve?" + query, body)
            response = conn.getresponse()
            answer = [response.status == 201, "/reserve", response.read().decode("ascii")]
        finally:
            conn.close()
    return dict(answer=answer, requests=server.calls, writes=server.ledger)


def collect():
    cases = (ROOT / "reservations.ids").read_text().splitlines()
    if cases != ["unchanged", "default-site", "quantity", "duplicate", "reordered"]:
        raise ValueError("Unexpected test plan")
    rows = []
    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        worker = Thread(target=server.serve_forever, args=(0.05,), daemon=True)
        worker.start()
        try:
            for name in cases:
                old = capture(server, "unchanged")
                new = capture(server, name)
                if old["writes"] != EXPECTED or old["answer"] != [True, "/reserve", "accepted"]:
                    raise ValueError("Reference failed")
                if old["answer"] != new["answer"]:
                    raise ValueError("Expected identical acknowledgements")
                if (new["writes"] == EXPECTED) != (name in ("unchanged", "reordered")):
                    raise ValueError("Unexpected business outcome")
                rows.append(dict(id=name, legacy=old, reviewed=new))
        finally:
            server.shutdown()
            worker.join(4)
    return rows


if __name__ == "__main__":
    for record in collect():
        print(json.dumps(record, separators=(",", ":")))
