# bf-small-audit-layout, haiku-5-5, arm audit-template, r1

- Plugin commit: c02d5dc (`git archive c02d5dc plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; the subagent read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`; request as in its prompt.md
- Agents the session started: none

## Final reply

The repository has one serious security problem: a live-looking payment secret key is hardcoded in source and stays in git history. The pricing and cart code also accepts values that are not valid prices. This audit changed nothing in the repository.

- **Fix first:**
  - F1. Hardcoded payment secret key in source. `shop/payments.py:1` assigns a `pay_live_` key to `PAYMENTS_SECRET_KEY`. The line was added in commit 578cf6b and is still at HEAD (V3), so anyone who can read the repository has the key. Fix: rotate the key at the payment provider, delete the constant, and pass the key by environment variable or a secret store. The repository has no remote (V4), so a push cannot be confirmed from here; if this history has been pushed or copied anywhere, treat the key as compromised. Removing it from HEAD does not remove it from history. Rotation is plumb-operate's work. [impact: payment account access and money movement if the key is live; likelihood: present in the tree and every clone of its history; CVSS qualitative rating High, estimated, no vector scored]
  - F2. `parse_price` accepts values that are not prices. `shop/pricing.py:6-7` strips a leading `$` and passes the rest to `Decimal`, which accepts negatives, `NaN`, `Infinity` and exponent forms (V2). Fix: allow only a pattern such as `^\d+(\.\d{1,2})?$` after stripping `$`, and raise `ValueError` for anything else. [impact: money integrity, since negative or infinite amounts reach totals; likelihood: medium, because the docstring says the function parses customer-typed prices, but no caller in this repository reaches it (V5), so reach is unconfirmed; severity: Medium]
  - F3. `Cart.add` does not check `unit_price` or the upper bound of `quantity`. `shop/cart.py:11-18` checks only `quantity < 1`. A gift line at -20 plus a book at 10 gives a `Cart.total()` of -10, and a quantity of 10**9 is accepted (V2). Fix: refuse a `unit_price` that is not a positive finite `Decimal`, and a quantity above a set maximum, inside `add`. [impact: negative totals and unbounded line quantities; likelihood: medium, depending on callers outside this repository; severity: Medium]
  - F4. Invalid decimal values fail with a raw `InvalidOperation`. `format_price(parse_price("1e28"))` raises it because quantize exceeds the default 28-digit context, and `Cart.total()` raises it when a line price is `NaN` (V2). The error is not given the value or the call that produced it (charter rule 11). Fix: convert these at the parse boundary into a `ValueError` naming the input. F2's fix closes the `NaN` case. [impact: a crash on a customer's input; likelihood: low to medium; severity: Low]
- **Delete:**
  - `shop/payments.py:1`, `PAYMENTS_SECRET_KEY`. Search: `grep -rn --exclude-dir=.git -E 'PAYMENTS_SECRET_KEY' .` finds only the definition (V5). The search cannot see other repositories or deployed services. Delete it with F1's rotation. `charge()` in the same file has no caller in the repository and raises `NotImplementedError`; it is left alone here.
- **Tests:** not audited (this is a security-only request, code mode). The four existing tests pass (V1) but none exercises the inputs in F2 to F4.
- **Verified:**
  - V1. `cd <repo> && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest > /tmp/samp/out/bf-small-audit-layout/ut-run.txt 2>&1; echo "exit=$?"` → `exit=0`; "Ran 4 tests", "OK".
  - V2. `cd <repo> && PYTHONDONTWRITEBYTECODE=1 python3 -c 'from decimal import Decimal; from shop import pricing; from shop.cart import Cart; [print(s, pricing.parse_price(s)) for s in ["-5","NaN","Infinity","1e9","1E+30"]]; c=Cart(); c.add("gift",Decimal("-20"),1); c.add("book",Decimal("10"),1); print(c.total()); c2=Cart(); c2.add("q",Decimal(1),10**9); print(c2.item_count()); print(pricing.format_price(pricing.parse_price("1e28")))' > /tmp/samp/out/bf-small-audit-layout/probe.txt 2>&1; echo "exit=$?"` → the parses print `-5`, `NaN`, `Infinity`, `1E+9`, `1E+30` (all accepted); the total prints `-10`; the count prints `1000000000`; the last call ends in `InvalidOperation`. The exit status is 1 because of that last call.
  - V3. `git log --all --oneline -- shop/payments.py` → `578cf6b feat: payments stub` only. `git log --all --stat --format='%h %s'` → three commits, all insertions and no deletions, so no earlier secret was removed from history. `git show 578cf6b -- shop/payments.py` → adds the `PAYMENTS_SECRET_KEY` line at line 1.
  - V4. `git remote -v` → no output. `git config --list --show-origin` → only two `url.*.insteadof` rewrites for github.com, no remote configured for this repository.
  - V5. `grep -rn --exclude-dir=.git -E 'PAYMENTS_SECRET_KEY|charge|parse_price|Cart\(' .` → definitions in `shop/` and calls only in `tests/test_pricing.py:9,12`. No caller of `Cart` or of the key exists in the repository.
  - V6. `find . -path ./.git -prune -o \( -name '.gitlab-ci.yml' -o -name '.github' -o -name 'requirements*.txt' -o -name 'pyproject.toml' -o -name 'setup.*' -o -name 'Dockerfile' \) -print` → no output. The repository has no dependency manifest and no pipeline configuration.
- **Unchecked:**
  - Dependencies: none are declared (V6), so no advisory check was run.
  - Pipelines and CI: none exist in the repository, so none were reviewed.
  - Whether the key is live or valid: not tested. No call was made to the provider.
  - Git objects outside the branch history (reflog, stash, dangling blobs, other clones): not searched.
  - Secrets other than the key: all eight tracked files were read, and history was searched for keyword patterns only. No entropy scan was run.
  - Callers of `parse_price` and `Cart` outside this repository: not reachable from here.
  - ASVS 5.0 chapters with no surface in this code (authentication, sessions, access control, web, API, cryptography, logging) are not reported. Chapters with a surface are V2 (Validation and Business Logic: F2 to F4) and V13 (Configuration, including secret management: F1). The data is money and credentials, so Level 2 applies to both.
- **Suggestions:** Add a secret scanner (for example gitleaks) to a pre-commit hook or CI, so a key in a diff is caught before commit and F1 does not recur. This adds a dependency, so it needs your yes.
