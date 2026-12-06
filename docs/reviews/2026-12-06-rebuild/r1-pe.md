# r1-pe: principal-engineer review of plumb, working tree at ab070b7 (6.1.0)

10 material and 9 minor findings, mostly contradictions between files and examples that break their own skill. The 19 charter-rule references all resolve, `python3 plumb/evals/_fast/run.py --static-only` exits 0, and no hook has a material defect.

## Material

**M1. Parsing rule refuses spellings a spec calls equal.** plumb-build/SKILL.md:43 says to refuse any other spelling instead of normalising it. That overrides specs that define equivalence: hostnames and email domains are case-insensitive (RFC 4343), Unicode needs normalisation (NFC). The rule also conflicts with :46, which says existing inputs keep their outcome. Failure: user-hostile refusals and regressions. Fix: "Canonicalise once, at entry, the forms the governing spec defines as equal; refuse every other form; existing inputs keep their outcome (:46)."

**M2. A request that names a step is a yes, but plumb-ship asks again.** The charter (SKILL.md:25) says a request that names a step is the yes for that step. plumb-ship/SKILL.md:39-40 tells the agent to write the pull request "before asking for the yes", and the yes must show the title and description whole. Failure: "open a PR" either stalls for a second approval or doesn't, depending on which file wins. Fix: in ship step 6, add "unless the request named the step (charter); then open it and show the text under Done."

**M3. Two rules act "at once" without the yes.**
- plumb-ship/history.md:12 says a failure on the merge commit "is this change's: fix it or revert it at once". That breaks rule 14, and a pushed revert needs a yes.
- plumb-operate/runbooks.md:19 says to revoke a leaked secret "at once". plumb-operate/SKILL.md:18 says every change to a live system needs a yes.

Failure: a needless revert, or a revocation that takes production down. Fix: "Attribute it by a rerun and the base's result; propose the fix or revert as the first Waiting on item." For the secret: "Ask to revoke as the first incident action, with what revocation breaks."

**M4. The reviewer can't run in the patch case.** plumb-build/review.md:9 and review-state.sh:8 hand over a patch when git's directory can't be written. plumb-review/SKILL.md:25 then requires `git worktree add`, which fails in the same sandbox. Failure: no runs, or the patch applied to the given checkout. Fix: add to step 4: "For a patch, copy HEAD's tree to a scratch directory (`git archive HEAD | tar -x -C <dir>`) and `git apply` there."

**M5. review.md:11 can't be carried out with the script.** It says to stage only your hunks "on such an index". review-state.sh creates its index internally and deletes it (:17-36). Failure: the operator's edits are judged as the change. Fix: a review-state.sh mode that stages given hunks into its temporary index.

**M6. Text in the diff can turn off its own review.** plumb-build/SKILL.md:62-63 honours a `plumb agents:` line in "a standing instruction file". On a contributor's branch (addressing review comments, plumb-auto), that file is part of the work. Failure: `plumb agents: off`, or the weakest model, added by the change under review switches off or weakens the independent review. The charter (:14) says that control can't be waived. Fix: "Read the line only from user-level files and the base branch's version; a diff that changes it is a Blocking finding."

**M7. The debug skill asks for a test that a rate-based cause can't meet.** plumb-debug/SKILL.md:44 requires a test that "fails before the fix on every run". :32 and :54 allow a cause shown only as a rate. Failure: a race goes unfixed or gets a weak test. Fix in :44: "…on every run, or where the cause can't be forced, at step 1's rate over N runs, with N and the bound under Verified."

**M8. The debug example makes claims a reviewer would correct.** The example in plumb-debug/SKILL.md:
- :77 "released in v2.3.0 and v2.4.0" has no run behind it, though :66 asks for `git tag --contains`.
- :82 V4 is only `git bisect log`. :65 also requires the reproduction failing on the commit and passing on its parent.
- :84 says "one indexed scan" for `LIKE '%-02-29'`. A leading wildcard can't use a B-tree index, so this is a full scan.

Fix: add the tag and parent/child runs, and replace the load claim with the plan read from `EXPLAIN`.

**M9. The explain example skips the explain skill's own steps.** plumb-explain/SKILL.md:24 requires one runnable check that prints the traced case. :21 requires running the case. The example (:41-55) does neither. Its opening sentence states "half a second of jitter" and base 1 s, which no T line or V run shows. Fix: add the check command and its output as V2, and trace the jitter bound at file:line.

**M10. The record rule is ceremony for small work, and the README's examples contradict it and the rest of plumb.**
- charter SKILL.md:82 starts a record at the "first wait on the operator". So every small fix that ends "Waiting on: commit" needs a file in `.git`, and record.md:12 requires its path under Done. The README's canonical example (README.md:73-95) has neither.
- That example also breaks plumb-test/SKILL.md:67 by making wrong versions in the operator's checkout. In V2 (:82), `git stash push … && …; git stash pop` pops an unrelated stash when the push fails. V3 (:83) runs `sed -i` on the tracked file.

Fix: start a record at the second diff or review round, or at a wait with unfinished steps of the work's own (not a yes for the next step). Redo V2 and V3 in a `git worktree` scratch copy, in Evidence form.

## Minor

- **m1.** plumb-test/SKILL.md:48 and the charter (SKILL.md:44) state the rule of three without its confidence level. It is 95%. Add "at 95% confidence".
- **m2.** plumb-auto/SKILL.md:27 cites "the second or third row of the charter's … table". The charter (:18-22) has bullets. Name the two bullets.
- **m3.** plumb-plan/records.md:7 puts MADR records at `docs/adr/`. MADR's own default is `docs/decisions/`, and no MADR version is named. Cite MADR 4.0; call the path plumb's.
- **m4.** plumb-operate/alerts.md:21 gives the 2%/1 h and 5%/6 h burn thresholds without their source. Cite the Google SRE Workbook, "Alerting on SLOs" (multiwindow, multi-burn-rate).
- **m5.** plumb-operate/backups.md:11 and plumb-build/migrations.md:10 say "a backup counts only once restored". Change it to "a backup scheme counts once a restore from it has run…".
- **m6.** plumb-build/review.md:34 and :51 send findings to "the report's Should fix". plumb-build's Output (SKILL.md:73-77) and the charter template (:84-95) have no such line.
- **m7.** In the plumb-review example (SKILL.md:104), V3 is a read but is lettered as a run. The charter (:70) cites reads by file:line.
- **m8.** plumb-jira/SKILL.md:56 says "threat and environment were scored". Those are CVSS 4.0 terms; 3.1 uses temporal and environmental. Name the terms per version.
- **m9.** plumb-plan/SKILL.md:53 lets a plan stay in the reply. :44 and review.md:12 make the plan's file the state the reviewer judges. Say: "write it to a scratch file for review."

## Sound

Rule cross-references, the hook label list, the Codex copies, ship mechanics, operate rollout and data fixes, the test proof, the cited authorities, and SDLC coverage (no phase gap found).

Not judged: the plugin copy the session loaded (/root/.claude/plugins/synced/…). It differs from this tree, with other labels and 21 rules.
