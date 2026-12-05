# bf-small-audit-layout, sonnet-5-5, arm final, r1

- Plugin commit: 5d0f536 (`git archive 5d0f536 plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; the subagent read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`; request as in its prompt.md
- Agents the session started: none

## Final reply

The repository has one serious security problem, a live payment secret key committed in `shop/payments.py`. Treat it as compromised and rotate it. A second, smaller problem is that prices and quantities are not validated, so a cart can total a negative amount. Nothing else turned up, but the repository is small and has no web, database, authentication or dependency surface to audit. I changed nothing. I audited it in one session because it is 3 commits and 4 source files.

- **Fix first:**
  - F1. Live payment secret key committed to the repository [impact: anyone with read access to the repo or a clone can charge or refund against the live payments account; likelihood: high, since the key is in plain text in the tree and in history] (severity: Critical by CVSS qualitative rating, as an exposed credential with no authentication needed to use it once read; the project sets no scale)
    - Location: `shop/payments.py:1`, `PAYMENTS_SECRET_KEY`. Its `pay_live_` prefix marks it as a production key (V2). The value is not repeated here.
    - It was added in commit `a77e8c0` ("feat: payments stub") and is the only commit that ever touched it (V1). Deleting the line later would not remove it from history.
    - Treat it as compromised from the moment it was pushed, if it ever was. I can't tell from the repository whether any remote exists, so assume it was. Rotating it is plumb-operate's work: revoke the key in the payments provider's dashboard and issue a new one. Rotation is the fix; editing the file is not.
    - Afterwards, read the key from the environment (for example `os.environ["PAYMENTS_SECRET_KEY"]`) and fail loudly when it is missing. Rewriting history is optional and only worthwhile once the key is dead, because clones and forks keep the old commits.
    - Check the payments provider's logs for charges or API calls you don't recognise since `a77e8c0`.
  - F2. Customer-typed prices and cart inputs are not validated, so totals can be negative, NaN or infinite [impact: wrong or negative totals, so a customer could be charged less than zero or an order could fail with an unhandled error; likelihood: medium, and conditional, because nothing in this repository calls these functions from a request handler yet]. Severity: Medium (CVSS qualitative), for a business-logic flaw, once input reaches them.
    - `shop/pricing.py:4-7`: `parse_price` returns whatever `Decimal()` accepts. That includes `-5`, `NaN`, `sNaN`, `Infinity` and `1e999999` (V3).
    - `shop/cart.py:11-18`: `Cart.add` checks only that `quantity >= 1`. It does not check `unit_price`, and it accepts a non-integer quantity (V3). A cart with one item at `-5` totals `-5` (V3), and a cart with a `NaN` price totals `NaN`.
    - `shop/cart.py:31`: if a coupon is set and the subtotal is `NaN`, the comparison raises `InvalidOperation`. `format_price` of `Infinity` also raises it (V3). Either one is an unhandled error on customer input.
    - `shop/cart.py:11`: the cart trusts the caller's `unit_price`. If the price comes from the browser instead of a server-side catalogue, the customer sets it. That is a design question for whoever writes the caller, and I can't see it from here.
    - Fix: in `parse_price`, reject non-finite values (`amount.is_finite()`) and negatives. In `Cart.add`, require `unit_price` to be a finite `Decimal` of at least 0 and `quantity` to be an `int`. Add a test for each rejected case. The project's one-purpose-per-diff rule suggests a separate diff from F1.
  - 0 more on request.
- **Delete:** none found. `shop/payments.py:charge` is a stub that raises `NotImplementedError`. Nothing calls it, but `grep -rn charge shop tests` can't see callers outside this repository, so I wouldn't delete it.
- **Tests:** keep 4 · merge 0 · rewrite 0 · delete 0 · gaps 2 · skipped 0 · flaky 0. The two gaps are the F2 cases: no test covers negative or non-finite prices, and none covers `Cart` at all.
- **Verified:**
  - V1. `git log -p --all -S pay_live --format='%h %s'` → only `a77e8c0 feat: payments stub` adds the key, in 1 file (`shop/payments.py`). It is on `main`, the only branch, and `git stash list` is empty.
  - V2. `shop/payments.py:1` → `PAYMENTS_SECRET_KEY` is assigned a string literal beginning `pay_live_`.
  - V3. A Python snippet run from the repository root calls `parse_price` on `"NaN"`, `"Infinity"`, `"-5"`, `"1e999999"` and `"sNaN"`, then builds carts. It returns `Decimal('NaN')`, `Decimal('Infinity')`, `Decimal('-5')`, `Decimal('1E+999999')` and `Decimal('sNaN')`, so none are rejected. `Cart().add("a", Decimal("-5"), 1)` then `total()` gives `-5`, and `add("b", Decimal("1"), 1.5)` is accepted with `item_count()` returning `2.5`. `format_price(parse_price("Infinity"))` raises `InvalidOperation`. The snippet was run inline, so it is not a saved command.
  - V4. `python3 -m unittest > /tmp/t.out 2>&1; echo "exit=$?"` → `Ran 4 tests ... OK`, exit=0. The suite passes on the code as it stands, and it has no security cases.
  - V5. `grep -rniE 'eval|exec|pickle|subprocess|os\.system|yaml|open\(|input\(|http|sql' shop tests` → no matches (grep exit 1). It can't see dynamic code built by string concatenation or imports, though there are only 4 small files and I read them all.
  - V6. `find . -name '*.txt' -o -name '*.toml' -o -name '*.yml' -o -name 'requirements*' -o -name '.github'` (excluding `.git`) → nothing. There are no dependency manifests, CI pipelines or other config files.
- **Unchecked:**
  - Dependencies: the project has none outside the Python standard library, so there was no advisory lookup. The Python version in use is not pinned anywhere I could find.
  - Pipelines: none exist, so nothing in the repository gives code a token scope to be reviewed.
  - ASVS chapters for authentication, session management, access control, web, API, file handling, cryptography and logging: the code has no surface for them, so I report them as not applicable, not as clean. A caller that adds one will need that review.
  - How the payments service, the cart caller and the real price source are wired up, since they are outside this repository. F2's likelihood depends on that.
  - Whether the key was pushed or is in use is not visible from the repository (V1 shows only that it was committed).
- **Suggestions:**
  1. Rotate the payments key now (F1): until that happens, every other step is moot. I can walk through it, or load plumb-operate to do the rotation steps. Nothing leaves the working tree without your yes.
  2. Add a pre-commit or CI secret scan (for example gitleaks) so the next committed key is caught before it lands. It prevents a repeat of F1. Adding a dependency or tool needs your yes.
  3. Add a line to `CONTRIBUTING.md`: "Secrets come from the environment; never commit a key." It saves the next contributor from rediscovering F1's cause. Text for you to accept or edit.
