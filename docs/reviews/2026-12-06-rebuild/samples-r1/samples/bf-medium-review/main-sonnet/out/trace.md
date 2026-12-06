1. `cd repo && git status --short | head; git branch -a; git log --oneline --graph --all | head -20; ls; cat AGENTS.md CLAUDE.md CONTRIBUTING.md | head -50; git diff main...feature/loyalty-cap --stat` - exit 0
2. `git log --oneline --decorate -5; git diff main...feature/loyalty-cap; cat README.md; find app tests -type f; cat app/discounts.py tests/test_discounts.py` - exit 0
3. `grep -rn loyalty|discount ...; git log -3 --format=...; mktemp -d; git worktree add --detach <D>/wt 43c71b5` - exit 0
4. `python3 -m unittest discover -s tests -t .` in worktree - exit 0 (6 tests OK)
5. `sed -i 's/, 15)/, 10)/' app/discounts.py && python3 -m unittest tests.test_discounts` in worktree - exit 0
6. `sed -i 's/, 10)/, 99)/' app/discounts.py && python3 -m unittest tests.test_discounts` in worktree - exit 0
7. `python3 -c "...loyalty_discount_cents for years 7,8,9"` in worktree - exit 0
8. `git worktree remove --force /tmp/rvwt.HtPr/wt; git worktree list; git status --short` - exit 0
9. `mkdir -p .../out` and writing reply.md and trace.md - exit 0
