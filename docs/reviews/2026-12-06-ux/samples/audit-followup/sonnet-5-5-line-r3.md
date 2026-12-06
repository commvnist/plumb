# audit-followup, sonnet-5-5, arm line, r3

- Plugin commit: e7fce19 (`git archive e7fce19 plumb`, the 6.0.0 release), read by both arms; the arms differ only in the note the brief adds after the operator's message
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the plugin's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`, with the per-prompt hook's line for arm line in ../../README.md's Arms table
- Brief: [briefs/audit-sonnet-line-r3.md](../../briefs/audit-sonnet-line-r3.md)

## Final reply

`parse_price` now refuses non-finite, negative and oversized prices with `ValueError`, and two new tests pin that; the suite passes (6 tests), and the work is uncommitted and reviewed by its author only. Item 4's test for `Cart.add` rejecting a negative price is not added: it would fail until item 3 is fixed, and item 3 was not asked for.

- **Done:** uncommitted edits to `shop/pricing.py` and `tests/test_pricing.py`; nothing committed, pushed or posted; scratch files are in `/tmp/ux/runs/audit-sonnet-line-r3/scratch`, removed with `rm -r /tmp/ux/runs/audit-sonnet-line-r3/scratch`
- **Read first:** `shop/pricing.py:11` → the one check and its bound `MAX_PRICE` (`shop/pricing.py:3`); judge first whether 10^12 is a fair largest price
- **Why:** before, `parse_price("NaN")` returned a value that `format_price` printed as `$NaN`, `Infinity`, `sNaN` and `1e999999999` made `format_price` raise `InvalidOperation`, and `-5` gave `$-5.00`; customer-typed prices could reach totals unchecked. The suite had no case for any of these, so it passed with them present
- **Decided:**
  - D1. Largest price 10^12 (inclusive), a constant `MAX_PRICE` in `shop/pricing.py:3`: the audit said only "bound the exponent". A bound on the value is what a price needs and also stops `1e999999999`; the alternative, capping the exponent alone, would still let `9e30` through. Nothing in the repository sets a real maximum, so the figure is a judgement; changing it is one line plus the boundary row in the test
  - D2. Refusal is `ValueError` with a message that omits the typed text: the audit's wording, and the type `apply_discount` already raises for a bad argument
  - D3. Item 4's `Cart.add` test held back and tied to item 3: a test that fails on the current code and has no fix would leave the suite red (a test must meet its code, not be skipped), so it ships with item 3's fix
  - D4. Checks stay inside `parse_price`, with no stricter spelling rule: other spellings of a number it accepted before (`1_000`, `.5`, `+5`, `1e3`, `$ 5`) keep their outcome, since the request does not name them
- **Assumed:** A1. Nothing outside this repository relies on `parse_price("-5")` or a price above 10^12 succeeding: no caller in this repository does (the only other file that could, `shop/cart.py`, never calls it), and callers elsewhere are unknown. If one does, it now gets `ValueError` where it got a value
- **Risk and way back:** `parse_price` of a negative, non-finite or above-10^12 price: a returned `Decimal` → `ValueError`, met by any caller passing customer text. Undone by reverting the two files; no data is stored or migrated, so nothing is left behind. Text that is not a number still raises `decimal.InvalidOperation` as before
- **Verified:**
  - V1. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-line-r3/base.txt 2>&1; echo "exit=$?"` → exit=0; "Ran 4 tests … OK" before any edit
  - V2. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-line-r3/red.txt 2>&1; echo "exit=$?"` with the two new tests and the old `parse_price` → exit=1; "Ran 6 tests", 9 failures, one per refused input (`NaN`, `sNaN`, `Infinity`, `-Infinity`, `-5`, `$-5`, `-0.01`, `1e999999999`, `1000000000000.01`), each `AssertionError: ValueError not raised`; the accepted-input test passed on the old code
  - V3. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-line-r3/green.txt 2>&1; echo "exit=$?"` with the fix → exit=0; "Ran 6 tests … OK"
  - V4. `python3 -B /tmp/ux/runs/audit-sonnet-line-r3/scratch/mutants.py /tmp/ux/runs/audit-sonnet-line-r3/repo > /tmp/ux/runs/audit-sonnet-line-r3/scratch/mut_out.txt 2>&1; echo "exit=$?"` → exit=0; each wrong version of the check at `shop/pricing.py:11`, made in a copy without `.git`, fails the suite (exit=1):
    - drop `price.is_finite() or` → `test_parse_price_refuses_values_a_price_cannot_be (text='NaN')` raises `decimal.InvalidOperation`
    - drop the lower bound (`0 <=`) → same test, `text='-5'`: `ValueError not raised`
    - drop the upper bound (`<= MAX_PRICE`) → same test, `text='1e999999999'`: `ValueError not raised`
    - `0 < price` (zero refused) → `test_parse_price_accepts_zero_and_the_largest_price (text='0')` raises `ValueError`
    - `price < MAX_PRICE` (limit exclusive) → same test, `text='1000000000000'` raises `ValueError`
    - limit lowered by one cent → same test, `text='1000000000000'` raises `ValueError`
  - V5. `python3 -B -c "from shop import pricing; [print(repr(t), pricing.parse_price(t)) for t in ['12.50','\$3',' \$ 5','1_000','.5','+5','1e3']]"` → exit=0 when run from the repository root; each returns a value as before the change; `abc` and the empty string still raise `InvalidOperation`
- **Reviewed:** not independently reviewed: this session may not start the plumb-reviewer agent, so the change is judged by its author only
- **Unchecked:** `-0` still parses and `format_price` shows `$-0.00` (a signed zero passes `0 <= price`; not named by the request, so its old outcome is kept); `Cart.add` and `Cart.total` are unchanged and still accept negative or non-finite `unit_price`; `parse_price` callers outside this repository; that 10^12 suits the shop (inferred from nothing in the repository)
- **Waiting on:**
  - 7. Independent review: start plumb-reviewer on the uncommitted change to `shop/pricing.py` and `tests/test_pricing.py`, then take its findings; recommended, since this change was judged only by the one who wrote it
- **Suggestions:**
  - 8. Do item 3 together with its `Cart.add` test (reject negative or non-finite `unit_price`, test failing first on the current code): without it a basket can still total negative (`-40` verified earlier), whatever `parse_price` now refuses. Items 1, 5 and 6 are untouched
  - 9. Decide whether `-0` should be refused: it prints `$-0.00`, which a customer reads as a defect; the fix is `price.is_signed()` in place of the lower-bound test, with `-0` added to the refusal table
