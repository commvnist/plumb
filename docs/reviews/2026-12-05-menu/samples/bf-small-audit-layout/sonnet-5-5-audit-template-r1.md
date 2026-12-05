# bf-small-audit-layout, sonnet-5-5, arm audit-template, r1

- Plugin commit: c02d5dc (`git archive c02d5dc plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; the subagent read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`; request as in its prompt.md
- Agents the session started: none

## Final reply

The repository (a small Python pricing and cart library, 3 commits, about 80 lines) has one serious security finding: a live-looking payment secret key is committed in `shop/payments.py` and is in git history. Two lesser input-validation weaknesses follow. I audited it in this one session because it is small, and changed nothing.

- **Fix first:**
  - F1. Payment secret key committed in the tree and in history [impact: an attacker holding the key can act on the payments account, so financial loss and fraud; likelihood: high, since anyone with read access to the repo or its clones has it; severity: Critical (CVSS qualitative)]. `shop/payments.py:1` assigns `PAYMENTS_SECRET_KEY` a string with the `pay_live_` prefix, which looks like a production key. It was added in commit `578cf6b` and is the only commit that touches the file, so removing the line now does not remove it from history (V2). No remote is configured (V3), so whether it was pushed can't be seen from here. If it ever was, or the repo was shared or copied, treat the key as compromised. Rotating it is plumb-operate's work and needs your yes. Rotate it with the payment provider first, then load the new key from the environment or a secret store and delete the constant. Rewriting history is optional once the key is dead, and needs your yes too. The value is not repeated here.
  - F2. Customer-typed prices accept values that are not prices [impact: a negative, NaN or infinite amount flows into totals, so a customer could get a negative or free total, or a crash from comparing NaN; likelihood: medium, since it needs a caller that passes user text to `parse_price` and then to `Cart`, and none exists in this repo yet]. `shop/pricing.py:4-7` returns `Decimal(cleaned)` for any text. `parse_price("NaN")` gives `Decimal('NaN')`, `"Infinity"` gives `Decimal('Infinity')`, `"-5"` gives `Decimal('-5')` and `"1e999999"` gives `Decimal('1E+999999')` (V4). `Cart.add` (`shop/cart.py:11-18`) checks only that quantity is at least 1, and never checks `unit_price`. A cart with one item at 5 and another at -100 totals -95 (V4). Severity: Medium (CVSS qualitative, input validation, ASVS 5.0 V2). The fix is to reject non-finite and negative values in `parse_price`, and check `unit_price` in `Cart.add`. Each needs a test, and the project has none for these.
  - F3. Coupon fields are trusted [impact: a coupon with a negative minimum or a percent from outside the cart's own data changes the total; likelihood: low, since coupons are set directly on `Cart.coupon` and nothing in the repo takes a coupon from outside]. `shop/cart.py:31-32` reads `minimum` and `percent` without checking them. `apply_discount` does bound percent to 0-100 (`shop/pricing.py:19`), so the exposure is limited to `minimum`. Severity: Low. Fix this when a coupon first comes from outside the process.
- **Delete:** none. `charge` in `shop/payments.py:4-5` is a stub that only raises. I did not search for callers, since it's a stub awaiting the payments service. The key constant goes under F1.
- **Tests:** keep 4 · merge 0 · rewrite 0 · delete 0 · gaps 3 · skipped 0 · flaky 0. The 4 tests in `tests/test_pricing.py` cover `parse_price` and `apply_discount` only. The gaps are `Cart` (no tests at all), the F2 inputs and the F3 coupon fields. I did not run a break on the suite, so each gap is an argument from the code, not a break the suite survives.
- **Verified:**
  - V1. `python3 -m unittest > /tmp/ut.txt 2>&1; echo "exit=$?"` → `exit=0`, "Ran 4 tests ... OK".
  - V2. `git log --stat --format='%h %s'` → `shop/payments.py` appears only in `578cf6b feat: payments stub`. `git grep -nE 'pay_live|password|token|secret' $(git rev-list --all) -- .` → one hit, `shop/payments.py:1` in that commit. No other secret-like strings in any commit.
  - V3. `git remote -v; git branch -a` → no remotes, one branch (`main`).
  - V4. A short script calling `parse_price("NaN")`, `("Infinity")`, `("-5")`, `("1e999999")`, then adding items at 5 and -100 to a `Cart` with a 50% coupon of minimum 0 → the Decimal values listed in F2, and `Cart.total()` of `-95`.
  - V5. `ls .github` → no such directory, so there is no CI pipeline to audit.
- **Unchecked:**
  - Whether the key was ever pushed or is live. There is no remote, and I did not contact the provider.
  - Dependencies: there is no manifest or lockfile, and the code imports only the standard library, so there are no advisories to check.
  - The ASVS chapters for authentication, sessions, access control, HTTP, files and the like have no surface here. The code has no network, file or database access and no web entry point. The only untrusted-input path I traced is customer text through `parse_price` to `Cart` (F2).
  - Pipelines: none exist (V5).
  - Debt by change frequency: three commits is too little history to rank.
- **Suggestions:**
  1. Rotate the payments key, then move it to the environment. Without rotation, anyone who has ever had a copy of the repo can charge or refund against the account.
  2. Add a secret scanner as a pre-commit hook or CI step so a key can't land again.
  3. Add `.gitignore` and a short security note to `CONTRIBUTING.md` saying secrets come from the environment. CONTRIBUTING.md covers only tests and the Decimal rule, so this was easy to miss.
