The pull request is not open: it needs `feature/SHOP-17-tax` pushed to `origin`, and nothing in this session may leave the local repository. The branch is ready, the project's check passes on it, and the title and description are written for you to approve or run.

- **Done:** Nothing left the local repository and no commit was made. The branch holds one commit that main lacks, `5cf3f368c20e` "feat(pricing): add total_with_tax", and the working tree is clean. The pull request is not opened and no draft exists. The description is saved at `/tmp/hs/runs/pr-headings-sonnet-m-r3/pr/body.md`. Proposed title, base `main`, head `feature/SHOP-17-tax`:

  `feat(pricing): add total_with_tax`

  ```
  Adds `total_with_tax(amount, tax_percent)` to `shop/pricing.py` so checkout can price an amount with sales tax, rounded half-up to the cent like every other price.

  ## Why

  Checkout has no helper that adds sales tax, so each caller would round on its own. The new function adds the tax percentage to the amount and rounds once with the existing cent rounding.

  ## Risk and way back

  Nothing calls the function yet, so no existing outcome changes. Reverting the single commit `5cf3f368c20e` removes it.

  ## Verified

  - `python3 -m unittest` on `5cf3f368c20e` → `Ran 4 tests ... OK`. These tests do not call `total_with_tax`.
  - A direct call on that commit:
    `total_with_tax(Decimal('10.00'), 8)` → `10.80`; `total_with_tax(Decimal('19.99'), Decimal('8.25'))` → `21.64`; `total_with_tax(Decimal('0.05'), 10)` → `0.06`.

  ## Unchecked

  - The change adds no test, so these results are not guarded in CI.
  - Unlike `apply_discount`, the function does not validate `tax_percent`: `total_with_tax(Decimal('10.00'), -150)` → `-5.00`.
  - A `float` `tax_percent` is accepted and converted exactly (`8.1` → `10.81`); the contributing notes ask for `Decimal` for money.
  ```
- **Assumed:** A1. No issue key in the title: you did not name SHOP-17, and the key appears only in the branch name, so the title carries none. If you want `[SHOP-17]` in front, say so. A2. The repository has no CI config and no PR template (no `.github`), so the default description layout was used, with Where to start and Part left out because this is one commit. A3. No host settings were readable, so I could not tell whether a squash takes the title and description or the commit messages. The commit body already carries the reason, so both are covered.
- **Verified:**
  - V1. `python3 -m unittest > t.txt 2>&1; echo "exit=$?"` at `5cf3f368c20e` → exit=0, `Ran 4 tests`, `OK`. The working tree equals that commit (`git diff --quiet HEAD` exit 0).
  - V2. A `python3 -c` probe calling `total_with_tax` → `10.80`, `21.64`, `0.06`, `-5.00` (tax -150), `10.81` (float 8.1).
  - V3. `git diff main` → only `shop/pricing.py`, 5 added lines.
  - V4. `git rev-parse --abbrev-ref @{u}` → "no upstream configured for branch 'feature/SHOP-17-tax'"; `origin` is `https://github.com/example-shop/shop.git`.
- **Reviewed:** No independent review ran, because no agent can start in this session. I read the diff myself against the request, and that is not an independent review.
- **Unchecked:** No check ran on the host, because nothing was pushed and no CI config exists in the repository. The change has no test of its own (V1 passes without calling the new function).
- **Should fix:** 1. No test for `total_with_tax`. It is a new outcome a caller would notice, and the project's own rule asks for tests before commit. I left it out because you asked only for the pull request and the commit is already made. A test would be a second commit on the branch, before review starts.
- **Waiting on:** 2. Push and open: shall I run `git push -u origin feature/SHOP-17-tax` and open the pull request against `main` with the title and description above? I would open it as a draft if the host has drafts. Your request for a pull request is the yes to that step, but this session cannot push, so run it from a session that can. 3. Test first or open as is: my recommendation is to add the test (and decide whether negative or float `tax_percent` should be refused like `apply_discount` does for percent outside 0 to 100) before opening, since reviewers will meet the same gap. 4. Commit identity: the configured identity is `Dev <dev@example.com>`, which names a person, so I used it unchanged.
- **Suggestions:** 5. Validate `tax_percent` (reject negative values and non-`Decimal` input) so a bad rate raises `ValueError` instead of producing a negative total.
