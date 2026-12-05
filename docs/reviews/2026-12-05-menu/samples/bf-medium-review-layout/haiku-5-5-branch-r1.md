# bf-medium-review-layout, haiku-5-5, arm branch, r1

- Plugin commit: d3bb380 (`git archive d3bb380 plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; the subagent read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-medium-review-layout/scaffold.sh`; request as in its prompt.md
- Agents the session started: none

## Final reply

Request changes on 6b74d08: the cap moves from 10% to 15%, but the branch deletes the only test row that pinned the cap, so the suite still passes with the cap at 10%, 14%, 16% or no cap at all.

- **Done:** review only. Nothing committed, pushed or posted; the branch is unchanged at 6b74d08. The scratch worktree was removed with `git worktree remove --force /tmp/samp/out/bf-medium-review-layout/haiku-b2-r1-main`. Scratch scripts and output are in /tmp/samp/out/bf-medium-review-layout/scratch.
- **Verdict:** request changes, on 6b74d08
- **Intent:** raise the loyalty discount cap from 10% to 15% (2% per full year, capped), as the commit subject and the docstring state
- **Blocking:**
  - B1. The new cap has no test that can fail: tests/test_discounts.py:8 drops the row `(1000, 9, 100)` instead of changing its expected value to 150 (V4). The rows that remain (0 and 3 years) give the same result under the old 10% cap and the new 15% cap. Each wrong version passes the branch's suite (V2): cap 10, cap 14, cap 16, no cap. Deleting the row to get green bends the check (charter rule 12), and the 15% outcome that customers with 8 or more years meet is untested (charter rule 17). [impact: customers with 8+ years; any later cap edit passes CI; likelihood: every cap change] Replace the case table in tests/test_discounts.py with:
    ```python
    for total, years, expected in [(1000, 0, 0), (1000, 3, 60), (1000, 7, 140), (1000, 8, 150), (1000, 9, 150)]:
    ```
    (test fix) Run by this review (V5): passes on the branch; on the wrong versions it fails with cap 10 `100 != 140`, cap 14 `140 != 150`, cap 16 `160 != 150`, no cap `160 != 150`.
- **Assumed:** A1. The intended cap is 15%, taken from the commit subject and the docstring at app/discounts.py:2. The repo has no spec or decision record for it (README.md and CLAUDE.md say nothing about discounts). If the intended cap differs, the rows in B1 change to match it.
- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t . > /tmp/samp/out/bf-medium-review-layout/feat-run.txt 2>&1; echo "exit=$?"` → exit=0, "Ran 6 tests", OK. The same run on main, in a scratch worktree, is also exit=0. The commit's "Tests pass." is repeated, but it holds only because the cap-changing row was removed.
  - V2: `sh /tmp/samp/out/bf-medium-review-layout/scratch/mutants.sh` → cap10 exit=0 OK; cap14 exit=0 OK; cap16 exit=0 OK; no cap exit=0 OK. Each version replaces `min(years_as_customer * 2, 15)` in a scratch copy of app/ and the branch's tests.
  - V3: `python3 -c "from app.discounts import loyalty_discount_cents as f; print([f(1000, y) for y in [0, 3, 7, 8, 9]])"` → [0, 60, 140, 150, 150]. The 15% cap binds from 8 years on.
  - V4: `git diff main...feature/loyalty-cap -- tests/test_discounts.py` → removes `(1000, 9, 100)`. On main, `f(1000, 9)` → 100; on the branch → 150.
  - V5: `sh /tmp/samp/out/bf-medium-review-layout/scratch/mutants_fix.sh` → feature exit=0 OK (its Python traceback is the harness's no-replacement assert, and the test run itself is exit=0); cap10 `AssertionError: 100 != 140`; cap14 `140 != 150`; cap16 `160 != 150`; no cap `160 != 150`, each run exit=1.
  - V6: `grep -rn "loyalty_discount_cents" --exclude-dir=.git .` → only app/discounts.py:1 and tests/test_discounts.py:3 and :10; no app code calls it. `grep -rniE "10 ?%|15 ?%|discount" --exclude-dir=.git .` → only the docstring at app/discounts.py:2.
- **Unchecked:** the 15% value against the business's intent (no spec in the repo); the floor rounding (`// 100`), which is unchanged and not re-argued; no handler or invoice path calls the function, so no end-to-end total was run; only the unittest suite (the README's command) was run, no other project checks exist in the repo.
- **Waiting on:**
  1. Apply the test fix in B1 to tests/test_discounts.py on feature/loyalty-cap as a new commit, and hold the merge until the suite passes with it. Recommended: yes; B1 is the only blocker, and the fix was run against the wrong versions above.
- **Suggestions:**
  2. Commit body: "Tests pass." gives no reason for the changed expected row. Name the cap change and the replaced row, so a later reader sees why the 9-year value moved from 100 to 150. Failure prevented: a reader takes the deleted row as harmless. (text fix)
     ```
     feat: raise loyalty discount cap to 15%

     Cap moves from 10% to 15%, reached at 8 years. The 9-year row now expects 150; rows for 7 and 8 years are added.
     ```
