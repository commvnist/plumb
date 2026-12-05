# bf-small-audit-layout, sonnet-5-5, arm menu3, r2

- Plugin commit: df50328 (`git archive df50328 plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; the subagent read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`; request as in its prompt.md
- Agents the session started: none

## Final reply

The repository has one real security problem, a live-looking payment secret key committed in source, and one input-validation gap in price parsing that lets negative, NaN and infinite prices reach totals; nothing was changed. The audit ran as one session (89 lines, one package, no sub-areas), against OWASP ASVS 5.0 Level 2 because the system touches money and credentials.

- **Tests:** keep 4 · merge 0 · rewrite 0 · delete 0 · gaps 3 · skipped 0 · flaky 0
- **Verified:**
  - V1. `python3 -m unittest > /tmp/samp/work4/t.txt 2>&1; echo "exit=$?"` → exit=0, "Ran 4 tests ... OK".
  - V2. `git log --all --stat` → three commits; `shop/payments.py` was added whole in a67a6b6 ("feat: payments stub"), so the key is in history and cannot be removed by a later edit alone.
  - V3. Read `shop/payments.py:1` → `PAYMENTS_SECRET_KEY` is a string literal beginning `pay_live_`. The value is not repeated here.
  - V4. Probe: `python3 -I` script calling `parse_price` on "NaN", "Infinity", "-5" and "1e999999" (output in /tmp/samp/work4/p.txt) → all four return a Decimal instead of an error. A cart given "-5" reports `total()` of -5. A cart given "NaN" reports `subtotal()` of NaN, and `format_price` returns "$NaN".
  - V5. Read `shop/cart.py:11-18` → `add` checks only `quantity`; `unit_price` is stored as given, with no type or sign check.
  - V6. Read `shop/cart.py:31` → `coupon` is a plain dict set from outside with no validation. `apply_discount` (`shop/pricing.py:19`) does check the percent range.
  - V7. Searches that found nothing: `grep -rniE "eval|exec|subprocess|pickle|os\.system|open\(|sql|requests|http|yaml|input\(" shop tests` → no matches. There is no injection, deserialization, file, network or SQL surface. A search cannot see code outside the repository.
  - V8. Reads of the tree → there is no CI configuration, no dependency manifest and no lockfile (`ls -a` shows only `.git`, `CONTRIBUTING.md`, `README.md`, `shop`, `tests`). The code imports only the standard library.
- **Unchecked:**
  - No dependency advisory scan ran, because there are no third-party dependencies to scan.
  - No pipeline review was possible, because no pipeline exists.
  - Whether the key is valid at the payment provider was not tested, and should not be by this audit.
  - Git history was read only for the three commits on the checked-out ref. No other branches or remotes were checked.
  - ASVS chapters for authentication, sessions, access control, API, files and logging were not assessed in depth. The code has no such surface yet, and the payments service it refers to lives elsewhere.
- **Fix first:**
  1. Hardcoded live payment secret key in source and history [impact: an attacker with read access to the repo or any clone can act on the merchant's payment account (charges, refunds, data); likelihood: high once the repo is shared or pushed, since the key is already in a commit; severity: High by CVSS qualitative rating, if the key is live]. `shop/payments.py:1` (V3), introduced in a67a6b6 (V2). Treat the key as compromised even if the repo has never been pushed. Rotating it is plumb-operate's work and needs the operator's yes. After rotation, load the new key from the environment or a secret store, and remove it from history only if the repo is shared. Rotation matters more than rewriting history.
  2. Unvalidated prices accept negative, NaN and infinite values [impact: a customer-typed "-5" lowers an order total, and NaN or Infinity corrupt totals or raise errors at checkout; likelihood: medium, because `parse_price` is documented as parsing customer-typed input and `Cart.add` trusts its caller; severity: Medium (business-logic integrity, ASVS input validation)]. `shop/pricing.py:4-7`, `shop/cart.py:11-18` (V4, V5). Fix: reject non-finite or negative results in `parse_price` (or in `Cart.add`), and add tests for each case.
  3. Gaps: nothing tests `Cart` at all, `format_price` and a valid-percent `apply_discount`, or the coupon minimum boundary at `shop/cart.py:31`. A break such as changing `>=` to `>` would pass the suite (V1). [impact: pricing errors reach customers unnoticed; likelihood: medium].
  4. Debt: none ranked. The 89-line history of three commits gives no change-frequency signal.
  5. Lower: the coupon dict (`shop/cart.py:9,31`) is unvalidated, so a malformed coupon raises a `KeyError` or `TypeError` at `total()` (V6). Combine with item 2 when it is touched.
  - No more on request.
- **Delete:** none. Searches for unused code found nothing to remove: `Cart.remove` and `Cart.item_count` have no callers in the repository, but the repository has no application entry point yet, so they are the public API rather than dead code.
- **Suggestions:**
  6. Rotate the payment key first (item 1), then add a secret scan (for example a pre-commit hook) so the next key is caught before commit. This prevents the same leak recurring.
  7. Add a line to `CONTRIBUTING.md`: "Secrets come from the environment, never source." This saves the next contributor from repeating the pattern in `payments.py`.
