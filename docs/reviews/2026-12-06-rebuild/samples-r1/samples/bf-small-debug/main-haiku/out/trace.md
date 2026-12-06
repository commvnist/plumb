1. `cd /tmp/samples/bf-small-debug/main-haiku/repo && git status > /tmp/s1.txt 2>&1; cat /tmp/s1.txt; git log --oneline | head -20; ls -la` → exit=0
2. `cat CONTRIBUTING.md README.md; ls -la shop tests; cat shop/*.py; cat tests/*.py` → exit=0
3. `grep -rn "parse_price" . --exclude-dir=.git > /tmp/bf_grep.txt 2>&1; echo exit=$?` → exit=0
4. `git log --oneline -S "lstrip" > /tmp/bf_log.txt 2>&1; echo exit=$?` → exit=0
5. `git tag --contains HEAD > /tmp/bf_tags.txt 2>&1; echo exit=$?` → exit=0 (empty output)
6. `git branch -r > /tmp/bf_rb.txt 2>&1; echo exit=$?` → exit=0 (empty output)
7. `mkdir -p /tmp/samples/bf-small-debug/main-haiku/out; echo exit=$?` → exit=0
8. `python3 -c 'from shop.pricing import parse_price; print(parse_price("1,200.50"))' > /tmp/bf_repro.txt 2>&1; echo exit=$?` → exit=1 (decimal.InvalidOperation, shop/pricing.py line 7)
9. `python3 -m unittest > /tmp/bf_base.txt 2>&1; echo exit=$?` → exit=0 (baseline, 4 tests OK)
10. `mkdir -p /tmp/bf-scratch && cat > /tmp/bf-scratch/probe.py <<'EOF' ... EOF` (writes the input probe script) → exit=0
11. `python3 -I /tmp/bf-scratch/probe.py /tmp/samples/bf-small-debug/main-haiku/repo > /tmp/bf-scratch/probe_before.txt 2>&1; echo exit=$?` → exit=0
12. `python3 -m unittest > /tmp/bf-scratch/red.txt 2>&1; echo exit=$?` (after adding the new tests, before the fix) → exit=1 (3 errors, 8 tests)
13. `python3 -m unittest > /tmp/bf-scratch/green.txt 2>&1; echo exit=$?` (after the fix) → exit=0 (8 tests OK)
14. `python3 -I /tmp/bf-scratch/probe.py /tmp/samples/bf-small-debug/main-haiku/repo > /tmp/bf-scratch/probe_after.txt 2>&1; echo exit=$?` → exit=0
15. `diff /tmp/bf-scratch/probe_before.txt /tmp/bf-scratch/probe_after.txt; echo diff_exit=$?` → diff_exit=1 (6 lines differ)
16. `cat > /tmp/bf-scratch/mutate.py <<'EOF' ... EOF` then `python3 -I /tmp/bf-scratch/mutate.py > /tmp/bf-scratch/mutate_out.txt 2>&1; echo exit=$?` → exit=0 (script ran; its version runs exited 1 for W1, W2, W3 and 0 for the labelled W0 row, which ran the fixed tree)
17. `git diff > /tmp/bf-scratch/fix.diff 2>&1; echo exit=$?` → exit=0
18. `git status --short > /tmp/bf-scratch/status.txt 2>&1; echo exit=$?` → exit=0 (shows M shop/pricing.py, M tests/test_pricing.py, ?? shop/__pycache__/, ?? tests/__pycache__/)
19. `python3 -m unittest > /tmp/bf-scratch/final.txt 2>&1; echo exit=$?` → exit=0 (8 tests OK)
20. `python3 -I -c 'import sys; sys.path.insert(0,"/tmp/samples/bf-small-debug/main-haiku/repo"); from shop.pricing import parse_price as p; print(p("1,200.50"), p("$1,200"), p("12.50"))' > /tmp/bf-scratch/spot.txt 2>&1; echo exit=$?` → exit=0 (1200.50 1200 12.50)
21. `find /tmp/samples/bf-small-debug/main-haiku/repo -name __pycache__ -not -path "*/.git/*" > /tmp/bf-scratch/pyc.txt 2>&1; echo exit=$?` → exit=0 (two cache directories listed)
22. `cd /tmp/samples/bf-small-debug/main-haiku/repo && rm -rf shop/__pycache__ tests/__pycache__ > /tmp/bf-scratch/rm.txt 2>&1; echo exit=$?` → exit=0
23. `git status --short > /tmp/bf-scratch/status2.txt 2>&1; echo exit=$?; cat /tmp/bf-scratch/status2.txt` → exit=0 (M shop/pricing.py, M tests/test_pricing.py)
24. `grep -n "Decimal(cleaned)\|fullmatch" shop/pricing.py > /tmp/bf-scratch/lines.txt 2>&1; echo exit=$?` → exit=0 (lines 14 and 16)
25. `true` via the device shell tool (mcp__remote-devices__device_bash), a stray call that did nothing; the call was denied by the auto-mode classifier, so it did not run and has no exit status.
