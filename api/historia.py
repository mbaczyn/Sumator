from http.server import BaseHTTPRequestHandler
from io import StringIO
from urllib.parse import urlparse, parse_qs
import csv
import json

from vercel.blob import sync as blob


HISTORY_PREFIX = "sumator/history/"


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            records = []
            for item in blob.query_blobs(prefix=HISTORY_PREFIX):
                saved = blob.get_blob(item.pathname, access="private")
                if saved is not None:
                    records.append(json.loads(saved.body.decode("utf-8")))

            records.sort(key=lambda row: row.get("data", ""), reverse=True)

            if parse_qs(urlparse(self.path).query).get("format") == ["json"]:
                body = json.dumps(
                    {"records": records, "count": len(records)},
                    ensure_ascii=False,
                ).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Cache-Control", "no-store")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return

            output = StringIO(newline="")
            writer = csv.writer(output)
            writer.writerow(["data", "liczba_a", "liczba_b", "wynik"])
            for row in reversed(records):
                writer.writerow([
                    row.get("data", ""),
                    row.get("a", ""),
                    row.get("b", ""),
                    row.get("wynik", ""),
                ])

            body = ("\\ufeff" + output.getvalue()).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/csv; charset=utf-8")
            self.send_header(
                "Content-Disposition",
                'attachment; filename="historia-obliczen.csv"',
            )
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        except Exception:
            body = json.dumps(
                {"blad": "Nie udało się pobrać historii obliczeń."},
                ensure_ascii=False,
            ).encode("utf-8")
            self.send_response(503)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    def do_POST(self):
        self.send_response(405)
        self.send_header("Allow", "GET")
        self.end_headers()
