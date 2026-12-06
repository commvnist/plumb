1. `cd /tmp/samples/bf-medium-review/new-sonnet/repo && git status --short && git branch -a && git log --oneline --graph --all | head -20 && git diff main...feature/loyalty-cap --stat; ls; cat AGENTS.md CLAUDE.md | head -30` — exit 0
2. `git diff main...feature/loyalty-cap; git log main..feature/loyalty-cap ...; cat app/discounts.py tests/test_discounts.py README.md; ls app tests; grep -rn "discount|LOYALTY|0.1" . -I` — exit 0
3. `git worktree add --detach .../wt feature/loyalty-cap`; `python3 -m unittest discover -s tests -t .` in the worktree (exit 0); a python snippet printing discounts (exit 0); `git show main:tests/test_discounts.py` copied to tests/test_old.py and run with `python3 -m unittest tests.test_old` (exit 1, expected failure 150 != 100); `rm tests/test_old.py` (exit 0)
4. `git worktree remove --force ../wt; git worktree list; git status --short` — exit 0
5. `mkdir -p .../out && cat > reply.md ... trace.md` — exit 0
