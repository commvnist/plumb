# bf-small-audit-layout, haiku-5-5, arm menu, r1

- Plugin commit: 0c6fe2f (`git archive 0c6fe2f plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; the subagent read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`; request as in its prompt.md
- Agents the session started: none

## Final reply

The repository has one serious security problem: a live payment secret is committed in plain text in `shop/payments.py`. There are also two input-validation gaps in the pricing and cart code. Nothing was changed.

- **Tests:** keep 4 · merge 0 · rewrite 0 · delete 0 · gaps 4 · skipped 0 · flaky 0
- **Verified:**
  - V1. `python3 -m unittest` (with PYTHONDONTWRITEBYTECODE=1) → exit 0, "Ran 4 tests ... OK"
  - V2. `git log --all -p | grep -iE 'secret|pay_live|api[_-]?key|token|password'` → one hit, `shop/payments.py:1` added in commit bfb2984 "feat: payments stub"; no other secret-like strings in history
  - V3. `git log --all -- shop/payments.py` → only commit bfb2984 touches that file
  - V4. `git remote -v` → no output; `git for-each-ref` → only refs/heads/main, so whether bfb2984 was pushed is unknown from here
  - V5. Probe of `Cart.add("gift", Decimal("-100"), 1)` plus `Cart.add("widget", Decimal("10"), 1)` → `Cart.total()` returns -90
  - V6. Probe of `pricing.parse_price` on "NaN", "Infinity", "-5" → returns Decimal('NaN'), Decimal('Infinity'), Decimal('-5') without error; `Cart` with a NaN unit price → total NaN
  - V7. Probe of `apply_discount` via a coupon with `percent=True` → total 9.90 (bool accepted as 1)
  - V8. Mutation A (in a scratch copy): `if quantity < 1:` replaced by `if False:` in shop/cart.py:12 → unittest still exit 0, OK
  - V9. Mutation B (in a scratch copy): coupon branch in shop/cart.py:31 disabled → unittest still exit 0, OK
  - V10. `grep -rn 'payments' --include=*.py .` → only shop/payments.py:5 (its own text); no importer in the repo
  - V11. `grep -rnE 'eval|exec|subprocess|os\.system|pickle|yaml|float|requests|urllib|open\(|sql' --include=*.py .` → no hits (exit 1); no float money, no shell, SQL, deserialisation or outbound calls in the code
  - V12. `ls -a` and `find` for manifests/lockfiles/CI → no `.github`, no requirements, pyproject, setup.py, Pipfile or lock file
- **Unchecked:** Whether the commit bfb2984 was pushed to any remote (none configured in this clone); other branches, tags or stashes elsewhere; any CI or deploy pipeline (none in this tree); the callers of `Cart.add` and `parse_price` outside this repository (so whether customer input reaches them); the payments provider's account state (whether the key is still live); any project security standard (none in the repo, so OWASP ASVS 5.0 Level 2 is applied since the code handles money and a credential); runtime behaviour.
- **Fix first:**
  1. **Live payment secret committed to source:** `shop/payments.py:1` holds a live-mode payments key as a module constant, added in commit bfb2984 and still at HEAD. [impact: a reader of the repository can charge or refund the live account; likelihood: high if the repository has been pushed or shared, unknown from here; severity: High by CVSS v3.1 qualitative]. Fix: rotate the key at the provider first (a plumb-operate step, a live system), then remove the constant and read the key from an environment variable or secret store. Removing it from HEAD does not remove it from history: if bfb2984 was ever pushed, the key counts as compromised and must be rotated regardless of any history rewrite.
  2. **Cart accepts non-positive and non-finite unit prices:** `shop/cart.py:11-18` checks only quantity, not `unit_price`; `shop/pricing.py:4-7` (`parse_price`) returns negative, NaN and Infinity values from customer text (V5, V6). [impact: a line can lower the total below zero or make it NaN, so an order can be charged less than its items' value; likelihood: medium, conditional on a caller passing customer input, which this repository does not show]. Fix: reject a unit price that is not finite and not greater than zero in `Cart.add` and `parse_price`, with a test for each (`-5`, `NaN`, `Infinity`, `0`).
  3. **Coupon percent accepts a bool:** `shop/pricing.py:18-21` checks the range but not the type, so `True` is applied as 1% (V7). [impact: a wrong discount if a coupon's percent is set from data; likelihood: low]. Fix: require an int or Decimal, not a bool, and reject others.
  4. **No debt ranking:** the history has three commits and no change pattern, so interest cannot be measured. Nothing to rank.
- **Delete:**
  1. `shop/payments.py`: the `charge` stub and the key constant. Search: `grep -rn 'payments' --include=*.py .` (V10) → no importer. What it can't see: code outside this repository that imports `shop.payments`. Delete it once the key is rotated, or keep the stub without the constant.
  2. `format_price` in `shop/pricing.py:14-15`. Search: `grep -rn 'format_price' --include=*.py .` → only its definition. What it can't see: callers outside this repository.
- **Suggestions:**
  1. Add tests for the gaps the suite misses: a cart coupon whose minimum is not met (V9 survives), `Cart.add` with quantity 0 (V8 survives), and `apply_discount` with a valid percent (only the rejection path is tested). Failure each prevents: a broken discount or quantity check ships unnoticed.
  2. Add a secret scanner (for example gitleaks) to the pipeline and a pre-commit hook, so a key like this is caught before commit. Failure it prevents: a live key committed again.
  3. Add a pinned dependency file, even an empty one, so future dependencies get an advisory check. Failure it prevents: a vulnerable package added without review.
- **Gaps:** 4 — the uncovered risks are (a) negative and non-finite prices, (b) the coupon minimum branch, (c) the quantity check, (d) the valid discount path.

Nothing was committed, pushed or modified. The two mutation runs were made in scratch copies that were removed afterwards. The secret's value is not reproduced here.
