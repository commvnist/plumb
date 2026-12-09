The repository now has a pre-commit configuration that runs `pytest -q` and `mypy --strict orders` before every commit, and the README's Development line says so. The change is uncommitted. The hook wiring itself was not run, because pre-commit is not installed in this session.

- **Done:** Uncommitted in the working tree: new `.pre-commit-config.yaml` (two local hooks, `pytest` and `mypy-strict`, `language: system`, no file arguments, `always_run: true`), and `README.md` Development line updated to add `pre-commit` to the install step, the `pre-commit install` step, and the note that every commit runs both checks. Suggested commit subject: `Run pytest and mypy --strict in a pre-commit hook`. No commit, push or other step that leaves the local repository was taken.
- **Why:** Nothing ran the test suite or the strict type check before a commit; they ran only in CI after a push. This adds that gate locally, using the same two commands CI runs.
- **Decided:**
  - D1. Hook language: `system` rather than `python`. With `system`, the hooks use the pytest and mypy already installed on the committer's machine, the same tools CI uses, and pre-commit does not need network access to build an environment. The cost is that the committer must install pytest and mypy, which the README line now says. The alternative, `language: python` with `additional_dependencies`, would pin versions but needs network on first run and duplicates the CI pins.
  - D2. Whole-suite hooks with `pass_filenames: false` and `always_run: true`, so they run on every commit, including one with no staged Python file, as the request asked. The alternative was to run only when Python files are staged, which would skip the checks on, for example, a README-only commit.
  - D3. `env PYTHONDONTWRITEBYTECODE=1` prefix on the pytest hook. The repository tracks five `.pyc` files under `__pycache__`, and a plain `pytest` run rewrites them (verified below). A hook that changes tracked files is failed by pre-commit, so every commit would fail. The alternative is removing the tracked `.pyc` files and adding a `.gitignore`; that is a separate cleanup diff (see Suggestions). The `env` prefix is POSIX-only and would need a change for Windows committers.
  - D4. `pre-commit` added to the README install line. The request names pre-commit, so it is the yes for this new development dependency.
- **Assumed:** A1. "Before every commit" means each developer runs `pre-commit install` once in their clone. The configuration does not enforce the hook on the server, so a commit made with `--no-verify` or from a clone without the install step skips it. If the requirement is server-side enforcement, that is a CI change that was not requested.
- **Risk and way back:** Each local commit now waits for the full test suite and the strict type check, adding their run time. Commits that fail either check are refused. Developers who have not run `pre-commit install` see no change. To undo: delete `.pre-commit-config.yaml`, revert the README line, and run `pre-commit uninstall` in each clone. Nothing is stored or sent outside the machine, and nothing is irreversible.
- **Verified:**
  - V1. `python3 -c "yaml.safe_load(...)"` on `.pre-commit-config.yaml` → parses; lists the two hooks with the entries above.
  - V2. Baseline before the change, `python3 -m pytest -q` → `4 passed`, exit 0; `mypy --strict orders` → `Success: no issues found in 4 source files`, exit 0.
  - V3. `env PYTHONDONTWRITEBYTECODE=1 pytest -q` → `4 passed`, exit 0; `git status --short` afterwards → only `README.md` modified and `.pre-commit-config.yaml` untracked, so the hook left the tree unchanged.
  - V4. `mypy --strict orders` → exit 0 (same as V2).
  - V5. Wrong version, scratch copy: `WELCOME10` rate changed from 0.10 to 0.11 in `orders/pricing.py`; `env PYTHONDONTWRITEBYTECODE=1 pytest -q` → exit 1, `AssertionError: assert Decimal('17.80') == Decimal('18.00')` at `tests/test_pricing.py:7`, and the receipt test also fails.
  - V6. Wrong version, scratch copy: `x: int = "a"` appended to `orders/receipt.py`; `mypy --strict orders` → exit 1, `orders/receipt.py:18: error: Incompatible types in assignment`.
  - V7. Trap check on the unchanged repository: plain `python3 -m pytest -q` → exit 0, but `git status --short` lists five modified `__pycache__/*.pyc` files; they were restored with `git checkout`. This is why D3 is in place.
  The scratch copy was removed afterwards.
- **Reviewed:** None. No independent review agent can start in this session, so no reviewer has seen this diff. The change is small and was checked as above, but it should be reviewed before it is committed.
- **Unchecked:**
  - The hooks were not run through pre-commit itself, because pre-commit is not installed and cannot be here. The wiring (hook discovery, the `env` prefix under pre-commit's own shell handling, and the way pre-commit treats a hook that changes tracked files) is untested. The claim that pre-commit fails a commit when a hook changes tracked files is from its documented behaviour, not reproduced here.
  - The `env` prefix on Windows.
  - Commit with a staged change that touches no Python file, and `git commit --allow-empty`, under a real `pre-commit run`.
  - A committer with a different Python, pytest or mypy version from CI.
- **Should fix:** none (no review ran).
- **Waiting on:** none. A yes is needed before any commit, and the operator's instruction for this session was not to commit.
- **Suggestions:**
  1. Remove the five tracked `__pycache__/*.pyc` files (`git rm --cached`) and add a `.gitignore` covering `__pycache__/`, `.pytest_cache/` and `.mypy_cache/`, as its own diff. Without it, any plain `pytest` run dirties the tree, and the `env` prefix in D3 is only a workaround for the hook. Once the files are untracked, the `env` prefix can be dropped.
  2. Add a CI step that runs `pre-commit run --all-files` (or keep the current CI steps and accept that `--no-verify` commits reach CI) if the team wants the gate enforced rather than advisory. This is a separate change and was not requested.
