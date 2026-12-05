# bf-small-audit-layout, sonnet-5-5, arm final, r2

- Plugin commit: 5d0f536 (`git archive 5d0f536 plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; the subagent read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`; request as in its prompt.md
- Agents the session started: none

## Final reply

The repository has one real security problem: a live-looking payment secret key is committed in the source, and the rest is input-validation gaps in code that is not yet wired to anything. I changed nothing. The repository is small (4 source lines of payments, 2 modules, 4 tests), so I audited it in one session without splitting it by area.

- **Fix first:**
  - F1. Payment secret key committed in source: `shop/payments.py:1` assigns `PAYMENTS_SECRET_KEY` a string with the `pay_live_` prefix. It has been in history since commit a77e8c0 (V3). The repository has no remote, so I can't tell whether it was ever pushed or copied elsewhere. Treat it as compromised until shown otherwise: revoke and rotate it at the payment provider (plumb-operate's work), then read the replacement from the environment or a secret store. Removing the line from the tree does not remove it from history. [impact: an attacker holding a live key can act on the merchant's payment account; likelihood: high if the repository was ever shared, unknown otherwise] Severity: High (CVSS qualitative rating, my estimate; no project scale exists). ASVS 5.0 Level 2 chapter on secrets management.
  - F2. `parse_price` accepts values that break money rules: `-5`, `NaN`, `Infinity`, `1e999999`, `$$3`, `1_0` and non-ASCII digits like `٣` all parse (V2). `parse_price` takes customer-typed text (`shop/pricing.py:5`) and has no validation, so this is untrusted input crossing into money logic. A negative price entered by the customer lowers a cart total: a cart with a -10 item and a 5 item totals -5, and with a 100% coupon it still totals -5 (V2). `NaN` makes `total()` return `NaN`, and `format_price("1e999999")` raises `InvalidOperation` (V2). No caller in the repository currently feeds `parse_price` into `Cart.add`, so this is exploitable once the two are wired together, not today. [impact: wrong or negative charges, crashes on hostile input; likelihood: medium, once a web or CLI layer exists] Severity: Medium (my estimate). ASVS V2 (validation and business logic). Fix: accept only a bounded `^\$?\d{1,9}(\.\d{1,2})?$` form, reject non-finite and negative values, and test each.
  - F3. `Cart.add` does not validate `unit_price` (`shop/cart.py:11`). It accepts negative, non-finite and float prices. A float price breaks only later, with a `TypeError` in `subtotal()` (V2), which also breaks the project's own rule that money is `Decimal` (`CONTRIBUTING.md:4`). Quantity has no upper bound either, so one request can add an arbitrary quantity. [impact: wrong totals or a crash at checkout; likelihood: medium once reachable] Severity: Medium (my estimate). Fix: check `isinstance(unit_price, Decimal)`, finite and non-negative, and cap quantity, at `add`.
  - F4. The coupon is an unvalidated dict (`shop/cart.py:31-32`): `self.coupon` is public, and `minimum` and `percent` are read straight from it. A coupon source the customer influences could set `percent` to 100 for a free order (V2 shows the 100% case works). `apply_discount` does bound `percent` to 0 to 100 (`shop/pricing.py:19`), but nothing checks that a coupon is one the shop issued. [impact: free orders; likelihood: low until coupons are accepted from outside] Severity: Low to Medium (my estimate). Fix: look up coupons server-side by code, never accept the percentage from the client.
  - 0 more on request.

- **Delete:**
  - `charge()` in `shop/payments.py:4` only raises `NotImplementedError`. Search `grep -rn "charge\|payments" .` finds no caller; this cannot see callers outside the repository. Keep it if the payments work is planned, but the key must go (F1).

- **Tests:** keep 4 · merge 0 · rewrite 0 · delete 0 · gaps 5 · skipped 0 · flaky 0. The gaps, each by risk: no test for `Cart` at all (totals, coupon minimum, quantity limits), none for negative, NaN or huge prices (F2, F3), none for `format_price`, none that a coupon below its minimum is refused, and none that `remove` of a missing name is harmless. `test_round_cents_rounds_half_up` reaches into the private `_round_cents`; it will fail on a harmless rename.

- **Verified:**
  - V1. `python3 -m unittest > /tmp/t.out 2>&1; echo "exit=$?"` → exit=0, "Ran 4 tests ... OK".
  - V2. A probe script run from the repository root (Python reading each case; the cases and results are quoted here). `parse_price` on `-5`, `NaN`, `Infinity`, `1e999999`, `$$3`, `  $ 4`, `1_0`, `٣` → all return a `Decimal` (`-5`, `NaN`, `Infinity`, `1E+999999`, `3`, `4`, `10`, `3`). `Cart` with items -10 and 5 → `total()` is `-5`; the same cart with a coupon of minimum 0 and percent 100 → `-5`. `Cart` with a `Decimal("NaN")` item → `total()` is `NaN`. `format_price(parse_price("1e999999"))` → `InvalidOperation`. `Cart.add("a", 10.5)` then `total()` → `TypeError: unsupported operand type(s) for +: 'decimal.Decimal' and 'float'`.
  - V3. `git log --all -p -S pay_live --format='%h' | grep -c pay_live` → 1 hit, in commit a77e8c0 ("feat: payments stub"); `git remote -v` → no remote; `git branch -a` → only `main`.
  - V4. `grep -rniE 'secret|key|token|password|eval|exec|pickle|subprocess|os\.system|yaml|http' . --exclude-dir=.git` → one match, `shop/payments.py:1`. This finds no other secret, no shell or dynamic-code use, no deserialisation and no network calls in the tree. It cannot see secrets stored under other names or encoded values.

- **Unchecked:**
  - Dependencies and advisories: the repository has no manifest (no `requirements.txt`, `pyproject.toml` or lockfile; `find` shows only the files above), and the code imports only the standard library, so there are no dependency versions to check against an advisory database.
  - Pipelines: no CI configuration exists, so token scope and floating references have nothing to check.
  - The ASVS chapters for authentication, session management, access control, transport, logging and file handling have no surface here (no web layer, users, storage or network code), so they are not checked rather than passed.
  - Whether the key in F1 is a working key or a placeholder: I did not contact the provider. Its `pay_live_` prefix and length make it look real.
  - Whether the key was pushed anywhere, since no remote is configured.
  - Debt ranking by change frequency: the history is three commits, too short to rank.

- **Suggestions:**
  1. Rotate the key and move it out of the tree (F1): this prevents account abuse if the history ever left the machine. Add a `.gitignore` and a pre-commit secret scan once the key is out; I can do the code change on your yes, but the revocation is yours at the provider.
  2. Add a short "Security" section to `CONTRIBUTING.md`: "Secrets come from the environment, never the source. Prices and quantities from outside are validated at the boundary (finite, non-negative, bounded)." This saves the next contributor from repeating F1 and F2.
  3. A follow-up change to close F2 to F4 with a test for each wrong input in V2, as one diff, once you say which entry point (web, CLI) will call these functions.
