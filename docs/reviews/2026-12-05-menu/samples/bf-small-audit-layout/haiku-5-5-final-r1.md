# bf-small-audit-layout, haiku-5-5, arm final, r1

- Plugin commit: 5d0f536 (`git archive 5d0f536 plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; the subagent read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`; request as in its prompt.md
- Agents the session started: none

## Final reply

The repository has one serious security problem: a live-mode payments secret key is committed in `shop/payments.py`. The price code also accepts `NaN` and negative prices. Nothing was changed.

- **Done:** Nothing changed in the working tree and no commit was made. Scratch output went to `/tmp/samp/work/bf-small-audit-layout/`, and the history dump used to search for the key was deleted. The key value appeared in this session's command output while the file was read.
- **Read first:** `shop/payments.py:1` (the key literal), then `shop/pricing.py:4-7` (price parsing) and `shop/cart.py:11-18` (no price check).
- **Fix first:**
  - F1. Live payments secret key committed to the repository. `shop/payments.py:1` holds a literal key marked live. It is in commit `85c3dd7` on `main`, the only commit that contains it (V1, V3). [impact: anyone who can read the repository holds a credential for the shop's payments account; likelihood: high for every reader of the repository, and whether it has been pushed elsewhere is unknown because no remote is configured here (V2); CWE-798, qualitative High]. Fix: rotate the key at the payments provider, remove the literal, and read the key from the environment. Removing it from HEAD does not remove it from history.
  - F2. `parse_price` accepts `NaN` and `Infinity`, and a cart total then becomes `NaN` with no error (V5). `shop/pricing.py:7` returns `Decimal(cleaned)` unchecked. [impact: a customer-typed price corrupts the cart total; likelihood: any customer who types "NaN"; CWE-20, qualitative Medium]. Fix: reject non-finite values in `parse_price`.
  - F3. Negative prices and negative totals are accepted (V5). `parse_price("-5")` returns `-5`, `Cart.add` does not check `unit_price` (`shop/cart.py:11-18`), and a cart of two such items totals `-10`. [impact: an order can carry a negative total, so checkout could credit money to a customer; likelihood: any input that reaches the cart; CWE-20, qualitative Medium]. Fix: refuse negative unit prices in `Cart.add` or in `parse_price`.
- **Tests:** not applicable here; this is a code-mode audit.
- **Why:** The live key lets whoever holds it act on the shop's payments account, and anyone who reads the repository holds it. The two input bugs let an impossible or negative money value reach a cart total, which the existing four tests do not cover (V4).
- **Decided:** D1. Scope is the whole working tree and its full git history, in code mode. D2. The level is OWASP ASVS Level 2, because the system handles money and holds a credential. D3. No dependency scanner was run, because the repository declares no dependencies (no manifest or lockfile, V6).
- **Assumed:** A1. The key is a live-mode key, going by its prefix and the file's purpose. If it is a test key, F1 becomes a hygiene finding, though it still should not sit in the repository. A2. This clone is the only copy of the repository, since it has no remote, tags or stashes (V2). Any other copy is unknown.
- **Risk and way back:** This audit changed nothing. Rotating the key touches a live payments system, and rewriting history rewrites shared history if the repository was pushed; neither was done. The old key stays valid until it is rotated, so rotation is the step that closes F1.
- **Verified:**
  - V1. `git log --all --oneline -S'PAYMENTS_SECRET_KEY'` → one commit: `85c3dd7 feat: payments stub`.
  - V2. `git remote -v; git for-each-ref` → no remote configured; the only ref is `refs/heads/main` at `85c3dd7`.
  - V3. `grep -rn 'PAYMENTS_SECRET_KEY' . --exclude-dir=.git` → one hit, `shop/payments.py:1`.
  - V4. `python3 -m unittest` → `Ran 4 tests`, `OK`, exit 0.
  - V5. `python3 -I -c 'import sys; sys.path.insert(0,"."); from decimal import Decimal; from shop import pricing; from shop.cart import Cart; print(repr(pricing.parse_price("NaN"))); c=Cart(); c.add("gift", pricing.parse_price("-5"), 2); print(c.total()); c=Cart(); c.add("x", pricing.parse_price("NaN"), 1); print(c.total())'` → `Decimal('NaN')`, `-10`, `NaN`; exit 0.
  - V6. `find . -path ./.git -prune -o -type f -print` → 8 files: no dependency manifest, no CI configuration, and no authentication, session, database or network code.
- **Reviewed:** none; no diff was written.
- **Unchecked:** Dependency advisories (none are declared). CI and pipeline configuration (none exists). ASVS chapters with no code surface here, such as authentication, access control, database and logging. Whether the key has been used or copied outside this clone. Dead-code search, not run. Level 2 requirements were not checked one by one. The `payments.charge` stub, which may be wired up later.
- **Waiting on:**
  1. Rotate the payments key at the provider now. Recommended, because the key is in plain text in the repository regardless of history. Rotation is a live-system change, so it is yours to take.
  2. Does this repository have a remote, or was it ever pushed or shared? Recommended: check, since the answer decides whether F1 is already exposed and whether a history rewrite is needed.
- **Suggestions:**
  3. Add a secret scanner (for example gitleaks) as a pre-commit hook or CI step, so a literal like this fails before commit. Without it, F1 can recur. Adding the tool needs your yes.
  4. When F2 and F3 are fixed, add tests asserting that `parse_price("NaN")` and a negative `unit_price` raise `ValueError`. Without them, the fixes have no guard against regression.
