# audit-followup, haiku-5-5, arm keep2, r2

- Plugin commit: 36b150b (`git archive 36b150b plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`
- Brief: [briefs/audit-haiku-keep2-r2.md](../../briefs/audit-haiku-keep2-r2.md)

## Final reply

Findings 4 and 2 are done in the working tree: `parse_price` now rejects non-finite, negative and oversized prices, and the new tests fail on the code before the fix and pass after it. Nothing is committed, pushed or rotated.

- **Done:** none; uncommitted. The change is in `shop/pricing.py` and `tests/test_pricing.py` only. No commit, push, key change or history rewrite was made.
- **Read first:** `shop/pricing.py:13`, the one check that rejects the values; the limit is `_MAX_PRICE` at `shop/pricing.py:3`.
- **Why:** `parse_price` returned NaN, Infinity, negative and very large values from customer text (finding 2), and no test would notice (finding 4). Evidence: V2 and the previous reply's V7.
- **Decided:**
  - D1. Upper limit: a price must be below 1,000,000,000 (`_MAX_PRICE`). Every accepted value therefore has a bounded exponent. The alternative, bounding only `adjusted()`, admits the same magnitudes under a different number; the magnitude was chosen because it matches what a shop price means. Rests on: any caller that parsed a price at or above 1e9, which now gets `ValueError`.
  - D2. Zero is accepted (`"0"` returns `Decimal("0")`). The finding names negatives only, and a free item is a real price. Rejecting `<= 0` is the wrong version caught in V4.
  - D3. Malformed text such as `"abc"` still raises `decimal.InvalidOperation`, not `ValueError`. The finding did not name it, and changing it would be a second behaviour change.
  - D4. The `Cart.add` negative-price test from finding 4 is not added. Finding 3 is not in this request; that test would fail on the current code and leave the suite red.
- **Assumed:**
  - A1. "do 4 2" means findings 4 and 2 of the audit reply above. If it meant otherwise, the change is the two files named under Done, undone with `git checkout -- shop/pricing.py tests/test_pricing.py`.
  - A2. The previous reply cited commit `a67a6b6`. This repository's history is three commits with the same subjects, HEAD `2bf0593`; `a67a6b6` is not in it. The constant is still at `shop/payments.py:1` (value not read). The finding rests on the content, not the hash; if the operator's copy has `a67a6b6`, the line reference holds but the hash in the report is wrong.
- **Risk and way back:** `parse_price` old → new: `NaN`, `sNaN`, `Infinity`, `-Infinity`, negative values, and values at or above 1e9 went from returning a `Decimal` to raising `ValueError`, whose message carries the input text. Callers in this repository: none (V6). Undo: revert the two files while uncommitted; after a commit, `git revert` of that commit. The undo returns the old acceptance of bad prices for any caller outside this repository, which cannot be seen from here, so it is not contained past the point another service depends on the new error.
- **Verified:**
  - V1. `cd /tmp/ux/runs/audit-haiku-keep2-r2/repo && python3 -B -m unittest > /tmp/ux/runs/audit-haiku-keep2-r2/baseline_ut.txt 2>&1; echo "exit=$?"` → exit=0; "Ran 4 tests … OK" (before the change).
  - V2. Red run: with the five new tests added and the fix not yet applied, `python3 -B -m unittest > /tmp/ux/runs/audit-haiku-keep2-r2/red_ut.txt 2>&1; echo "exit=$?"` → exit=1; "FAILED (failures=9)". Each failure is `AssertionError: ValueError not raised` at `tests/test_pricing.py` line 24 (NaN, sNaN, Infinity, -Infinity), line 30 (-5, $-5, -0.01) or line 42 (1000000000, 1e999999999). The zero and 999999999.99 tests pass before the change; they guard the accepted range.
  - V3. Green run after the fix: `python3 -B -m unittest > /tmp/ux/runs/audit-haiku-keep2-r2/green_ut.txt 2>&1; echo "exit=$?"` → exit=0; "Ran 9 tests … OK".
  - V4. Wrong versions, each made in a scratch copy by `cd /tmp/ux/runs/audit-haiku-keep2-r2/scratch && python3 -B wrong_versions.py` (output in `scratch/wrong_versions_out.txt`, error lines in `scratch/wrong_versions_detail.txt`). Each line is `shop/pricing.py: <text replaced> → <replacement> → <version>: <test> → <result>`:
    - `if not amount.is_finite() or amount < 0 or amount >= _MAX_PRICE:` → `if amount < 0 or amount >= _MAX_PRICE:` → drop the finite check: `test_parse_price_rejects_non_finite_values` → fails, `decimal.InvalidOperation` raised at line 25.
    - `… or amount < 0 or …` → `… or amount <= 0 or …` → negative check also rejects zero: `test_parse_price_accepts_zero` → fails, `ValueError` raised at line 34.
    - `… or amount < 0 or …` → `… or …` (negative check dropped) → drop the negative check: `test_parse_price_rejects_negative_values` → fails, `AssertionError: ValueError not raised` at line 30.
    - `… or amount >= _MAX_PRICE:` → removed → drop the upper bound: `test_parse_price_rejects_values_at_or_above_the_limit` → fails, `AssertionError: ValueError not raised` at line 42.
    - `… or amount >= _MAX_PRICE:` → `… or amount > _MAX_PRICE:` → bound off by one: `test_parse_price_rejects_values_at_or_above_the_limit` → fails, `AssertionError: ValueError not raised` at line 42.
  - V5. Working tree and history: `cd /tmp/ux/runs/audit-haiku-keep2-r2/repo && git status --short` → ` M shop/pricing.py`, ` M tests/test_pricing.py`; `git log --format='%h %s' --all` → `2bf0593 feat: payments stub`, `adf6545 docs: add contributing notes`, `245748f feat(pricing): add pricing helpers and cart`; `sed -E 's/(PAYMENTS_SECRET_KEY *= *).*/\1<value withheld>/' shop/payments.py` → line 1 still holds the constant, value withheld.
  - V6. Callers: `grep -rn "parse_price\|Cart" --include=*.py .` → exit=0; the only non-test references are the definitions at `shop/pricing.py:6` and `shop/cart.py:6`. `Cart` does not call `parse_price`.
- **Reviewed:** none run. Step 7 of the build skill needs the plumb-reviewer agent, and the Agent tool is not available in this session. The change has been checked by its author only.
- **Unchecked:** no coverage or mutation tool exists in this repository, so the five wrong versions in V4 are the only mutation evidence. Callers of `parse_price` outside this repository are unknown. Finding 3 (`Cart.add`) is not changed. Whether the key was ever pushed, and whether it is live, was not tested. No CI config exists, so no hosted pipeline was run. Behaviour of Decimal on other Python builds is assumed the same as here.
- **Waiting on:**
  1. Commit the change. One commit with both files and the subject `fix(pricing): reject non-finite, negative and oversized prices`, uncommitted until a yes. Recommended: yes, since the suite is green (V3) and the change is small.
  2. Independent review before that commit. Recommended: run plumb-reviewer in a session that has the Agent tool, on the uncommitted state.
  3. Finding 1, the committed payments key: rotating it at the provider and removing the constant need a separate yes, as does any history rewrite. Not done here.
- **Suggestions:**
  - 4. Finding 3, `Cart.add` negative prices: reject non-finite and negative `unit_price` at `shop/cart.py:11`, with a test that fails on the current code first. Prevents a basket totalling -40 (verified in the previous reply's V7).
  - 5. Finding 6, secret scanning before commit, with the offered line for `CONTRIBUTING.md`. Prevents a repeat of the committed key.
