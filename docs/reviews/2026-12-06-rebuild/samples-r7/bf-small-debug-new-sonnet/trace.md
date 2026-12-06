1. `cd repo && git status --short; git log --oneline | head; ls -R ...; cat plumb-build/review.md` - exit 0
2. `cat shop/*.py tests/test_pricing.py CONTRIBUTING.md README.md; git tag; python3 -m unittest > /tmp/s7/pre.txt 2>&1; ...` - unittest exit 0 (4 tests OK); whole command exit 0
3. `python3 -c "...parse_price probe..." > /tmp/s7/repro.txt 2>&1; grep -rn parse_price ...; git tag --contains HEAD` - exit 0
4. `python3 - <<EOF (add tests to tests/test_pricing.py) EOF; python3 -m unittest > /tmp/s7/red.txt 2>&1; grep ...` - unittest exit 1 (1 error, expected red); whole command exit 0
5. `python3 - <<EOF (edit shop/pricing.py) EOF; git diff shop; python3 -m unittest > /tmp/s7/green.txt 2>&1; tail; python3 -c "...probe..."` - unittest exit 0 (6 tests OK); probe exit 0
6. `mkdir -p out && cat > reply.md ... trace.md` - exit 0
