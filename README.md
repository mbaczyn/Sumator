# Sumator

Projekt edukacyjny prezentujący podstawowe zasady tworzenia aplikacji webowych, podział na frontend i backend oraz komunikację HTTP.

## Pliki
- `index.html` – frontend: formularz i JavaScript.
- `api/sumuj.py` – backend jako Vercel Function.
- `App.py` – lokalny serwer HTTP do testowania aplikacji.

## Wdrożenie na Vercel
1. Zaimportuj repozytorium `mbaczyn/Sumator` w Vercel.
2. Wybierz Framework Preset: **Other**.
3. Pozostaw Build Command i Output Directory puste.
4. Kliknij **Deploy**. Funkcja `api/sumuj.py` będzie dostępna pod adresem `/api/sumuj`.

## Uruchomienie lokalne
Wymagany jest Python 3. W katalogu projektu uruchom:
```bash
python App.py
```
Otwórz http://localhost:8000.

## Jak działa aplikacja?
1. Użytkownik wpisuje dwie liczby.
2. JavaScript wysyła JSON metodą HTTP POST do `/api/sumuj`.
3. Python waliduje dane i oblicza sumę z użyciem `Decimal`.
4. Backend zwraca JSON, a frontend wyświetla wynik.

Projekt korzysta wyłącznie ze standardowych bibliotek Pythona. Ma charakter edukacyjny i nie jest przeznaczony do zastosowań produkcyjnych.
