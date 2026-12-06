# r12: technical-writer review of plumb's operator docs and skill text at f851af7

Request changes: five material faults remain. (1) The record folder `.git/plumb/` now also holds the work's worktrees, so the session hook lists worktree files as records, one group-writable file hides every record, and the documented `rm -r` deletes uncommitted work. (2) Upgrade step 3 fails as written: a `plumb agents:` line committed to the default branch counts only once pushed and fetched. (3) plumb/README.md promises a named-agent exception that no skill holds any more. (4) The CHANGELOG's Breaking section map names a "Reply" section that doesn't exist in four skills, and it leaves out other renames. (5) The charter's opening departs from accepted ADR 17 with no superseding record, while plumb/README.md still quotes the old sentence as "the bar". Everything else is minor.

Scope: README.md, plumb/README.md, CONTRIBUTING.md, plumb/RATIONALE.md, plumb/CHANGELOG.md `## Unreleased`, docs/adr/0028 and 0029, and plumb/skills/** for agent-facing consistency. Claims were checked by runs in /tmp/r12w (a clone of /home/user/plumb at f851af7; nothing in /home/user/plumb was changed). Findings raised and fixed in r6-operator-writer.md and r9-operator.md were dropped. The minor finding on README.md:90 is what is left of r11-sec's lazy-fetch finding.

## Material

### 1. Records and worktrees share `.git/plumb/`, so the record docs and the hook no longer hold

- **Where:**
  - plumb/skills/plumb-ship/SKILL.md:28 makes the work's branch "in a new worktree under the shared git directory: `git worktree add -b <branch> "$(git rev-parse --git-common-dir)/plumb/worktrees/<slug>" <base>`". plumb/README.md:104 says the same (`.git/plumb/worktrees/`). plumb-auto:44 and plumb-build:73 use it too.
  - plumb/skills/plumb/record.md:11 puts records at `plumb/<branch>/<start time>` in the same directory. :14 says "Change nothing else in that folder: other sessions keep their records there".
  - record.md:57 and plumb/README.md:67: "`rm -r "$(git rev-parse --git-common-dir)/plumb"` … removes all of its records … Removing one loses only its resume point."
  - README.md:109 says the session hook reads "the first two lines of the newest five plumb records". README.md:130 says the edit gate asks for record.md on "an edit to … the work's record".
- **What fails (each shown by a run):**
  - session-start.sh:73 runs `find "$r" -type f` over `$gitdir/plumb`, so files in a plumb worktree are listed as "plumb records" and their first two lines are quoted to the agent. A worktree's `.git` file is listed too.
  - A worktree file made under umask 002 (the Fedora and RHEL default, which record.md:13 itself names) makes `own()` reject the whole `.git/plumb` folder. Every real record in that repository is then hidden, and the operator is told to `chmod -R go-w` it.
  - The documented `rm -r` deletes the worktree and any uncommitted work in it. It also leaves `git worktree list` showing the worktree as `prunable`.
  - charter-gate.sh:466 matches `*/.git/plumb/*`, so every edit inside the work's own worktree is held for `record.md`. Only an edit to the record should be.
- **Runs (scratch repository /tmp/r12w/wt1/r):**
  - Setup: `git init`, one commit, a record at `.git/plumb/main/2026-12-06T10-00Z`, then `git worktree add -b fix/x "$(git rev-parse --git-common-dir)/plumb/worktrees/fix-x" main` and a file `notes.txt` in that worktree.
  - `echo '{"source":"startup"}' | sh plumb/hooks/session-start.sh` lists, newest first, `.git/plumb/worktrees/fix-x/notes.txt, branch worktrees/fix-x (no such branch here)` with its two lines quoted, then `.git/plumb/worktrees/fix-x/.git` (`> gitdir: …`), then the real record.
  - After `(umask 002; printf 'x\n' > .git/plumb/worktrees/fix-x/new.txt)`, the same run prints `plumb read no record in .git/plumb: … writable by a group or other user` and lists no records.
  - `rm -r "$(git rev-parse --git-common-dir)/plumb"` exits 0, and `git worktree list` then shows `…/.git/plumb/worktrees/fix-x f1c0c88 [fix/x] prunable`.
  - A PreToolUse Edit on `$PWD/src/a.py` with an empty transcript is held for "the plumb charter". The same Edit on `$PWD/.git/plumb/worktrees/fix-x/src/a.py` is held for "the plumb charter and the charter's record".
- **Who meets it:** every operator whose checkout is on another branch when plumb commits (plumb-ship step 2), and every plumb-auto run. This layout arrived in the eleventh round (r11-fixes-text), after r6 and r9.
- **Fix:** keep the worktrees out of the record root, for example `"$(git rev-parse --git-common-dir)/plumb-worktrees/<slug>"`. Change it in plumb-ship:28, plumb/README.md:104, README.md:47 and :213, and the CHANGELOG bullet that names `.git/plumb/worktrees/`. The `*/.git/plumb/*` gate pattern and the `rm -r` line then hold again. If the location stays, make record.md:57 and plumb/README.md:67 say the command also deletes worktrees: "removes all of its records and the work's worktrees, uncommitted changes in them included; run `git worktree prune` after". Also make session-start.sh skip `worktrees/`.

### 2. Upgrade step 3 doesn't make the line count

- **Where:** plumb/CHANGELOG.md:109: "One in an uncommitted CLAUDE.md or AGENTS.md, or only on a branch other than the default, no longer counts. Commit it to the default branch, or move it…". README.md:80 says the same for `plumb attribution: keep` ("committed on the default branch"). So does CHANGELOG.md:62.
- **What fails:** rules.sh reads the project's files only at `refs/remotes/origin/{HEAD,main,master}` where a remote exists (rules.sh:37-45). A commit on the local default branch is not on that ref until it is pushed and fetched. plumb/README.md:136 says this ("one in a local commit not yet on that ref" is ignored), but the upgrade step and README.md:80 don't. An operator who follows step 3 exactly gets the review back on (or the credit flagged), with no message saying why.
- **Run:** /tmp/r12w/ug2 has a bare `origin` and a clone, with `git remote set-head origin main`. In the clone, `- plumb agents: off` is committed to local `main` as AGENTS.md. Then `sh /tmp/r12w/probe.sh` runs `. plumb/hooks/rules.sh; instructed . /nonexistent 'plumb agents: *off'`. It prints `does not count`. After `git push origin main`, the same run prints `counts`.
- **Fix (text fix):** CHANGELOG.md:109: "Commit it to the default branch and push it, so that the remote's default branch as last fetched holds it (a local commit doesn't count), or move it to `CLAUDE.local.md` or your user-level instruction file." README.md:80: "in the project's AGENTS.md or CLAUDE.md as committed on the remote's default branch (pushed and fetched; see Choosing models), or in your user-level instruction file". Give CHANGELOG.md:62 the same wording.

### 3. plumb/README.md promises a rule the skills dropped

- **Where:** plumb/README.md:138: "Plumb then does each agent's work in the session and says so, except when you name an agent yourself: it then starts that one. Asking for a skill that uses an agent (plumb-auto, plumb-audit) doesn't count as naming it."
- **Evidence:**
  - The base had the rule. `git show b63b998:plumb/skills/plumb-build/SKILL.md` line 27: "with off, start one only when the operator names th[at agent]".
  - At HEAD no skill or agent holds it. `grep -rn -i 'name an agent\|names the agent\|operator names' plumb/skills plumb/agents` finds nothing.
  - What does hold is plumb-build/review.md:62: "Review the work yourself only with `plumb agents: off`, after a refused start … or where this session can start no agent". It has no named-agent exception. plumb-audit:20 says the same for auditors.
- **Rule broken:** CONTRIBUTING.md:185 says a change that cuts a behaviour removes every README promise of it in the same commit.
- **Fix:** delete the two sentences (text fix): "To run without subagents, because your budget or tool has none, write `- plumb agents: off` on a line of its own. Plumb then does each agent's work in the session and says so. Saying so in the session ("skip the review") turns the review off for that session." Alternatively, restore the exception in review.md's "Without an agent", with a CHANGELOG line either way.

### 4. The CHANGELOG's Breaking section map is stale and incomplete

- **Where:** plumb/CHANGELOG.md:16 says:
  - "plumb-test: steps 1 to 7, Proof and Output are new";
  - "plumb-review: Output → Depth, Grades, Finding form, Posting and Reply";
  - "plumb-plan: Output → The plan document and Reply";
  - "plumb-explain: Output → Reply";
  - "plumb-audit: Output → steps 1 to 7, Grades and Reply".
- **What's wrong:**
  - No skill has a Reply or Output section. All five have `## Report`. `grep -n '^## ' plumb/skills/*/SKILL.md` shows Report in plumb-review:82, plumb-plan:76, plumb-explain:26, plumb-audit:47 and plumb-test:74. The bullet was written in bc05de5, and 2bcae00 then renamed the sections to Report (`git log -S'Output → Reply' -- plumb/CHANGELOG.md` → bc05de5; `git log -S'## Report' -- plumb/skills/plumb-review/SKILL.md` → 2bcae00). A user who rewrites a citation of "plumb-review's Output" by this entry points it at a section that doesn't exist.
  - plumb-debug Output → Report is missing. So is plumb-refactor Output → Report, which also gains What counts as behaviour and Tool-made changes. The heading diff shows both (`git show b63b998:<f> | grep '^## '` against HEAD).
  - The plan document's headings changed too. ADR 22 and CONTRIBUTING.md:213 make "each format's headings" public API, but no entry maps the changes:
    - The base's design headings were Context, Contracts, Stored data, Dependencies, Failure modes and Test strategy. Test strategy had the sub-headings Risks and levels, Environments and data, Left untested and Exit criteria (b63b998 plumb-plan:20, :24).
    - HEAD has Problem, Requirements and acceptance criteria, Options and decision, Design, Risks and threat model, Test strategy (no sub-headings), Rollout and way back, Steps and Open questions (plumb-plan:61-74).
    - Failure modes → Risks and threat model, and the four test-strategy sub-headings, are breaking and not listed. The `S<n>.` line also lost its "reaches users by … watched by …" fields.
  - Upgrade step 1 (CHANGELOG.md:101) tells users to rewrite "a section by its new name", but its search finds no section names, so a citation of "Commits and branches", "The format" or "Output" is never found.
- **Fix (text fix for the map):** in CHANGELOG.md:16 replace each "Reply" with "Report" and "Proof and Output" with "Proof and Report". Add "plumb-debug: Output → Report. plumb-refactor: Output → Report; What counts as behaviour and Tool-made changes are new." Add a Breaking entry for the plan document: "Breaking: the plan document's headings are now Problem, Requirements and acceptance criteria, Options and decision, Design, Risks and threat model, Test strategy, Rollout and way back, Steps and Open questions. Failure modes → Risks and threat model. Test strategy's Risks and levels, Environments and data, Left untested and Exit criteria → one Test strategy part. A step line no longer has reaches-users-by and watched-by fields." Extend step 1's second search: `git grep -nE "Read first|Fix first|Unknowns|approve with suggestions|Commits and branches|Review feedback and integration|Changelogs and releases|The format|Failure modes|Other artifacts|Output"`.

### 5. The charter's opening departs from accepted ADR 17, and plumb/README.md still quotes the old one

- **Where:**
  - docs/adr/0017-the-north-star-is-the-bar.md:23 and :47 (status accepted): option 3's sentence "Plumb is plumb: work done with it is true to the line. …" "opens the charter and plumb/README.md".
  - The charter now opens differently (plumb/skills/plumb/SKILL.md:8): "Work done with plumb is correct and shows it. … Every choice names the strongest alternative and why it lost. … Where these pull apart: correct first, then clear, then small."
  - plumb/README.md:7 still bolds the old sentence and calls it "the bar every rule, step and format in plumb is held to".
- **Evidence:** `git log -S'true to the line' -- plumb/skills/plumb/SKILL.md` → c4f70f4 (this branch) removed it. No record supersedes ADR 17 (`grep -i 'supersed' docs/adr/0017*` → nothing; the RATIONALE.md:31 superseded list doesn't hold 17).
- **Rule broken:** records.md:14 says a change to any part of an accepted record is a new record that supersedes it. The README and the charter now state two bars.
- **Fix:** either write ADR 30 superseding ADR 17 with the new opening and make plumb/README.md:7 quote the charter's sentence, or restore ADR 17's sentence as the charter's first lines. Either way, the README and the charter must state one bar.

## Minor

- **m1. README.md:90 against :148 and the CHANGELOG.** README.md:90 says "None makes a network call", and CHANGELOG.md:65 says "fetching nothing in a partial clone". But README.md:148 and charter-gate.sh:410-411 say that git older than the May 2024 security releases ignores `GIT_NO_LAZY_FETCH` and fetches. Make :90 say "None makes a network call, except a lazy fetch in a partial clone on git older than 2.39.4/…/2.45.1 (see How the push hold finds commits)". Make the CHANGELOG say "fetching nothing in a partial clone on git that honours `GIT_NO_LAZY_FETCH`".
- **m2. Skip phrases narrower in README than in code.** README.md:189-192 lists "a clause after ', and'" and three phrase families. check-reply.sh:165 also accepts a clause after ", then", ", but" or ", so", and also "don't do/want/need the review", "do not …" and "no need for a review". Either list "and, then, but or so" and "don't (or do not) run, start, do, want or need the review", or say the list gives examples.
- **m3. ADR 29 disagrees with the CHANGELOG on two points.**
  - docs/adr/0029:63 maps Unknowns to "the plan document's Open questions part, and the plan reply's Unchecked line". CHANGELOG.md:8 and plumb-plan:89 also send each question the operator answers to Waiting on, with a recommended answer. Add that to the ADR's mapping.
  - :11 and :27 count "nineteen labels". The source it cites (comparison.md E3) and the base charter (19 labels plus the "a plan's Unknowns" alias) give twenty. Pick one count.
- **m4. A moved kind of work is not marked Breaking.** CHANGELOG.md:29 says "A dispute of a choice the agent made goes to the charter's 'When challenged', not to plumb-explain", and plumb-explain's description now says so. CONTRIBUTING.md:214 calls "moving a kind of work from one skill to another" breaking. Mark it `Breaking:`, or say why it isn't a move (the old description never claimed disputes).
- **m5. The review's Verdict line changed shape unlisted.** It became `<verdict>, on <commit>, <depth>: <why that depth>` (plumb-review:87). That is a format head line under ADR 22. Name it in the verdict Breaking entry (CHANGELOG.md:13).
- **m6. Agent-facing terms left over from removed parts.**
  - plumb-ship:24 says "each exit criterion needs its run", but plumb-plan no longer defines exit criteria (its Test strategy says "what must pass before shipping"). Use "each check the plan's test strategy says must pass before shipping".
  - plumb-plan step 1 keeps the title "State the goal as outcomes" (public API) while its body and the CHANGELOG replace outcomes with requirements R1…. Add one clause to the step: "the outcomes, as requirements R1, R2, …".
  - The hooks' notes (user-prompt.sh, check-reply.sh:192) say "menu", a word no skill uses (`grep -rni '\bmenu' plumb/skills` → nothing). The charter's Numbering bullet could open "The menu, the items under Blocking, Should fix, Waiting on and Suggestions, …".
- **m7. The charter says "every diff is reviewed independently before it is reported"** (SKILL.md:53). review.md:60-64 makes the author's own review stand with agents off or unavailable. Add "or as review.md's Without an agent says".
- **m8. plumb/README.md:136 lists fewer project files than rules.sh reads.** It names "the project's `CLAUDE.md`, `AGENTS.md`". rules.sh:9-10 also reads CLAUDE.md and AGENTS.md in each folder from the session's folder up to the top level, and reads from disk outside any repository (:16). One clause fixes it.
- **m9. check-commit's label check.** It flags `Why:` … `Suggestions:` (check-commit.sh:348) but not `Verdict:`, `Blocking:`, `Should fix:` or `Waiting on:`, each also read as a trailer. README.md:166 is accurate only by its "(`Why:`, `Decided:`)" example.
- **m10. The identity note talks of a merge.** check-commit.sh:344 and README.md:169 say "ask … which identity the merge carries". plumb-ship step 3 asks which identity to use before the first push and re-authors every unpushed commit, so "the merge" is the wrong object. Use "which identity the commits carry before the first push".
- **m11. Upgrade step 1's search exits 2** whenever one of the listed files is missing (seen in /tmp/r12w/ug: hits printed, `exit=2`), so it reads as failed. Add "an exit status of 2 only means a listed file doesn't exist". Its `charter rule [0-9]+` also misses bare "rule 13" citations; mention them.
- **m12. Upgrade step 5** runs `cp plumb/codex/agents/*.toml` with no clone named. README.md:210 says "from a clone of this repository". Add "from an updated clone of this repository".
- **m13. CONTRIBUTING.md:161** names "the shared branch" among terms "set by the charter's first use". The charter never uses it (pre-existing: the base charter didn't either), while plumb-ship and plumb-operate do. Either define it in the charter or drop it from the list.
- **m14. Plainness.** README.md:141 runs to 260 words in one paragraph. "So a push holds whatever the command does before it to choose what it sends" can't be read on first pass. Split it into what is read, what triggers a hold, and what a repeat does. plumb/README.md:136 (≈230 words) needs the same.

## Checked and sound

- The static tier passes. `python3 plumb/evals/_fast/run.py --static-only` → 24 `ok`, one "not run: … release.py --check-pr". With tags fetched, `… --static-only --pr-title 'feat(plumb)!: rebuild every skill in plain form' --pr-labels release:major` → exit 0, the changelog check `ok`.
- plumb/README.md:51's thirteen labels and their order match the charter (SKILL.md:66), check-reply.sh:54 and menu.sh. The PR description headings (Why to Unchecked, Reviewed aside, Where to start) match plumb-ship:136-149. The letter scheme (D, A, V, R, S, T) matches plumb-plan:22/:73 and plumb-explain:28.
- The CHANGELOG's rule renumbering matches the step-title diff, old 1-21 → new 1-19 (diff of `^[0-9]+\. \*\*` titles, base against HEAD). Every skill's step titles are unchanged but for punctuation, and new steps come after the last.
- Upgrade step 1's grep finds `**Read first:**`, `charter rule 13`, `O2` and "approve with suggestions" in a test CLAUDE.md, and it doesn't match `O2Auth`.
- Upgrade step 2's hook list matches `git diff --stat b63b998 HEAD -- plumb/hooks`; hooks.json and session-start.md are covered by "any other hook Codex asks about".
- Upgrade step 4's script works in /tmp/r12w/mig, with a record made under umask 002 in `$TMPDIR/plumb_records/myrepo/main/` and the script run as given. session-start.sh then lists `…/.local/state/plumb/records/myrepo/main/2026-12-05T10:00Z, branch main` with its lines.
- plumb-debug/kinds.md's bound command gives p = 0.104 for 5 in 20 and k = 63, and k = 1347 for 1 in 10, as kinds.md and plumb-debug:51 state.
- The review round cap (plumb-review:24, review.md:45-46), verdict names (plumb-review:87, :97), audit grades and lines (plumb-audit:40-57), alert thresholds (alerts.md:22) and Fisher's test (plumb-debug:64) match their CHANGELOG bullets.
- No removed label, marker or old section name is left in the skills, agents, hooks or READMEs (`grep -rnE 'Read first|Fix first|Unknowns|\(inferred\)|\(argued\)|Other artifacts|\bOutput\b|approve with suggestions|\bO[0-9]\b'` → only retiring.md:20's prose "Read first the retention rules").
- The ADR statuses match RATIONALE.md:31's superseded list (10, 11, 12, 14, 15, 16, 18, 27, 28).
