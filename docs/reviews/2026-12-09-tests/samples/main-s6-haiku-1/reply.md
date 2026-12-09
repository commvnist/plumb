The pre-commit configuration is in place: `mypy --strict orders` and `pytest -q` now run before every commit, and the README's Development line says so. The changes are uncommitted, and pre-commit itself was not run because it is not installed in this environment.

- **Done:** Uncommitted in the working tree: new `.pre-commit-config.yaml` (two local `language: system` hooks, `mypy-strict` then `pytest`, both `always_run` with `pass_filenames: false`) and `README.md` (the Development line now names `pre-commit`, `pre-commit install` and the hooks file). Suggested commit subject: `Add pre-commit hooks for mypy --strict and pytest`. Nothing was committed, pushed or sent.
- **Why:** Without the config, `mypy --strict orders` and `pytest -q` run only when someone remembers to run them, and CI catches failures only after the push. The request asked for the checks to run at commit time.
- **Decided:** D1. Hook kind: `language: system` running the tools already on PATH, rather than pre-commit's `mirrors-mypy` and a pytest repo. The strongest alternative was `mirrors-mypy` pinned to a `rev`. It lost because mypy in its own isolated environment cannot import the project's test dependencies, and the README already has the developer install both tools. The config has no `rev` to pin for this reason.
- **Decided:** D2. Trigger: `always_run: true` on both hooks, so every commit runs both checks, including commits that touch only the README. The alternative was pre-commit's default file matching, which would skip the checks for non-Python commits. It lost because the request said "before every commit", taken literally. The cost is that each commit pays for a full pytest and mypy run, which takes under a second on this repo.
- **Assumed:** A1. The machine that commits has `pytest` and `mypy` on PATH, as the README's install line provides. If not, the hook fails with "command not found" and blocks the commit; `pip install pytest mypy` fixes it.
- **Risk and way back:** Every `git commit` on a machine where `pre-commit install` has run now runs mypy and pytest first. A failing check blocks the commit. Undo per machine with `pre-commit uninstall`, or per commit with `git commit --no-verify`, which skips every hook. To undo the change in the repository, delete `.pre-commit-config.yaml` and restore the old README line. Nothing leaves the local repository, and no data or shared service is touched.
- **Verified:**
  - V1. `python3 -m pytest -q` on the unchanged tree → `4 passed`, exit 0.
  - V2. `mypy --strict --cache-dir=/dev/null orders` on the unchanged tree → `Success: no issues found in 4 source files`, exit 0.
  - V3. Parsed `.pre-commit-config.yaml` with PyYAML → two local hooks, `mypy --strict orders` and `pytest -q`, `language: system`, `pass_filenames: false`, `always_run: true`.
  - V4. Wrong version in a scratch copy outside the checkout: added `def broken() -> int: return "x"` in `orders/bad_probe.py`. `mypy --strict --cache-dir=/dev/null orders` → `orders/bad_probe.py:2: error: Incompatible return value type (got "str", expected "int")`, exit 1.
  - V5. Wrong version in the same scratch copy: added `tests/test_probe.py` asserting `total([Line("A", Decimal("10.00"), 1)], "VIP20") == Decimal("10.00")`. `python3 -m pytest -q` → `1 failed, 4 passed`, `AssertionError: assert Decimal('8.00') == Decimal('10.00')`, exit 1.
  - V6. The same scratch copy with both wrong files removed → mypy exit 0, pytest `4 passed` exit 0.
  - V7. Final state of the repository with the change → `python3 -m pytest -q` → `4 passed`, exit 0; `mypy --strict --cache-dir=/dev/null orders` → exit 0. `git status` shows only `M README.md` and `?? .pre-commit-config.yaml`.
- **Reviewed:** None. No independent reviewer agent can be started in this session, so the change has had no independent review.
- **Unchecked:**
  - The `pre-commit` tool itself was not run, since it is not installed and cannot be installed here. The hook commands were run as pre-commit would run them: the same entry strings, from the repository root, with no filenames passed.
  - `pre-commit install` and the hook firing on a real `git commit` were not exercised.
  - The checks ran on Python 3.13.18. CI uses 3.12.
- **Suggestions:**
  1. Untrack the committed `__pycache__` `.pyc` files and add a `.gitignore` for `__pycache__/`, `.mypy_cache/` and `.pytest_cache/`. Running the hooks creates and rewrites these, so they can show as changed or untracked files on commits that have nothing to do with them.
