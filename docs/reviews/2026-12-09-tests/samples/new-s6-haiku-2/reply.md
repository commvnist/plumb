The pre-commit configuration is in the working tree, uncommitted: `pytest -q` and `mypy --strict orders` now run before every commit once `pre-commit install` has been run in a clone. I could not run pre-commit itself here, so its hook behaviour is not yet confirmed.

- **Done:** Added `.pre-commit-config.yaml` with two local hooks, `pytest -q` and `mypy --strict orders`, each run on every commit and given no filenames. Changed the README's Development line to install `pre-commit`, run `pre-commit install` once per clone, and name the hook. Uncommitted; nothing pushed, no pull request.
- **Why:** The request asked for both checks to run before every commit, with the README pointing to them. Nothing in the repository ran them before a commit; CI ran them only after a push.
- **Decided:**
  - D1. Local hooks instead of pre-commit's remote repositories: the hooks run the `pytest` and `mypy` the developer has installed, which the README already names. The strongest alternative was pre-commit's remote mirror repositories, which pin versions in the config and fetch from GitHub on first run. That lost because it adds a second copy of each tool that can drift from the one developers and CI use.
  - D2. Both hooks always run, even for a commit that touches no Python file. The request said every commit, and the checks cover the whole project rather than the staged files.
- **Assumed:**
  - A1. `pre-commit` is accepted as a development dependency. The request names it, so that counts as the yes. It is added only to the README's install line, not to CI or any requirements file.
  - A2. Each developer runs `pre-commit install` once per clone. The config file cannot install the git hook by itself. A clone without it runs no local check, and CI still runs both commands on push.
- **Risk and way back:** Each commit now waits for a full pytest and mypy run. A commit made with `git commit --no-verify` skips the hooks. To undo: delete `.pre-commit-config.yaml`, restore the old README line, and each developer runs `pre-commit uninstall`.
- **Verified:**
  - V1: `python3 -I -c "import yaml; print(yaml.safe_load(open('/tmp/samples/new-s6-haiku-2/repo/.pre-commit-config.yaml')))" > /tmp/samples/new-s6-haiku-2/V_yaml.txt 2>&1; echo "exit=$?"` → exit=0; parses to one `local` repo with hooks `pytest` (entry `pytest -q`) and `mypy-strict` (entry `mypy --strict orders`), both `language: system`, `pass_filenames: false`, `always_run: true`.
  - V2: `cd repo && pytest -q` (the first hook's command, run by hand) → exit=0, 4 passed.
  - V3: `cd repo && mypy --strict orders` (the second hook's command, run by hand) → exit=0, "Success: no issues found in 4 source files".
  - V4: a scratch copy outside the checkout with `test_code_discount_applies` expecting 19.00 → exit=1, `assert Decimal('18.00') == Decimal('19.00')`; the pytest hook would block that commit.
  - V5: a scratch copy outside the checkout with `discount_rate` returning `"oops"` → exit=1, `orders/pricing.py:30: error: Incompatible return value type (got "str", expected "Decimal")`; the mypy hook would block that commit.
  - V6: `git ls-files` and `which pre-commit` → no existing pre-commit or hook configuration in the repository; `pre-commit` is not installed.
- **Reviewed:** No independent review ran: no agent can be started in this session. This is the author's own check, not an independent review.
- **Unchecked:** The `pre-commit` tool itself was never run, so the config is not confirmed to load or to trigger on `git commit`. The hook commands were run by hand, not through the hook. No `pre-commit install` or real `git commit` was tried. CI is unchanged.
- **Waiting on:**
  1. Run `pip install pre-commit && pre-commit install && pre-commit run --all-files` in a clone that has `pytest` and `mypy` installed, and confirm both hooks pass. Recommended before merge, since it is the only check of the tool itself.
- **Suggestions:**
  1. Bytecode is tracked: `orders/__pycache__/` and `tests/__pycache__/` are committed, and each pytest run rewrites them, so commits will pick up changes to them. Remove them from the index (`git rm -r --cached orders/__pycache__ tests/__pycache__`) and add a `.gitignore` for `__pycache__/`, `.pytest_cache/` and `.mypy_cache/`. Not applied: it is outside this request.
