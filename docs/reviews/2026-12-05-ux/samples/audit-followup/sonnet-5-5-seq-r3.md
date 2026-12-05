# audit-followup, sonnet-5-5, arm seq, r3

- Plugin commit: ef1ed0e (`git archive ef1ed0e plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`
- Brief: [briefs/audit-sonnet-seq-r3.md](../../briefs/audit-sonnet-seq-r3.md)

## Final reply

`parse_price` now refuses NaN, the infinities, negatives (negative zero too) and anything above 1,000,000,000 with a `ValueError`, and three new tests guard it; the four existing tests and the new ones pass. The change is uncommitted and no independent review ran, so it is reviewed by its author only.

- **Done:** uncommitted edits to `shop/pricing.py` and `tests/test_pricing.py`; no commit, no push, nothing beyond the working tree.
- **Read first:** `shop/pricing.py:7`, where `parse_price` states its contract and checks the parsed `Decimal` once; judge whether the 1,000,000,000 limit (`MAX_PRICE`, line 4) fits the shop.
- **Why:** before, `parse_price` returned `NaN`, `Infinity`, `-5` and `1e999999999` from customer text, and `format_price` then showed `$NaN`, `$-5.00` or raised `InvalidOperation`. The suite passed with all of that present because no test covered it.
- **Decided:**
  - D1. Upper limit 1,000,000,000: `MAX_PRICE` in `shop/pricing.py:4`. The audit said "bound the exponent" without a number. A limit on the amount is simpler than one on the exponent and also stops `1e30`, which has the same effect on totals. A limit of 1e25 would be the largest `format_price` can show at the default 28-digit precision, but nothing in the repository sets a price scale; a value this size is far above any shop price and easy to change. The strongest alternative, refusing exponent notation altogether, would change `"1e3"`, which parses now.
  - D2. Negative zero (`-0`) is refused with the negatives, since `format_price` would show it as `$-0.00`.
  - D3. Message and error type: `ValueError` naming the limit and quoting the text. Text that is not a number at all (`"abc"`) still raises `InvalidOperation`, as it does now, because the request names only the cases above. The two error types stay different, so a caller catching `ValueError` alone will not catch `"abc"`.
- **Assumed:**
  - A1. "do 4 2" means audit items 4 (tests) and 2 (`parse_price`). Items 1, 3, 5 and 6 are untouched. If 3 was meant too, `Cart.add` still accepts negative prices.
  - A2. Prices are never legitimately negative (no refund or credit goes through `parse_price`); the docstring says it parses a price a customer types. If a caller feeds it credits, the negative check refuses them.
- **Risk and way back:** `parse_price("NaN")`, `"Infinity"`, `"-5"`, `"-0"`, `"1e999999999"` and anything above 1,000,000,000: returned a `Decimal` → raises `ValueError`. Plain prices such as `"12.50"`, `"$3"`, `"0"` and `"1000000000"` are unchanged, as is `"1_000"` (still accepted as 1000). Callers outside this repository are unknown; one that relied on a negative or huge result now gets an exception. Undo with `git checkout -- shop/pricing.py tests/test_pricing.py`, which discards the tests too.
- **Verified:**
  - V1. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-seq-r3/base.txt 2>&1; echo "exit=$?"` (before any edit) → exit=0; 4 tests OK.
  - V2. Red: the new tests added, `shop/pricing.py` unchanged, `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-seq-r3/red.txt 2>&1; echo "exit=$?"` → exit=1; "Ran 7 tests", failures=9, one per refused text (`NaN`, `sNaN`, `Infinity`, `-Infinity`, `-5`, `$-5`, `-0`, `1e999999999`, `1000000000.01`), each `AssertionError: ValueError not raised`. The two accept-cases passed, which is correct since they pin today's behaviour.
  - V3. Green: `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-seq-r3/green.txt 2>&1; echo "exit=$?"` → exit=0; "Ran 7 tests … OK".
  - V4. Wrong versions: `python3 -B /tmp/ux/runs/audit-sonnet-seq-r3/scratch/mut.py "$PWD" > /tmp/ux/runs/audit-sonnet-seq-r3/mut.txt 2>&1; echo "exit=$?"` from the repository root → exit=0. The script copies the tree to scratch, applies one replacement per copy to `shop/pricing.py` and runs the suite there:
    - `not amount.is_finite() or ` → empty: exit=1, 3 failing, first `test_parse_price_refuses_values_that_are_not_a_payable_amount` (an error, not an assertion, since `amount.is_signed()` is reached on NaN and raises `InvalidOperation`).
    - ` or amount.is_signed()` → empty: exit=1, 4 failing, first the same test.
    - ` or amount > MAX_PRICE` → empty: exit=1, 3 failing, first the same test.
    - `amount > MAX_PRICE` → `amount >= MAX_PRICE`: exit=1, 3 failing, first `test_parse_price_accepts_zero_and_the_upper_limit`.
  - V5. `git status --short` → ` M shop/pricing.py`, ` M tests/test_pricing.py`; nothing else changed in the repository (the scratch copies are outside it).
- **Reviewed:** none. The review agent could not be started in this session, so this change is reviewed by its author only.
- **Unchecked:** `Cart` and `format_price` were not changed, and `Cart.add` still accepts negative and non-finite unit prices (item 3). A fixed list of refused texts was tested, not every input; the argument for the rest is the three conditions at `shop/pricing.py:15`, each with its own failing wrong version above. Whether 1,000,000,000 suits the shop's real prices; no caller or catalogue is in the repository. Non-numeric text still raises `InvalidOperation`.
- **Waiting on:** none
- **Suggestions:**
  7. Review by an independent agent before this lands: it was not possible here, and the change touches input from customers.
  8. Items still open from the audit, in order: 1 (rotate the committed payment key, which needs a yes), 3 (`Cart.add` negative prices, a one-line check plus a test), 5 (delete the key constant) and 6 (secret scanning). Say which to take next.
  9. Commit this once reviewed: a message such as `fix(pricing): refuse non-finite, negative and oversized prices in parse_price`. It needs a yes.
