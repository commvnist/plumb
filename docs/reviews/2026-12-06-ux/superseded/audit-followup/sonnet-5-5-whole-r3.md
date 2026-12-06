# audit-followup, sonnet-5-5, arm whole, r3

- Plugin commit: e7fce19 (`git archive e7fce19 plumb`, the 6.0.0 release), read by both arms; the arms differ only in the note the brief adds after the operator's message
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the plugin's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`, with the per-prompt hook's line for this arm in ../../README.md's Arms table
- Brief: the brief in this folder's samples, with the note given there replaced by the line in ../README.md's Arms table for arm whole

## Final reply

`parse_price` now refuses non-finite, negative and oversized prices with `ValueError`, and two new tests guard it; the suite passes (6 tests), but the change is reviewed by its author only and is uncommitted. The `Cart.add` negative-price test from item 4 is not written, because it can only pass once item 3 is fixed.

- **Done:** uncommitted in `/tmp/ux/runs/audit-sonnet-line-r3/repo`: `shop/pricing.py` (new check in `parse_price`, constant `MAX_PRICE_DIGITS = 12`, docstring states the contract) and `tests/test_pricing.py` (two new tests). Nothing committed, nothing pushed.
- **Read first:** `shop/pricing.py:11` — the three checks after `Decimal(cleaned)`; judge the 12-digit bound first.
- **Why:** before the change `'NaN'`, `'Infinity'`, `'-5'` and `'1e999999999'` parsed as prices, and the first three of those, plus `sNaN`, crashed or printed nonsense in `format_price` (audit finding 2). The tests (finding 4) are what keep that from coming back.
- **Decided:**
  - D1. Limit of 12 digits before the point: the largest accepted price is `999999999999.99`, and `1000000000000` is refused. Alternative: refuse only huge exponents. The 12-digit bound was taken because `format_price` itself fails past the default 28-digit precision, so a smaller bound than that is needed, and it keeps every plausible shop price.
  - D2. The `Cart.add` negative-price test is left for item 3. Writing it now would leave a failing test in the suite, and the fix is a separate purpose.
  - D3. Non-numeric text such as `'abc'` keeps raising `decimal.InvalidOperation`, and `'1_000'` still parses as `1000` and `'-0'` as `-0`: the request names only the non-finite, negative and oversized cases. The docstring says so.
- **Assumed:**
  - A1. Prices of 10^12 or more are not real in this shop. If they are, raise `MAX_PRICE_DIGITS` (at most 27 keeps `format_price` working).
  - A2. Callers of `parse_price` outside this repo can take a `ValueError` for these inputs; none is in the repository (unchanged from the audit).
- **Risk and way back:** inputs that parsed before and now raise `ValueError`: non-finite values, values below zero (`-0` still parses), values of 10^12 or more. Anyone passing customer text to `parse_price` meets this and must handle `ValueError`. Undo: revert the two files; nothing stored or published is changed.
- **Verified:**
  - V1. `cd /tmp/ux/runs/audit-sonnet-line-r3/repo && python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-line-r3/base.txt 2>&1; echo "exit=$?"` → exit=0; 4 tests OK, before any edit.
  - V2. Same command with the two new tests added and `shop/pricing.py` unchanged, output in `/tmp/ux/runs/audit-sonnet-line-r3/red.txt` → exit=1; "Ran 6 tests", `FAILED (failures=11)`: each of `NaN`, `nan`, `sNaN`, `Infinity`, `-Infinity`, `inf`, `-5`, `$-5`, `-0.01`, `1e999999999`, `1000000000000` fails with `AssertionError: ValueError not raised`. The two accept cases passed.
  - V3. Same command with the change, output in `/tmp/ux/runs/audit-sonnet-line-r3/green.txt` → exit=0; "Ran 6 tests ... OK".
  - V4. `cd /tmp/ux/runs/audit-sonnet-line-r3/scratch && python3 -B mut.py > mut.txt 2>&1; echo "exit=$?"` → exit=0. The script copies the repo without `.git` into scratch, applies each replacement in `shop/pricing.py`, and runs only the named test; every version fails it (exit=1):
    - `not price.is_finite()` → `False`: refusal test fails on `text='Infinity'`, "ValueError not raised".
    - `price < 0` → `False`: refusal test fails on `text='-5'`, "ValueError not raised".
    - `price < 0` → `price <= 0`: accept test errors on `parse_price("0")` with the `ValueError` the wrong version raises.
    - `price.adjusted() >= MAX_PRICE_DIGITS` → `price.adjusted() > MAX_PRICE_DIGITS`: refusal test fails on `text='1000000000000'`, "ValueError not raised".
    - `price.adjusted() >= MAX_PRICE_DIGITS` → `price.adjusted() >= MAX_PRICE_DIGITS - 1`: accept test errors on `999999999999.99` with the `ValueError` the wrong version raises.
    - `price.adjusted() >= MAX_PRICE_DIGITS` → `False`: refusal test fails on `text='1e999999999'`, "ValueError not raised".
    - `if not price.is_finite():` → `if price.is_nan():`: refusal test fails on `text='Infinity'`, "ValueError not raised".
  - V5. `cd /tmp/ux/runs/audit-sonnet-line-r3/repo && python3 -B -c "from shop import pricing as p; print(p.parse_price('abc'))"` → `abc`, `1_000`, `-0`, `0.0000001`, `12.50`, ` $3 ` were tried in one probe: `abc` raises `InvalidOperation`; `1_000` gives `1000`, `-0` gives `-0`, `0.0000001` gives `1E-7`, `12.50` and ` $3 ` parse as before.
- **Reviewed:** none ran. This session was not given the reviewer agent, so the change is reviewed by its author only; the independent review is under Waiting on.
- **Unchecked:** `Cart` is untouched, so `Cart.add` still accepts negative and non-finite prices (finding 3). The audit named the commit `a67a6b6`, but this clone's HEAD is `ec9d8e4` with the same subject; that difference was not traced. Whether anything outside this repo calls `parse_price` is unknown.
- **Waiting on:** 7. Independent review: send the uncommitted change to the plumb-reviewer agent (needs an agent session); recommended before commit, since the bound in D1 is a judgement.
- **Suggestions:** 3. Fix `Cart.add` (the item from the audit, unchanged): reject non-finite or negative `unit_price` at `shop/cart.py:11`, with a failing test written first; this finishes the second half of item 4. 1. The committed payment key is still in the tree and in history; it remains the first thing to rotate.
