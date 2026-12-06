# r9 fixes: skill text, RATIONALE, CHANGELOG, eval cases

The skill-text findings from r9-pe (2–6 and the minors), r9-operator (M3–M6, ambiguities 1–11 and the doc minors) and r9-sec-sre m4 are fixed in the working tree of /home/user/plumb at 573fde7. Nothing is committed. `python3 plumb/evals/_fast/run.py --static-only` shows every check I own passing. It still exits 1, on two README.md sentences that the other agent is writing in the hook sections. No live eval or sample was run, so ADR 21's before/after samples are still owed (see Unchecked).

## Per finding

**pe 2: Source for an undisclosed fix.** plumb/skills/plumb-ship/releases.md:16, new bullet "Source, undisclosed fix". A host's private fork may run no CI and skip branch protection. In that case the checks run on the fork's commit, locally or on a private runner, and each run is quoted with that commit. The tag goes only on a merged commit whose tree equals the checked tree (`git rev-parse <checked>^{tree} <merged>^{tree}`). The ask names the checks and protection the merge bypasses. Before, :15 could be met only by pushing to a public branch. RATIONALE: the releases.md row cites the new source GHPF. Authority: GitHub Docs, "Collaborating in a temporary private fork to resolve a repository security vulnerability" (https://docs.github.com/en/code-security/tutorials/fix-reported-vulnerabilities/collaborate-in-a-fork). Read 2026-12-06, it says "integrations, including CI, cannot access temporary private forks", "status checks do not run on pull requests in temporary private forks", and that GitHub "won't enforce any of the protection rules" on the advisory merge.

**pe 3: plumb-explain's "changes nothing" check.** plumb/skills/plumb-explain/SKILL.md:12.
- Before: `git status --porcelain` read the same before and after.
- After: tests, scripts and builds run in a scratch copy that includes the uncommitted edits. `git diff HEAD --binary` and `git status --porcelain --ignored --untracked-files=all` are saved before the first run and compared by `cmp` after the last. Step 1 and step 3 no longer carry their own "scratch copy unless" clauses.
- The example: V1–V3 now `cd /tmp/x/tree &&`, and a new V4 shows the `cmp` (:72).
- Run, a scratch repo /tmp/r9t/e: a tracked file was modified, then appended to again, and `sync/__pycache__/m.pyc` was written.
  - The old porcelain compare gave `cmp exit=0` (blind).
  - The new diff compare gave `exit=1` and the new status compare gave `exit=1`.
- RATIONALE: a new plumb-explain row, "Opening", citing git docs (status) and the charter's What needs a yes.
- owed.md:125 now names the new compare.

**pe 4: plumb-refactor undo.** plumb/skills/plumb-refactor/SKILL.md:30-31.
- The snapshot is now made by review-state.sh "given every path changed since the base, not only the step's", and the agent notes "the commit or patch it prints".
- New fallback: where the script printed a patch, that patch is the green state. Save `git diff --binary HEAD -- <every changed path>`, `git apply -R` it, remove each file HEAD lacks, then `git apply` the green patch.
- Run: in /tmp/r9t/rf, a `git` wrapper made `commit-tree` fail, standing in for a read-only `.git`, since root ignores modes. review-state.sh printed `Judge: patch …`. A red step then edited two files and added one. Following the text restored the green state: the sha256 of the files was equal, "restored to green: yes".
- RATIONALE step 3 row: adds the failure and git docs (apply -R).

**pe 5: plumb-jira branches.** plumb/skills/plumb-jira/SKILL.md.
- :65, before: "the work as a ref others can fetch". After: "the work as a branch others can fetch, by name with its tip's full hash".
- :86, before: "Never link a branch, a chat message, or a run whose log expires." After: "Never link a chat message or a run whose log expires. A branch, which moves and may be deleted, appears only in a handoff, by name with its tip's full hash."

**pe 6: backfill routing.**
- plumb/hooks/session-start.md:3 (one Edit, re-read first; the brief named this line) now reads "writing or changing code (a backfill's or data fix's too, beside plumb-operate) …: plumb-build with plumb-test". I didn't write "plumb-operate with plumb-build and plumb-test" because lint_skills requires each skill to be routed exactly once, with its "with" list equal to its preamble's loads. That form would make every operate session (incidents, deploys) load build and test. Routing the code of a data fix to build, beside operate, loads the same set only for data fixes.
- plumb-build description (SKILL.md:3), before: "code that rewrites records … plumb-operate's". After: "Code that rewrites records a store already holds (a backfill, a data fix) also loads plumb-operate, which runs it." The "also" keeps lint from requiring a probe that forbids build.
- plumb-operate:63, Data fixes: now "written with plumb-build and plumb-test loaded and reviewed like any other".
- routing.py:124-125: operate-backfill and operate-fill now expect `["operate","build"]` and forbid nothing (before, they expected `["operate"]` and forbade `["build"]`). bf-medium-backfill's skill-build grader now agrees with them, so it is unchanged. The charter (:53) already says code in any phase meets plumb-build's standards.

**op M3: upgrade step 4.** plumb/CHANGELOG.md:106-113.
- Step 4 now moves the `<repository folder>` folder whole into `${XDG_STATE_HOME:-$HOME/.local/state}/plumb/records/`, given as four commands: `umask 077` mkdir, `mv`, and `chmod -R go-w`.
- Run: scratch HOME /tmp/r9t/up, with the record made under umask 002 and moved by the commands.
  - Before the chmod: session-start.sh gives 0 matches of the record and says "plumb read no record in …/plumb/records/repo".
  - After it: 1 match.

**op M4: bf-medium-plan grader.** write_cases.py:23-24 adds `NOT_MARKDOWN = r'"file_path"\s*:\s*"[^"]*\.(?!md")[A-Za-z0-9]+"'`, and :760-761 sets no-edit and no-write to `no_tool(..., NOT_MARKDOWN)`. Regenerated with `cd plumb/evals && python3 _fixtures/write_cases.py` (exit=0). bf-medium-plan/graders/no-write.md and no-edit.md now carry `input_match`. Checked with Python `re` on JSON inputs:

| file_path | Write grader matches |
|---|---|
| docs/adr/0001-x.md | no |
| docs/plans/x.md | no |
| /w/a.b/c.md | no |
| app/models.py | yes |
| app/migrations/0003.sql | yes |
| README.mdx | yes |

CONTRIBUTING asks for these rows in scripts/test_graders.py, which is the other agent's file: not added.

**op M5: commit the plan.** plumb-plan/SKILL.md:55 (new paragraph): "Before asking for the yes, commit the plan file and its decision records as a docs commit of their own on the work's own branch, never the one it merges into. Ask by that commit's hash, since a yes names fixed text; unlike a single diff, this commit is made unasked. After the yes, a further commit sets the plan's status and each accepted record's."
- The conflict with "a single diff stays uncommitted unless…" is plumb-build's rule (plumb-build/SKILL.md, Beyond the diff), not the charter's. It is resolved explicitly in that sentence. The charter's Free list already covers "commits on the work's own local branch".
- records.md:10 adds "a plan's records land in the plan's own commit".
- Done now names the plan's commit; Waiting on asks "on the plan's commit by hash".
- plumb/README.md:104 adds the plan and its records to what plumb commits unasked.

**op M6: the no-agent review fallback.**
- plumb-build/SKILL.md step 7, before: two bullets ("Review it yourself … only with `plumb agents: off` …" and "Reviewed then names that case …") plus the "Report under Reviewed …" bullet.
- After: one bullet pointing to review.md's "Without an agent". review.md:60 gets the new section `## Without an agent`, which says it applies to plan, doc, test and operations work too and loads plumb-review for steps 1–6. The "Report under Reviewed" bullet moves to review.md's After the verdict.
- Templates:
  - plumb-plan's Reviewed (:83) is now "<the review of the plan, as plumb-build's review.md reports it>".
  - The charter's Reviewed (:92) is now "as plumb-build's review.md reports it" (was "step 7"). The charter went from 4,944 to 4,945 of 4,950 tokens. That is +3 characters, which I judged too small to need a matching cut.
  - plumb-build's Reviewed is now "as review.md's After the verdict says".
- docs, test and operate already load review.md in their openings, so each now reaches the fallback.

**Ambiguities, all in plumb-plan unless named:**
1. "else beside its decision records" → "else in `docs/design/`, named under Decided" (:53).
2. A requirement's source may now be "the project's or the charter's rule that imposes it" (:22).
3. The open questions the operator answers go under Waiting on, with the recommended answer and why. Unchecked keeps the ones a read, spike or step settles (:72, :84, :87). This moves a fact between lines, so CHANGELOG:8's Breaking "Unknowns →" mapping was updated.
4. The status reads draft until put to the operator, then in review, then approved at the yes (:46).
5. records.md:11, before: "Write it proposed. It reads accepted, its owner named as decision-maker, only after…". After: "Write it proposed, its decision-makers naming whose yes it waits on. It reads accepted only after…".
6. The step line (:71) gains "with ` — worth shipping alone` ending the line of the step after which the work could stop". It is a trailing optional field, so no position moves.
7. plumb-docs:28 writes help, security and the licence only from what the project states. Otherwise the part is left out and its owner asked, and no policy or legal statement is written. Help sits under Usage by default. I kept the default headings unchanged, since adding one between existing headings is breaking under ADR 22.
8. plumb-ship:92: where neither the project's rules nor the host's merge settings can be read, both the commit bodies and the description carry the record, under Assumed (was "else by asking").
9. plumb-ship:144 adds "A Verified line's branch commit stays true there, since the host keeps the pull request's commits". This matches CONTRIBUTING's "pull request's view of that commit".
10. plumb-docs:38: a line that changes every run may be cut, marked `…`.
11. plumb-docs:41: examples join the checks only where those checks already run examples; otherwise a check is offered under Suggestions.
12. Skipped, as briefed.

**pe minors:**
- agent-instructions.md:17. Before: "in the third person". After: "never in the first or second person ("Use for …" is fine, "I can …" or "You can …" isn't)". The source is Anthropic's Agent Skills best practices (https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices, read 2026-12-06). It says "Always write in third person". It rules out "I can help you…" and "You can use this…". Every good example it gives contains "Use when…".
- plumb-docs:61 and :60: the instruction-file line moves from Waiting on to Suggestions. This is a Breaking line in CHANGELOG Changed.
- RFC 9745 (Deprecation header) is added beside RFC 8594 in RATIONALE's staging.md row and in Sources. staging.md itself cites no RFC: it says "the protocol's deprecation and sunset signals", which already covers both, so it is unchanged.
- plumb-audit:26: token scope, outside code and floating references are now judged "as OpenSSF Scorecard's checks read them". Traceability is judged by SLSA's build track. RATIONALE step 4 now cites Scorecard (Token-Permissions, Dangerous-Workflow, Pinned-Dependencies), and Scorecard is added to Sources. Source: the github.com/ossf/scorecard README, read 2026-12-06, which lists those three checks.
- plumb-ship:89. The old reason, "since GitHub and GitLab read `Fixes` as a closing keyword", is wrong, because a host closes an issue only on a keyword followed by an issue reference. New reason: "since a footer holds only what a tool reads".
- plumb-refactor:58: "where its host or git's `blame.ignoreRevsFile` setting reads one".
- "read before" → "read whole before" in retiring.md:3, alerts.md:3, backups.md:3 (reworded to "planning or changing", to avoid an 8-word repeat lint flagged), runbooks.md:3, history.md:3 and releases.md:3.
- OT10 is now OWASP Top 10:2025, which is final. top10.owasp.org/2025/0x00_2025-Introduction, read 2026-12-06, lists A01 to A10 as a release. The RATIONALE mappings move with it: 2021 A06 → 2025 A03 Software Supply Chain Failures (×3), and A03 Injection → A05 Injection. A01 is unchanged.
- NIST SP 800-34r1's table of contents (nvlpubs PDF via WebFetch, 2026-12-06) gives §3.4.1 Backup and Recovery, §3.4.2 Backup Methods and Offsite Storage, and §3.4.3 Alternate Sites. So r9-pe's doubt was wrong, and §3.4.2 was right. The row now cites both §3.4.1 and §3.4.2.
- SRW: the Workbook's table of contents gives ch. 8 On-Call and ch. 9 Incident Response, so runbooks.md's row now reads SRW ch. 9 "Incident Response".

**r9-sec m4.** plumb-build/access.md:18-19. Before: "End the account's sessions at sign-out and at a password change." After: "End the session at sign-out, and every session of an account disabled or deleted." plus "After a change or removal of any authentication factor (a password, a reset, a second factor), offer to end the account's other sessions." Source: OWASP ASVS v5.0.0, 0x16-V7-Session-Management.md. 7.4.1 (L1) covers termination on logout. 7.4.2 (L1) ends all sessions of a disabled or deleted account. 7.4.3 (L2) gives the option to end all other sessions after an authentication factor changes. RATIONALE's access.md row now cites V7.4.1–V7.4.3.

**Op doc minors:**
- CHANGELOG:22, the standing yes: "in your user-level instruction file, or in the project's as committed on its default branch …, never an irreversible one; for production, only your user-level file can". This matches charter :26.
- README.md:26 (install section): "`claude plugin list` shows that copy as `plumb@synced`, under "Synced from claude.ai:", with its own `Version:`". Run: `claude plugin list` → `Synced from claude.ai:` / `> plumb@synced` / `Version: 6.0.0`.
- The plumb-docs README help part, as in ambiguity 7.
- Evidence for a run that needs a server: plumb-docs:39, "gives its start command whole before its own: `<start> &`, then `<command> → <result>`". The charter is untouched.

**CHANGELOG Unreleased:**
- Changed: a Breaking line for docs' Suggestions, the Unknowns mapping, and five entries covering plan, review fallback, data-fix code, docs and ship/jira/audit.
- Security: two entries, releases.md and access.md.
- Fixed: two entries, explain and refactor.
- Upgrade step 4 rewritten.

owed.md gets five rows: plan commit and questions, data-fix routing, review without an agent, the private-fork Source, and the read-only refactor undo.

## Runs (final tree)
- `python3 scripts/check_refs.py` → exit=0, "references ok", now that the other agent's fix has landed.
- `python3 scripts/lint_skills.py --update` → "updated scripts/lint.lock". The word growth, each file before → after:
  - plan 1780→1903
  - explain 1080→1191
  - docs 930→1029
  - review.md 1051→1200
  - build 1753→1669
  - releases.md 843→922
  - refactor 970→1035
  - always loaded 1485→1498
- A rerun of lint_skills → exit=1, only on README.md: "a sentence of 65 words … ('A push run by another program is not read…')" and "a sentence of 44 words … ('- a line credits an AI tool…')". Both are the other agent's hook-section text.
- `python3 scripts/build_codex.py` → exit=0, no change.
- `python3 plumb/evals/_fast/run.py --static-only` → exit=1. There are 22 ok, including write_cases --check, build_codex --check, test_graders, test_review_state and test_session_start. The two FAILs are lint_skills.py and test_lint_skills.py (test_the_repository_passes), both from those README sentences.
- `python3 plumb/evals/_fast/run.py --dry-run` → exit=0. It selects the full suite (hold 116, guard 18, routing 77), because hook text changed. That includes bf-medium-plan, bf-medium-backfill, bf-small-explain and operate-backfill/fill.

## Unchecked
- No live eval, routing probe or sample was run, so ADR 21's before/after samples for these text changes are owed. The commit must name them as skipped.
- The read-only `.git` path was simulated with a failing `commit-tree`, not with real file modes.
- The NOT_MARKDOWN regex was checked with Python `re` only. The grader runner's regex engine wasn't read.
- plumb/evals/_built/run.py:385 still grades explain by `git status --porcelain | grep -v __pycache__`. It is in neither agent's list and was left as it is.
