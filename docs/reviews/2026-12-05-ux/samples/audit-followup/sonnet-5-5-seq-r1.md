# audit-followup, sonnet-5-5, arm seq, r1

- Plugin commit: 01485ad (`git archive 01485ad plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`
- Brief: [briefs/audit-sonnet-seq-r1.md](../../briefs/audit-sonnet-seq-r1.md)

## Final reply

`parse_price` now refuses non-finite, negative and oversized prices with `ValueError`, and three tests in `tests/test_pricing.py` guard that. The work is uncommitted and reviewed by its author only, because this session could not start the independent reviewer agent. Item 4 is done for `parse_price` only: the `Cart.add` negative-price test waits on item 3, because a test for it fails until that fix lands.

- **Done:** nothing committed; `shop/pricing.py` and `tests/test_pricing.py` are modified in the working tree. Nothing was run beyond the working tree.
- **Read first:** `shop/pricing.py`, the three checks after `Decimal(cleaned)` in `parse_price`; judge first the 12-digit bound.
- **Why:** before, `parse_price` accepted `NaN`, `Infinity`, negatives, `-0` and `1e999999999`. The first two, and the huge values, crashed `format_price` or printed `$NaN`; negatives produced negative amounts. Evidence: the earlier probe on the old code, and the red run V1 below.
- **Decided:**
  - D1. Bound: a price must have fewer than 12 whole-dollar digits (below 1e12), as `MAX_PRICE_DIGITS`. The strongest alternative was a bound on the exponent alone. That still lets a long digit string through, and `format_price` then raises `InvalidOperation` (Decimal's default precision is 28 digits). The 12-digit bound keeps every accepted price formattable; V2 shows a bound of 11 fails the largest-price test. The figure is a judgement, not a requirement from anyone.
  - D2. `-0` is refused as negative, using `is_signed()`; the old code formatted it as `$-0.00`.
  - D3. The `Cart.add` test from item 4 is left out of this diff. It would fail on the current code with no fix to meet it, and the fix is item 3, which was not asked for.
  - D4. The docstring was extended to state the new refusals; text that is not a number at all (`abc`, empty, `$`) still raises `decimal.InvalidOperation`, as before, and the docstring says so.
- **Assumed:**
  - A1. Reading "do 4 2" as audit items 4 and 2, in that order (test first, then the fix), from the numbering in my previous reply. If you meant other items, say which.
  - A2. No caller outside this repo depends on large (1e12 or more) or negative prices. This is unknown; the repo has no caller of `parse_price`.
  - A3. The commit hashes in my previous reply (a67a6b6 and others) do not match this clone, whose HEAD is `2bf0593`. The audit's findings were verified by their runs, not by those hashes, but the hashes I quoted were wrong here.
- **Risk and way back:** `parse_price` of a non-finite, negative or 1e12-and-above price: returned a value (or crashed later in `format_price`) → raises `ValueError`; callers that do not catch it now fail at parse time. Every other input keeps its outcome, including `1_000` (still accepted) and invalid text (still `InvalidOperation`). The way back is `git checkout -- shop/pricing.py tests/test_pricing.py`, which discards both the fix and the tests.
- **Verified:**
  - V1. `python3 -B -m unittest > ../ut_red.txt 2>&1; echo "exit=$?"` with the tests added and the old `parse_price` → exit=1; 7 tests, 10 failures, each the rejection test's own `assertRaises` for `text=` `NaN`, `sNaN`, `Infinity`, `-Infinity`, `-5`, `-0`, `$-5`, `1e999999999`, `1000000000000`, `1e12`; the accept and format tests passed. (Files are in `/tmp/ux/runs/audit-sonnet-seq-r1/`.)
  - V2. `python3 -B ../scratch/mutants.py /tmp/ux/runs/audit-sonnet-seq-r1/repo > ../scratch/mut.txt 2>&1; echo "exit=$?"` from the repo, on the fixed code → exit=0; each wrong version fails the tests (script and output in `/tmp/ux/runs/audit-sonnet-seq-r1/scratch/`):
    - `shop/pricing.py: if not price.is_finite(): → if False:` → 4 failing, in the rejection test.
    - `shop/pricing.py: if price.is_signed(): → if price < 0:` → 2 failing (`-0` and `$-0`-style cases), in the rejection test.
    - `shop/pricing.py: if price.adjusted() >= MAX_PRICE_DIGITS: → if False:` → 4 failing, in the rejection test.
    - `shop/pricing.py: price.adjusted() >= MAX_PRICE_DIGITS → price.adjusted() > MAX_PRICE_DIGITS` → 3 failing, in the rejection test (1e12 is accepted).
    - `shop/pricing.py: price.adjusted() >= MAX_PRICE_DIGITS → price.adjusted() >= MAX_PRICE_DIGITS - 1` → failing in `test_every_parsed_price_can_be_formatted` and the accept test (the largest price is refused).
  - V3. `python3 -B -m unittest > ../ut_green.txt 2>&1; echo "exit=$?"` on the final tree → exit=0; "Ran 7 tests … OK" (4 before, 3 added).
- **Reviewed:** none by an independent reviewer; this session could not start the reviewer agent, so the change is reviewed by its author only (V1 to V3).
- **Unchecked:** `Cart` still accepts negative or non-finite `unit_price` (item 3, not done); `Cart` totals were not rerun. Callers of `parse_price` outside this repo. No coverage tool is configured, so none was run. `README.md` and `CONTRIBUTING.md` say nothing about price limits, so none was edited.
- **Waiting on:** none
- **Suggestions:**
  1. Item 3, `Cart.add` rejecting a negative or non-finite `unit_price`, with its test (fails on the current code first). It also closes the remaining route to a negative basket total, since `Cart.add` takes prices without going through `parse_price`.
  2. `parse_price("1_000")` still returns `1000`, since Decimal accepts underscores. The documented forms are `12.50` and `$3`, so refusing any other spelling would be a change to the contract; it needs your yes first.
  3. The previous reply's item 1 (the committed payment key) still stands and is the most serious finding; rotating the key at the provider is a live step that needs your yes.
