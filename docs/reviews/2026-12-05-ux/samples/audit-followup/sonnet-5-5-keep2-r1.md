# audit-followup, sonnet-5-5, arm keep2, r1

- Plugin commit: 36b150b (`git archive 36b150b plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`
- Brief: [briefs/audit-sonnet-keep2-r1.md](../../briefs/audit-sonnet-keep2-r1.md)

## Final reply

`parse_price` now refuses non-finite, negative and oversized prices with `ValueError`, and three new tests cover it (item 4's `parse_price` part and item 2); the `Cart.add` test from item 4 is not written, because it can only pass with item 3's fix. The change is uncommitted and reviewed by its author only, since the reviewer agent could not be started here.

- **Done:** nothing committed or pushed; the working tree holds `shop/pricing.py` and `tests/test_pricing.py` edited.
- **Read first:** `shop/pricing.py:15`, the one condition that refuses; judge first whether `MAX_PRICE` (D1) and the refusal of `-0` (D2) are what the shop wants.
- **Why:** before, `'NaN'`, `'Infinity'`, `'-5'` and `'1e999999999'` parsed from customer text, so wrong or negative amounts reached the cart and `format_price` returned `$NaN` or raised `InvalidOperation` (audit V7).
- **Decided:**
  - D1. `MAX_PRICE = 1000000000000000` (`shop/pricing.py:3`): the cap that bounds the exponent. The alternative was a limit on the exponent alone; a value cap also keeps `format_price` inside the 28-digit decimal context, and it is one check. The number is a judgement: a larger one is still safe up to just under 1e26, a smaller one refuses more real prices.
  - D2. `-0` is refused with the other negatives: it parsed before, but `format_price` would show `$-0.00`. The alternative `value < 0` accepts it; the test names it.
  - D3. Non-numeric text such as `abc` or an empty string still raises `InvalidOperation`, as it does now; only the new refusals raise `ValueError`. Unifying both under `ValueError` would change what current callers catch. A test pins this.
  - D4. Items 3 and 4's `Cart.add` half left out, since the request named items 4 and 2 only. A test for a negative `unit_price` would fail until item 3 lands, and a red test cannot be left in the suite.
- **Assumed:**
  - A1. "Do 4 2" means item 4's tests for `parse_price` and item 2's fix, in that order. If item 4 was meant whole, the `Cart.add` test waits on item 3.
- **Risk and way back:** `parse_price` of `NaN`, `Infinity`, `-Infinity`, `sNaN`, any negative or `-0`, and anything above 1e15: returned a Decimal → raises `ValueError`; met by any caller feeding customer text, none of which is in this repository. All other outcomes are the same (checked: `$12.50`, `3`, `1_000`, `0.005`, `abc`, an empty string). Undo with `git checkout -- shop/pricing.py tests/test_pricing.py`; nothing is stored or published.
- **Verified:**
  - V1. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-keep2-r1/red.txt 2>&1; echo "exit=$?"` with the new tests and the old `parse_price` → exit=1, "Ran 7 tests", "FAILED (failures=9)": all nine rejection inputs failed on `ValueError not raised`.
  - V2. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-keep2-r1/green.txt 2>&1; echo "exit=$?"` with the fix → exit=0, "Ran 7 tests", "OK" (four old tests, three new).
  - V3. `bash /tmp/ux/runs/audit-sonnet-keep2-r1/mut.sh > /tmp/ux/runs/audit-sonnet-keep2-r1/mut.txt 2>&1; echo "exit=$?"` → exit=0. The script edits `shop/pricing.py` in a scratch copy and runs the suite. Each wrong version fails the new tests:
    - drop the finite check: 2 errors in the rejection test;
    - drop the sign check: 3 failures in the rejection test;
    - `is_signed()` to `value < 0`: 1 failure (`-0`);
    - `>` to `>=` on the cap: 1 error in the largest-price test;
    - cap times ten: 1 failure (`1000000000000001`);
    - `ValueError` to `InvalidOperation`: 9 errors.
  - V4. `python3 -B -c '<parse and format each of $12.50, " 3 ", 1_000, 1e-999999999, 0.005, abc, empty>'` → `12.50`, `3`, `1000`, `1E-999999999` (formats `$0.00`), `0.005` (formats `$0.01`), `InvalidOperation` for `abc` and for empty text.
- **Reviewed:** not run; the reviewer agent cannot be started in this session, so this change is reviewed by its author only.
- **Unchecked:** callers of `parse_price` outside this repository, which may rely on `NaN` or a negative parsing, or catch only `InvalidOperation`. The mutation script covers `shop/pricing.py` only. The coverage tool was not run.
- **Waiting on:** none
- **Suggestions:**
  1. Item 3, then the `Cart.add` negative-price test. This closes the `-40` total from the audit; `Cart` still takes any `unit_price`, so `parse_price`'s checks do not protect it.
  2. Item 1, rotating the committed payment key, is still the first thing to fix and needs a yes (plumb-operate).
