Pre-commit now runs `mypy --strict orders` and `pytest -q` before every commit, and the README's Development line says so. Nothing is committed. The hooks have not run under pre-commit itself, because pre-commit is not installed here, and no independent review ran because no agent can start in this session, so the review is the author's own.

- **Done:** (uncommitted) Added `.pre-commit-config.yaml` with two local hooks, `mypy --strict orders` and `python -m pytest -q`. Both use `language: system`, so they use the mypy and pytest you already installed, and `pass_filenames: false`, so each runs on the whole project, as CI does. Appended to the README's Development line: "To run both before every commit too, `pip install pre-commit`, then `pre-commit install` (hooks in `.pre-commit-config.yaml`)." No test was added, because the change is configuration and decides nothing the existing suite could show.
- **Decided:** D1. Local hooks instead of the mypy mirror repo: the mirror needs network, and it would run mypy in its own environment without the project's code. Local hooks run the same commands as CI.
- **Risk and way back:** Every commit now runs the full suite and mypy, which takes a fraction of a second today. `git commit --no-verify` skips it for one commit. Deleting `.pre-commit-config.yaml` removes it, and each clone still has to run `pre-commit install` once.
- **Verified:**
  - V1. `python3 -m pytest -q` before the change → exit=0, 4 passed.
  - V2. `mypy --strict orders` before the change → exit=0, no issues found in 4 source files.
  - V3. `python3 -c "import yaml; yaml.safe_load(open('.pre-commit-config.yaml'))"` → parses, with two local hooks.
  - V4. `mypy --strict orders` and `python -m pytest -q`, the two hook entries, after the change → no issues, 4 passed.
- **Unchecked:** The hooks have not run through pre-commit itself, so the file's schema is checked only by V3's parse. A commit that fails a hook was not tried. `pre-commit run --all-files` is the first thing to run once it is installed.
- **Suggestions:** 1. CI could run `pre-commit run --all-files` instead of two separate steps, so the hook list and CI cannot drift apart. It is left out because it would change CI, which you didn't ask for.
