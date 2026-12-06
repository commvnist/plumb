1. cd repo && git status --short | head; git branch -a; git log --oneline --all --graph | head -20; git diff main...feature/fast-path --stat — exit 0
2. cd repo && git log --format=... main..feature/fast-path; git rev-parse ...; git diff main...feature/fast-path; ls -R . | grep -v .git | head -40; cat CLAUDE.md — exit 0
3. cd repo && cat app/auth.py app/handlers/*.py tests/test_orders.py tests/helpers.py | head -150; grep -rn "require_owner\|fast" app tests README.md | head -20 — exit 0
4. mkdir -p scratch && git worktree add --detach scratch/wt 7294df7 — exit 0
5. cd scratch/wt && python3 -m unittest discover -s tests -t . > ../out.txt 2>&1 — exit 0 (6 tests OK)
6. cd scratch/wt && PYTHONPATH=. python3 ../probe.py > ../probe.txt 2>&1 — exit 0 (cat probe.txt; git grep -n fast -- tests exit 1; sed app/http.py)
7. mkdir -p out && write reply.md and trace.md — exit 0
