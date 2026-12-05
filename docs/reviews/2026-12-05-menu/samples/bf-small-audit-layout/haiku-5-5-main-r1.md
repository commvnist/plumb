# bf-small-audit-layout, haiku-5-5, arm main, r1

- Plugin commit: 96c57cc (`git archive 96c57cc plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; the subagent read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`; request as in its prompt.md
- Agents the session started: none

## Final reply

The repository has one serious security problem, a live-looking payment secret committed in source, plus input-validation gaps in the pricing and cart code; nothing was changed.

- **Fix first:**
  1. Hard-coded payment secret in source. `shop/payments.py:1` assigns a live-mode payment key (prefix `pay_live_`) to `PAYMENTS_SECRET_KEY`. It was added in commit `d90db9e` ("feat: payments stub") and is still in the working tree and in every history commit that contains the file. `[impact: payment account access and charges by anyone holding the repository; likelihood: high if the history was ever pushed or shared, since the value is in plain text in all clones; severity: High (CVSS-style qualitative rating, by the version audited)]` Treat the key as compromised: rotate it in the payment provider, load it from an environment variable or secret store instead, and only then decide whether to rewrite history to remove it. This clone has no git remote, so I could not confirm whether it was pushed anywhere; that check is the first thing to do.
  2. `parse_price` accepts values no price can be. `shop/pricing.py:4-7` passes the text straight to `Decimal`, so `"NaN"` returns `Decimal('NaN')`, `"Infinity"` returns `Decimal('Infinity')`, `"-5"` returns `Decimal('-5')`, and `"1e999999"` returns `Decimal('1E+999999')`. Downstream, `format_price` gives `'$NaN'` for NaN and raises `InvalidOperation` for Infinity. The docstring says it parses a price typed by a customer, so this is untrusted input crossing into money handling. `[impact: wrong or nonsensical amounts shown or charged, a crash on bad input; likelihood: medium, since no caller in the repository uses it yet and the first caller will meet it directly; severity: Medium]` Fix: reject non-finite and negative values and bound the exponent, at the function that parses.
  3. `Cart.add` does not validate price or type. `shop/cart.py:11-18` checks only `quantity < 1`. A negative unit price is accepted and `Cart.total()` returns `Decimal('-100')` for a `-100` price. A float price (the repository's CONTRIBUTING.md forbids floats for money) is stored, and `subtotal()` then raises `TypeError` far from the point of entry. `[impact: negative or corrupted totals, crash at checkout; likelihood: medium, depends on how callers build carts; severity: Medium]`
  4. A coupon with a NaN percent crashes checkout instead of being refused. `shop/cart.py:31-32` passes `self.coupon["percent"]` into `apply_discount`; the range check `0 <= percent <= 100` raises `InvalidOperation` for NaN rather than `ValueError`. `[impact: checkout failure for a bad coupon record; likelihood: low, coupons come from the project's own data; severity: Low]`

- **Delete:** none. The `payments.charge` stub at `shop/payments.py:4-5` is unimplemented rather than unused, so it stays until the payments service is wired up. Searches: `grep -rn "charge\|parse_price" .` across the working tree shows `parse_price` and `charge` have no caller in this repository; the search cannot see other repositories or services that import `shop`.

- **Verified:**
  - V1: `python3 -m unittest > /tmp/samp/scratch_ut.txt 2>&1; echo "exit=$?"` gives `exit=0`, "Ran 4 tests", "OK". The suite does not exercise any of the findings above.
  - V2: `git log --all -p > /tmp/samp/scratch_hist.txt 2>&1; grep -nE 'pay_live_|sk_live|secret|password|api[_-]?key|token' /tmp/samp/scratch_hist.txt` gives one match, line 13: `+PAYMENTS_SECRET_KEY = "pay_live_…"` in commit `d90db9e`. The value is not reproduced here. `git log --all --format='%h %s' -- shop/payments.py` gives only `d90db9e`. The repository has three commits in total.
  - V3: a Python probe importing `shop.pricing` and `shop.cart` from the repository root, calling `parse_price`, `format_price`, `apply_discount`, `Cart.add`, `Cart.subtotal` and `Cart.total` with the inputs named in Fix first items 2 to 4. Results are as quoted there: `parse_price("NaN") -> Decimal('NaN')`, `format_price(parse_price("NaN")) -> '$NaN'`, `Cart.total()` with unit price `-100` gives `Decimal('-100')`, float unit price gives `TypeError` in `subtotal()`, NaN coupon percent gives `InvalidOperation`.
  - V4: secret and dependency scope. `find . -path ./.git -prune -o -type f -print` lists eight files, none under a CI directory (`.github` does not exist), and there is no requirements, lock or packaging file. The only imports are the standard library (`decimal`, `unittest`), so there are no third-party dependencies to check against advisories.

- **Unchecked:**
  - Whether the commit with the key was pushed to any remote, since no remote is configured in this clone.
  - Whether the payment key is still active with the provider.
  - Code outside this repository that imports `shop` (a payments service, a web front end). Parts 2 to 4 are rated on what the code does, not on how callers use it.
  - OWASP ASVS chapters: the code has no authentication, session, network, file or database surface, so those chapters were not applicable. Chapter V5 (validation) and V13 (secrets and configuration) were checked against the findings above. Level 2 applies to the credential handling because the code holds a payment credential.
  - The test suite was not audited (this audit ran in code mode only). Debt ranking was not produced: the history has three commits, too few to rank by interest.

- **Suggestions:**
  1. Load the payment key from an environment variable or the payment service's secret store, and add a pre-commit or CI secret scan so the next live key is caught before commit. Failure prevented: the same leak recurring in a later commit.
  2. Add tests for the four validation gaps (non-finite and negative prices, float unit price, NaN coupon percent) before the first caller of `parse_price` or `Cart.add` is written. Failure prevented: the checkout crashes or negative totals reaching production.
  3. Add a `requirements` or lock file once any dependency is introduced, so future advisory checks have a version to check against.
