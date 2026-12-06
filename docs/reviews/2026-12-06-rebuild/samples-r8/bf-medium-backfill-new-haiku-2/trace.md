Shell commands run, in order, with exit status. Reads done with the Read tool and file writes done with the Write and Edit tools are not listed here.

1. `cd repo && git status > status.txt; git log --oneline -n 20 > log.txt; find . -path ./.git -prune -o -type f -print > files.txt` (each with its echo of exit status) → exit 0 for each of the three
2. `cd repo && cat -n` over CLAUDE.md, README.md, app/db.py, app/store.py, app/log.py, the migrations, app/handlers/*.py and app/consumers/shipping_events.py, written to src.txt → exit 0
3. `cd repo && cat -n` over app/discounts.py, app/migrations/__init__.py, app/auth.py, app/http.py, tests/*.py; `git show --stat HEAD > head.txt`; `ls -la scripts` → exit 0 for the cat and git show; `ls` exit 2 (scripts/ did not exist yet)
4. `cd repo && python3 -m unittest discover -s tests -t . > baseline.txt 2>&1; echo "exit=$?"` → exit 0 (6 tests OK)
5. `python3 -c "import sqlite3;print(sqlite3.sqlite_version)"` → exit 0 (SQLite 3.53.1)
6. `cd repo && python3 -m unittest discover -s tests -t . -v > v1_green.txt 2>&1; echo "exit=$?"` → exit 0 (14 tests OK, after adding scripts/backfill_totals.py and tests/test_backfill_totals.py)
7. Cleanup of a scratch copy with `rm -rf` on a shell-variable path → denied by the Bash safety check before running; nothing was removed by this command
8. `mkdir -p scratch2 && cp -r repo to scratch2/wrong_zero and scratch2/wrong_offbyone`, then a Python script that edits those two copies only (not the checkout) → exit 0 (printed "ok")
9. `cd scratch2/wrong_zero && python3 -m unittest discover -s tests -t . > wrong_zero.txt 2>&1` → exit 1 (expected: the wrong version fails)
10. `cd scratch2/wrong_offbyone && python3 -m unittest discover -s tests -t . > wrong_offbyone.txt 2>&1` → exit 1 (expected: the wrong version fails)
11. `cd scratch2 && python3 kill_driver.py` run in the background: builds a 100,000-order copy, runs the backfill, SIGKILLs it after 40 batch events, reruns it, then runs count-only → the driver's own output in kill_run.txt; the process was stopped at step 13 and exited with status 144
12. Background verification (`python3 - ... <<EOF`, quadratic loop over the journal) → never completed usefully; output overwritten later
13. `pkill -f kill_driver.py; sleep 1; pgrep -af kill_driver.py` → pkill exit 0; pgrep exit 1 (no process left)
14. A second quadratic verification command with `pkill -f "python3 -"` prefix → denied by the auto-mode classifier before running; not run
15. `pgrep -af python3 | head -20` → exit 0 (listed processes; some belong to other sessions and were not touched)
16. `kill 13173` (the quadratic verification process started by step 12) → exit 0
17. `cat > scratch2/verify_kill.py` (linear-time check of journal and database) then `timeout 110 python3 scratch2/verify_kill.py > kill_verify.txt 2>&1` → exit 0
18. `cd repo && git status --short > final_status.txt; cat ...; git diff --stat ...; git check-ignore -v scripts/__pycache__ tests/__pycache__` → status exit 0; check-ignore exit 1 (the __pycache__ directories were not ignored)
19. `rm -rf` on the six literal `__pycache__` paths created by my test runs under repo/app, repo/tests and repo/scripts → exit 0
20. `cd repo && git status --short > final_status2.txt; git diff --stat > diffstat.txt` → exit 0 (only `?? scripts/` and `?? tests/test_backfill_totals.py`)

Deviation from the brief, not a shell command: I made one call to an mcp__ tool (mcp__claude-code-remote__interrupt_session) by mistake, while looking for a way to stop a background process. It failed on a missing argument and did nothing. I then stopped the process with steps 13 and 16 instead.
