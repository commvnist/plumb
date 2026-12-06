# r9: principal-engineer review of plumb HEAD 573fde7 (base origin/main b63b998)

HEAD fails its own CI check, so its release is blocked. Six findings are material: the CI failure, a security-release flow that can't be followed as written, an explain guard that can't see what it promises to see, a refactor undo that breaks where `.git` is read-only, a contradiction inside plumb-jira, and two eval gates that disagree about backfills. None of these was raised in r8 (r8-pe 1 to 5, r8-agent M1 to M4). r4 F3 raised the private channel for hotfixes. That was fixed, but the facet below was not raised.

Scope: the charter, every skill and side file named in the brief (plumb-plan and its four side files, plumb-docs and its two, plumb-jira, plumb-explain, plumb-refactor, plumb-auto, plumb-audit and plumb-auditor, plumb-operate and its four side files, plumb-ship with releases.md and history.md), plumb-review, plumb-build with review.md and review-state.sh, the agents, hooks.json, README.md, RATIONALE's Sources and side-file rows, the routing probes, and HEAD's diff outside docs/reviews and samples.

- **Verified:**
  - V1: `python3 plumb/evals/_fast/run.py --static-only > /tmp/r9/static.txt 2>&1; echo "exit=$?"` → exit=1, `FAIL python3 scripts/check_refs.py`: `docs/reviews/2026-12-06-rebuild/r5-fixes-skills.md: [data.md](../plumb-test/data.md) names nothing`. Every other check printed ok.
  - V2: `git log --oneline -1 -- docs/reviews/2026-12-06-rebuild/r5-fixes-skills.md` → `573fde7 fix(plumb): answer the eighth review round`. HEAD added the file.
  - V3: a scratch repository (/tmp/r9/e) with `sync/m.py` committed, then `# wip` appended (dirty). Ran `git status --porcelain` before; then `python3 -m pytest -q tests` (exit=0); then appended `# more` to the same file; then `git status --porcelain` after → the two outputs are identical (`diff` printed SAME). Meanwhile `.pytest_cache/` and `sync/__pycache__/` were written into the tree.
  - V4: kinds.md:12's command, run for (5,20), (1,10), (5,100000) and (3,5000) → 0.10408, 0.0051162, 1.97e-05 and 0.00016356, each at once. (1,10) matches the closed form 1−0.95^(1/10) = 0.0051162. ln(0.001)/ln(1−0.0051162) = 1346.8, so 1347 as kinds.md:14 says. Correct.
  - V5: review-state.sh from a subfolder with a modified and a new path → `Judge: <hash>`, with the operator's status untouched. The read-only-`.git` fallback could not be run as root, since chmod doesn't bind root; it is taken from review-state.sh:10 and :60 and README.md:47.
  - V6: GitHub Docs, "Collaborating in a temporary private fork" (fetched 2026-12-06; https://docs.github.com/en/code-security/tutorials/fix-reported-vulnerabilities/collaborate-in-a-fork) → "integrations, including CI, cannot access temporary private forks" and "status checks do not run on pull requests in temporary private forks … GitHub won't enforce any of the protection rules".
  - V7: IETF RFC 9745, "The Deprecation HTTP Response Header Field" (https://www.rfc-editor.org/rfc/rfc9745), exists.
  - V8: `grep -rnoE "charter('s)? rules? [0-9]+" plumb/ CONTRIBUTING.md` gave every citation. Each was checked against the numbered rules at plumb/skills/plumb/SKILL.md:33-51 → every one points at the right rule.

## Material

**1. HEAD fails CI, so nothing releases from it.**
`docs/reviews/2026-12-06-rebuild/r5-fixes-skills.md:59`: "`[data.md](../plumb-test/data.md)`"
- What fails: `check_refs.py` resolves every Markdown link in the repository. This archived review quotes a link that was relative to plumb/skills/plumb-refactor/, so it resolves to nothing (V1). The `check-refs` workflow runs the same command on push and on PRs. `.github/workflows/release.yml:24` calls it before publishing. So the merge of this branch fails CI and its release does not run.
- r8-fixes-text.md:88 reports `check_refs.py → exit=0` from before the archive landed in the same commit (V2). The commit was not checked on its final tree, which CONTRIBUTING.md:43 requires.
- Who meets it: the maintainer merging this release, and every later PR until it is fixed.
- Root fix: have check_refs skip `docs/reviews/`. That folder holds history quoting old trees, so its links will keep breaking. Then run `--static-only` on the tree that is committed. Fencing the one link only fixes this instance.
- Authority: CONTRIBUTING.md:43 (one command, the same as CI); charter rule 14 (use the project's checks after the last edit).

**2. A security release can't meet "Source", and the advisory merge skips checks without saying so.**
- `plumb/skills/plumb-ship/releases.md:15`: "Cut a release from a commit that the project's checks passed on … on the shared branch, or for a release line's patch, on that line's branch."
- `releases.md:25`, `:35`: "every step … runs in the private channel … the default branch takes the fix at disclosure."
- `releases.md:45`: "Build and check the fix … in the private channel (the host's private fork for an advisory, where it has one)."
- What fails: an undisclosed fix may not be on the shared branch or a line branch before disclosure, so no commit can satisfy :15. An agent obeying :15 pushes the fix to a public branch and discloses early, which can't be undone. An agent obeying :45 on GitHub "checks" in a temporary private fork, where CI and status checks don't run and branch protection isn't enforced on the merge (V6). history.md:54 ("Merge only once the project's required checks pass") then can't be met either. history.md:57 requires a yes that names any bypass, and the advisory merge is an unnamed bypass.
- Who meets it: an operator whose agent cuts a security release, at the moment a mistake costs the embargo.
- Root fix: give Source an exception for an undisclosed fix. The checks run on the private fork's commit by the project's commands in a local or private runner, each run quoted with that commit. The tag names the commit merged at disclosure, whose tree equals the one checked (`git rev-parse <a>^{tree} <b>^{tree}`). In the ask, state that the advisory merge bypasses required checks and protection, as history.md:57 requires.
- Authority: GitHub Docs (V6); CERT Guide to CVD (embargo); charter rule 17; history.md:54 and :57.

**3. plumb-explain's "changes nothing" check can't see the changes it is meant to catch.**
`plumb/skills/plumb-explain/SKILL.md:12`: "An explanation changes nothing, the working tree included: `git status --porcelain` reads the same before and after its runs."
- What fails: porcelain status lists each path's state, not its content, and leaves out ignored files. A further edit to a file the operator already has modified gives the same ` M` line. A test run that writes ignored caches into the tree shows nothing (V3). So the reply can certify "changed nothing" after altering the operator's uncommitted work. The skill's own example, V1 at :53, runs `pytest` at the repository root. That writes `.pytest_cache` and `__pycache__` into the tree, which :18 and :21 send to a scratch copy instead.
- Who meets it: the operator, whose uncommitted edits plumb promises never to touch. An explanation is the one skill they expect to be inert.
- Root fix: snapshot content, not status. For example, take `git stash create` (or `git diff HEAD --binary | sha256sum`) plus `git status --porcelain --ignored --untracked-files=all` before and after. Better, run every command in the scratch copy, and make the example's V1 do so (`cd <scratch> && …`).
- Authority: git-status(1), `--porcelain` and `--ignored`; charter rule 15 (a guard earns its place by catching the realistic fault); "the operator's uncommitted work" under Needs a yes.

**4. plumb-refactor's undo needs a commit hash that review-state.sh does not give where `.git` is read-only.**
`plumb/skills/plumb-refactor/SKILL.md:104-105`: "a snapshot … made by review.md's review-state.sh. Note its hash." / "`git restore --source=<hash> -- <paths>`"
- What fails: where git's directory can't be written, review-state.sh prints `Judge: patch <file> on <HEAD>`, not a commit (review-state.sh:10, :60). README.md:47 says this is the default on Codex ("Codex's workspace sandbox keeps `.git` read-only"). Refactor then has no hash to note, `git restore --source` has nothing to restore from, and step 3's "return to it exactly" fails on a host plumb says it supports. Separately, the script snapshots HEAD plus only the paths passed. Refactor never says to pass every path changed since the base, so a snapshot taken with one step's paths restores earlier steps' edits to HEAD.
- Who meets it: a Codex user refactoring. Also any user whose snapshot was taken with the current step's paths only, whose earlier green edits are lost by the restore.
- Root fix: in refactor step 3, name the fallback. Where review-state.sh prints a patch, keep each green state as that patch (`git diff --binary HEAD` of every path changed since the base) and undo by `git apply -R` of the failed step's diff. Say "each path changed since the base" in place of review.md's wording.
- Authority: README.md:47; review-state.sh:10; charter "Who decides" (formats hold on every host plumb lists).

**5. plumb-jira asks for a ref in a handoff and forbids linking a branch.**
- `plumb/skills/plumb-jira/SKILL.md:65`: "A handoff: the work as a ref others can fetch, its base, and the last check on its tip".
- `:86`: "Never link a branch".
- What fails: unmerged work handed to another person is a branch. An agent either breaks :86 or hands off a bare commit hash, which nobody can fetch unless a ref holds it. That is the failure the handoff exists to prevent. The reader can't tell which rule wins.
- Root fix, `(text fix)` for :86: "Never link a chat message or a run whose log expires. A branch appears only in a handoff, by name, with its tip's full hash, since a branch moves and may be deleted."
- Authority: the charter's "one home per fact" (rule 8).

**6. Two eval gates contradict each other on backfills, and the skills leave the charter's build standard unloaded.**
- `plumb/evals/_fast/routing.py:124`: `"operate-backfill": (…, "Write and run a backfill …", ["operate"], ["build"])`. A run fails if plumb-build loads.
- `plumb/evals/bf-medium-backfill/graders/skill-build.md`: passes only if plumb-build loads, for "Write scripts/backfill_totals.py: it sets every order's total_cents …".
- What fails: the same kind of work, writing backfill code, must load plumb-build in one gate and must not in the other, so no agent passes both. The text has the same split. The charter says "Code written in any phase meets plumb-build's standards" (SKILL.md:55). But plumb-build's description sends backfills to plumb-operate, and the session-start map (hooks/session-start.md) routes "a backfill, a data fix" to plumb-operate alone. plumb-operate's Data fixes say the fix is "reviewed like any other" but never load plumb-build. An operate-routed backfill is written without the standards the charter says apply.
- Who meets it: contributors reading eval results, since one of the two gates measures the opposite of the text. Also every operator whose data fix is written without plumb-build's step 1 to 6 checks.
- Root fix: settle it in one home. Make the map line "a backfill, a data fix …: plumb-operate with plumb-build and plumb-test" and drop `build` from the forbid list of operate-backfill and operate-fill. Alternatively, state in the charter that operate's Data fixes replace build's standards, and drop the skill-build grader.
- Authority: charter SKILL.md:55; CONTRIBUTING (a case guards the text it names).

## Minor

- plumb-docs agent-instructions.md:77 asks for a description "in the third person". Every plumb description opens with the imperative "Use for" or "Load first". Either the rule or the descriptions should change.
- plumb-docs SKILL.md:59 puts "an instruction-file line given whole, for a yes" under Waiting on. Charter rule 19 and plumb-auto:20 offer it under Suggestions, so the same line has two homes.
- staging.md:16 and RATIONALE.md:226 cite only RFC 8594 (Sunset). The deprecation signal has its own standard, RFC 9745 (V7), which is the stronger citation for "the protocol's deprecation … signals".
- plumb-audit SKILL.md:26 cites "SLSA's build track" for token scope and floating references. SLSA's Build track is about provenance and build isolation. OpenSSF Scorecard's Token-Permissions, Pinned-Dependencies and Dangerous-Workflow checks are the authority for those three items.
- plumb-ship SKILL.md:89: "GitHub and GitLab read `Fixes` as a closing keyword". They close an issue only when the keyword is followed by an issue reference, so a `Fixes: <hash>` trailer closes nothing. The advice still stands, but its reason is wrong.
- plumb-refactor SKILL.md:132 "where git reads one": git reads a blame-ignore file only when `blame.ignoreRevsFile` is configured. GitHub reads `.git-blame-ignore-revs` without configuration.
- retiring.md:3 says "read before". Every other side file says "read whole".
- RATIONALE.md cites OWASP Top 10:2021 (OT10). Check whether the 2025 edition (A03 Software Supply Chain Failures) supersedes it for the unvetted-code row (see Unchecked).

## Checked, nothing material

- The plumb-plan steps, the plan document and its report agree with records.md (MADR 4.0's parts and its `docs/decisions/` default are right), staging.md, spikes.md and tracker.md.
- In alerts.md, the SRE Workbook's burn-rate figures (2%/1 h, 5%/6 h, 10%/3 d, short window one twelfth) are right.
- The Jira ADF/v2 wiki markup split and the CVSS 4.0/3.1 group names are right.
- NIST SP 800-61r3 and OWASP ASVS 5.0 are current.
- Git 2.44's autosquash change and `--update-refs` are correctly stated.
- The kinds.md bound and k figures are right (V4).
- review-state.sh worked from a subfolder (V5).
- Every rule-number citation is right (V8).

## Unchecked

- RATIONALE's "800-34 (§3.4.2)" for backups: the NIST PDF couldn't be fetched (proxy 403). If §3.4.2 is Alternate Sites, as recalled, backups belong to §3.4.1.
- "SRW ch. 8" for runbooks: chapter 8 of the Workbook is On-Call, and Incident Response is chapter 9. This was recalled, not fetched.
- OWASP Top 10:2025's final status: not fetched.
- review-state.sh's read-only-`.git` path: not run, since root ignores file modes. Taken from its text and README.md:47.
- No eval or sample was run. The skill findings above rest on reads, plus V3 for item 3.
