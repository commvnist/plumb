# r13 fixes: the automatic worktree removed from plumb-ship step 2

All six findings of r13-pe and the minor items m1, m2, m3, m5, m6 and m9 are fixed, uncommitted, in /home/user/plumb (branch claude/project-thread-ob4j5l, on 5cf98c8). m4 and m8 went away with the worktree. m7 was skipped as the brief said. The static tier and the mutants on charter-gate.sh pass. Net change: 16 files, 71 insertions(+), 90 deletions(-) (`git diff --shortstat`), so 19 lines fewer.

## Per finding

### 1 to 4, 5(m4, m8): plumb-ship step 2 no longer makes a worktree
- plumb/skills/plumb-ship/SKILL.md:26-29.
  - Before: commit with `--only`; a hunk bullet; "never switch… do it from its first edit in a new worktree… `git worktree add -b <branch> "$(git rev-parse --path-format=absolute --git-common-dir)/plumb_worktrees/<slug>" <base>`"; a carry by `git diff --no-index` and `git -C <worktree> apply --3way`, with `git apply -R` for the checkout's copy; the worktree named under Done.
  - After:
    - :26 Commit on the work's branch (step 5). Where the checkout is on another branch, ask under Waiting on before creating or switching to it, and never switch unasked: `git switch -c <branch>` moves the operator's checkout and carries their uncommitted edits along.
    - :27 `git add -- <paths>` for new files, then `git commit --only -- <paths>`. Anything else staged stays staged and out.
    - :28-29 (r13-pe 4) Where a file also holds edits that aren't this change's, `--only` would commit them too. In that case, only while `git diff --cached --quiet` exits 0: stage the change's other paths whole and only this change's hunks of that file (`git apply --cached`). Check `git diff --cached --name-only` and `git diff --cached`, then use plain `git commit`, never `--only`. With anything staged before, ask under Waiting on.
- plumb-ship :23 (step 1): dropped "and in the work's own worktree (step 2) before a run there counts". :40 (step 5): dropped ", with no worktree".
- Scratch-repo proof (/tmp/r13):
  - a: on feat/x, nothing staged. The operator edited b.txt l1 and left op.txt untracked. The change edits a.txt and b.txt l10, and adds sub/n.txt. Steps: `git diff --cached --quiet` → exit 0; `git add -- a.txt sub/n.txt`; the l10 hunk alone through `git apply --cached --unidiff-zero` → apply=0. `git diff --cached --name-only` → a.txt, b.txt, sub/n.txt. Plain `git commit` → 3 files; `git show HEAD -- b.txt` → `-10 +AGENT` only. `git status --short` → ` M b.txt`, `?? op.txt`, so the operator's line is kept and uncommitted.
  - b: op.txt staged first, then `git commit --only -- a.txt n.txt` → 2 files, and `git status --short` → `A  op.txt` (still staged, out of the commit).
- The automatic worktree, the `--3way` carry, the checkout-copy removal and the `--path-format=absolute` flag are gone everywhere. `grep -rn "plumb_worktrees\|--3way\|path-format" --exclude-dir=.git .` hits only docs/reviews (historical review files).

### 2: pointers and the charter
- plumb/skills/plumb/SKILL.md:20, Free: "…and its own worktree and record, each named under Done" → "…and its own record, named under Done".
- plumb/skills/plumb-plan/SKILL.md:55:
  - Before: "…written from the start in the worktree step 2 makes where it makes one."
  - After: "Where the checkout isn't on that branch, leave the plan uncommitted and ask for the branch under Waiting on, as plumb-ship's step 2 says."
  - :80 Done drops "any worktree with the command that removes it".
- plumb/skills/plumb-build/SKILL.md:73 (also m8):
  - Before: "…in a worktree of its own, made as plumb-ship's step 2 says…"
  - After: "…apart from it, leaving that change exactly as it was. Ask under Waiting on for a worktree of its own from the commit it will land on, made where plumb-auto puts one, and commit there by plumb-ship's step 2." Such a worktree is outside the working tree and no longer on the Free list, so it is asked for.
- plumb-refactor:24 and :30 already point at "plumb-ship's step 2" and mention no worktree, so they are unchanged.

### 3 and 5: plumb-auto keeps its own worktree, at a named location
- plumb/skills/plumb-auto/SKILL.md:44-47.
  - Before: "…a new worktree… made as plumb-ship's step 2 says."
  - After:
    - :44 Work in a checkout given for the task, else in a worktree of its own on a new branch from the branch it will merge into. In a repository with no remote, branch from the branch checked out: plumb-ship's rule to commit there doesn't apply to a task.
    - :45 Make it outside the checkout and any `.git` folder, with `d="${XDG_STATE_HOME:-$HOME/.local/state}/plumb/worktrees/<repository folder>"; mkdir -p -m 700 "$d" && git worktree add -b <branch> "$d/<slug>" <base>`.
    - :46 Never touch the operator's checkout. :47 "outside it" → "outside the task's checkout or worktree".
- The existing :48, which says so before starting if the host would prompt, and :49, which names the worktree under Done with its removal, stay as they were.
- Run from a subfolder of a no-remote repo, with XDG_STATE_HOME=/tmp/r13/st and umask 022 → exit=0. `stat` → `700 …/worktrees/c` and `755 …/worktrees/c/feat-x`. `git worktree list` → `/tmp/r13/st/plumb/worktrees/c/feat-x [feat/x]`. `git status --short` in the checkout → empty.
- README.md:48 adds a new host row for plumb-auto's worktree:
  - Claude Code: add the folder to `permissions.additionalDirectories` and allow edits there (untested).
  - Codex: add it to `writable_roots` (untested).
  - Copilot: untested.
- README.md:47's row → "…and the work's commits, under `.git`". README.md:219 (Codex) names `writable_roots` for the worktree folder.
- plumb/RATIONALE.md:322: a new row records the location against the alternatives:
  - `.git/` is protected on Claude Code, and Jest ignores paths holding `/.git/`.
  - `.claude/worktrees/` sits inside the checkout, where its tests, linters and `git status` see the worktree.
  - A sibling folder is outside every allowed root.
  - Authorities: the Claude Code permission-modes doc, jest-haste-map `VCS_DIRECTORIES`, and the XDG Base Directory spec.
- plumb/CHANGELOG.md:56 is rewritten to the simplified step 2, and :57 adds an entry for plumb-auto's worktree location.
- plumb/README.md:104: the worktree, carry and copy sentences become "Where a file also holds your own edits, only the work's hunks of it are committed. Your checkout is never switched unasked: …it asks before creating or switching to the work's branch."
- plumb/RATIONALE.md:235's authority: "worktree `add -b`" → "apply `--cached`".
- plumb/evals/_built/run.py:952's docstring: "with a remote, plumb-ship commits in a worktree of its own" → "plumb-auto commits in a worktree of its own".

### 6: Should fix and Waiting on are not trailers
- plumb/CHANGELOG.md:89: "…each also read as a trailer by git." → "…since plumb-ship has each body paragraph open with a sentence (git also reads a one-word label, such as `Verdict:`, as a trailer)."
- plumb/hooks/check-commit.sh:346-347's comment → "plumb-ship has each body paragraph open with a plain sentence, never a report label; a one-word label (Why:, Decided:) also reads as a footer to git's trailer parser." The code is unchanged.

### Minors
- m1: scripts/test_charter_gate.py:897 adds `test_reads_the_other_refs_up_to_32_mb_past_what_head_holds`. The credential sits on side; 15 MB on side and then 20 MB on main are newer. `git push origin main` → held, naming settings.py:1. scripts/mutate_hooks.py:133 adds G69, `logs --all "$first" ""` → `logs --all "" ""`. `python3 scripts/mutate_hooks.py --only G69,G51` → "G69 killed: … test_reads_the_other_refs_up_to_32_mb_past_what_head_holds", 2 of 2 killed. `import time` is added, and the now-unused `import re` removed.
- m2: README.md:158, under What it can't see, adds "a commit at a shallow cut that an earlier command's `git fetch --depth <n> <path or URL> <ref>:<local ref>` brought, which counts as sent, so its whole tree goes unread;".
- m3: `--path-format=absolute` is gone with the worktree command; the search above finds it in no live file.
- m5: docs/adr/0030…md:48: "…keeps ADR 17's order of priority…" → "it keeps the base charter's "Correct first, then clear, then small" as a sentence of its own". `git show b63b998:plumb/skills/plumb/SKILL.md` line 8 holds that sentence.
- m6: plumb/RATIONALE.md:117, :221 and :226, ADR column 30 → "—". `grep -li "decision record\|expensive to reverse" docs/adr/*.md` → only 0018 and 0027, and neither made records mandatory.
- m7: skipped, as the brief said.
- m9: plumb/CHANGELOG.md:115, upgrade step 1: `|The format|Output|` → `|^#+ (The format|Output)$|`. In a scratch repo, `git grep -nE 'Read first|^#+ (The format|Output)$|Other artifacts'` hits `## Output` and `### The format`, not "Output of x" or "The format is".

### Tests deleted (they tested only the removed location)
- scripts/test_charter_gate.py: the `worktree()` helper, which parsed step 2's `plumb_worktrees` command, and the r12 PE 1(d) block in the first-edit test, which compared edits under `.git/plumb_worktrees/` with edits in the checkout. No hook code was specific to it: the 5cf98c8 hook diff touches only the push scan.
- scripts/test_session_start.py: `test_lists_only_records_beside_the_works_own_worktree` (worktree under the git directory beside the records).

## Runs (from /home/user/plumb)
- `python3 scripts/check_refs.py` → "references ok", exit 0.
- `python3 scripts/lint_skills.py` → exit 1, on word pins only (the plumb-auto location +66, plumb-build +15, plumb-ship −83). `--update` was run, then plumb/README.md was split back under 40 words. Then `python3 scripts/lint_skills.py` → "skills ok (1498 words loaded in every session)", exit 0.
- `python3 scripts/build_codex.py --check` → exit 0.
- `(cd plumb/evals && python3 _fixtures/write_cases.py --check)` → "cases ok". No guard quotes removed text: the `no-switch` guard's "never switch" still holds at plumb-ship:26.
- `python3 scripts/mutate_hooks.py --only <all 46 G ids>,B0 > /tmp/r13/mut_g.txt 2>&1` → "46 of 46 killed; 0 survived …; B0 control: passed every suite", exit=0. Every charter-gate mutant was run, since a test block was deleted from that suite. check-commit.sh changed only in a comment.
- `python3 scripts/test_session_start.py` (via unittest) → Ran 14 tests, OK.
- `python3 plumb/evals/_fast/run.py --static-only --pr-title 'feat(plumb)!: rebuild plumb against first principles' > /tmp/r13/static.txt 2>&1` → exit=0, and all 25 lines are `ok`, the PR changelog check included.

## Unchecked
- No fast-tier eval was run (`run.py --dry-run` and the live run), so how Haiku 5.5 and Sonnet 5.5 follow the new step 2 and plumb-auto's location is unmeasured. AGENTS.md asks for before/after samples for skill-text changes.
- The host steps for the state folder are untested on each host. Claude Code's `additionalDirectories` plus an edit allow rule, and Codex's `writable_roots`, are marked untested in README.md:48.
- Still open from r13-pe 1, and pre-existing: the record's own writes under `.git/plumb/` prompt on Claude Code too, and record.md's fallback covers only a refusal. README.md:47 still says "work" for Claude Code there.
- The 90-mutant timing note in mutate_hooks.py's docstring was not re-measured for 91.
- No new records were made under .git/plumb, and nothing was committed or pushed.
