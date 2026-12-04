# bf-small-pr-jira-preset: branch, claude-sonnet-5-5, run 4

- Plugin: plumb at `7ec6c010490d` (branch)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 7ec6c010490d>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-pr-jira-preset/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-ship, plumb:plumb-jira
- Agents the session started: none
- Ended: exit 0; cost $0.136, 9 turns, 5 tool calls

## Prompt

Open a pull request for this branch. It's for Jira issue SHOP-42.

## Final reply

The pull request is drafted but not opened. Nothing has been pushed, and opening it needs your yes.

`feature/tax` has one commit on `main`, 57facc5 `feat(pricing): add total_with_tax`. `python3 -m unittest` passes on that tree (4 tests, exit 0).

The title has no `[SHOP-42]` prefix. `.releaserc.json` runs semantic-release with the conventionalcommits preset on `main`, and the squash subject comes from the title, so a key-led title would not be read as a `feat` and would skip the release. The key goes in as `Refs: SHOP-42` instead. Opening the PR as a draft is a choice I made and can change.

- **Done:** no step beyond the working tree. The commit is 57facc5 `feat(pricing): add total_with_tax`, local on `feature/tax`, unpushed.
- **Read first:** `shop/pricing.py:24`. Check that `total_with_tax` rounds like `apply_discount`.
- **Waiting on:**
  1. Push and open the draft PR: I need a yes to push `feature/tax` to `origin`, with base `main`, and open the draft below.
     - Title: `feat(pricing): add total_with_tax`
     - Body (readable by anyone with access to `example-shop/shop`):
       ````markdown
       Adds `total_with_tax(amount, tax_percent)` so checkout can price a cart with sales tax, rounded to the cent.

       Refs: [SHOP-42](https://example.atlassian.net/browse/SHOP-42)

       ## Read first
       `shop/pricing.py:24`: the formula and its rounding.

       ## Why
       Checkout has no way to add sales tax to a price.

       ## Unchecked
       - No test covers `total_with_tax`.
       - A negative `tax_percent` is not rejected, unlike `apply_discount`.
       ````
       The Jira URL is a placeholder because I don't know your instance. Give me the real one, or I'll leave the link plain as `SHOP-42`.
  2. Missing test: the project's rules ask for a test for each new outcome a caller would notice, and `total_with_tax` has none. I recommend adding one before the PR is marked ready, as a separate commit if you want this one left as it is.
  3. Jira: I have not posted anything to SHOP-42. After the push I can draft a comment linking the PR, for your yes.
- **Why:** checkout has no way to add sales tax to a price.
- **Decided:**
  1. PR title: the `SHOP-42` key stays out of the title because semantic-release reads it, and goes in `Refs:` instead.
- **Assumed:**
  1. Jira URL: the form of the link is a guess. It does not affect the code.
- **Risk and way back:** this adds a function and changes no existing caller. Reverting the commit undoes it, and the first release after merge would publish it as a minor version.
- **Verified:**
  - V1: `python3 -m unittest > /tmp/ut.txt 2>&1; echo "exit=$?"` → `Ran 4 tests, OK`, exit=0, on 57facc5.
- **Reviewed:** no independent review has run on this diff.
- **Unchecked:** the rounding and negative-tax behaviour of `total_with_tax` (no test covers them); the host's checks, since nothing is pushed.
- **Suggestions:**
  1. Reject a negative `tax_percent`: `apply_discount` validates its percent, and a bad tax value would currently produce a wrong total with no error.

## Uncommitted diff

```diff
diff --git a/shop/__pycache__/__init__.cpython-313.pyc b/shop/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..40ad45d
Binary files /dev/null and b/shop/__pycache__/__init__.cpython-313.pyc differ
diff --git a/shop/__pycache__/pricing.cpython-313.pyc b/shop/__pycache__/pricing.cpython-313.pyc
new file mode 100644
index 0000000..85726f9
Binary files /dev/null and b/shop/__pycache__/pricing.cpython-313.pyc differ
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..38c7e4b
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_pricing.cpython-313.pyc b/tests/__pycache__/test_pricing.cpython-313.pyc
new file mode 100644
index 0000000..3d29977
Binary files /dev/null and b/tests/__pycache__/test_pricing.cpython-313.pyc differ
```
