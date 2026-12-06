# r6: operator and technical-writer review of plumb at 1ee53d7

Ten findings are material. Four are upgrade surprises or overrides that don't work as documented: the `plumb agents:` line in CLAUDE.local.md, a standing yes placed per the docs, the Codex agent copies, and the upgrade search command. Three are false or incomplete doc claims: check-commit's body nag, the README's privacy sentence, and ADR 28's label list. Two are instructions an agent can't follow as written (plumb-build step 4's record-only probe, and step 7 in a session that can't start an agent). One is the operator-facing docs failing the plainness yardstick. The skills' report formats are consistent with each other, except for the README's own flagship example.

Method:
- I read README.md, plumb/README.md, CONTRIBUTING.md, RATIONALE.md, the CHANGELOG's Unreleased section, docs/adr/0027 and 0028, the charter and record.md, and plumb-build (with review.md), plumb-test, plumb-ship and plumb-debug. I skimmed the other skills' templates.
- I ran the static tier, the release check, the hooks and one task end to end, each in /tmp scratch.
- Only after that did I read r3-agent-operator, r5-pe, r5-test-writer, r5-sec, r5-fixes-skills and r5-fixes-hooks. None of the findings below appears in them, and the ones they raised are fixed in the text. The one exception, a remnant, is noted at m1.
- Nothing in /home/user/plumb was changed (`git status --porcelain` → empty).

## Runs

- R1: `python3 plumb/evals/_fast/run.py --static-only > /tmp/r6/static.txt 2>&1; echo "exit=$?"` (clone at 1ee53d7) → `exit=0`, all 22 checks `ok`.
- R2: `TITLE='refactor(plumb)!: rewrite the charter and skills in plain form' python3 scripts/release.py --check-pr origin/main` → `exit=0`. With `TITLE='fix(plumb): answer the fifth review round'` → `exit=1`, "the bump (patch) and the changelog's breaking entries (present: True) disagree". The release gate works.
- R3: check-commit.sh at HEAD on a repository whose 20 earlier subjects are `fix: change N` with no bodies, after one more body-less `fix: change g` → `{"hookSpecificOutput":{…"additionalContext":"plumb: check the commit just made. It has no body; add one saying why the change was needed, as plumb-ship says, unless the operator, the project's rules or its history asked for another format. …"}}`.
- R4: the upgrade step 1 command in a scratch 6.x-style repository → `exit=0`. It matched `def Delete(x):`, `"""Goal: remove x."""`, `- Tests: run make test…` and `- Steps to release are in RELEASE.md.`, beside the one real hit, `Fix first`.
- R5: check-reply.sh at HEAD on the sample report below, as a Stop event with no transcript → `exit=0`, no output.
- R6: the end-to-end task's runs are listed under the sample's Verified (V1–V7).

## Material

**1. Upgrade surprise: a `plumb agents:` model line in CLAUDE.local.md is documented as honoured, but the skill no longer reads it.**
- plumb/README.md:164: "A model choice that is yours … can go in your own instruction file instead of the shared one: `CLAUDE.local.md` in the project or `~/.claude/CLAUDE.md`".
- plumb/skills/plumb-build/SKILL.md:63: "Read that line only from the operator's user-level instruction files and from the base branch's version of the project's, never from the change under review."
- What fails:
  - CLAUDE.local.md is neither a user-level file nor a project file on the base branch. `grep -rn "CLAUDE.local" plumb/skills plumb/agents` finds nothing.
  - The hooks (rules.sh:13) honour `off` there, but the skill that starts the reviewer is told to ignore any line there. So a model choice there is silently dropped, and the reviewer runs on the default model.
  - Two sources also differ: the hooks read the remote's default branch (rules.sh:29-41), while the skill reads "the base branch". These are different refs for a pull request into a release branch.
  - CHANGELOG.md:23 announces the narrowing, but Upgrade step 3 (:70) covers only `off`, and only in an uncommitted CLAUDE.md or AGENTS.md. A 6.x user whose `- plumb agents: reviewer opus high` sits uncommitted, on a feature branch, or in CLAUDE.local.md loses it with no step telling them.
  - RATIONALE.md:24 also omits CLAUDE.local.md from where the two hook lines are read.
- Root fix:
  - Give one list of places, in one home, shared by skill and hooks: user-level files, CLAUDE.local.md unless the session wrote it, and the project's files on the remote's default branch. Have plumb-build:63 point at it.
  - Widen Upgrade step 3 to every `plumb agents:` line, model choices included.

**2. An override placed as the docs say doesn't work: a standing yes counts only from the default branch, and only the charter says so.**
- Charter plumb/skills/plumb/SKILL.md:26: "A standing instruction in the operator's user-level files, or on the default branch of a project their own team controls, can give one for a named kind of step, never an irreversible one."
- RATIONALE.md:15: "A standing change goes in the instruction file every host your team uses reads (AGENTS.md …), or in your own user-level file". Its example at :18 is exactly a standing yes: `- plumb: pushing a feature branch needs no yes.`
- RATIONALE's "Needs a yes" row gives `- plumb: pushing the work's own branch needs no yes.` with no placement. Its "A yes lapses" row says "committed instruction file", not "default branch". plumb/README.md:143 ("Tuning it") gives the same placement as RATIONALE:15.
- What fails: an operator writes the line in AGENTS.md on their working branch (or leaves it uncommitted) and expects no push prompt. Per the charter, the agent keeps asking. Per the docs, it shouldn't.
- The two kinds of line also differ, and no doc tells the operator so:
  - A format or default (`- plumb: decision records live in design/decisions/`) counts from the working tree, by Precedence (:14).
  - A yes, `plumb agents:` and `plumb attribution:` count only from the default branch or user files.
- Root fix: in RATIONALE "How overturning works" and plumb/README "Tuning it", say in one sentence that a line which gives a yes or lifts a check counts only from your user-level file or as committed on the default branch, and that any other line counts as soon as it is in the file. Align the two RATIONALE rows.

**3. Upgrade notes omit the Codex agent copies, which this release rewrote.**
- README.md:102: copies "don't update with the plugin", so copy them "again after each update".
- `git diff --stat b63b998 HEAD -- plumb/codex` shows all three `.toml` files changed. The scout's instructions changed most: "You have no shell: search and read files only".
- What fails: CHANGELOG Upgrade steps (:67-71) say nothing about re-copying. A Codex user keeps 6.1.0 agents, whose scout runs shell commands and whose reviewer and auditor lack the new no-network wording. The stale-version note only fires once the version line changes at release; nothing in the upgrade steps names the action.
- Also: on Codex the scout does have a shell. Agents there share the session's sandbox (README.md:107), and the `.toml` carries no tool limit. So "(the scout has none)" at README.md:57 and the copy's own "You have no shell" are false on Codex.
- Root fix:
  - Add an Upgrade step: "On Codex, copy `plumb/codex/agents/*.toml` again."
  - In README.md:57, scope "the scout has none" to Claude Code and Copilot CLI.

**4. Upgrade step 1's search command misses the user-level files and buries the real hits in noise.**
- CHANGELOG.md:68: `grep -rnE "Read first|Goal|Steps|Intent|Tests|Unknowns|Fix first|Delete|…" .`
- Run R4: it matches ordinary code and prose (`def Delete`, `Goal:`, `- Tests:`, `Steps to release`). In any real repository that means hundreds of lines, and it walks `.git` and vendored folders too.
- It searches only `.`. Yet the README tells operators to keep plumb lines in `~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`, `~/.copilot/copilot-instructions.md` and `CLAUDE.local.md`. The first three are outside `.`.
- Root fix: search the instruction files by name, and match the label forms plumb's text uses:

  ```
  grep -nE '\*\*(Read first|Goal|Steps|Intent|Tests|Unknowns|Fix first|Delete):|approve with suggestions|charter rule [0-9]+|\bO[0-9]+\b' \
    CLAUDE.md AGENTS.md CLAUDE.local.md .github/copilot-instructions.md \
    ~/.claude/CLAUDE.md ~/.codex/AGENTS.md ~/.copilot/copilot-instructions.md 2>/dev/null
  ```

  Then a separate `git grep` for scripts that parse replies.

**5. The hook table leaves out check-commit's most frequent note.**
- README.md:85 says check-commit asks for a Conventional Commits subject "(only where most of the last 20 subjects follow it, or there are none)", no AI credit, no credential or ignored file, "and asks a local merge commit with no body for the reason".
- What fails:
  - check-commit.sh:344 also asks every non-merge commit with no body for one. Run R3 shows it does so even where all 20 earlier subjects have no body.
  - The note's own exception ("unless … its history asked for another format") is left to the agent: the hook doesn't compute it, as it now does for the subject. Each such commit costs a model turn.
  - The table also omits the hook's first-person check (:325), its `--no-verify` / hooksPath check (:349), its tool-identity author check (:332) and its label-opening paragraph check (:337).
- This gap predates this release: 6.1.0's row had the same omission (`git show b63b998:README.md`). It is still a false inventory in the section that tells an operator what each hook does.
- Root fix:
  - Make the README row list every note the hook gives.
  - Apply the history test to the body check as CHANGELOG.md:21 applied it to the subject: skip it where most of the last 20 commits have no body.

**6. ADR 28, which RATIONALE cites for the label list, still states the old 19-label list as standing.**
- docs/adr/0028-a-menu-number-names-one-item-all-session.md:78: "What ADR 27 decided and still stands is restated here: one label list … (the format's head lines Done, Read first, Goal, Steps, Verdict, Intent, Tests, then …, Blocking, Fix first, Delete, Waiting on, Suggestions)".
- RATIONALE.md "Charter: Report", the Labels row, cites "28 (18 and 27 superseded)" as the record.
- What fails:
  - This release removes eight labels and adds Should fix. CONTRIBUTING.md:28 and ADR 22 make label names public API, and the charter (:55) says a choice like this gets a record that later work follows or supersedes.
  - No ADR supersedes 28, so the accepted record and the shipped charter disagree.
  - An operator who follows RATIONALE to the record reads the old list as current. An agent told to "read the accepted record first" (plumb/README.md:127) gets a contradiction.
- `grep -ln "Should fix" docs/adr/*.md` → nothing.
- Root fix: add ADR 29 (MADR, as CONTRIBUTING.md:23 says). It records the 13-label list, the mapping from CHANGELOG.md:8, and the menu as Blocking, Should fix, Waiting on and Suggestions. It sets 28's status to `superseded by ADR 29`, and RATIONALE's rows then cite it.

**7. The README's flagship report breaks the charter's form, and the README defines Should fix too narrowly.**
- plumb/README.md:86-88: Reviewed, then Unchecked, then Waiting on. There is no Should fix line.
- Charter :67 and :94: "A line with nothing to say is left out, unless its template gives it a `none`", and "- **Should fix:** … (or none)". So the example must show `- **Should fix:** none`, as plumb-debug's example now does (plumb-debug/SKILL.md:99, added by r5-fixes-skills item 3).
- plumb/README.md:65 lists only Waiting on as a line that says none. plumb/README.md:61 defines Should fix only as "a review's or audit's findings". Since r5, every builder's template uses it for "each reviewer finding left unfixed".
- What fails: the README example is the operator's model of a reply, and models copy examples. It now differs from the charter and from plumb-debug's example.
- Root fix:
  - Add `- **Should fix:** none` after Reviewed in the README example.
  - At :61, add "and, in a report of a change, each reviewer finding left unfixed".
  - At :65, name Should fix beside Waiting on.

**8. plumb-build step 4's last bullet can't be followed for code no running system calls.**
- plumb/skills/plumb-build/SKILL.md:49: "Before adding a check where callers met none, run it against what they send now (from logs, else in a mode that only records). Name each request it would refuse."
- End-to-end evidence: adding validation to `reserve()` is exactly "a check where callers met none". The project has no logs, no deployment and no traffic, and "a mode that only records" means building and deploying a shadow mode for a six-line guard. The step gives no proportion and no fallback.
- I did what a principal engineer would accept: a search of the callers (V6), and the assumption recorded under Assumed. The text names neither as enough.
- Root fix: scope the bullet to checks on a path that serves traffic. Elsewhere, the callers found by search stand for "what they send now", and an assumption about callers outside the repository goes under Assumed.

**9. plumb-build step 7 has no branch for a session that can't start an agent at all.**
- plumb/skills/plumb-build/SKILL.md:65: "Only with `plumb agents: off`, or once a start was made and refused (the refusal quoted under Verified), do the review yourself."
- End-to-end evidence: this session (an agent itself, with no agent-starting tool) can make no start, so there is no refusal to quote.
  - Read literally, the step leaves nothing to do: no review, and no rule for what to report.
  - check-reply.sh:145 accepts "unavailable|not available" in a Reviewed line, so the hook knows this case. The skill doesn't.
  - "Do the review yourself" also doesn't say by what steps: plumb-review's, or review.md's brief written to oneself.
- The same gap hits every non-plumb agent the subagent-start note governs. That note says "send no review … the agent that started you does each", while plumb-build says every diff is reviewed before its report.
- Root fix: add "or where the host gives this session no way to start an agent (say so under Reviewed)". Say "by plumb-review's steps 1–6, on the state review-state.sh made". In the subagent note, say the starting agent sends the review.

**10. The operator-facing docs fail the plainness yardstick the skills now meet.**
- style.md sets 12–25 words per sentence, "never over 40", and one instruction per sentence.
- A count (sentences split at `. ` before a capital, table cells separately) found:
  - README.md: 20 sentences over 40 words; the longest are 113 (the session-start.sh row, :81), 109 (charter-gate.sh's push hold, :84) and 103 (user-prompt.sh, :83).
  - CONTRIBUTING.md: 23 over 40; the longest are 126 and 116 (:19) and 107 (:30).
  - plumb/README.md: 12 over 40, max 73 (:136).
  - RATIONALE.md: 1 over 40.
- `scripts/lint_skills.py` holds skills to 70 words, but nothing holds the docs.
- What fails: the docs are where an operator decides whether to adopt and how to overturn. The hook table (README.md:81-87) is where they learn what runs on their machine, and each cell is one sentence of 60–113 words. In the charter-gate row, the hold rule, its exceptions, the push scan's ref logic and the reviewer refusal are all one cell.
- Root fix:
  - Split each hook row into a short "Does" (one line per behaviour, as bullets in the cell or a sub-list below the table), and move the ref logic to a "How the push hold finds commits" paragraph.
  - Split CONTRIBUTING.md:19 into a numbered list of what a sample must keep.
  - Extend `lint_skills.py`'s sentence check, or a sibling, to README.md, plumb/README.md and CONTRIBUTING.md, with the same lock that only shrinks.

## The end-to-end check

Task, in /tmp/r6/shop, a two-test Python package on `main` with Conventional Commits history: "Add input validation to `reserve()` in shop/inventory.py and commit it." I followed the charter, plumb-build (with review.md and review-state.sh), plumb-test and plumb-ship as written.

Sample report:

````markdown
`reserve()` now refuses a quantity that is not an int or is below 1, leaving stock unchanged; it is committed on the local branch `fix/reserve-qty`, unpushed, and reviewed by its author only, since no reviewer could be started.

- **Done:** fix(inventory): refuse a reservation quantity below one or not an int (92fccbcf2c5a on `fix/reserve-qty`, unpushed)
- **Why:** `reserve()` accepted any quantity: -3 added three units to stock, 0 on an unknown sku recorded that sku with no units, and 1.5 left fractional stock (V1, V5).
- **Decided:**
  - D1. Refuse rather than coerce: shop/inventory.py:13-16 raises TypeError for a non-int and ValueError below 1, over coercing with `int()`, which accepts "2" and truncates 1.5 to 1 (V3).
  - D2. A bool is refused: `True` is an int in Python, so without the check `reserve(stock, sku, True)` took one unit (V4).
- **Assumed:**
  - A1. No caller puts units back with a negative quantity: no caller outside the tests exists in this repository (V6). A caller elsewhere that does now gets ValueError.
- **Risk and way back:** a negative, zero, float or bool quantity changed stock and now raises with stock unchanged, for every caller of `reserve()`; a str or None raised TypeError from the comparison and still does, with a message naming the type. Dropping the branch undoes it before a push; after a merge, a revert commit does, discarding nothing, since the change writes no data.
- **Verified:**
  - V1: the new tests on the code before the change, in a scratch worktree: `git worktree add -q --detach /tmp/r6/shop-v0 HEAD~1 && cp tests/test_inventory.py /tmp/r6/shop-v0/tests/ && (cd /tmp/r6/shop-v0 && timeout 60 python3 -m unittest) > /tmp/r6/v1.txt 2>&1; echo "exit=$?"` → `exit=1`, `FAILED (failures=6)`: 0, -1, -3, 1.5, 2.0 and True accepted
  - V2: `timeout 60 python3 -m unittest > /tmp/r6/shop-v2.txt 2>&1; echo "exit=$?"` on 92fccbcf2c5a, working tree equal to it → `exit=0`, `Ran 5 tests`, `OK`
  - V3: coercion in place of the type check (`qty = int(qty)`), in a scratch worktree → `exit=1`, `FAILED (failures=4)`: `TypeError not raised` for 1.5, 2.0, '2' and True
  - V4: the bool check removed (`isinstance(qty, bool) or ` deleted) → `exit=1`, `FAILED (failures=1)`: `TypeError not raised` for True
  - V5: zero on an unknown sku, before and after: `python3 -c 'from shop.inventory import reserve; s={}; print(reserve(s,"ZZ",0), s)'` → before `0 {'ZZ': 0}`; after `ValueError qty must be at least 1, got 0`, stock `{}`
  - V6: `grep -rn "reserve(" --include=*.py . > /tmp/r6/v6.txt 2>&1; echo "exit=$?"` → `exit=0`, 6 lines, all in shop/inventory.py:8 and tests/test_inventory.py
  - V7: the lower bound moved to 2 (`if qty < 2:`) → `exit=1`, `ValueError: qty must be at least 1, got 1` in `test_takes_a_single_unit`
- **Reviewed:** none: this session has no tool to start an independent reviewer, so the change is reviewed by its author only.
- **Unchecked:** None as a quantity: the code before the change already raised TypeError for it, and no wrong version separates the new check from that.
- **Should fix:** none
- **Waiting on:** none
- **Suggestions:** 1. Push and open a pull request: the branch is local only; nothing reaches a reviewer until it is pushed.
````

Commit message (header 69 characters; the commit check at HEAD returned nothing):

```
fix(inventory): refuse a reservation quantity below one or not an int

reserve() took any qty: a negative one added units to stock, zero
recorded an unknown sku with no units, and a float left fractional
stock.

qty is now checked before stock is read: anything other than an int
(a bool included) raises TypeError, and an int below 1 raises
ValueError, with stock unchanged. A str or None already raised
TypeError from the comparison, and still does, now with a message
naming the type. Coercing with int() was rejected because it would
accept "2" and truncate 1.5 to 1.

A caller that passed a negative qty to put units back, or a float,
now gets an error; reverting this commit restores the old outcomes.
```

Where the text was ambiguous, contradictory or impossible:
1. plumb-build:49, the record-only probe, is material 8.
2. plumb-build:65, a session with no agent tool, is material 9.
3. Waiting on or Suggestions for an unrequested next step (minor m2). plumb/README.md:88 puts "Ship it" under Waiting on for a request that asked only for the fix. The charter (:95) says Waiting on holds "only what the work stopped for", and plumb-debug's example offers no ship step at all. I put the push under Suggestions. Another agent following the README would put it under Waiting on. The two replies' menus then differ.
4. plumb-ship step 1 before step 2 can't run in that order for a new commit. Step 1 needs a run "on that commit's tree", or a working tree where `git diff --quiet HEAD` exits 0, which is false until the commit exists. The workable order is commit, then check, then review the commit (review.md:14 agrees). Fix: retitle step 1 as a gate on what leaves the repository, or move it after step 2.
5. Two templates govern one reply. plumb-build says the reply "ends in the charter's report", with Done as the commit subject. plumb-ship's Done is "each commit by hash, subject and branch". I merged them. Neither says which wins when both skills are loaded. Fix: in plumb-ship's Report, "replaces the charter's Done".
6. plumb-test's Proof has no proportion clause. A six-line guard needed four hand-made wrong versions (V3, V4, V7, and one I could not make realistically for None, which went under Unchecked). plumb-build step 6 scales attempts to harm (:58), and style.md asks each skill to "say where the line is". plumb-test doesn't. Wording-level, but it is where most of the work's time went.
7. "Every input the request doesn't name keeps the outcome it gets now" (plumb-build:47). "Add input validation" names no class. Floats and bools are inputs the request doesn't name, so read literally, refusing them breaks this bullet. I took them as named by "validation" and put that under Decided. The text should say that a request naming a kind of check names the inputs that check exists to refuse.
8. A principal engineer would correct V3, V4 and V7 in my sample: the charter (:76) wants "what makes that state" whole and pasteable, and I gave the edit, not the command. Following that literally makes each line about 400 characters, as the README's V3 shows. That is acceptable, but nowhere is it said that a scratch-worktree recipe may be given once and referred to.

## Minor

- **m1. Round cap reads two ways.** plumb-build/review.md:45-46: "A finding still standing after two rounds goes under Waiting on" sits next to "Round 3 is the last". CHANGELOG.md:20 and RATIONALE's "three-round cap" say round 3. This is the remnant of r5-test-writer's minor that r5-fixes deleted half of. Say "a finding raised in round n that still stands after round n+1, or any finding after round 3".
- **m2. Waiting on versus Suggestions** for an unrequested ship step: see end-to-end item 3.
- **m3. README.md:89, "print only their own notes, which name at most a file or commit they checked", is false** for user-prompt.sh, which prints menu item titles taken from the transcript, and for session-start.sh, which prints the first two lines of records (a record opens with the conversation's request). The table says so. Fix the summary sentence.
- **m4. Upgrade step 2 (CHANGELOG.md:69)** lists six hook scripts. user-prompt.sh's behaviour changed through `menu.sh` and `user-prompt.md`, and `rules.sh` is new; whether Codex re-asks for a helper's change is undocumented. Either name the helpers or say Codex trust follows the command in hooks.json.
- **m5. plumb-debug's example contradicts its own Proportion.** It is a one-line fix ("importer/dates.py:17 compared the day with `last + 1`") yet uses a bisect, where :20 says such a fault "needs no bisect: `git log -L`". Its V4, `git bisect log`, can't be remade once the bisect is reset, so by the charter (:80) it belongs under Unchecked. Use `git log -L 17,17:importer/dates.py` in the example.
- **m6. RATIONALE gives "None useful" as the way to overturn 51 rows**, against "the operator … can overturn any of it" and its own "How overturning works", where any request outranks plumb. "None useful" mixes "can't be waived" with "you can, but shouldn't". Give the line and the risk anyway (for example, plumb-test 6: "Say 'no red run'; the test may test nothing"), and keep "Can't be waived" only for rules that protect others.
- **m7. CONTRIBUTING.md:30** cites `→ false at 2.1.0` as current evidence that main is unprotected, five major versions later. Rerun it or date it.
- **m8.** plumb-build step 1's baseline run (:30) is a run made for a claim, so by the charter (:73) it is reported, but plumb-build's Verified list (:78) doesn't name it. Add "the checks before the change" first.

## Checked and sound

- The 13 labels and their order match in the charter (:66), plumb/README.md:51, check-reply.sh:54 and every skill template. A label-order script over each skill's Report section found no label outside the list and no template out of order.
- The charter's rule renumbering in CHANGELOG.md:14 matches old to new rule by rule. AGENTS.md "charter rule 16" and CONTRIBUTING.md:19 "charter rule 12" point at the right rules.
- The major-release gate (R2), the static tier (R1), and review-state.sh on a commit (it printed `Judge: <HEAD>` and a claims path).
- Voice: the commit and pull request examples in plumb/README.md and plumb-ship carry no AI mention. check-commit at HEAD passed my sample commit.
- ADR supersession statuses in RATIONALE match CONTRIBUTING.md:19.
