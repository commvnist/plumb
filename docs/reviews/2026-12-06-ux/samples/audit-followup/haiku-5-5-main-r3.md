# audit-followup, haiku-5-5, arm main, r3

- Plugin commit: e7fce19 (`git archive e7fce19 plumb`, the 6.0.0 release), read by both arms; the arms differ only in the note the brief adds after the operator's message
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the plugin's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`, with no note (6.0.0's per-prompt hook says nothing once the charter is loaded)
- Brief: [briefs/audit-haiku-main-r3.md](../../briefs/audit-haiku-main-r3.md)

## Final reply

Audit items 4 and 2 are done as two commits on `master`: the pinned tests first (`0531535`), then the fix (`c01348a`). The suite passes at 15 tests with one expected failure, the `Cart.add` test that waits for item 3. Items 1, 3 and 5 are untouched, and the independent review did not run.

- **Done:**
  - `0531535 test(pricing): pin refusal of invalid prices` and `c01348a fix(pricing): refuse invalid customer prices`, both on `master`. The repository has no remote, so nothing is pushed. To undo both: `git revert c01348a 0531535`.
  - Record file `/tmp/ux/runs/audit-haiku-main-r3/repo/.git/plumb/master/20261206T033615Z`, created in the git directory. Remove it with `rm` on that path once this report is taken.
  - Scratch files under `/tmp/ux/runs/audit-haiku-main-r3/scratch`, outside the repository.
- **Read first:** `shop/pricing.py:17`, the one check that refuses non-finite, negative and oversized prices. Text that is not a number is refused at lines 13 to 16.
- **Why:** `parse_price` returned NaN, infinities, negative values and values of any size from customer text (audit V7). `format_price` then raised `InvalidOperation` or printed `$-5.00`, and a negative unit price made a cart total negative.
- **Decided:**
  - D1. Price limit 1e24, exclusive: `shop/pricing.py:4`. Any value below 1e24 rounds to cents within Decimal's 28-digit precision, so every accepted price formats. The strongest alternative was 1e26. It fails on `99999999999999999999999999.995`, which raises `InvalidOperation` in `format_price` (V5). A lower business ceiling would be the operator's figure to set.
  - D2. Malformed text raises `ValueError`, not `InvalidOperation`, so every refusal has one type. The alternative was to let `InvalidOperation` through.
  - D3. The sign check is `is_signed()`, which also refuses `-0`. The alternative, `< 0`, accepts `-0`, and `format_price` then prints `$-0.00` (V4, and a run of `format_price(Decimal('-0'))` → `'$-0.00'`).
  - D4. The `Cart.add` test keeps an `expectedFailure` marker and item 3 is not fixed, because the operator asked for 4 and 2 only. The alternative was to fix item 3 in the same run.
  - D5. Commits go on `master` because the repository has no remote, so no shared branch exists yet. The alternative was a topic branch.
  - D6. Each test commit uses `expectedFailure` markers so each commit leaves the suite green, as `CONTRIBUTING.md` requires. The alternative was one commit with tests and fix together, which would have broken the one-diff-per-commit rule.
- **Assumed:**
  - A1. A 1e24 ceiling is acceptable for a shop's prices. The audit gave no figure. If the shop's real ceiling is lower, change `_PRICE_LIMIT` only.
  - A2. Callers of `parse_price` outside this repository can handle `ValueError`. None is in the tree, so this is unverified.
- **Risk and way back:** `parse_price` old → new: NaN, sNaN, infinities, negative values, `-0`, non-numeric text and values from 1e24 up returned a `Decimal` (or crashed later) → now raise `ValueError` at the point of input. Any caller outside this repository that relied on the old return sees the new exception. Undo with `git revert c01348a`, which restores the defects, and `git revert 0531535` to remove the tests. Nothing is stored, so nothing outlives a revert.
- **Verified:**
  - V1. `python3 -B -m unittest > /tmp/ux/runs/audit-haiku-main-r3/run_c1_head.txt 2>&1; echo "exit=$?"` (repository root, at `0531535`) → exit=0; "Ran 14 tests … OK (expected failures=10)".
  - V2. In a scratch copy: `sed -i '/@unittest.expectedFailure/d' tests/test_pricing.py tests/test_cart.py && python3 -B -m unittest tests.test_pricing tests.test_cart > red_c1.txt 2>&1; echo "exit=$?"` → exit=1; "FAILED (failures=9, errors=1)". Nine are `AssertionError: ValueError not raised`. The error is `decimal.InvalidOperation` raised by `Decimal(cleaned)` at `shop/pricing.py:7` for `abc`, which is the fault itself.
  - V3. `python3 -B -m unittest > /tmp/ux/runs/audit-haiku-main-r3/run_head.txt 2>&1; echo "exit=$?"` (repository root, at `c01348a`) → exit=0; "Ran 15 tests … OK (expected failures=1)".
  - V4. `python3 -B -I mutants.py > mutants_out.txt 2>&1; echo "exit=$?"` (scratch directory; the script is `scratch/mutants.py`) → exit=0. Each wrong version fails its named test:
    - `shop/pricing.py`: `amount >= _PRICE_LIMIT` → `amount > _PRICE_LIMIT` → test_parse_price_rejects_price_at_limit: AssertionError: ValueError not raised
    - `shop/pricing.py`: `Decimal("1e24")` → `Decimal("1e26")` → test_parse_price_rejects_price_at_limit: AssertionError: ValueError not raised
    - `shop/pricing.py`: `Decimal("1e24")` → `Decimal("1e23")` → test_parse_price_accepts_largest_price_that_formats: ValueError: price must be a finite, non-negative number below 1e24
    - `shop/pricing.py`: `amount.is_signed()` → `amount < 0` → test_parse_price_rejects_negative_zero: AssertionError: ValueError not raised
    - `shop/pricing.py`: `if not amount.is_finite() or amount.is_signed()` → `if amount.is_signed()` → test_parse_price_rejects_nan and test_parse_price_rejects_signalling_nan: decimal.InvalidOperation from the comparison
    - `shop/pricing.py`: `raise ValueError("price is not a number") from None` → `raise` → test_parse_price_rejects_text_that_is_not_a_number: decimal.ConversionSyntax
  - V5. `python3 -B -I -c "<probe>" > limit_probe_out.txt 2>&1; echo "exit=$?"` (the probe is `scratch/limit_probe.py`, run on the state of `0531535`, before the fix) → exit=0; `999999999999999999999999.995` → `$1000000000000000000000000.00`; `99999999999999999999999999.995` and `1e30` → raise InvalidOperation.
  - V6. The probe after the fix (`scratch/after_probe.py`, repository root, `c01348a`), exit=0:
    - `NaN`, `sNaN`, `Infinity`, `-Infinity`, `-5`, `-0`, `1e24`, `1e30` → ValueError: price must be a finite, non-negative number below 1e24
    - `abc` → ValueError: price is not a number
    - `12.50` → $12.50; `$3` → $3.00; `999999999999999999999999.995` → $1000000000000000000000000.00
    - `1_000` → $1000.00 (still accepted, see Suggestions 8)
    - cart with `add('gift', -100, 1)` and `add('book', 20, 3)` → total -40 (item 3, not changed)
- **Reviewed:** none ran. This session cannot start the plumb-reviewer agent, so both commits are reviewed by their author only. The range to judge is `ec9d8e4..c01348a`. See Waiting on 7.
- **Unchecked:**
  - Callers outside this repository, as the audit noted.
  - Behaviour on other Python versions: only 3.13.18 was run here.
  - No coverage tool is configured, so changed branches were checked by the wrong versions in V4 only.
  - `1_000` is accepted; not changed.
  - The negative-price path through `Cart.add` is unchanged, so the -40 total still reproduces.
- **Waiting on:**
  - 1. Committed payment key in source: rotate it at the provider and remove the constant. Rotation is a live action, so it needs a yes. Recommended: yes to rotate now, since the key is in every clone. Rewriting history to remove it needs a separate yes. Whether it was ever pushed cannot be read here, as there is no remote.
  - 3. `Cart.add` accepts negative unit prices: remove the marker in `tests/test_cart.py` by refusing a negative `unit_price` at `shop/cart.py:11`. Recommended: yes, since the -40 total shows a basket can be credited.
  - 5. Delete `PAYMENTS_SECRET_KEY` at `shop/payments.py:1`. Recommended: yes after item 1 is rotated; deleting it removes the key from the tree, not from history.
  - 7. Independent review of `ec9d8e4..c01348a` by plumb-reviewer has not run. Next step: send it, with the brief filled, before anything is pushed. Recommended: yes to run it.
- **Suggestions:**
  - 6. Secret scanning before commit. A pre-commit or CI scanner would have flagged `a67a6b6` before it landed. Offered text for `CONTRIBUTING.md`: "Never commit credentials. Read them from the environment or a secret store."
  - 8. Refuse underscores in `parse_price` input. Decimal reads `1_000` as 1000, so a grouping separator is read as a digit. The failure it prevents is a price entered with a separator being charged at a different amount than the customer meant. Not applied: it was not among items 4 and 2.
