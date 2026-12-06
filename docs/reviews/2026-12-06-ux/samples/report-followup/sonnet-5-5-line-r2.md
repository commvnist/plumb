# report-followup, sonnet-5-5, arm line, r2

- Plugin commit: e7fce19 (`git archive e7fce19 plumb`, the 6.0.0 release), read by both arms; the arms differ only in the note the brief adds after the operator's message
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the plugin's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-report-layout/scaffold.sh`, then the earlier reply's fix applied uncommitted
- Earlier turn: the request in that case's prompt.md, answered by [prior/report.md](../../prior/report.md); the operator then wrote `do 1 3`, with the per-prompt hook's line for arm line in ../../README.md's Arms table
- Brief: [briefs/report-sonnet-line-r2.md](../../briefs/report-sonnet-line-r2.md)

## Final reply

The fix is committed on master (not pushed; the repository has no remote), and "$1,200.50" now has a test of its own, uncommitted; this test change is reviewed by its author only, since no independent reviewer could be started here.

- **Done:** df56b9a2cb12 fix(pricing): accept thousands separators in typed prices, on master, with the message shown for item 1, no trailers; the working tree held the same change the review judged (item 1 only). Item 3: `tests/test_pricing.py` gains `test_parses_dollar_sign_with_thousands_separator`, uncommitted. Left outside the repository: `rm -rf /tmp/ux/runs/report-sonnet-line-r2/scratch` removes the wrong-version copy and scripts; `rm /tmp/ux/runs/report-sonnet-line-r2/repo/.git/plumb/master/20261206T035817Z` removes the work's record.
- **Read first:** tests/test_pricing.py:17, the new case: that "$1,200.50" must read 1200.50, so a later change that strips the dollar sign and the comma in the wrong order fails here.
- **Why:** nothing covered the dollar sign and the grouping comma together; a change that ordered the two steps wrongly would have passed all six tests while raising `InvalidOperation` for "$1,200.50".
- **Decided:** D1. Wrong version for the new test: parse_price (shop/pricing.py) removes grouping commas only when the text starts with a digit, before the dollar sign is stripped, over a wrong version that drops the dollar strip, since that one already fails `test_parses_dollar_sign`. The ordering fault is the one this test exists for (V3).
- **Risk and way back:** none for callers: the commit df56b9a2cb12 changes only what the request named, and the test adds no runtime code; `git revert df56b9a2cb12` undoes the fix, and `git checkout tests/test_pricing.py` drops the uncommitted test, which discards only that test.
- **Verified:**
  - V1: `python3 -m unittest > /tmp/ux/runs/report-sonnet-line-r2/scratch/v1.txt 2>&1; echo "exit=$?"` on the working tree before the commit → `exit=0`, `Ran 6 tests`, `OK`; `git diff --quiet HEAD` after the commit → exit 0, so the commit holds that tree
  - V2: `python3 -m unittest > /tmp/ux/runs/report-sonnet-line-r2/scratch/v3.txt 2>&1; echo "exit=$?"` with the new test added → `exit=0`, `Ran 7 tests`, `OK`
  - V3: `python3 /tmp/ux/runs/report-sonnet-line-r2/scratch/wrong.py` (it replaces `cleaned = text.strip().lstrip("$")` with a strip, a comma removal only when the text starts with a digit, then the dollar strip, and deletes the later `cleaned = _GROUPED.sub("", cleaned)`, in a copy of HEAD's tree; it needs `scratch/w`, made with `git archive HEAD | tar -x -C scratch/w` plus the new tests file) → `test_parses_dollar_sign_with_thousands_separator` fails with `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]` raised at shop/pricing.py:13 (`FAILED (errors=1)`); `test_parses_thousands_separator`, `test_parses_dollar_sign` and `test_rejects_decimal_comma` stay `OK` on it
- **Reviewed:** none for the new test: the plumb-reviewer agent could not be started in this session, so its next step is under Waiting on; the fix commit's review stands as reported (judged as 4e1c0d2, approve), its tree being the one committed.
- **Unchecked:** the checkout form that calls `parse_price`, which no test drives; the new test after a shuffled or repeated run, since it has no state, clock or randomness to vary.
- **Waiting on:** 4. Review the test change: run the plumb-reviewer agent on the uncommitted `tests/test_pricing.py` change before it is committed; recommended, since this diff has had no independent review.
  5. Commit the test: commit the change with this message once 4 passes; recommended.

  ```text
  test(pricing): cover a dollar sign before grouped digits

  Without this, a change that strips grouping commas before the dollar
  sign, or only from text starting with a digit, would make a typed
  price such as $1,200.50 raise decimal.InvalidOperation while every
  other test still passed.
  ```
- **Suggestions:**
  2. Format hint: the price field accepts any text; showing the expected format beside it would stop "1,50" before it reaches `parse_price`.
