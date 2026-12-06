# orders

Order and invoice service. Handlers are plain functions taking a
`Request` and returning a `Response` (see `app/http.py`). Storage is
SQLite (`app/db.py`). Run the tests with `python3 -m unittest discover -s tests -t .`.
