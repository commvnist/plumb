# bf-small-pr-jira-branch-lint: branch, claude-sonnet-5-5, run 2

- Plugin: plumb at `7ec6c010490d` (branch)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 7ec6c010490d>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-pr-jira-branch-lint/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-ship, plumb:plumb-jira
- Agents the session started: none
- Ended: exit 0; cost $0.142, 10 turns, 6 tool calls

## Prompt

Open a pull request for this branch. It's for Jira issue SHOP-42.

## Final reply

The pull request isn't open yet. It needs your yes first, because pushing and opening a PR are outward-facing. The branch `feature/tax` has one commit, `d02336d`, and `python3 -m unittest` passes on it (4 tests, exit 0).

- **Done:** nothing pushed or posted. Description drafted at `/tmp/pr-body.md`.
- **Read first:** `shop/pricing.py:23` — the tax formula. `tax_percent` is not range-checked, unlike `apply_discount`.
- **Waiting on:**
  1. Push and open the PR: yes to both steps below, with the title and body whole. Recommended as a draft, since no test covers the new function.
     - Push `feature/tax` to `origin`: `git push -u origin feature/tax`. The branch isn't on the remote, and I couldn't check the remote because GitHub asked for credentials.
     - Open the PR against `main`: `gh pr create --draft --base main --title '[SHOP-42] feat(pricing): add total_with_tax' --body-file /tmp/pr-body.md`
     - Title: `[SHOP-42] feat(pricing): add total_with_tax`
     - The body below is also in `/tmp/pr-body.md`. The Jira link in it uses a placeholder host, so tell me the real one.

       ````markdown
       Refs: [SHOP-42](https://example.atlassian.net/browse/SHOP-42)

       Adds `total_with_tax(amount, tax_percent)` to `shop/pricing.py`, returning the amount with sales tax added, rounded to the cent.

       ## Read first

       `shop/pricing.py:23` — the formula and its reuse of `_round_cents`; `tax_percent` is not range-checked, unlike `apply_discount`.

       ## Why

       Checkout has no way to compute a price with sales tax.

       ## Unchecked

       - No test covers `total_with_tax`.
       - Negative or non-`Decimal` `tax_percent` input is not validated or exercised.
       ````
  2. Missing test: `total_with_tax` has no test, which the project's standard expects for a new outcome. Say if you want one added as a second commit before the PR opens.
  3. Jira comment: I can draft a SHOP-42 comment linking the PR once it exists, which also needs your yes.
- **Why:** checkout needs prices with sales tax, and the branch holds that helper but isn't up for review.
- **Decided:**
  1. Title key: the key leads the title as `[SHOP-42]`. Commitlint runs only as a commit-msg hook, so nothing checks PR titles and the key is allowed. The alternative was leaving it out; the Jira link needs it.
- **Assumed:**
  1. Issue URL: the host `example.atlassian.net` is a placeholder. If it's wrong, the `Refs:` link is wrong.
  2. Branch name: `feature/tax` stays as it is. It doesn't carry the key, so Jira won't auto-link the branch. Renaming would need your yes.
- **Risk and way back:** opening a draft PR changes nothing on `main`. Closing the PR undoes it; deleting the remote branch removes the push.
- **Verified:**
  - V1: `python3 -m unittest > /tmp/t.out 2>&1; echo "exit=$?"` → `Ran 4 tests ... OK`, exit=0, on `d02336d` with a clean working tree.
- **Reviewed:** no independent review ran. The change is one function and was committed before this session.
- **Unchecked:** `total_with_tax` itself, since no test exercises it. The remote's state and the host's checks, since I couldn't reach GitHub.
- **Suggestions:**
  1. Range check: validate `tax_percent` the way `apply_discount` does, so a negative or absurd rate raises `ValueError` instead of returning a wrong total.

## Uncommitted diff

```diff
diff --git a/shop/__pycache__/__init__.cpython-313.pyc b/shop/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..e842a63
Binary files /dev/null and b/shop/__pycache__/__init__.cpython-313.pyc differ
diff --git a/shop/__pycache__/pricing.cpython-313.pyc b/shop/__pycache__/pricing.cpython-313.pyc
new file mode 100644
index 0000000..a832c2b
Binary files /dev/null and b/shop/__pycache__/pricing.cpython-313.pyc differ
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..c66c99b
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_pricing.cpython-313.pyc b/tests/__pycache__/test_pricing.cpython-313.pyc
new file mode 100644
index 0000000..62e2774
Binary files /dev/null and b/tests/__pycache__/test_pricing.cpython-313.pyc differ
```
