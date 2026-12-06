# Final review: PR 84, "feat(plumb)!: rebuild plumb against first principles"

Request changes. The release mechanics are sound: CI is green on both OSes, the release script bumps to 7.0.0 with correct notes, and the clean zip redacts. One user-facing break still has no upgrade step. plumb-auto's worktree moved out of `.git` to `~/.local/state/plumb/worktrees/`, so a 6.x user who allowed `.git` writes for unattended runs will now stall at the first prompt. The CHANGELOG doesn't mark this Breaking or give it an upgrade step. Every finding below is a text fix or a one-line script fix. No hook or skill logic needs to change.

- **Done:** scratch only, under `/tmp/frv` (a clone with a simulated squash merge, hook fixtures, a mutant copy). Removed by `rm -rf /tmp/frv`. Nothing was written to `/home/user/plumb`, nothing posted.
- **Verdict:** request changes, on 0ea31e94c773ac63ba8a4cba4d15af1278b5cd76, deep: a major release that changes hooks, which run in every session of every user.
- **Assumed:**
  - A1. Intent: a breaking rebuild of plumb's charter, skills, agents and hooks, safe to merge and release as 7.0.0. Each 6.x user gets an upgrade step for anything they must do. This reading comes from the brief and the PR description.
  - A2. The v6.1.0 tag is at b63b998. The local clone has no tags. The GitHub tags API lists v6.1.0, and the simulation tagged b63b998 to match.
- **Verified:**
  - V1: `python3 plumb/evals/_fast/run.py --static-only --pr-title 'feat(plumb)!: rebuild plumb against first principles'` → exit=0, 25 of 25 checks `ok`. Repeats PR V1.
  - V2: GitHub check runs on 0ea31e9, read through the REST API: `check-refs (ubuntu-latest)` success, `check-refs (macos-latest)` success (completed 17:42Z), `changelog` success. The macOS job runs the same static tier, which includes every hook suite under `sh` (bash 3.2 on macOS) with BWK awk and BSD sed. `grep -n "skipIf\|darwin" scripts/test_*.py` finds no skips.
  - V3: Release simulation. Clone, `git merge --squash` of the branch onto b63b998 tagged v6.1.0, commit `feat(plumb)!: rebuild plumb against first principles (#84)`, then `scripts/release.py` `main()` with `pr_labels` stubbed to `[]`.
    - It prints `7.0.0`.
    - It rewrites both plugin.json files, the three Codex agent tomls and the CHANGELOG (`## 7.0.0 - 2026-12-06` with the compare link).
    - `check_refs.py` and `build_codex.py --check` both pass on the bumped tree.
    - `changelog_problems` passes: Breaking entries come first and `### Upgrade steps` is present.
  - V4: Clean zip. `git archive --prefix=plumb/ HEAD | tar -x` into scratch, then `python3 -I scripts/clean_release.py zipout commvnist` → exit=0. No case-insensitive hit for the handle remains. Size is 18 MB (13.1 MB archive, against 11.4 MB at b63b998).
  - V5: The counts in the description match docs/reviews/2026-12-06-rebuild/README.md and the files behind it.
    - Thirteen rounds.
    - Runs: 16+10+6+12+2+6+12 = 64. The reply.md counts per sample dir are 16, 10, 12, 2, 6 and 12; round 3's 6 runs are graded in r3-agent-operator.md.
    - Pairs: 8+4+6+6 = 24, with 5+2+2+3 = 12 preferring the rebuild.
    - Round 13 checked by hand: samples-r13-mapping.json against the six "Preference" lines of samples-r13-verdict.md gives 3 for the new text.
  - V6: D1 to D6 against the code:
    - D1: ADR 30 is accepted, and ADR 17 now reads `status: superseded by ADR 30`. RATIONALE.md exists.
    - D2: the charter's Labels line (plumb/skills/plumb/SKILL.md:66) lists 13 labels, and ADR 28 is superseded by ADR 29.
    - D3: the scan is `git log -p --cc … --all --not --remotes` (plumb/hooks/charter-gate.sh:428-436), in two passes of 32 MB each.
    - D4: plumb-ship/SKILL.md:26-30 uses `git commit --only` and asks before switching. `grep -rn worktree` finds no automatic ship worktree left.
    - D5: ADRs 29 and 30 read `accepted` with `decision-makers: commvnist`.
    - D6: the review README's "No round found nothing material".
    - The rule renumbering in the CHANGELOG matches the base charter's 21 rules against the new 19, one by one.
  - V7: Push hold on a real repository: a clone of this repo with its remote removed → deny, naming `89cdaa2 docs/reviews/2026-12-04-forty-rounds/round-14-review.md:22` (a commit from main). Wall time 0.93 s. A 40-commit repository with 80 MB of diff took 1.8 s.
  - V8: In a repository whose remote holds HEAD, with the charter loaded in the transcript:
    - `git commit -m "feat: add a" && git push origin HEAD` → deny "the check can't read every commit it may send (the command makes or brings in commits before it pushes)".
    - `git push origin HEAD` alone → no output, exit 0.
    - So every combined commit-and-push one-liner is held once, with or without a credential (charter-gate.sh:397).
  - V9: `git grep -n "AKIA\|SECRET=" b63b998 -- plumb/hooks/charter-gate.sh` finds nothing. 6.1.0 had no push hold at all; only check-commit.sh's post-commit note existed (b63b998:plumb/hooks/check-commit.sh:343).
  - V10: `python3 scripts/mutate_hooks.py` (full run, at head) → `102 of 105 killed; 2 survived (0 not in EQUIVALENT or ACCEPTED); B0 control: passed every suite`, `K10 STALE: its text occurs 0 times in plumb/hooks/check-commit.sh`, exit=1.
  - V11: K10's intent tried by hand in a scratch copy:
    - Drop `Why|` from check-commit.sh:348's label list → `scripts/test_check_commit.py` FAILED (failures=1).
    - Restore the 6.x list → FAILED (failures=4).
    - The suite still guards the line. Only the mutant's text is stale.
  - V12: Base README (b63b998:README.md:45) placed "plumb-auto's worktree and commits, under `.git`". Head puts it at `${XDG_STATE_HOME:-$HOME/.local/state}/plumb/worktrees/` (plumb/skills/plumb-auto/SKILL.md:45; README.md:48, which says "needs a step to run unattended"). The Upgrade steps (plumb/CHANGELOG.md:106-126) name no such step, and the CHANGELOG entry (plumb/CHANGELOG.md:57) is not marked Breaking.
  - V13: rules.sh with a repository on default branch `develop`, its remote added by `git remote add` and fetched, so there is no `origin/HEAD`, and `plumb agents: off` committed and pushed. `instructed … 'plumb agents: *off'` → "not counted". The loop at plumb/hooks/rules.sh:41 tries only HEAD, main and master.
  - V14: `git show fabec54 --stat` → charter-gate.sh `208 ++++----`, raw 145 lines removed and 63 added (82 net). Across the commit's hook and script files, 320 deletions against 199 insertions (121 net). charter-gate.sh is 574 → 492 lines over that commit and 526 at head.
- **Unchecked:**
  - The fast eval tier (`plumb/evals/_fast/run.py` without `--static-only`), Codex and Copilot. As the PR says, none ran.
  - Hooks inside a live Claude Code session. The checks here fed hook JSON by hand.
  - The real `gh api …/commits/<sha>/pulls` label lookup in release.py was stubbed. The PR has no labels today, so `release:*` overrides are untested.
  - Whether `/plugin marketplace add` can pin v6.1.0, which the description's "6.1.0 stays installable" rests on. It was not run, and README.md:5-17 gives no command for it.
- **Blocking:**
  1. plumb-auto's unattended runs break without an upgrade step: plumb/CHANGELOG.md:57 (and Upgrade steps, :106-126).
     - What goes wrong: a 6.x user who runs plumb-auto unattended allowed writes under `.git`, where 6.x README.md:45 put its worktree. 7.0.0 creates it under `~/.local/state/plumb/worktrees/` instead. Without `additionalDirectories` on Claude Code, or `writable_roots` on Codex, the run stalls at the first prompt.
     - Rule broken: a changed default with no upgrade line for who meets it. The PR's Risk and way back omits it too (V12).
     - Fix: in plumb/CHANGELOG.md, change line 57 to `- Breaking: plumb-auto makes its own worktree under \`${XDG_STATE_HOME:-$HOME/.local/state}/plumb/worktrees/<repository folder>/\`, where 6.x made it under \`.git\`, in a folder only you can read, outside the checkout and any \`.git\` folder, branched from the branch checked out where the repository has no remote.` and move it up among the Breaking entries. release.py fails the PR if a Breaking entry follows a non-Breaking one.
     - Then add under Upgrade steps: `6. If you run plumb-auto unattended, allow writes to its new worktree folder, \`${XDG_STATE_HOME:-$HOME/.local/state}/plumb/worktrees/\`: on Claude Code add it to \`permissions.additionalDirectories\` and allow edits there; on Codex add it to \`writable_roots\` in your permissions profile (README.md's host notes). Allowing writes under \`.git\` no longer covers it.`
     - Rerun V1, since the changelog check reads the order. (text fix)
     - [impact: every user who runs plumb-auto unattended; likelihood: the first task after updating]
- **Should fix:**
  2. The description's old → new line for the push hold is wrong against 6.1.0: /tmp/pr_body.md:39.
     - "where before only the pushed refs were read" describes this branch's round-4-to-9 state. 6.1.0 had no push hold (V9).
     - It also leaves out that every `git commit … && git push` one-liner is now held once, credential or not (V8).
     - Replace the sentence with: `Hooks hold where they never held before: a push is held once while any local commit no remote-tracking branch holds adds what looks like a credential, and a command that commits (or pulls from a path or URL) and pushes in one call is held once whatever it holds; 6.1.0 held no push. Making the same call again goes through.` (text fix)
     - [impact: whoever judges the merge from the description, and every user who meets the new holds; likelihood: every session that commits and pushes in one call]
  3. Upgrade step 3 is incomplete where `origin/HEAD` is unset: plumb/CHANGELOG.md:117 (and plumb/hooks/rules.sh:41).
     - What goes wrong: the default branch here is neither main nor master, and the remote was added by `git remote add` rather than a clone, so there is no `origin/HEAD`. A user then commits and pushes `plumb agents: off` as step 3 says, and the hooks still ignore it (V13).
     - Append to step 3: `Where the default branch is neither main nor master, check that \`git rev-parse --verify origin/HEAD\` succeeds, and run \`git remote set-head origin --auto\` if it doesn't; a remote added by \`git remote add\` has none.` (text fix)
     - [impact: users with `develop`-style defaults and added remotes; likelihood: occasional]
  4. The mutation harness exits 1 at head: scripts/mutate_hooks.py:215.
     - Round 12 (5cf98c8) changed check-commit.sh:348's label list, and K10's text no longer occurs, so the full run reports `K10 STALE` (V10).
     - The PR's V3 reads as if the harness were green, but it rests on a charter-gate-only subset and a 90-mutant run from before 5cf98c8. The suite itself still catches the fault (V11).
     - Fix: `('K10', K, "grep -Eq '^(Done|Verdict|Why|Decided|", "grep -Eq '^(Done|Verdict|Decided|"),`, then rerun `python3 scripts/mutate_hooks.py K10`.
     - Then make V3 read: `python3 scripts/mutate_hooks.py` → <n> of 105 killed, B0 passing, at <head>.
     - [impact: the next contributor's mutation run and the proof the PR cites; likelihood: every full run]
- **Waiting on:** none.
- **Suggestions:**
  5. The description's Unchecked line about macOS tools is now false: /tmp/pr_body.md:55.
     - CI's `check-refs (macos-latest)` ran every hook suite on this head under bash 3.2, BWK awk and BSD sed, and passed (V2).
     - Replace with: `macOS bash 3.2, BWK awk and BSD sed ran only through CI's macos-latest job (every hook suite, passing on 0ea31e9); no session on macOS ran with the hooks.` (text fix)
     - [impact: the record; likelihood: n/a]
  6. D3's figures are imprecise: /tmp/pr_body.md:28.
     - "bounded at 32 MB of diff" is 32 MB for HEAD and the named refs, then 32 MB more for the others (charter-gate.sh:435-436).
     - "deletes 124 lines" matches no measure (V14).
     - Replace with: `…bounded at 32 MB of diff for HEAD and the refs the command names, then 32 MB more for the others. … this change removes the parser, 82 lines net from charter-gate.sh.` (text fix)
     - [impact: the record; likelihood: n/a]
  7. The relative links in the release notes break on the GitHub release page: plumb/CHANGELOG.md:22, :65, :67.
     - `../docs/adr/0030-…`, `RATIONALE.md` and `../README.md#keeping-an-ai-credit` resolve against `/releases/tag/v7.0.0`, so they 404 there. They work in the file.
     - The older sections use the same pattern (pre-existing; offered as an issue).
     - Fix: absolute `https://github.com/commvnist/plumb/blob/main/...` links. clean_release.py redacts the owner in the zip either way.
     - [impact: readers of the release page; likelihood: each click]
  8. The "6.1.0 stays installable" way back names no command: /tmp/pr_body.md:41.
     - Install is from main's head (README.md:5-17; release.py's docstring "users install from main's head"), so after merge every update takes 7.0.0.
     - Fix: give the command or the zip (`plumb-v6.1.0-clean.zip` on the v6.1.0 release) that installs 6.1.0, or drop the claim. (text fix once the command is known)
     - [impact: a user who needs to go back; likelihood: rare]
