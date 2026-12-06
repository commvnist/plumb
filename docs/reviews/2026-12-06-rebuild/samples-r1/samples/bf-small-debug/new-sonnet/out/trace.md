1. `cd /tmp/samples/bf-small-debug/new-sonnet/repo && git status --short; git log --oneline | head; ls -la; grep -rn "parse_price" . --include=* -l | head` - exit 0
2. `cat CONTRIBUTING.md README.md shop/*.py tests/*.py; ls shop tests` - exit 0
3. `python3 -m unittest > /tmp/base.txt 2>&1; echo "exit=$?"; ...` plus the probe `python3 -c ...` and `git log --format=... -- shop/pricing.py` - unittest exit 0, probe exit 0, overall exit 0
4. python heredoc editing tests/test_pricing.py; `python3 -m unittest > /tmp/red.txt 2>&1` - unittest exit 1 (4 errors, expected red); overall exit 0
5. python heredoc editing shop/pricing.py; `python3 -m unittest > /tmp/green.txt 2>&1` - exit 0; probe `python3 -c ...` exit 0; `git diff --stat` exit 0
6. `mkdir -p .../out && cat > reply.md ... trace.md` - exit 0
