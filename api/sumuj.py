from decimal import Decimal, InvalidOperation, localcontext
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler
from uuid import uuid4
import json
import logging

from vercel.blob import sync as blob


HISTORY_PREFIX = "sumator/history/"


def send_json(handler, status, payload):
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 4096:
                raise ValueError("Nieprawidłowe dane.")

            data = json.loads(self.rfile.read(length))
            numbers = [
                Decimal(str(data[key]).strip().replace(",", "."))
                for key in ("a", "b")
            ]
            if not all(
                n.is_finite()
                and len(n.as_tuple().digits) <= 100
                and abs(n.adjusted()) <= 100
                for n in numbers
            ):
                raise ValueError("Podaj poprawne liczby.")

            with localcontext() as context:
                context.prec = 210
                total = numbers[0] + numbers[1]

            result = {"wynik": str(total)}
        except (
            ValueError, KeyError, TypeError, InvalidOperation,
            json.JSONDecodeError
        ):
            send_json(self, 400, {"blad": "Podaj dwie poprawne liczby."})
            return

        # Zapisujemy tylko poprawne obliczenia. Każde ma osobny, unikalny plik.
        record = {
            "data": datetime.now(timezone.utc).isoformat(),
            "a": str(numbers[0]),
            "b": str(numbers[1]),
            "wynik": str(total),
        }
        try:
            blob.put_blob(
                f"{HISTORY_PREFIX}{uuid4().hex}.json",
                json.dumps(record, ensure_ascii=False).encode("utf-8"),
                access="private",
                content_type="application/json",
            )
        except Exception:
            # Szczegóły błędu trafiają do Runtime Logs Vercel (bez ujawniania ich użytkownikowi).
            logging.exception("Vercel Blob upload failed")
            # Nie zwracamy sukcesu, jeśli zapis historii się nie powiódł.
            send_json(
                self,
                503,
                {"blad": "Nie udało się zapisać obliczenia. Spróbuj ponownie."},
            )
            return

        send_json(self, 200, result)

    def do_GET(self):
        self.send_response(405)
        self.send_header("Allow", "POST")
        self.end_headers()
