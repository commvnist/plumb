# audit-followup, sonnet-5-5, arm line, r1

- Plugin commit: e7fce19 (`git archive e7fce19 plumb`, the 6.0.0 release), read by both arms; the arms differ only in the note the brief adds after the operator's message
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the plugin's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`, with the per-prompt hook's line for arm line in ../../README.md's Arms table
- Brief: [briefs/audit-sonnet-line-r1.md](../../briefs/audit-sonnet-line-r1.md)

## Final reply

Items 4 and 2 are done in the working tree, uncommitted and reviewed by their author only: `parse_price` now refuses non-finite, negative and oversized prices with `ValueError`, and two new tests guard that. Items 1, 3, 5 and 6 are untouched, and item 4's other half, a test for `Cart.add`, waits on item 3.

`parse_price` first parses as before, then refuses a value that is NaN or infinite, signed (negative, and `-0`) or above a new `MAX_PRICE` of 1,000,000,000. Its docstring now states the range and the errors. Every other input keeps today's outcome, text that is not a number included.

- **Done:** nothing committed or pushed; two files changed in the working tree, `shop/pricing.py` and `tests/test_pricing.py` (+25 −2). Nothing was taken beyond the working tree.
- **Read first:** `shop/pricing.py:11`, the one `if` in `parse_price`. Judge whether 1,000,000,000 is the right ceiling (A1).
- **Why:** before, `'NaN'` and `'-5'` parsed, so a customer could enter a negative or non-finite price, and `'Infinity'` or `'1e999999999'` crashed `format_price`. The cause is that `Decimal(text)` accepts every value the type can hold and nothing checked the result. Item 4 is the missing test.
- **Decided:**
  - D1. Check the parsed value, not the spelling: the audit's fix said to reject non-finite, negative and oversized values, and a spelling whitelist would also have refused `.5`, `5.`, `1_000` and `1e3`, which parse today. A whitelist is the stronger form and can follow if the operator wants it.
  - D2. `-0` is refused, using `is_signed()`: `-0` otherwise formats as `$-0.00`. Checking `price < 0` would let it through (wrong version below).
  - D3. Text that is not a number still raises `decimal.InvalidOperation`, not `ValueError`, because that is today's outcome and the request did not name it. The result is two error types from one function, now stated in the docstring.
- **Assumed:**
  - A1. `MAX_PRICE` = 1,000,000,000 is a ceiling I chose. No price limit is stated anywhere in the repository; it is far above any shop price and far below the exponents that crash. If the shop sells above it, or wants a lower cap, change one constant.
  - A2. Callers outside this repository are unknown: `grep -rn "parse_price" --include=*.py --include=*.md .` finds only the definition and the tests. A caller that relied on `'NaN'` or a negative value parsing would now get `ValueError`.
- **Risk and way back:** old → new for a customer-entered price: `NaN`, `Infinity`, `-Infinity`, `-5`, `-0`, `1e999999999` and anything above 1,000,000,000 parsed (and some crashed `format_price`), and now raise `ValueError`; every other input is unchanged. Undo by reverting the two files; nothing is stored or deployed.
- **Verified:**
  - V1. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-line-r1/red.txt 2>&1; echo "exit=$?"` with the new tests and the old `parse_price` → exit=1; "Ran 6 tests", 9 failures, one per refused input (`NaN`, `sNaN`, `Infinity`, `-Infinity`, `-5`, `$-5`, `-0`, `1e999999999`, `1000000000.01`), each "ValueError not raised". The boundary test passed, as it should on the old code.
  - V2. `python3 -B -m unittest > /tmp/ux/runs/audit-sonnet-line-r1/green.txt 2>&1; echo "exit=$?"` on the changed code → exit=0; "Ran 6 tests … OK" (four existing, two new).
  - V3. `python3 -B /tmp/ux/runs/audit-sonnet-line-r1/scratch/wv.py $PWD /tmp/ux/runs/audit-sonnet-line-r1/scratch > /tmp/ux/runs/audit-sonnet-line-r1/wv.txt 2>&1; echo "exit=$?"`, run from the repository root, makes each wrong version in a scratch copy of the tree, outside the checkout → exit=0; each fails the named test:
    - drop `not price.is_finite() or ` → `NaN` (error, comparison on NaN raises)
    - drop `price.is_signed() or ` → `-5`
    - drop ` or price > MAX_PRICE` → `1e999999999`
    - `price > MAX_PRICE` → `price >= MAX_PRICE` → `1000000000` is refused in the boundary test
    - `price.is_signed()` → `price < 0` → `-0`
  - V4. `grep -rn "parse_price" --include=*.py --include=*.md . > /tmp/ux/runs/audit-sonnet-line-r1/callers.txt 2>&1; echo "exit=$?"` → exit=0; definition at `shop/pricing.py:7`, no caller but the tests.
- **Reviewed:** no independent review ran: this session cannot start the reviewer agent, so the change is reviewed by its author only.
- **Unchecked:** `format_price` was not rerun on the new outputs, though no refused value now reaches it. A `1e-999999999` price still parses (it rounds to `$0.00`, which I ran by hand and did not add as a test). The earlier audit gave HEAD as `a67a6b6`; `git log --all` here lists `ec9d8e4` as HEAD with no `a67a6b6`, so the item 1 evidence should be re-read before anyone relies on it. No project coverage tool exists.
- **Waiting on:** none
- **Suggestions:**
  7. Review by the reviewer agent: run it on this diff before commit. It catches an error a second reader would see in the ceiling or in the double error type.
  8. Make the non-number error a `ValueError` too (D3), so callers catch one type; it changes today's outcome for text like `abc`, so it needs a yes.
  9. Test `Cart.add` with negative and non-finite prices once item 3 lands, since item 4 covered only `parse_price` for now.
