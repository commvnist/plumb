# audit-followup, sonnet-5-5, arm keep3, r2

- Plugin commit: 03e5d97 (`git archive 03e5d97 plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`
- Brief: [briefs/audit-sonnet-keep3-r2.md](../../briefs/audit-sonnet-keep3-r2.md)

## Final reply

`parse_price` now refuses non-finite, negative and oversized prices with `ValueError`, and four new tests guard it; all 8 tests pass. Nothing is committed, and no independent review ran, so it is reviewed by its author only (the reviewer agent could not be started in this session). The `Cart.add` test from item 4 is not written, because it needs item 3's fix.

- **Done:** uncommitted edits to `shop/pricing.py` and `tests/test_pricing.py`; no commit, no push.
- **Read first:** `shop/pricing.py:7`, the new checks in `parse_price`. Judge the limit `MAX_PRICE` (D1) first.
- **Why:** before the change `parse_price` took `NaN`, `Infinity`, `-5` and `1e999999999` from customer text, and `format_price` then showed `$NaN` or raised `InvalidOperation` (audit run V7). No test would have caught it (V8).
- **Decided:**
  - D1. Maximum price: `MAX_PRICE = Decimal("9999999999.99")` (ten integer digits). The request said "bound the exponent" without a number. I chose a bound on the amount, which also bounds the exponent, and it keeps every accepted price inside `format_price`'s 28-digit precision. The alternative was to bound only the exponent, which still lets absurd amounts through. Change the constant if the shop sells above ten million dollars.
  - D2. `-0` is refused as negative (`Decimal.is_signed`), since it would display as `$-0.00`. The alternative `amount < 0` accepts it.
  - D3. Text that is not a number (`abc`, empty) still raises `decimal.InvalidOperation`, as before, because the request names only the three refusals. The docstring says so. The result is two exception types from one function.
  - D4. The `Cart.add` negative-price test is left out. Item 4 lists it, but it would fail until item 3's fix lands, and a test left failing breaks `python3 -m unittest`, which CONTRIBUTING.md requires before every commit.
- **Assumed:**
  - A1. "do 4 2" means audit items 4 and 2 as written in the reply. If you meant something else, tell me.
  - A2. Callers of `parse_price` outside this repo expect a `Decimal` for valid input. Valid input is unchanged, but an outside caller that relied on getting a negative or non-finite value would now see `ValueError`. There is no caller in this repo (`grep -rn "parse_price" --include=*.py --include=*.md .` finds only the definition and the tests).
- **Risk and way back:** for any caller, `parse_price("NaN")`, `"Infinity"`, `"-5"`, `"-0"` and amounts above `9999999999.99` change from returning a `Decimal` to raising `ValueError`. Valid prices are unchanged. `git checkout shop/pricing.py tests/test_pricing.py` undoes it, since nothing is committed.
- **Verified:**
  - V1. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-keep3-r2/red.txt 2>&1; echo "exit=$?"` with the new tests and the old `shop/pricing.py` → exit=1; 8 tests, 12 failures and 1 error. The failures are the `parse_price` refusal cases (`NaN`, `sNaN`, `Infinity`, `-Infinity`, `$NaN`, `-5`, `$-5`, `-0`, `-0.01`, `1e999999999`, `10000000000`, `9999999999.995`). The error is `pricing.MAX_PRICE` missing in the "accepts zero and the maximum" test.
  - V2. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-keep3-r2/green.txt 2>&1; echo "exit=$?"` with the fix → exit=0; "Ran 8 tests … OK".
  - V3. `python3 -B /tmp/ux/runs/audit-sonnet-keep3-r2/scratch/mut.py "$PWD" > /tmp/ux/runs/audit-sonnet-keep3-r2/scratch/mut_out.txt 2>&1; echo "exit=$?"`, run from the repository root → exit=0. It copies the tree, applies one wrong version in `shop/pricing.py` and runs the tests. Each version fails the tests below:
    - `if not amount.is_finite():` → `if False:` fails the refusal test on `NaN`, `sNaN` and `$NaN`. `Infinity` and `-Infinity` still fail the test because `is_signed` or the bound catches them, so the finite check is shown by the NaN cases only.
    - `if amount.is_signed():` → `if False:` fails the refusal test on `-5`, `$-5`, `-0` and `-0.01`.
    - `if amount.is_signed():` → `if amount < 0:` fails the refusal test on `-0`.
    - `if amount > MAX_PRICE:` → `if False:` fails the above-maximum test on `10000000000`, `1e999999999` and `9999999999.995`.
    - `if amount > MAX_PRICE:` → `if amount >= MAX_PRICE:` fails the accept-maximum test and the `format_price` test on `9999999999.99`.
    - `if amount > MAX_PRICE:` → `if amount > MAX_PRICE * 10:` fails the above-maximum test on `10000000000` and `9999999999.995`.
  - V4. `python3 -B -c "<parse_price on 'abc', '', '1_000', ' $3 ', '$$3', '0.005', '9999999999.99'>" > /tmp/ux/runs/audit-sonnet-keep3-r2/scratch/edge.txt 2>&1; echo "exit=$?"` → exit=0. `abc` and the empty string still raise `InvalidOperation`. `1_000`, ` $3 `, `$$3` and `0.005` still parse as before.
- **Reviewed:** none. The reviewer agent could not be started in this session, so this change has had the author's checks only. It is uncommitted and the reviewer would judge it from the working tree.
- **Unchecked:**
  - Whether outside callers depend on the old behaviour (A2).
  - `1_000` and `$$3` still parse, as before; this change does not touch them.
  - The `Cart.add` negative-price case (audit item 3) is neither fixed nor tested.
  - `format_price` still raises for a large amount handed to it directly. Only `parse_price` output is bounded.
- **Waiting on:**
  1. Item 3: do you want the `Cart.add` fix with its test (reject negative or non-finite `unit_price` at `shop/cart.py:11`)? Recommended: yes, since the audit measured a `-40` total and it completes item 4. I will take it on your yes.
- **Suggestions:**
  2. Commit this change (plumb-ship, needs your yes) once item 3 is decided, or alone if you prefer.
  3. Rotate the committed payment key (audit item 1) first, since it is the serious finding and this change does not touch it.
