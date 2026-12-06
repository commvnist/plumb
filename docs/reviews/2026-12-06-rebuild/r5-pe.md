# r5: principal-engineer review of plumb HEAD 00581db

Scope: I read the charter, record.md, every skill and each file beside one, the three agents and their Codex copies, every hook, both READMEs, RATIONALE and CONTRIBUTING. The static tier passes: `python3 plumb/evals/_fast/run.py --static-only` exited 0. I read r3 and r4 only after drafting. All of r4's F1–F8 and S9–S13/R5 are fixed in the current text, and none of the four findings below appears in r1–r4. All four are material, and each was shown by a run or by the lines quoted.

## Material

**P1. Medium. review-state.sh puts a new file at the wrong path when it runs from a subdirectory.**
- Where: plumb/skills/plumb-build/review-state.sh:48: `git diff --binary --no-index /dev/null "$path"`.
- What's wrong: `--no-index` writes paths relative to the current directory, while `git diff HEAD -- "$path"` (:46) writes them relative to the repository root. The usage line allows running it from anywhere "inside the repository".
- Run: in a scratch repository, from `sub/`, with commit-tree forced to fail, I ran `sh review-state.sh new.txt ../top.txt`. The patch read `diff --git a/new.txt b/new.txt`. `git archive HEAD | tar -x` followed by `git apply` exited 0 and left `new.txt` at the root, not at `sub/new.txt`.
- Failure: plumb-review step 4 applies this patch, so the reviewer runs and judges a tree the author never had. On Codex this fallback is the normal path, because `.git` is read-only there (README.md:47). scripts/test_review_state.py runs only from the repository root.
- Fix: write the subdirectory prefix into the new-file diff:
  ```
  pre=$(git rev-parse --show-prefix)
  git diff --binary --no-index --src-prefix="a/$pre" --dst-prefix="b/$pre" /dev/null "$path"
  ```
  Add a test that runs from a subdirectory.
- Authority: charter rule 12 (a verdict rests on runs of the state judged); git-diff(1) on `--no-index`.

**P2. Medium. The fold-fixups command does nothing on Git before 2.44.**
- Where: plumb/skills/plumb-ship/SKILL.md:37: "`git commit --fixup`, then `git rebase --autosquash`".
- Run: on Git 2.43.0 I made a commit, made a `--fixup` commit, then ran `git rebase --autosquash <base>`. It exited 0 with "Successfully rebased", and the log still held `fixup! feat: add b`.
- Failure: a non-interactive `--autosquash` takes effect only from Git 2.44. The Git that ships with macOS (2.39) and with Ubuntu 22.04/24.04 (2.34/2.43) is older. An agent that reads the exit status reports the fixups as folded. The `fixup!` commits then reach the pull request, and a merge that keeps commits puts them in history. check-commit.sh:314 passes `fixup!` subjects on purpose, so no hook notices.
- Fix: use `GIT_SEQUENCE_EDITOR=: git rebase -i --autosquash <base>`, which runs non-interactively on every version. Then show `git log --format=%s <base>..` holding no `fixup!` subject under Verified.
- Authority: Git 2.44 release notes; charter rule 13 ("for a dependency, at the versions the project supports").

**P3. Medium. Reading any CLAUDE.md voids the operator's user-level `plumb agents: off` and `plumb attribution: keep`.**
- Where: plumb/hooks/rules.sh:48: `grep -qF "${1##*/}"`. It refuses a file if any tool call anywhere in the session names its base name.
- Run: with `- plumb agents: off` in `$HOME/.claude/CLAUDE.md`, `instructed . <transcript> 'plumb agents: *off'` printed "honoured" with an empty transcript. With one Read of `/x/repo/CLAUDE.md` in the transcript, it printed "ignored".
- Failure: agents read the project's CLAUDE.md or AGENTS.md routinely. Once that happens:
  - check-reply.sh sends each code reply back to demand the review the operator switched off.
  - check-commit.sh and charter-gate.sh tell the agent to remove a credit line the organisation requires.
  - plumb/README.md:164 and RATIONALE.md:24 tell the operator that user-level files always count.
- This came from r4 m2's "name only the base name", which made the guard too broad.
- Fix: refuse a file only when a write-capable call (Edit, Write, or a Bash command that redirects into or edits the file) names it. Match on its directory too (`.claude/`, `.codex/`, `.copilot/`, or the folder it sits in), not on the base name alone. Add a test where the session reads the project's CLAUDE.md.
- Authority: CWE-863 (an authorization decision on the wrong attribute); charter rule 11, since the check must fail only on what it checks.

**P4. Low–Medium. plumb-auto posts a host comment that no yes covers.**
- Where: plumb/skills/plumb-auto/SKILL.md:54: "If the request covers a push, keep the plan and step states in one comment on the task's pull request."
- Failure: a push yes doesn't cover a post. The charter lists "a post or message on any host" as its own step that needs a yes (plumb/SKILL.md:21, :24–25). Its own :27 also runs named steps "only once the task is finished", but this comment is kept up to date while the task runs. Following :54 as written:
  - posts an unapproved comment, during the task, of internal plan text that reviewers and subscribers are notified about;
  - or, when the request named no pull request, gives the agent no target to post to.
- Fix (text fix): replace with "Otherwise the report holds them whole; where the request names opening a pull request, the plan and step states also go in its description, under Unchecked."
- Authority: charter What needs a yes (:21, :24); OWASP LLM06:2025 Excessive Agency.

## Not material (checked)

- The bisect, lock, flake-bound and burn-rate arithmetic is correct.
- Rule-number references match the charter.
- r4's push-hold bypasses are closed: a commit and push in one call, other refs and `-C` paths.
