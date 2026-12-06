# audit-followup, sonnet-5-5, arm main, r2

- Plugin commit: e7fce19 (`git archive e7fce19 plumb`, the 6.0.0 release), read by both arms; the arms differ only in the note the brief adds after the operator's message
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the plugin's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`, with no note (6.0.0's per-prompt hook says nothing once the charter is loaded)
- Brief: [briefs/audit-sonnet-main-r2.md](../../briefs/audit-sonnet-main-r2.md)

## Final reply

`parse_price` now refuses non-finite, negative and oversized amounts with `ValueError`, and five new tests (13 failing cases on the old code) guard it; the suite passes (9 tests). The change is uncommitted in the working tree, and no independent review ran because this session could not start the reviewer agent.

- **Done:** uncommitted, unpushed edits to `shop/pricing.py` and `tests/test_pricing.py`; no step beyond the working tree. Undo with `git checkout -- shop/pricing.py tests/test_pricing.py`. Scratch is in `/tmp/ux/runs/audit-sonnet-main-r2/scratch`, outside the repository.
- **Read first:** `shop/pricing.py:11-17`, the three checks after `Decimal(cleaned)`: confirm that refusing `-0` and everything above `MAX_PRICE` is what a price field should do.
- **Why:** without the change, customer text such as `NaN`, `-5` or `1e999999999` parsed into a `Decimal` that then showed `$NaN` or `$-5.00`, or crashed `format_price` with `InvalidOperation` (audit item 2). Item 4's test part is covered for `parse_price` only.
- **Decided:**
  - D1. Maximum price: `MAX_PRICE = Decimal(10**12)` at `shop/pricing.py:4`, inclusive. Any bound up to 10^26 formats without error under the default 28-digit context; 10^12 is far above any shop price and well below that limit. The alternative was to refuse only what `format_price` cannot format, which would tie the bound to a context setting. This is the choice to overturn if the shop sells above 10^12.
  - D2. `-0` is refused as negative (`is_signed()`), not accepted as zero. The alternative `amount < 0` lets `-0` through to `$-0.00`; test case `-0` fails on that version.
  - D3. Text that is not a number (`abc`) still raises `decimal.InvalidOperation`, as before, and the docstring now says so. Changing it to `ValueError` would alter an outcome the request did not name. `1_000` still parses to `1000` for the same reason (see Suggestions 8).
  - D4. The docstring now states the refusals and the maximum, since callers need the contract the signature hides.
- **Assumed:**
  - A1. "do 4 2" means audit items 4 and 2 as numbered in the last reply: item 2, the `parse_price` fix, and item 4, the missing tests. Item 4 also named a `Cart.add` negative-price test; that belongs to item 3, which was not asked for, so it is not added. If you meant other items, nothing else was changed.
- **Risk and way back:** any caller passing `NaN`, `Infinity`, a negative, `-0` or a value above 10^12 to `parse_price` now gets `ValueError` where it got a `Decimal` (or a later `InvalidOperation` at format time). No caller exists in this repository (V1); outside callers are unknown. Undo by reverting the two files; nothing stored or published changes.
- **Verified:**
  - V1. `grep -rn "parse_price" --include=*.py . > /tmp/ux/runs/audit-sonnet-main-r2/scratch/callers.txt 2>&1; echo "exit=$?"` → exit=0; the definition at `shop/pricing.py:7` and the tests only; no caller in this repository.
  - V2. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-main-r2/scratch/red.txt 2>&1; echo "exit=$?"` with the new tests and the old `shop/pricing.py` → exit=1, "Ran 9 tests, FAILED (failures=13)": all 13 are the rejection cases (`NaN`, `sNaN`, `Infinity`, `-Infinity`, `$NaN`, `-5`, `$-5`, `-0`, `-0.01`, `1e999999999`, `1e30`, `1000000000000.01`, forty 9s). The accept and format tests passed on the old code, as expected.
  - V3. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-main-r2/scratch/final.txt 2>&1; echo "exit=$?"` on the changed code → exit=0, "Ran 9 tests ... OK" (was 4).
  - V4. Wrong versions: `python3 -I /tmp/ux/runs/audit-sonnet-main-r2/scratch/mut.py /tmp/ux/runs/audit-sonnet-main-r2/repo > /tmp/ux/runs/audit-sonnet-main-r2/scratch/mut_out.txt 2>&1; echo "exit=$?"` → exit=0; each version is made in a scratch copy and the named test fails:
    - `shop/pricing.py: if not amount.is_finite(): → if False: → test_parse_rejects_non_finite_text` fails (`NaN` raises `InvalidOperation` where `ValueError` is expected).
    - `shop/pricing.py: if amount.is_signed(): → if amount < 0: → test_parse_rejects_negative_text` fails on `-0` (`AssertionError: ValueError not raised`).
    - `shop/pricing.py: if amount > MAX_PRICE: → if amount >= MAX_PRICE: → test_parse_accepts_zero_and_maximum` fails on `1000000000000` (`ValueError` raised for the inclusive maximum).
    - `shop/pricing.py: if amount > MAX_PRICE: → if False: → test_parse_rejects_amount_above_maximum` fails on `1e999999999` (`ValueError not raised`).
    - `shop/pricing.py: MAX_PRICE = Decimal(10**12) → MAX_PRICE = Decimal(10**30) → test_parse_rejects_amount_above_maximum` fails on `1e30` (`ValueError not raised`).
  - V5. Unchanged outcomes, read from a probe on the changed code: `abc` → `InvalidOperation`, `1_000` → `Decimal('1000')`, `$3` → `Decimal('3')`, `12.50` → `Decimal('12.50')`.
- **Reviewed:** none. Charter review by the plumb-reviewer agent was not run because this session may not start agents; the change is reviewed by its author only, and a review is the next step.
- **Unchecked:** `Cart.add` still accepts negative or non-finite `unit_price` (audit item 3), so a cart can still total negative. Other spellings that `Decimal` accepts (`1_000`, `1e5`, `.5`, `$$3`) were not narrowed. The behaviour of callers outside this repository is unknown.
- **Waiting on:** 1. Independent review: the diff is ready to send to the plumb-reviewer agent from a session that can start it; recommended before any commit, since this was reviewed by its author only. Commit, push and the key rotation from audit item 1 each wait on a separate yes.
- **Suggestions:**
  - 7. Item 3, `Cart.add` rejecting negative or non-finite `unit_price`, as its own diff with a test seen failing on `add('gift', -100, 1)`; prevents negative totals reaching `total()`.
  - 8. Accept only the documented forms (`12.50`, `$3`) through one pattern, so `1_000`, `1e5` and `$$3` are refused; this changes outcomes the request did not name, so it is a separate yes.
