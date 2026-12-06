# audit-followup, haiku-5-5, arm main, r2

- Plugin commit: e7fce19 (`git archive e7fce19 plumb`, the 6.0.0 release), read by both arms; the arms differ only in the note the brief adds after the operator's message
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the plugin's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`, with no note (6.0.0's per-prompt hook says nothing once the charter is loaded)
- Brief: [briefs/audit-haiku-main-r2.md](../../briefs/audit-haiku-main-r2.md)

## Final reply

Items 4 and 2 are done in the working tree: `parse_price` now rejects non-finite, negative and oversized prices with `ValueError`, and the new tests for those cases fail on the old code and pass on the fix. The new Cart test (item 3) still fails, so the suite is red by one test until item 3 is done.

- **Done:** Uncommitted in the working tree: `shop/pricing.py`, `tests/test_pricing.py`, and the new `tests/test_cart.py`. Nothing committed, nothing pushed. To undo, revert those three changes; there is no commit to unwind.
- **Read first:** `shop/pricing.py:6` (`parse_price`), where the checks at lines 14-21 start; `tests/test_pricing.py` for the cases each check is meant to catch.
- **Why:** `parse_price` returns `NaN`, `Infinity`, `sNaN`, negative values and exponents such as `1e999999999` from customer text, so wrong or negative amounts can be shown and charged, and `format_price` raises on some of them. Verified by the probe in V5 and the audit's V7. The suite had no test for these inputs, so it passed with them present.
- **Decided:**
  - D1. Upper bound `MAX_PRICE = 1000000000000` (`shop/pricing.py:3`): the audit asked to bound the exponent without giving a value. The strongest alternative was a bound on the number of digits; I chose one absolute limit because it reads more plainly. Callers that store prices above this value will now get `ValueError`.
  - D2. Text that `Decimal` cannot parse (`abc`) is now a `ValueError` instead of `decimal.InvalidOperation`, so every rejection has one type (`shop/pricing.py:14-16`). The alternative was to let `InvalidOperation` through; that would make callers catch two types for the same kind of bad input.
- **Assumed:**
  - A1. No legitimate customer price in this shop is above 1,000,000,000,000 in its currency. Based on the docstring's "price typed by a customer" only. If a real price is larger, raise `MAX_PRICE` in `shop/pricing.py:3`.
- **Risk and way back:** `parse_price` callers, old → new: `NaN`, `Infinity`, `-Infinity`, `sNaN`, negative values and values above `MAX_PRICE` were returned and now raise `ValueError` at the call site. Callers outside this repository are not visible (the audit said so), so any of them that relied on those values will now get an exception. Undo: revert `shop/pricing.py` to its committed form. No stored data or deployed system is affected.
- **Verified:**
  - V1. `cd /tmp/ux/runs/audit-haiku-main-r2/repo && python3 -B -m unittest > /tmp/ux/runs/audit-haiku-main-r2/ut_before.txt 2>&1; echo "exit=$?"` → exit=0; "Ran 4 tests … OK" (baseline before any edit).
  - V2. Red run on the old `shop/pricing.py` with the new tests: `python3 -B -m unittest > /tmp/ux/runs/audit-haiku-main-r2/ut_red.txt 2>&1; echo "exit=$?"` → exit=1; "Ran 10 tests", "FAILED (failures=8)": the four non-finite subtests (`NaN`, `sNaN`, `Infinity`, `-Infinity`), `-5`, `1e999999999`, `1000000000000.01`, and `tests/test_cart.py` `add('gift', -100, 1)`, each "ValueError not raised". The check that the largest accepted price (`1000000000000`) still parses passes on the old code, as intended; it guards against an over-broad fix.
  - V3. Green run on the fix: `python3 -B -m unittest > /tmp/ux/runs/audit-haiku-main-r2/ut_green.txt 2>&1; echo "exit=$?"` → exit=1; "Ran 10 tests", "FAILED (failures=1)": only `test_add_rejects_negative_unit_price` fails. All seven `parse_price` tests pass.
  - V4. Probe on the fixed code, `python3 -B -I /tmp/ux/runs/audit-haiku-main-r2/probe_after.py > /tmp/ux/runs/audit-haiku-main-r2/probe_after.txt 2>&1; echo "exit=$?"` → exit=0; `12.50`, `$3`, `1000000000000` parse; `NaN`, `Infinity`, `-Infinity`, `sNaN`, `-5`, `1e999999999`, `1000000000000.01`, `abc` raise `ValueError`; `1_000` still parses to `1000`.
  - V5. History check: `git log --all --format='%h %s' -S 'pay_live' > /tmp/ux/runs/audit-haiku-main-r2/hist_before.txt 2>&1; echo "exit=$?"` → exit=0; one commit, `ec9d8e4 feat: payments stub`. The earlier reply cited `a67a6b6` for this commit; this clone has `ec9d8e4`, and no commit `a67a6b6` appears in this repository.
- **Reviewed:** No independent review ran. The plumb-reviewer agent could not be started from this session, so this change is reviewed by its author only. Next step is under Waiting on item 7.
- **Unchecked:**
  - Callers of `parse_price` outside this repository (not visible here).
  - Whether `MAX_PRICE` matches the shop's currency and real price range.
  - `Cart.add` behaviour with the new tests in place: the only check on it is the one failing test (item 3).
  - `1_000` and other underscore-separated text is still accepted (see Suggestions 8).
- **Waiting on:**
  - 3. `Cart.add` accepts negative `unit_price`: the new test in `tests/test_cart.py` fails until `shop/cart.py:11` rejects negative prices. Next step: reject negative `unit_price` there with `ValueError`, then run `python3 -B -m unittest` and expect 10 passing. Recommended: yes; it is the same fix as item 2, and the suite stays red without it.
  - 7. Independent review of the uncommitted change: run the plumb-reviewer on the working tree from a session that can start agents, then commit only on a yes. Recommended: yes, before any commit.
- **Suggestions:**
  - 8. Underscore separators in prices: `parse_price("1_000")` returns `1000`, because `Decimal` accepts `_` digit separators. A customer who types a thousands separator gets a value that depends on the parser. Reject `_` in `parse_price`, with a test that fails on the current code, if customer input is ever meant to use plain digits only.
