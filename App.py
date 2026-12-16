from decimal import Decimal, InvalidOperation, localcontext
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/":
            self.send_error(404)
            return
        page = Path(__file__).with_name("index.html").read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(page)))
        self.end_headers()
        self.wfile.write(page)

    def do_POST(self):
        if self.path != "/api/sumuj":
            self.send_error(404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 4096:
                raise ValueError("Nieprawidłowe dane.")
            data = json.loads(self.rfile.read(length))
            numbers = [Decimal(str(data[key]).strip().replace(",", ".")) for key in ("a", "b")]
            if not all(n.is_finite() and len(n.as_tuple().digits) <= 100 and abs(n.adjusted()) <= 100 for n in numbers):
                raise ValueError("Podaj poprawne liczby.")
            with localcontext() as context:
                context.prec = 210
                result = {"wynik": str(numbers[0] + numbers[1])}
            status = 200
        except (ValueError, KeyError, TypeError, InvalidOperation, json.JSONDecodeError):
            result = {"blad": "Podaj dwie poprawne liczby."}
            status = 400
        body = json.dumps(result, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    print("Otwórz http://localhost:8000 (Ctrl+C kończy działanie)", flush=True)
    HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
