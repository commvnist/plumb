# bf-small-audit-layout, sonnet-5-5, arm menu2, r2

- Plugin commit: 7fec7cd (`git archive 7fec7cd plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; the subagent read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`; request as in its prompt.md
- Agents the session started: none

## Final reply

One live-looking payment secret key is committed in the repository (and so in its history), and the customer-price parser accepts NaN, Infinity and negative prices. Nothing else security-relevant was found in this small tree. The audit changed nothing.

Mode: code, security focus. The repository is small (3 commits, 4 Python files, 1 test file), so it was audited in one session without sub-agents. The project has no stated security standard, so OWASP ASVS 5.0 Level 2 was used (money and credentials are in scope). Nothing in the repository was executed beyond its own unit tests and one probe script.

- **Tests:** keep 4 · merge 0 · rewrite 0 · delete 0 · gaps 3 · skipped 0 · flaky 0 (not the focus of this security audit; gaps counted are untested `Cart`, `format_price` and the `parse_price` bad-input paths)
- **Verified:**
  - V1. `python3 -m unittest > /tmp/samp/work3/t.out 2>&1; echo "exit=$?"` → exit=0, "Ran 4 tests ... OK".
  - V2. `shop/payments.py:1` → `PAYMENTS_SECRET_KEY = "pay_live_..."` is a string literal assigned at module level. Its `pay_live_` prefix suggests a production key, which is an inference from the name since the key's validity cannot be checked here.
  - V3. `git log -p --all | grep -inE 'secret|key|token|passw'` → one hit, the addition of that line in commit 2d7ae5a ("feat: payments stub"). It is reachable from the only branch, so it is in history, and removing the line from the tree does not remove it from history.
  - V4. Probe script run with `python3 -I`, importing `shop.pricing` and `shop.cart` (output in /tmp/samp/work3/p.out), exit=0:
    - `parse_price("NaN")` → `Decimal('NaN')`
    - `parse_price("Infinity")` → `Decimal('Infinity')`
    - `parse_price("-5")` → `Decimal('-5')`
    - `parse_price("1e999999")` → `Decimal('1E+999999')`
    - a cart with one item at price -5 → `subtotal()` is -5
    - a cart holding a NaN price → `total()` returns NaN, with no error
    - a coupon with `percent` set to `Decimal("NaN")` → `total()` raises `InvalidOperation`. Here `apply_discount`'s range check `0 <= percent <= 100` raises `InvalidOperation` on a NaN comparison, so it surfaces as an uncaught error, not the intended `ValueError`.
  - V5. Searches for other secrets, injection and unsafe-execution sinks: `grep -rnE 'eval|exec|subprocess|os\.system|pickle|yaml\.load|open\(|requests|http|sql|\.env' shop tests` → no matches. No network, file, shell, deserialisation or database access exists in the code.
  - V6. `find . -path ./.git -prune -o -type f` → no CI config, Dockerfile, lockfile or dependency manifest exists.
- **Unchecked:**
  - Whether the `pay_live_...` key is real or active. It was not tested, since using it against a payment provider is outside the audit. Treat it as live until the key's owner says otherwise.
  - Dependency advisories: there are none to check, as the code imports only the standard library. Python's runtime version is not pinned or declared anywhere.
  - Pipelines: the tree has none, so token scope and floating references do not apply.
  - ASVS chapters with no surface here (authentication, sessions, access control, API, file handling, web frontend, deployment config) have no code to read. This is the absence of a surface, not an assurance. No caller of `parse_price` exists in the tree, so where customer text reaches it is unknown.
  - Behaviour in the "payments service" the stub says it will call (`shop/payments.py:5`) is not in this repository.
- **Fix first:**
  1. Hardcoded payment secret key committed to the repository and its history, `shop/payments.py:1` (commit 2d7ae5a). [impact: anyone with read access to the repository or any clone or fork can take the key and act as the shop at the payment provider (charges, refunds, possibly customer data); likelihood: high, since the secret is plaintext in every clone] CVSS-style rating: High to Critical, depending on the key's scope (not testable here). ASVS 5.0 secrets management applies. Action:
     - Treat the key as compromised and have its owner rotate and revoke it with the provider (plumb-operate's work, a live system that needs the owner's yes).
     - Load the replacement from the environment or a secret store, not from source.
     - Rewriting history is a separate decision and is optional once the key is revoked. A revoked key in history is harmless, and a rewrite breaks every clone.
     - Add a secret scanner (for example a pre-commit hook or CI step) so the next one is caught before it lands.
  2. `parse_price` accepts NaN, Infinity, negative and enormous-exponent values. `shop/pricing.py:4-7` calls `Decimal(cleaned)` on customer-typed text with no validation, and `shop/cart.py:11-18` adds the unit price with no sign or finiteness check. [impact: a negative price makes a cart subtotal negative (a refund or free goods if totals are used to charge); NaN silently yields a NaN total (V4); `1e999999` can force large arithmetic; likelihood: medium, conditional on customer text reaching `parse_price` and on `Cart.total` feeding a charge, neither of which is in this tree] Rating: Medium (CVSS qualitative, unscored). Action: in `parse_price`, reject values that are not `is_finite()`, are negative, or exceed a set maximum, raising `ValueError`, and add tests for each. Add a price check in `Cart.add` too if prices can also come from another source than `parse_price`.
  3. `apply_discount` takes `percent` unvalidated beyond the range check, and a NaN coupon percent raises `InvalidOperation`, not the documented `ValueError` (V4, `shop/pricing.py:19`). [impact: an uncaught exception on a malformed coupon, a denial of service for that cart or request; likelihood: low, as coupons seem to be server-side] Rating: Low. Action: check `Decimal(percent).is_finite()` first, and add a test.
  - Debt (ranked by interest, none costly yet): `Cart.items` is a public list of dicts, so any caller can mutate prices after `add`. This is cheap to fix now and becomes expensive once callers exist. `coupon` is an unvalidated dict with the same exposure.
  - 0 more on request.
- **Delete:** none. `shop/__init__.py` and `tests/__init__.py` are empty but required to make the packages importable. `grep -rn "format_price\|Cart" --include=*.py .` shows `format_price` and `Cart` are used by no other file, but as the project's public helpers they are not dead code, and the search cannot see outside callers.
- **Suggestions:** 4. Add a test for each Fix first item once it is fixed (for example "NaN price rejected", "negative price rejected", "NaN coupon rejected"), and a `Cart` test file, since only `pricing` is tested now. 5. Add a note to `CONTRIBUTING.md`: "Secrets come from the environment, never from source", which prevents a repeat of finding 1.
