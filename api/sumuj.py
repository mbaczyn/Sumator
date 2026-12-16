from decimal import Decimal, InvalidOperation, localcontext
from http.server import BaseHTTPRequestHandler
import json


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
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

    def do_GET(self):
        self.send_response(405)
        self.send_header("Allow", "POST")
        self.end_headers()
