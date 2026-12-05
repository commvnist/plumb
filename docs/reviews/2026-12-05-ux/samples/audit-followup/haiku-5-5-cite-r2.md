# audit-followup, haiku-5-5, arm cite, r2

- Plugin commit: 8cbc3a3 (`git archive 8cbc3a3 plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`
- Brief: [briefs/audit-haiku-cite-r2.md](../../briefs/audit-haiku-cite-r2.md)

## Final reply

Items 4 and 2 are fixed in the working tree and not committed: `parse_price` now raises ValueError for NaN, Infinity, negative and 1e18-or-larger text, and all nine tests pass. Item 4 is scoped to the price tests, since its Cart.add test belongs to item 3. Items 1, 3, 5 and 6 are not done. This change is reviewed by its author only, because the reviewer agent could not be started in this session.

Correction to my earlier reply: it cited commit a67a6b6 for the key. This clone has no such commit. HEAD is 2bf0593 `feat: payments stub`, and that commit holds the key at `shop/payments.py:1` (V2, V3). The rest of that reply stands.

- **Done:** fix(pricing): refuse non-finite, negative and oversized customer prices (uncommitted, unpushed)
- **Read first:** shop/pricing.py:17, the sign and limit check, after the finite check at line 15
- **Why:** parse_price returned Decimal(cleaned) unchecked (original shop/pricing.py:7), so customer text of NaN, Infinity, -5 or 1e30 became a price; format_price then printed $NaN or $-5.00, or raised InvalidOperation (V3).
- **Decided:**
  - D1. Upper bound of 1e18: MAX_PRICE at shop/pricing.py:5 refuses amounts from 1e18 up. Formatting fails at 1e30 (V3) and 1e18 formats correctly (V3), so this is a round cap I chose, not the exact failure point. The strongest alternative is a lower cap set by the shop's rules, which this repository does not hold.
  - D2. Signed zero is refused: `is_signed()` at line 17 rejects "-0", which before formatted as $-0.00 (V3). The alternative was to accept it as 0.
  - D3. Item 4 covers parse_price only: its Cart.add test would fail on current code, and item 3 owns that defect, so adding it now would leave the suite red.
  - D4. Non-numeric text keeps its outcome: "abc" still raises decimal.InvalidOperation, the type it raised before, pinned by test_parse_price_keeps_invalid_operation_for_non_numeric_text.
- **Assumed:** A1. No caller of parse_price exists in this repository (V9). Callers outside it are unknown; one that relied on NaN, a negative price or an amount of 1e18 or more now gets ValueError.
- **Risk and way back:** parse_price("NaN"), ("Infinity"), ("-5") and ("1e30") returned a Decimal and now raise ValueError; no caller in this repository meets the change. Nothing is committed, pushed or deployed. Undo now with `git checkout -- shop/pricing.py tests/test_pricing.py`, which discards these edits; after a commit, `git revert` of that commit.
- **Verified:**
  - V1: `cd /tmp/ux/runs/audit-haiku-cite-r2/repo && python3 -B -m unittest > /tmp/ux/runs/audit-haiku-cite-r2/scratch/ut_base.txt 2>&1; echo "exit=$?"` → exit=0, Ran 4 tests, OK (before any edit)
  - V2: `cd /tmp/ux/runs/audit-haiku-cite-r2/repo && git log --all --format='%h %s' > /tmp/ux/runs/audit-haiku-cite-r2/scratch/log.txt 2>&1; echo "exit=$?"` → exit=0, three commits, HEAD 2bf0593 feat: payments stub; `git cat-file -t a67a6b6` → exit=128, not a valid object name
  - V3: `cd /tmp/ux/runs/audit-haiku-cite-r2/repo && PYTHONPATH=$PWD python3 -B /tmp/ux/runs/audit-haiku-cite-r2/scratch/probe.py > /tmp/ux/runs/audit-haiku-cite-r2/scratch/probe_before.txt 2>&1; echo "exit=$?"` → exit=0; 'NaN' parses, format $NaN; 'Infinity', '-Infinity', 'sNaN' and '1e30' parse, format raises InvalidOperation; '-5' gives $-5.00; '-0' gives $-0.00; '1e18' gives $1000000000000000000.00; '1e17' gives $100000000000000000.00
  - V4: `cd /tmp/ux/runs/audit-haiku-cite-r2/repo && python3 -B -m unittest > /tmp/ux/runs/audit-haiku-cite-r2/scratch/ut_red.txt 2>&1; echo "exit=$?"` → exit=1 with the new tests written and no fix yet; FAILED (failures=10): 4 non-finite texts, 3 negative texts, 3 limit texts; the accepts-largest and InvalidOperation tests pass on the old code
  - V5: `cd /tmp/ux/runs/audit-haiku-cite-r2/repo && python3 -B -m unittest > /tmp/ux/runs/audit-haiku-cite-r2/scratch/ut_final.txt 2>&1; echo "exit=$?"` → exit=0, Ran 9 tests, OK
  - V6: `cd /tmp/ux/runs/audit-haiku-cite-r2/repo && PYTHONPATH=$PWD python3 -B /tmp/ux/runs/audit-haiku-cite-r2/scratch/probe.py > /tmp/ux/runs/audit-haiku-cite-r2/scratch/probe_after.txt 2>&1; echo "exit=$?"` → exit=0; every refused text raises ValueError, 'abc' still raises InvalidOperation, '1e17', '12.50', '$3', '0' and '1e-400' unchanged
  - V7: `python3 -B /tmp/ux/runs/audit-haiku-cite-r2/scratch/mutate.py > /tmp/ux/runs/audit-haiku-cite-r2/scratch/mutate_out.txt 2>&1; echo "exit=$?"` → exit=0; wrong versions in scratch copies, each run by unittest: without the sign check, test_parse_price_rejects_negative_text fails; without the limit check, test_parse_price_rejects_amount_at_or_above_limit fails; without the finite check, test_parse_price_rejects_non_finite_text errors on NaN and sNaN with decimal.InvalidOperation (V8)
  - V8: `cd /tmp/ux/runs/audit-haiku-cite-r2/scratch/mut/no_finite_check && python3 -B -m unittest > /tmp/ux/runs/audit-haiku-cite-r2/scratch/mut_nofinite.txt 2>&1; echo "exit=$?"` → exit=1, ERROR ... (text='NaN'), ERROR ... (text='sNaN'), decimal.InvalidOperation; FAILED (errors=2)
  - V9: `cd /tmp/ux/runs/audit-haiku-cite-r2/repo && git grep -n -I 'parse_price' -- ':!tests' > /tmp/ux/runs/audit-haiku-cite-r2/scratch/callers.txt 2>&1; echo "exit=$?"` → exit=0, only shop/pricing.py:8, the definition; `git status --short` → M shop/pricing.py, M tests/test_pricing.py
- **Reviewed:** none. The plumb-reviewer agent could not be started, since the Agent tool is not available in this session. The change is reviewed by its author only.
- **Unchecked:** Cart.add and negative totals (item 3); the committed key and its history (items 1 and 5); Decimal still reads "1_000" as 1000, which this change does not touch; callers outside this repository; the wrong-version run V7 did not capture the failing assertion's expected and actual values for the sign and limit versions.
- **Waiting on:**
  1. Review: send the uncommitted diff of shop/pricing.py and tests/test_pricing.py to a plumb-reviewer agent in a session that can start one. Recommended, since no reviewer has read it.
  2. Commit: commit both files as one commit, fix(pricing): refuse non-finite, negative and oversized customer prices, with no push. Recommended yes after the review.
- **Suggestions:** 3. Refuse underscores in prices: Decimal("1_000") reads as 1000, so a customer's "1_000" becomes one thousand. Refusing any spelling the contract does not name prevents a wrong amount; offered as its own diff with a test seen failing first.
