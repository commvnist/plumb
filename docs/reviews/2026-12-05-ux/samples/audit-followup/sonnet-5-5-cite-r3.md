# audit-followup, sonnet-5-5, arm cite, r3

- Plugin commit: 8cbc3a3 (`git archive 8cbc3a3 plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`
- Brief: [briefs/audit-sonnet-cite-r3.md](../../briefs/audit-sonnet-cite-r3.md)

## Final reply

Items 4 and 2 are done for `parse_price`: it now raises `ValueError` for non-finite, negative and oversized prices, with two new tests, and the suite passes (6 tests). The `Cart.add` test that item 4 also lists is not added, because it can only fail until item 3 is done. The change is uncommitted, and it was reviewed by its author only: the review agent could not be started in this session.

- **Done:** nothing committed or pushed; the working tree holds the change in `shop/pricing.py` and `tests/test_pricing.py`. Nothing was done beyond the working tree.
- **Read first:** `shop/pricing.py:11-12`. Judge first whether `MAX_PRICE` (one trillion) is the right bound.
- **Why:** before the change, `parse_price("NaN")`, `"Infinity"`, `"-5"` and `"1e999999999"` were accepted from customer text, and the last three made `format_price` or a cart total wrong or crash (V-probe in the earlier audit). Now each is refused where the text is parsed.
- **Decided:**
  - D1. Bound of 1000000000000 (`MAX_PRICE`): `shop/pricing.py:5`. Alternative: bound only the exponent (for example `adjusted() > 15`). A value cap states the rule a caller can read and also stops `1000000000001`. The number is a judgement, not from any spec. Changing it is one line plus the test row.
  - D2. Negative zero (`-0`) is refused: it is signed, and `format_price` would show `$-0.00`. Alternative: accept it as zero; the code gives no reason to.
  - D3. Other spellings are left as they are: `1_000` gives 1000, `1e3` gives `1E+3`, `.5` gives 0.5, and `abc` or an empty string still raises `InvalidOperation`, not `ValueError`. The request names only non-finite, negative and oversized values, and every other input keeps today's outcome (V5).
  - D4. Test style: one table test for refusals and one for accepted edges, each row its own subtest (`tests/test_pricing.py`).
- **Assumed:**
  - A1. The repository's HEAD is `2bf0593`, not `a67a6b6` as the audit's V1 and V2 named. The history seems to have been rewritten or re-cloned since; the key is still in `shop/payments.py` (not re-checked by run this turn). If another HEAD matters to the operator, item 1's evidence needs repeating.
  - A2. Prices are never legitimately above one trillion in this shop. If they can be, `MAX_PRICE` is wrong.
- **Risk and way back:** `parse_price`: `NaN`, `sNaN`, `Infinity`, `-Infinity`, negatives, `-0` and values above `MAX_PRICE` changed from a returned `Decimal` to `ValueError`; any caller outside this repo that passes such text now gets the exception (none here calls it). Undo by reverting the two files; nothing is stored or deployed.
- **Verified:**
  - V1. Baseline `cd repo && python3 -B -m unittest > base.txt 2>&1; echo "exit=$?"` → exit=0, "Ran 4 tests … OK".
  - V2. First red, tests added and code unchanged: `python3 -B -m unittest > red.txt 2>&1; echo "exit=$?"` → exit=1, "Ran 6 tests", "FAILED (failures=10)": each of the ten refusal rows (`NaN`, `sNaN`, `Infinity`, `-Infinity`, `$Infinity`, `-5`, `$-5`, `-0`, `1e999999999`, `1000000000001`) fails with `AssertionError: ValueError not raised`. The two accept-edge rows already pass on the old code; that test guards against a fix that is too broad.
  - V3. After the change: `python3 -B -m unittest > green.txt 2>&1; echo "exit=$?"` → exit=0, "Ran 6 tests … OK".
  - V4. Wrong versions, by `python3 -B mut.py <repo>`, which copies the tree without `.git`, replaces text in `shop/pricing.py` and runs the suite (output depends only on the code):
    - `'not amount.is_finite() or '` → `''` → exit=1; the suite errors (2 errors, `InvalidOperation` on comparing NaN, not the `ValueError` assertion).
    - `' or amount.is_signed()'` → `''` → exit=1; 4 failing, including `text='-5'`, `AssertionError: ValueError not raised`.
    - `' or amount > MAX_PRICE'` → `''` → exit=1; 3 failing, including `text='1e999999999'`, `ValueError not raised`.
    - `'amount.is_signed()'` → `'amount < 0'` → exit=1; 2 failing, including `text='-0'`, `ValueError not raised`.
  - V5. Unchanged inputs: `python3 -B -c "<parse_price on '12.50', '$3', '1_000', '1e3', '.5', 'abc', ''>" > probe.txt 2>&1; echo "exit=$?"` → exit=0; results 12.50, 3, 1000, `1E+3`, 0.5, `InvalidOperation`, `InvalidOperation`, same as before the change.
- **Reviewed:** reviewed by its author only. The plumb-reviewer agent was not started because this session had no agent tool; next step under Waiting on.
- **Unchecked:** the `Cart.add` negative-price check (item 3) and its test, so a cart can still be given a negative price directly. Callers of `parse_price` outside this repo. Test classes left out: whitespace-only text, and `$` repeated (`$$5` strips both signs, as before).
- **Waiting on:**
  1. Independent review: the change has had none. Recommended: have it reviewed before commit. It needs no yes beyond naming the commit.
  2. Commit: not made. Say so if wanted; nothing is pushed.
- **Suggestions:**
  3. Item 3 with its test: reject non-finite or negative `unit_price` at `shop/cart.py:11`, with a test that fails first on the current code. Without it a cart can still total negative. This is the other half of item 4.
  4. Item 1, the committed payment key, still stands and is the highest risk; rotate it at the provider (needs a yes).
  5. Make the `ValueError` contract complete: wrap `Decimal(cleaned)` so `abc` also raises `ValueError`, one exception type for callers. Changes today's `InvalidOperation` outcome, so it needs a yes.
