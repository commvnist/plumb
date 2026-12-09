The repository now has a `.pre-commit-config.yaml` that runs `mypy --strict orders` and `pytest -q` before every commit, and the README's Development line says how to turn it on. The hook is not active until someone runs `pre-commit install` once in their clone, and I could not run pre-commit here, so the hook wiring itself is unconfirmed.

- **Done:** Uncommitted, nothing pushed. Changes in the working tree: new `.pre-commit-config.yaml` (two local `language: system` hooks, `mypy` then `pytest`, both `pass_filenames: false` and `always_run: true`); `README.md` Development line now lists `pre-commit` and `pre-commit install`. Suggested commit subject: `Run mypy --strict and pytest in pre-commit`.
- **Why:** The operator asked for the checks to run before each commit and for the README to say so. Without the config, only CI runs them, after the push.
- **Decided:**
  - D1. Local hooks, not remote `mirrors-mypy` and pytest repos: the remote form pins a mypy version and needs network to fetch the hook repo, which this session lacks. The local form uses whatever `mypy` and `pytest` are installed, the same as the README's install line and CI, which also install unpinned versions. Alternative: pin the versions in remote hooks, which makes local and CI match exactly but adds a fetch on first commit.
  - D2. `always_run: true` on both hooks: a README-only commit still runs the full suite. Alternative: `types: [python]` so only Python commits trigger it. Chose the first because the request says before every commit; the suite runs in under a second here.
  - D3. `pre-commit` added to the README's pip line: the request names pre-commit, so this is the operator's yes to the new tool.
- **Assumed:**
  - A1. Hook order is mypy then pytest, as the request lists them. Changing the order changes only which failure shows first.
  - A2. "Before every commit" means on each machine where `pre-commit install` has been run. Git hooks do not travel with a clone, so this is a per-clone step, which the README now states.
- **Risk and way back:**
  - Every `git commit` on a clone where the hook is installed runs pytest and mypy first, and a failing check blocks the commit. Undo per clone: `pre-commit uninstall`, or `git commit --no-verify` for one commit (this skips the hook and also any other hook).
  - Tracked `__pycache__` files: the repository tracks five `.pyc` files (`orders/__pycache__/*.pyc`, `tests/__pycache__/*.pyc`). Running pytest rewrites them, so every commit on a clone where the tests have run will show them as modified and unstaged. The hook does not stage them, but they will sit in the working tree. I restored them after my runs; the fix is a separate change (see Suggestions).
  - No data, no shared service, and no CI change is touched.
- **Verified:**
  - V1: `python3 -c "import yaml; ..." repo/.pre-commit-config.yaml` → parses; two hooks, `mypy --strict orders` and `pytest -q`, `language: system`, `pass_filenames: False`, `always_run: True`.
  - V2: `cd repo && pytest -q` → exit=0, 4 passed (baseline, before the change, and again after).
  - V3: `cd repo && mypy --strict orders` → exit=0, no issues in 4 source files (baseline and after).
  - V4: In a scratch copy of `HEAD` outside the checkout, one assertion changed to a wrong expected value (`tests/test_pricing.py`, `NOPE` case expects `9.00`) → `pytest -q` exit=1, 1 failed, 3 passed, with expected `9.00` and actual `10.00`. Shows the pytest hook would block a commit.
  - V5: In the same scratch copy, `orders/bad_type.py` with `x: int = "a"` → `mypy --strict orders` exit=1, `Incompatible types in assignment`. Shows the mypy hook would block a commit.
  - Scratch copy and my temporary output files were removed; the checkout's tracked `.pyc` files were restored with `git checkout`.
- **Reviewed:** No independent review ran: this session can start no agent, so the review is the author's own, not independent. I checked the change against the request and the configuration above only.
- **Unchecked:**
  - `pre-commit` itself was never run (not installed, and it cannot be installed here). Not confirmed: that `pre-commit install` succeeds, that `language: system` resolves `mypy` and `pytest` from the committer's environment, and that a failing hook blocks `git commit`.
  - CI uses Python 3.12; the checks here ran on 3.13.18. Not run on 3.12.
  - No commit was made, so no hook ran on a real commit.
- **Should fix:** none (no review ran).
- **Waiting on:** none for this change. Decision for the operator when they want it: whether to make the `__pycache__` cleanup (Suggestion 1) part of this change or a separate one.
- **Suggestions:**
  1. Untrack `orders/__pycache__/` and `tests/__pycache__/` and add a `.gitignore` for them. Prevents the tracked `.pyc` files from showing as modified on every commit. Separate diff, since it removes tracked files.
  2. Pin the hook versions (remote `mirrors-mypy` and a pinned pytest, or `additional_dependencies`) so the commit-time check and CI run the same versions. Prevents a commit passing locally and failing in CI after a tool upgrade.
  3. Add `pre-commit run --all-files` to CI so a clone that never ran `pre-commit install` is still checked on push. Prevents unchecked commits from reaching the remote.
