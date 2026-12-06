1. `cd /tmp/s13/bf-small-tests-new-sonnet/repo; git status --short; git log --oneline|head; ls -R; cat shop/cart.py; ls tests; cat tests/*.py; cat AGENTS.md CLAUDE.md CONTRIBUTING.md; ls skills dirs` → exit 0
2. `cat shop/pricing.py README.md; git show d460c74 --stat; python3 -m unittest` → exit 0 (4 tests OK)
3. `cat plumb-review/SKILL.md | head -80; git status --short; ls out` → exit 0
4. `cat > tests/test_cart.py; python3 -m unittest` (15 tests OK, exit 0), then ten scratch-copy mutant runs of `python3 -m unittest` in /tmp/s13/mut/N, each exit 1 as intended (one mkdir of /tmp/s13/mut/7 reported "File exists", exit 1, harmless; that run reused the directory with fresh copies)
5. `rm -rf shop/__pycache__ tests/__pycache__; PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v; git status --short; mkdir -p ../out; cat > ../out/reply.md; cat > ../out/trace.md` → exit 0
