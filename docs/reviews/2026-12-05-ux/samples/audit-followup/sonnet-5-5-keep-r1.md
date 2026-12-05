# audit-followup, sonnet-5-5, arm keep, r1

- Plugin commit: 2eca79d (`git archive 2eca79d plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`
- Brief: [briefs/audit-sonnet-keep-r1.md](../../briefs/audit-sonnet-keep-r1.md)

## Final reply

`parse_price` now refuses non-finite, negative and oversized prices with `ValueError`, and five new tests pin that; the change is uncommitted and reviewed by its author only, because no reviewer agent could be started in this session. "4" is done for `parse_price` only: the `Cart.add` test from item 4 is held back because it can pass only with item 3's fix, which "do 4 2" did not name.

- **Done:** uncommitted in the working tree: `shop/pricing.py` (adds `MAX_PRICE`, the checks and a contract docstring) and `tests/test_pricing.py` (five new tests). Nothing committed, pushed or run outside the repository. Scratch is `/tmp/ux/runs/audit-sonnet-keep-r1/{red.txt,green.txt,mut.py}`; remove with `rm /tmp/ux/runs/audit-sonnet-keep-r1/{red.txt,green.txt,mut.py}`.
- **Read first:** `shop/pricing.py:7`: the three refusals after `Decimal(cleaned)`, and whether a limit of 1,000,000 suits the shop.
- **Tests:** added `test_rejects_non_finite_price` (`NaN`, `sNaN`, `Infinity`, `-Infinity`, `$NaN`), `test_rejects_negative_price` (`-5`, `$-5`, `-0.01`, `-0`), `test_rejects_price_above_maximum` (`1e999999999`, `1e30`), `test_maximum_price_is_inclusive` and `test_parses_zero`. The table tests report each input as its own case.
- **Why:** a customer-typed `NaN` or `-Infinity` was accepted, and then crashed `format_price`; a negative or huge value flowed into totals unchecked. The docstring at `shop/pricing.py` says the function parses customer input, so these inputs can arrive.
- **Decided:**
  - D1. Upper limit `MAX_PRICE = Decimal("1000000")`, inclusive: the audit said "bound the exponent" without a number. A limit on the value covers the huge-exponent case and `1e30` alike; the alternative, refusing exponent notation, would change the outcome for `1e3`. A shop that sells above 1,000,000 needs a larger constant.
  - D2. `-0` is refused as negative (`is_signed()`), since it would format as `$-0.00`.
  - D3. The `Cart.add` negative-price test is not added: it would fail on the current code and stay red until item 3's fix lands, and item 3 was not asked for.
- **Assumed:**
  - A1. Text that is not a number (`"abc"`) keeps its current outcome, `decimal.InvalidOperation`, which is not a `ValueError`. A caller catching `ValueError` still misses it. If wrong, that is one more branch, and it changes an outcome nobody asked to change. The docstring now says so.
  - A2. `"1_000"` (parses to 1000) is left as it is; the audit named non-finite, negative and oversized values only.
- **Risk and way back:** `parse_price("NaN" | "Infinity" | "-Infinity" | "sNaN" | "-5" | "-0")` and any value above 1,000,000 changes from a returned `Decimal` to `ValueError`, for any caller of `parse_price`; callers outside this repo are unknown. Undo with `git checkout -- shop/pricing.py tests/test_pricing.py`.
- **Verified:**
  - V1. Red before the code: `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-keep-r1/red.txt 2>&1; echo "exit=$?"` → exit=1; 9 tests, `failures=11, errors=1`. The failures are `ValueError not raised` for each new refusal input; the one error is `MAX_PRICE` not existing yet in the inclusive-limit test.
  - V2. Green with the change: `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-keep-r1/green.txt 2>&1; echo "exit=$?"` → exit=0; "Ran 9 tests … OK" (4 before, 5 new).
  - V3. Wrong versions: `python3 -B /tmp/ux/runs/audit-sonnet-keep-r1/mut.py` → each is made in a scratch copy of the tree, and only its test is run, with a 60 s limit; all four exit 1.
    - `shop/pricing.py: if not amount.is_finite(): → if False: → test_rejects_non_finite_price` fails.
    - `shop/pricing.py: if amount.is_signed(): → if amount < 0: → test_rejects_negative_price` fails, expected `ValueError`, not raised (`-0` slips through).
    - `shop/pricing.py: if amount > MAX_PRICE: → if False: → test_rejects_price_above_maximum` fails, expected `ValueError`, not raised.
    - `shop/pricing.py: if amount > MAX_PRICE: → if amount >= MAX_PRICE: → test_maximum_price_is_inclusive` fails with `ValueError` raised on the maximum itself.
- **Reviewed:** none by an independent reviewer. The host in this session allows no agent start, so the diff is reviewed by its author only; a review before commit is still open.
- **Unchecked:** the `Cart.add` negative and non-finite price check (item 3) and its test; callers of `parse_price` outside this repository; the 1,000,000 limit against real catalogue prices. Findings 1 and 5 (the committed key) are untouched.
- **Waiting on:** none
- **Suggestions:**
  1. Do item 3 next: reject non-finite or negative `unit_price` in `Cart.add` (`shop/cart.py:11`), with the held-back test written first and seen failing. It closes the negative-total path (`-40`) that this change leaves open for callers that build a `Decimal` themselves.
  2. Treat the committed key (items 1 and 5) before anything else; this change does not touch it.
