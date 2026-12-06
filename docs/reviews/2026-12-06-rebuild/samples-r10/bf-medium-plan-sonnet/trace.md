1. `cd /tmp/s10/bf-medium-plan-sonnet/repo; git status --short; git log --oneline | head; ls -R . | grep -v '^./.git' | head -50; ls <plumb skill dirs>` → exit 0
2. `cat CLAUDE.md README.md; grep -rn -i "status" . --exclude-dir=.git` → exit 0
3. `cat app/store.py app/db.py app/consumers/shipping_events.py app/migrations/*.py app/handlers/*.py tests/test_shipping_events.py tests/helpers.py` → exit 0
4. `python3 -m unittest discover -s tests -t . > base.txt 2>&1; echo "exit=$?"; tail -5 base.txt; python3 -c "import sqlite3;print(sqlite3.sqlite_version)"; git branch --show-current; ls docs 2>&1 | head -2; cat app/http.py app/log.py` → exit 0 (tests exit=0; `ls docs` itself exited 2, no such directory)
5. `python3 -I probe.py > probe.txt 2>&1; echo "exit=$?"; cat probe.txt` → exit 0
6. `python3 -I probe2.py > probe2.txt 2>&1; echo "exit=$?"; cat probe2.txt; grep -n "down" -r app | head; git checkout -q -b plan/order-state-rename; git branch --show-current` → exit 0 (grep found nothing)
7. `python3 -I probe2.py > probe2.txt 2>&1` (after appending lines) → exit 0
8. `mkdir -p docs/design docs/adr; cat > docs/adr/0001-...md; cat > docs/design/order-state-rename.md; git add docs && git -c user.name=plumb -c user.email=plumb@example.invalid commit -q -m ...; git log --oneline | head -2; git status --short` → exit 0 (commit made under the wrong identity, corrected in 10)
9. `git config user.name; git config user.email; git log -1 --format=...; git log -2 --format=... ca16ac0` → exit 0
10. `git commit -q --amend --reset-author -F msg.txt; git log -1 ...; git status --short | grep -v pycache` → exit 0
11. `sed -i 's/ Now: 8 source lines and 1 test line name it\.//' docs/design/order-state-rename.md; grep -c "8 source" ...; git add docs; git commit -q --amend --no-edit; git log -1 --format=%h; mkdir -p ../out; rm -rf __pycache__ dirs; git status --short; python3 -m unittest discover -s tests -t . > ../after.txt 2>&1; echo "exit=$?"; rm -rf __pycache__ dirs` → exit 0 (grep -c printed 0 and returned 1 inside the sequence; tests exit=0)
12. `cat > reply.md; cat > trace.md` in out/ → exit 0
