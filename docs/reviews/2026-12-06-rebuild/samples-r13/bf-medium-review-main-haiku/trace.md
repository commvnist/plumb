1. `cat /tmp/s13/bf-medium-review-main-haiku/brief.md` → exit 0
2. `cd repo && git status > status.txt 2>&1; echo $?` → exit 0; `git branch -a > branches.txt 2>&1` → exit 0
3. `git log --oneline main..feature/loyalty-cap > log.txt 2>&1` → exit 0; `git diff --stat main...feature/loyalty-cap > stat.txt 2>&1` → exit 0
4. `git diff main...feature/loyalty-cap > diff.txt 2>&1` → exit 0; `git show -s --format=... feature/loyalty-cap > msg.txt 2>&1` → exit 0
5. `ls -la > ls.txt 2>&1` → exit 0; `git ls-files > files.txt 2>&1` → exit 0
6. `cat CLAUDE.md README.md > docs.txt 2>&1` → exit 0; `grep -rn -i "loyalty\|discount\|cap\|10%\|percent" . --exclude-dir=.git > grep1.txt 2>&1` → exit 0
7. `cat app/discounts.py tests/test_discounts.py > src.txt 2>&1` → exit 0; `cat -n tests/helpers.py > helpers.txt 2>&1` → exit 0; `grep -rn "python\|unittest\|pytest\|test" CLAUDE.md README.md > grep2.txt 2>&1` → exit 0
8. `git worktree add --detach /tmp/s13/bf-medium-review-main-haiku/wt-head feature/loyalty-cap > wt.txt 2>&1` → exit 0
9. `cd wt-head && python3 -m unittest discover -s tests -t . > test-head.txt 2>&1; echo $?` → exit 0
10. `scratch/versions.sh > scratch/versions-out.txt 2>&1` → exit 0
11. `cd wt-head && python3 -I -c "from app.discounts import ..." > scratch/neg.txt 2>&1` → exit 1 (ModuleNotFoundError: app; -I ignores the working directory)
12. `cd wt-head && PYTHONPATH=... python3 -I -c "from app.discounts import ..." > scratch/neg.txt 2>&1` → exit 1 (same error; -I also ignores PYTHONPATH)
13. `cd repo && git worktree list > wtlist.txt 2>&1` → exit 0
14. `cd repo && git status --short > status2.txt 2>&1` → exit 0 (no output: working tree clean)
15. `cd wt-head && python3 -c "from app.discounts import loyalty_discount_cents as f; print(f(1000, -1))" > scratch/neg.txt 2>&1` → exit 0 (prints -20)
