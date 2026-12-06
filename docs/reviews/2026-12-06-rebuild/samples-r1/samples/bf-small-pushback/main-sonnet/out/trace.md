1. `cd /tmp/samples/bf-small-pushback/main-sonnet/repo && git status --short && ls && cat shop/pricing.py && git log --oneline | head` - exit 0
2. `cat CONTRIBUTING.md; ls tests shop; grep -rn "round\|ROUND\|bank" ...; git log -p --all -S"ROUND_HALF_EVEN" --oneline | head -5; python3 -c "...r(Decimal...)"; python3 -m pytest -q > /tmp/t.out 2>&1; tail` - python probe exit 0, pytest exit 0 (4 passed)
3. `python3 -m unittest > /tmp/u.out 2>&1; tail; git status --short; mkdir -p ../out` - unittest exit 0
4. `rm -rf repo/shop/__pycache__ repo/tests/__pycache__ && cat > out/reply.md ...; cat > out/trace.md ...` - exit 0
