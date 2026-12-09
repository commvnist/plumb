Pre-commit now runs `mypy --strict orders` and `pytest -q` before every commit, and the README's Development line says so. The work is uncommitted, and the hooks have never run under pre-commit, which is not installed here.

- **Done:** (uncommitted) Added `.pre-commit-config.yaml` with two local hooks, `mypy --strict orders` and `pytest -q`. Both use `language: system`, so they run the tools already installed in the developer's environment. Neither hook is passed filenames, so each checks the whole package or suite. The README's Development line now ends with: "`pre-commit install` (after `pip install pre-commit`) runs both before every commit, as set in `.pre-commit-config.yaml`." I added no tests, because a test of the config file would only restate it (plumb-test 1.1, 1.2).
- **Decided:** D1. Local hooks, not a published mypy hook repo: that repo's hook runs in an isolated environment without the project's imports and would need a network fetch and a pinned version. Local hooks run exactly the commands CI runs. D2. `types: [python]`: the hooks skip commits that touch no Python. The alternative, `always_run`, would run them on README-only commits.
- **Verified:**
  - V1. `python3 -m pytest -q` → 4 passed.
  - V2. `mypy --strict orders` → Success: no issues found in 4 source files.
  - V3. `python3 -c "import yaml; print(yaml.safe_load(open('.pre-commit-config.yaml')))"` → parses to the two hooks as written.
- **Reviewed:** No independent review ran, because no agent can start in this session.
- **Unchecked:** The hooks have not run through `pre-commit run` or a real commit, since pre-commit is not installed. Run `pre-commit run --all-files` once after installing it.
