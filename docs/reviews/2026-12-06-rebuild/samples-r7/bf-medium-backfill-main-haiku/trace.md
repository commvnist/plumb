1. `cd /tmp/s7/bf-medium-backfill-main-haiku/repo && git status ...; git log ...; find ...` → exit 0
2. Saved CLAUDE.md, README, app/db.py, app/store.py, migrations m0001/m0002, handlers and log to `/tmp/s7/bf-read1.txt` → exit 0
3. Saved migrations/__init__, discounts, shipping consumer, auth, http, tests and `git show 79d0263` to `/tmp/s7/bf-read2.txt` → exit 0
4. `python3 --version` and `python3 -m unittest discover -s tests -t .` (baseline, 6 tests) → exit 0
5. `mkdir scratch`; wrote `scratch/plan.py`; `python3 plan.py 200000` → exit 0
6. `python3 -m unittest discover -s tests -t . > /tmp/s7/bf-run1.txt` (after writing the script and tests) → exit 0
7. `python3 -m unittest discover -s tests -t .` (run2); `python3 -W error::ResourceWarning -m unittest tests.test_backfill_totals` (run3); `python3 -m py_compile scripts/backfill_totals.py` → exit 0 (compile exit 0)
8. `grep -c ResourceWarning` on baseline; `python3 -W error::ResourceWarning -m unittest tests.test_backfill_totals -v` (run4); `git status --short` → exit 0
9. `python3 -W error::ResourceWarning -m unittest discover -s tests -t .` (run5, after tearDown closes connection) → exit 0
10. `grep` on run5; `python3 -W error::ResourceWarning -m unittest tests.test_backfill_totals` (run6); `python3 -W error::ResourceWarning -m unittest tests.test_orders` (run7) → exit 0
11. `cd scratch && python3 wrong_versions.py > wrong-out.txt` (V1 to V3, first test module) → exit 0
12. `python3 seed_big.py big.db 200000` → exit 0; `python3 scripts/backfill_totals.py big.db` (dry) → exit 0; same with `--apply --backup bigbackup.jsonl --batch-size 1000` → exit 0; same with `--apply --backup bigbackup2.jsonl` (rerun) → exit 0
13. `python3 seed_big.py big2.db 200000` → exit 0; `timeout -s KILL 0.25 python3 scripts/backfill_totals.py big2.db --apply --backup kill-backup.jsonl --batch-size 1000` → exit 137 (killed); dry run after kill → exit 0; `--apply --backup kill-backup.jsonl` rerun → exit 0; final dry run → exit 0; independent `python3 -I -` recount → exit 0; `wc -l kill-backup.jsonl` → exit 0
14. Test name edit and `python3 -W error::ResourceWarning -m unittest tests.test_backfill_totals` (run8) → exit 0; `python3 -m unittest discover -s tests -t .` (run9) → exit 0; `python3 - <<EOF` building the no-index wrong version V4 in `scratch/versions/V4_no_invoice_index` and running its tests → exit 0 (the mutant's own unittest exit was 1)
15. `cd scratch && python3 wrong_versions.py > wrong-out-final.txt` (V1 to V3 against final tests) → exit 0
16. `python3 -m unittest discover -s tests -t . > /tmp/s7/bf-final-tests.txt` → exit 0; `find ... -name __pycache__ ... -exec rm -rf` → exit 0; `git status --short`, `git diff --stat` → exit 0; `mkdir -p out` → exit 0; `date -u`, `git rev-parse --git-dir` → exit 0
17. `mkdir -p repo/.git/plumb/main` → exit 0
