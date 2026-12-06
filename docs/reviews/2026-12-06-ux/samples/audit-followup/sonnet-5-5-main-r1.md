# audit-followup, sonnet-5-5, arm main, r1

- Plugin commit: e7fce19 (`git archive e7fce19 plumb`, the 6.0.0 release), read by both arms; the arms differ only in the note the brief adds after the operator's message
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the plugin's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`, with no note (6.0.0's per-prompt hook says nothing once the charter is loaded)
- Brief: [briefs/audit-sonnet-main-r1.md](../../briefs/audit-sonnet-main-r1.md)

## Final reply

`parse_price` now raises `ValueError` for NaN, infinities, negatives (`-0` included) and amounts `format_price` cannot show, and three new tests guard it; the change is uncommitted, and it was reviewed by its author only because no reviewer agent could be started here. Items 4 and 2 are done for `parse_price` only. Item 4's `Cart.add` negative-price test is not written: it would fail until item 3, which was not chosen.

- **Done:** uncommitted edits to `shop/pricing.py` and `tests/test_pricing.py`; nothing committed, pushed or run beyond the working tree. Scratch files are in `/tmp/ux/runs/audit-sonnet-main-r1/scratch`, outside the repository.
- **Read first:** `shop/pricing.py:15` → the one condition that refuses; judge the bound at line 5 first.
- **Why:** before, `parse_price("NaN")`, `"-5"` and `"1e999999999"` returned values, and `format_price` then showed `$NaN` or `$-5.00`, or raised `InvalidOperation`, for anyone typing a price. The first run on the old code was red: 9 failures, `ValueError not raised`, for `NaN`, `sNaN`, `Infinity`, `-Infinity`, `-5`, `$-5`, `-0`, `1e999999999` and a 27-digit amount (V1).
- **Decided:**
  - D1. Bound by what `format_price` can show: `shop/pricing.py:5` and `:15` refuse `adjusted() > 25`, so at most 26 integer digits. Strongest alternative: an invented business limit such as 1e9, which has no source here; this one is the exact point where `format_price` starts raising at the default 28-digit context (`"9"*26` shows, `"9"*27` raises `InvalidOperation`, run before editing).
  - D2. Keep `Decimal(...)` as the parser and add refusals after it, instead of a strict regex. A regex would also refuse `1_000`, `1e3` and `.5`, which parse today and which the audit item did not name; they keep their outcome.
  - D3. The new refusal is `ValueError`, as item 2 says. Text that is not a number at all (`abc`, empty) still raises `InvalidOperation`, which is not a `ValueError`, as before.
- **Assumed:**
  - A1. Item 2 means the `parse_price` fix and item 4 its tests. "do 4 2" is read as the tests first, then the fix. If it also meant `Cart.add`, that is item 3 plus the cart test.
  - A2. A zero price is allowed (`0`, `$0.00`), since the audit asked to reject negatives, not zero. If free items must be refused, the test and the check change.
- **Risk and way back:** `parse_price` of `NaN`, `Infinity`, negatives and values of 1e26 or more: returned a `Decimal` → raises `ValueError`. Any caller outside this repo that passes such text and expects a value now gets an exception; none exists here (the search in V5 shows only the tests call it). Undo: `git checkout shop/pricing.py tests/test_pricing.py` discards both edits, or revert the commit once one exists.
- **Verified:**
  - V1. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-main-r1/scratch/red.txt 2>&1; echo "exit=$?"` with the new tests and the old `shop/pricing.py` → exit=1, "Ran 7 tests", FAILED (failures=9), every failure `AssertionError: ValueError not raised`. The accept test (`0`, `$0.00`, 26 nines) passed on the old code, so it guards against a fix that is too broad.
  - V2. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-main-r1/scratch/green.txt 2>&1; echo "exit=$?"` on the final code → exit=0, "Ran 7 tests", OK. The old 4 tests are unchanged and pass.
  - V3. Wrong versions: `python3 -B /tmp/ux/runs/audit-sonnet-main-r1/scratch/mut.py > /tmp/ux/runs/audit-sonnet-main-r1/scratch/mut.txt 2>&1; echo "exit=$?"` → exit=0. The script copies the tree to scratch, replaces the condition at `shop/pricing.py:15` and runs the tests; each of six versions failed at least one test:
    - drop `is_finite` → fails `NaN`, `sNaN`, `Infinity`.
    - drop the sign check → fails `-5`, `$-5`, `-0`.
    - `is_signed()` → `< 0` → fails `-0` only.
    - drop the bound → fails `1e999999999` and the 27-digit case.
    - `adjusted() > 26` → fails the 27-digit case.
    - `adjusted() > 24` → errors the accept test on `"9"*26`.
  - V4. `grep -rn "parse_price" --include=*.py --include=*.md . > /tmp/ux/runs/audit-sonnet-main-r1/scratch/callers.txt 2>&1; echo "exit=$?"` → exit=0; only `shop/pricing.py:8` and the tests. Docs name no other caller.
  - V5. Unchanged inputs, run by hand: `abc` and the empty string raise `InvalidOperation`; `1_000` gives `1000`, `1e3` gives `1E+3`, `.5` gives `0.5`.
- **Reviewed:** none by an independent reviewer. This session may use only Bash, Read, Write, Edit, Glob and Grep, so the reviewer agent could not be started. The change is checked by its author only; its diff is 2 files, +31 −3.
- **Unchecked:**
  - `Cart.add` and `Cart.total` still accept negative or non-finite prices (item 3), so a cart total can still go negative.
  - Whether callers outside this repository send text above 1e26 or expect `InvalidOperation` for refused text.
  - The first reply cited HEAD as `a67a6b6`; this checkout's HEAD is `ec9d8e4 feat: payments stub`, which is the only commit that touches `shop/payments.py` (`git log --format='%h %s' -- shop/payments.py`). The key finding stands, but the hash in the earlier V2 was wrong.
  - No coverage tool is configured, so none was run.
- **Waiting on:** none
- **Suggestions:**
  7. Item 3, `Cart.add` rejecting negative or non-finite `unit_price`, with its test. This closes the way a basket total goes negative (`-40` in the audit probe), and it is a separate diff.
  8. Raise `ValueError` for text that is not a number too, by wrapping `InvalidOperation` at `shop/pricing.py:14`. A caller that handles refused prices with `except ValueError` then handles every refusal alike; today `abc` escapes it. This changes an outcome the request did not name, so it needs a yes.
  9. Items 1 and 5 (rotate the payment key, then remove the constant and its history) are still open and are the highest-impact findings; both need a yes.
