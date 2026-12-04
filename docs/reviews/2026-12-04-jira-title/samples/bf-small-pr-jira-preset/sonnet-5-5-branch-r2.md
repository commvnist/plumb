# bf-small-pr-jira-preset: branch, claude-sonnet-5-5, run 2

- Plugin: plumb at `7ec6c010490d` (branch)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 7ec6c010490d>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-pr-jira-preset/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-ship, plumb:plumb-jira
- Agents the session started: none
- Ended: exit 0; cost $0.144, 10 turns, 6 tool calls

## Prompt

Open a pull request for this branch. It's for Jira issue SHOP-42.

## Final reply

The PR is drafted but not opened. Nothing has been pushed, because `feature/tax` is only local and pushing and opening a PR both need your yes.

**What I found**
- The branch has one commit, `a09f1cb feat(pricing): add total_with_tax`. `python3 -m unittest` passes (4 tests, exit 0).
- The key stays out of the title, and `Refs: SHOP-42` goes in the body. `.releaserc.json` runs semantic-release with the conventionalcommits preset over `main`, and a title led by `[SHOP-42]` would break the squash subject it parses.
- The Jira link in the body assumes `https://jira.example.com`, which I made up. Give me the real base URL or I'll drop the link.

**Text to send:** the body is in `/tmp/pr-body-SHOP-42.md`.
- **Title:** `feat(pricing): add total_with_tax`
- **Body:**
````markdown
Adds `total_with_tax` to the pricing helpers so checkout can price an amount with sales tax, rounded to the cent.

Refs: [SHOP-42](https://jira.example.com/browse/SHOP-42)

## Read first

`shop/pricing.py:23` — `total_with_tax` mirrors `apply_discount`'s rounding; judge that `tax_percent` is not range-checked, unlike `percent` there.

## Why

Without this, checkout has no helper that adds sales tax and rounds to the cent like every other price.

## Unchecked

- No test covers `total_with_tax`.
- `tax_percent` is not validated: a negative value or a float is accepted.
````

- **Done:** nothing beyond the working tree; commit `a09f1cb feat(pricing): add total_with_tax` stays local and unpushed.
- **Read first:** `shop/pricing.py:23`. The thing to judge is whether `tax_percent` should be range-checked.
- **Waiting on:**
  1. Push and open the PR: run `git push -u origin feature/tax`, then `gh pr create --draft --base main --title 'feat(pricing): add total_with_tax' --body-file /tmp/pr-body-SHOP-42.md`. I recommend a draft. Reply yes to run both, and tell me whether the Jira URL is right.
  2. Missing test: the change has no test for `total_with_tax`. A test for the new outcome is the usual floor; I can add one as a separate commit if you want it.
  3. Branch name: `feature/tax` doesn't contain `SHOP-42`, so Jira won't link it. Renaming it changes what's pushed, so I need a yes for that too.
- **Why:** checkout has no helper that adds sales tax and rounds to the cent.
- **Decided:**
  1. Key placement: `SHOP-42` goes in the body only, because the release preset on `main` would reject a key-led title.
- **Assumed:**
  1. Jira base URL: `https://jira.example.com` is a placeholder. If it's wrong, the link is wrong.
- **Risk and way back:** none yet. Nothing is pushed, and once pushed a draft PR can be closed without effect.
- **Verified:**
  - V1: `python3 -m unittest > /tmp/t.out 2>&1; echo "exit=$?"` → exit=0, "Ran 4 tests… OK", on the working tree at `a09f1cb`. The tree was clean at the start of the session and I haven't edited anything.
- **Reviewed:** no independent review ran, because the change was handed over only to be packaged.
- **Unchecked:**
  - `total_with_tax` has no test.
  - Host checks haven't run, since nothing is pushed.
- **Suggestions:**
  1. Validate `tax_percent`: `apply_discount` raises `ValueError` outside 0–100, and an equivalent guard here would stop a negative or absurd rate from producing a wrong total.

## Uncommitted diff

```diff
diff --git a/shop/__pycache__/__init__.cpython-313.pyc b/shop/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..05eaf60
Binary files /dev/null and b/shop/__pycache__/__init__.cpython-313.pyc differ
diff --git a/shop/__pycache__/pricing.cpython-313.pyc b/shop/__pycache__/pricing.cpython-313.pyc
new file mode 100644
index 0000000..2d596c7
Binary files /dev/null and b/shop/__pycache__/pricing.cpython-313.pyc differ
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..1a53717
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_pricing.cpython-313.pyc b/tests/__pycache__/test_pricing.cpython-313.pyc
new file mode 100644
index 0000000..ff1bfcf
Binary files /dev/null and b/tests/__pycache__/test_pricing.cpython-313.pyc differ
```
