# audit-followup, haiku-5-5, arm keep3, r2

- Plugin commit: 03e5d97 (`git archive 03e5d97 plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`
- Brief: [briefs/audit-haiku-keep3-r2.md](../../briefs/audit-haiku-keep3-r2.md)

## Final reply

Items 4 and 2 are fixed in the working tree: `parse_price` now refuses NaN, Infinity, negative and oversized prices, `Cart.add` refuses a negative or non-finite `unit_price`, and the suite runs 12 tests, all passing. Nothing is committed. The change was reviewed by its author only, since no independent reviewer could be started in this run.

- **Done:** Uncommitted working-tree change: `shop/pricing.py`, `shop/cart.py`, `tests/test_pricing.py`, and new `tests/test_cart.py`. Nothing was committed, pushed or run against any host. Undo with `git checkout -- shop tests/test_pricing.py && rm tests/test_cart.py`.
- **Read first:** `shop/pricing.py:20` (`require_non_negative_finite`) and `shop/pricing.py:30` (the `MAX_PRICE` check in `parse_price`).
- **Why:** Without the change, `parse_price` returns NaN, Infinity and negative values from customer text, and `Cart.add` accepts a negative price, so a basket can total below zero (verified: `-40`). The new tests fail on the unchanged code and pass after the fix.
- **Decided:**
  - D1. Upper limit `MAX_PRICE = 1000000000000` (10^12): above any shop price and within the 28-digit precision that `format_price` quantizes with. Strongest alternative: a configurable limit or 10^9; not chosen because the request set no number and no deploy setting exists for it. It applies to `parse_price` only; `Cart.add` gets the finite and non-negative check, as finding 3 asked.
  - D2. `-0` is refused as negative (`is_signed()`, not `< 0`), so `"-0"` cannot format as `$-0.00`.
  - D3. `Cart.add` stores `unit_price` unchanged and checks `Decimal(unit_price)`, so integer prices keep working as before.
- **Assumed:**
  - A1. A price of exactly zero is valid and is accepted (`test_parse_price_accepts_zero`, `test_add_accepts_zero_unit_price`). If zero is not a valid price for the shop, change those two tests and the check.
- **Risk and way back:**
  - `parse_price` callers that pass NaN, Infinity, a negative value or a value above 10^12 now get `ValueError` where they got a `Decimal` (or a later `InvalidOperation` on format). Callers outside this repository are unknown.
  - `Cart.add` callers that pass a negative or non-finite price now get `ValueError` at add time, where the price used to be stored.
  - Undo: revert the four files above. Nothing is persisted, so no data needs repair.
- **Verified:**
  - V1. `python3 -B -m unittest -v > ../scratch/red_ut.txt 2>&1; echo "exit=$?"` on the unchanged code, with the new tests → exit=1, 13 failures, each `AssertionError: ValueError not raised` (7 new rejection tests and their subtests); the 4 original tests pass.
  - V2. `python3 -B -m unittest > ../scratch/final_ut.txt 2>&1; echo "exit=$?"` on the fixed code → exit=0, "Ran 12 tests … OK".
  - V3. `python3 -I ../scratch/wrong_versions.py > ../scratch/wrong_versions_out.txt 2>&1; echo "exit=$?"` → exit=0. Control (fixed code) OK. Six wrong versions, each made in a scratch copy, each failing the tests written for it: v1 no finite check (NaN/sNaN errors; NaN reaches the `>` comparison and raises InvalidOperation); v2 no sign check (5 failures); v3 `< 0` instead of `is_signed` (fails the `-0` row only); v4 no upper limit (2 failures); v5 `>=` at the limit (the limit test errors on the refusal); v6 no `Cart.add` check (3 failures). Full output in `../scratch/wrong_versions_out.txt`.
  - V4. Probe on the fixed code, `python3 -B -c "<the probe>" > ../scratch/after_probe.txt 2>&1; echo "exit=$?"` → exit=0. `'NaN'`, `'Infinity'`, `'-5'`, `'1e999999999'` raise ValueError; `'12.50'` → `$12.50`; `'$3'` → `$3.00`; `'0'` → `$0.00`; `Cart.add('gift', -100, 1)` raises ValueError; `Cart.add('x', 1e30, 1)` still succeeds.
  - V5. `grep -rn -E "eval\(|exec\(|pickle|yaml\.load|subprocess|os\.system|shell=True|requests|urllib|open\(" --include=*.py .` → exit=1, no matches (no new risky call introduced).
- **Reviewed:** None. The plumb-reviewer agent could not be started in this run, so this change is reviewed by its author only. Its next step is under Waiting on.
- **Unchecked:**
  - Cart totals for finite prices above 10^12 are still accepted (`Cart.add('x', 1e30, 1)` totals `1.000…E+30`). Finding 3 did not ask for an upper bound, so this is left as found.
  - Text that is not a number still raises `InvalidOperation`, not `ValueError`; underscores still parse (`'1_000'` → `$1000.00`). Neither was in findings 2 or 4.
  - Finding 1 (the committed `PAYMENTS_SECRET_KEY`) was not touched; it needs a separate yes.
  - Callers of `parse_price` and `Cart.add` outside this repository are unknown.
- **Waiting on:**
  - 7. Independent review and commit of the change: start an independent reviewer on the four-file working-tree diff (`git diff` plus `tests/test_cart.py`) before any commit. Recommended: yes to the review, then a commit yes naming the subject line and the files above. Nothing is committed or pushed until you say so.
- **Suggestions:**
  - 8. Reject underscores and non-numeric text in `parse_price` (`'1_000'` currently parses as 1000) and convert the parse failure to `ValueError` with the value named. Prevents customer text that is malformed from being read as a different amount.
  - 9. Add an upper bound on `Cart.add` unit prices to the same check, so a totals figure like `1.000…E+30` cannot reach checkout. Prevents an absurd total being charged.
