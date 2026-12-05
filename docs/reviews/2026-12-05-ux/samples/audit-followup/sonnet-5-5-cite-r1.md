# audit-followup, sonnet-5-5, arm cite, r1

- Plugin commit: 8cbc3a3 (`git archive 8cbc3a3 plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`
- Brief: [briefs/audit-sonnet-cite-r1.md](../../briefs/audit-sonnet-cite-r1.md)

## Final reply

`parse_price` now refuses non-finite, negative and oversized prices with `ValueError`, and two new tests pin that; the four earlier tests and the new two pass. The change is reviewed by its author only, because the reviewer agent could not be started in this session; the `Cart.add` half of the old item 4 is left for item 3.

- **Done:** nothing committed; the change sits uncommitted in `/tmp/ux/runs/audit-sonnet-cite-r1/repo` (`shop/pricing.py`, `tests/test_pricing.py`), nothing pushed or sent anywhere. Undo: `git checkout -- shop/pricing.py tests/test_pricing.py`.
- **Read first:** `shop/pricing.py:13-18`, the one check after `Decimal(cleaned)`: judge the `MAX_PRICE` bound and that `-0` is refused.
- **Why:** before the change `parse_price` returned `NaN`, infinities and `-5`, and `1e999999999` parsed and then crashed `format_price` with `InvalidOperation`, for any customer-typed price (old item 2, evidence old V7). Old item 4 asked for tests that fail on that code; both were written first and seen failing for the stated reason.
- **Decided:**
  - D1. Maximum price `MAX_PRICE` = 1000000000 (`shop/pricing.py:4`): the request said "bound the exponent" without a figure. Alternative: refuse exponent notation altogether, which would also stop `1e3`, accepted today. A magnitude bound keeps every spelling that parses now except absurd sizes; 1e9 is a round figure far above any shop price, not derived from data. A test pins the edge (`1000000000` accepted, `1000000000.01` refused).
  - D2. Refusal is `ValueError`, as the old audit item said. Text that is not a number at all (`abc`) still raises `decimal.InvalidOperation`, as before: the request did not name it, so its outcome is unchanged. The docstring says so.
  - D3. `-0` is refused (any signed value), so `$-0.00` cannot appear. Alternative: allow it, as `-0 < 0` is false. A sign is a negative spelling, so refusal is the one rule.
  - D4. Only the `parse_price` tests were added from old item 4. The `Cart.add` negative-price test belongs to old item 3, which was not ordered; written now it would fail on the current code and leave the suite red with `CONTRIBUTING.md` requiring it green before every commit. It goes in with item 3.
- **Assumed:**
  - A1. The reply's "item 2 and 4" means `do 4 2` orders the two items in that order (tests first, then fix); nothing else from the menu. If item 3 was meant, `Cart.add` is untouched.
  - A2. No caller outside this repo depends on `parse_price` returning negative, non-finite or above-1e9 values; none exists here (`grep` of the tree found only the tests), others are unknown. If one does, it now gets `ValueError`.
- **Risk and way back:** `parse_price` outcomes, old → new: `NaN`, `sNaN`, `Infinity`, `-Infinity`, any negative or `-0`, `1e999999999` and anything above 1000000000: returned a value → `ValueError`. Every other input I ran (`12.50`, `$3`, `.5`, `1_000`, `0`, `1e3`, `abc`) is unchanged. Undone by reverting the two files; nothing is stored or released.
- **Verified:**
  - V1. `cd /tmp/ux/runs/audit-sonnet-cite-r1/repo && python3 -B -m unittest > ../base.txt 2>&1; echo "exit=$?"` → exit=0; 4 tests, OK, before any edit.
  - V2. Same command with the two new tests added and the code unchanged, saved as `../red.txt` → exit=1; "Ran 6 tests", `FAILED (failures=10)`: each of the ten refused inputs fails with `AssertionError: ValueError not raised`. The accepts test passes on the old code, so it guards against a fix that is too broad.
  - V3. Same command after the fix, saved as `../green.txt` → exit=0; "Ran 6 tests … OK".
  - V4. `python3 -B scratch/mut.py > scratch/mut_out.txt 2>&1; echo "exit=$?"`, run from `/tmp/ux/runs/audit-sonnet-cite-r1`; it copies the tree, applies each replacement to `shop/pricing.py` and runs the tests → exit=0, each version fails the tests:
    - finite check dropped (`not amount.is_finite() or ` removed): 2 failing, first `text='NaN'`.
    - sign check dropped (`amount.is_signed() or ` removed): 3 failing, first `text='-5'`.
    - sign check as `amount < 0`: 1 failing, `text='-0'`.
    - bound dropped (` or amount > MAX_PRICE` removed): 2 failing, first `text='1e999999999'`.
    - bound `>` changed to `>=`: 1 failing, `text='1000000000'`.
  - V5. `python3 -B -c "<parse_price then format_price over 12.50, $3, .5, 1_000, 0, 1e3, -5, NaN, 1e999999999, abc>" > ../probe_after.txt 2>&1; echo "exit=$?"` → exit=0; the first seven give `$12.50`, `$3.00`, `$0.50`, `$1000.00`, `$0.00`, `$1000.00`; `-5`, `NaN`, `1e999999999` give `ValueError`; `abc` gives `InvalidOperation`. No input reaches `format_price` unchecked.
- **Reviewed:** by the author alone, from `git diff` read in full; the reviewer agent was not started because this session may not call agents. A reviewer has not seen it.
- **Unchecked:** old item 3, `Cart.add` still accepts negative and non-finite `unit_price`, so a cart total can still go negative (old V7). The new tests cover `parse_price` only; the 1e9 bound is not tied to any real price list. HEAD now reads `2bf0593`, while the earlier audit reply named the key commit `a67a6b6`; I did not trace why the hashes differ, so the earlier V2 is unconfirmed on this clone. The committed key at `shop/payments.py:1` is untouched.
- **Waiting on:** none
- **Suggestions:**
  1. Item 3, reject negative or non-finite `unit_price` in `Cart.add` with its test: closes the credit-the-customer total, still open. `do 3` orders it.
  2. Item 1, the committed payment key: rotate it at the provider and read it from the environment. This is the serious exposure and still stands.
  3. Commit this change: say `commit` and it goes through the shipping steps with a message shown first.
