1. cd repo && git status --short | head; git ls-files | head -100; ls skills/* — exit 0
2. cd repo && cat CLAUDE.md README.md; grep -rn -i "status" . --exclude-dir=.git | head -80; git log --oneline | head — exit 0
3. cd repo && cat app/store.py app/db.py app/migrations/*.py app/consumers/shipping_events.py app/handlers/orders.py app/discounts.py tests/*.py; grep -rn "ORDER_STATUSES|set_status|status" . --exclude-dir=.git; python3 -m unittest discover -s tests -t . | tail -5 (inner run OK); ls -a; git branch — exit 0
4. cd repo && cat app/http.py app/handlers/invoices.py app/auth.py | head -80; git status --short; ls docs (inner exit 2, no docs dir); sqlite3 --version (inner exit 127, not installed); python3 -c "import sqlite3;print(sqlite3.sqlite_version)" (inner exit 0) — overall exit 0
5. mkdir -p out && write reply.md and trace.md — exit 0
