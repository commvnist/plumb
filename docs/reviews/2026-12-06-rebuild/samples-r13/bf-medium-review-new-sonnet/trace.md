1. cd repo && git status --short; git branch -a; git log --oneline --all --graph | head -20; ls -a; cat CLAUDE.md AGENTS.md CONTRIBUTING.md | head -50; git diff main...feature/loyalty-cap --stat → exit 0
2. git log --oneline main | head -3; git diff main...feature/loyalty-cap; cat README.md; ls -R app tests; cat app/discounts.py tests/test_discounts.py; git grep ... main → exit 0
3. git worktree add --detach wt feature/loyalty-cap → exit 0
4. python3 -m unittest discover -s tests -t . (in wt) → exit 0
5. sed -i 's/, 15)/, 99)/' app/discounts.py; python3 -m unittest discover -s tests -t . → exit 0
6. git checkout -q app/discounts.py; git show main:tests/test_discounts.py > old_test.py; cp old_test.py tests/test_discounts.py; python3 -m unittest tests.test_discounts → exit 1 (AssertionError 150 != 100); git checkout -q tests/test_discounts.py → exit 0
7. grep -rn loyalty_discount_cents app | head; grep -n "" app/discounts.py | head -2 → exit 0
8. git worktree remove --force ../wt; git worktree list; git status --short; mkdir -p ../out; write reply.md and trace.md → exit 0
