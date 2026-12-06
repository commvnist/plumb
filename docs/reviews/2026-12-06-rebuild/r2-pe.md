# r2: principal-engineer review of plumb HEAD d236d45

Scope: the charter, plumb-ship, plumb-jira, plumb-operate, plumb-docs, plumb-plan and plumb-auto, each with the files beside it, and every hook under plumb/hooks/. Judged only against the stated goal, by reads and greps.

## Material

**M1. The default PR title takes the squash subject out of Conventional Commits.**
- Where: plumb-ship/SKILL.md:110-111, history.md:11 and hooks/check-commit.sh:43,315.
- What's wrong: the title is `[PROJ-123] fix(parser): …`, and a squash or merge "passes the title as its subject". The commit hook's regex accepts that key prefix.
- Failure: under plumb's own fallback (line 61), shared-branch subjects break CC 1.0 §1 (a subject starts with its type). commitlint, release-please and semantic-release skip the commit, so a fix gets no bump and no changelog entry. Line 112 helps only where such a tool is already found.
- Fix: keep the key out of the title by default; line 114's branch name and `Refs:` footer already link it. Lead with the key only where the project's history does.
- Authority: Conventional Commits 1.0.0 §1; Atlassian, "Reference issues in your development work"; GitHub docs, "About merge methods".

**M2. A breaking change before 1.0.0 loses its `!`.**
- Where: plumb-ship/SKILL.md:79, compared with :109 and :145.
- What's wrong: line 79 adds `!` only where the version test "makes the change major". Below 1.0.0, line 145 never makes a change major.
- Failure: a 0.y breaking change gets no `!`, so release tools and changelog generators treat it as non-breaking. It also contradicts line 109 (`!` in the title "if any commit is breaking").
- Fix: mark every breaking change with `!` and `BREAKING CHANGE:`. Leave the size of the bump to Changelog and version.
- Authority: CC 1.0.0 §13 and FAQ; SemVer 2.0.0 §4.

**M3. Incidents point to a "hotfix path" that doesn't exist, and the release source rule rules out a patch release.**
- Where: plumb-operate/runbooks.md:10; plumb-ship/releases.md:54 against :64-67.
- What's wrong: the incident procedure says to ship the change "by plumb-ship's hotfix path", but no file defines one. releases.md:54 cuts every release "from a commit on the shared branch", while the Release lines section cuts a line's patch from that line's own branch.
- Failure: in an incident, an agent releases the default branch's HEAD, unreleased changes and all, or stalls between the rules.
- Fix: add a Hotfix part to releases.md: start from the tag serving now, land on the default branch first, `cherry-pick -x` to the line, release its next patch; let Source accept the line's branch.
- Authority: upstream-first practice (Linux kernel stable rules).

**M4. A data fix fires its side effects by default.**
- Where: plumb-operate/SKILL.md:62.
- What's wrong: the rule is to make the change "through the code that makes it in normal operation, so its side effects happen (money moved, events, messages…)".
- Failure: a repair of past records re-sends emails, charges or events. The charter treats an unrecallable message as irreversible (plumb/SKILL.md:22); here it fires unshown.
- Fix: on either route, list each side effect, whether the repair should fire it, and its guard (idempotency key, suppression); show each unrecallable one in the ask as irreversible.
- Authority: charter rules 1 and 22; Stripe API docs, "Idempotent requests".

**M5. The docs skill and the ship skill disagree about a contract the code never met.**
- Where: plumb-docs/SKILL.md:142 against plumb-ship/SKILL.md:144.
- What's wrong: docs says a doc "never true is corrected to the code". Ship calls a patch "a fix that restores documented behaviour", which treats the documentation as the contract.
- Failure: a contract never met ("returns 404" when it returns 500; "input is validated") is rewritten to describe the bug, unreviewed.
- Fix: where the doc is a contract callers were given, stop (charter rule 18) and offer fixing the code or changing the contract by plumb-plan; correct non-contract prose to the code.
- Authority: SemVer 2.0.0 FAQ, "What do I do if I accidentally release a backward incompatible change" and the documentation-as-public-API reading of §1.

## Minor

**m1. The `Fixes:` footer clashes with closing keywords.**
- Where: plumb-ship/SKILL.md:74,85.
- What's wrong: `Fixes:` names the commit that introduced the fault, but `Fixes` is also a closing keyword on GitHub and GitLab, and line 85 allows both.
- Fix: name the commit with a different token, or require `Closes`/`Resolves` for issues.

**m2. The major-version test is wider than SemVer's.**
- Where: plumb-ship/SKILL.md:144.
- What's wrong: "Anything a caller … can observe failing" is wider than line 143's "public API the project declares". Read that way, almost any bug fix counts as major.
- Fix: limit the test to the declared API (SemVer §1, §8).

**m3. "Breaking first" doesn't say where it goes in Keep a Changelog.**
- Where: plumb-ship/SKILL.md:147.
- What's wrong: "Comes first in its version's section" has no place in Keep a Changelog's fixed groups.
- Fix: say "first within its group, prefixed **BREAKING**", or name a leading Upgrade/Breaking subsection.

**m4. The charter bans human co-author credits too.**
- Where: plumb/SKILL.md:48; history.md:11.
- What's wrong: the charter bans every "co-author line", including a human pair's `Co-authored-by`. history.md keeps "every footer", and the hooks flag only AI credits.
- Fix: write "no co-author line naming a tool or model".

**m5. A pull request named in an autonomous request can still stall.**
- Where: plumb-auto/SKILL.md:27 against plumb/SKILL.md:25.
- What's wrong: auto doesn't repeat that a named step loses its yes once the work has acted on text from outside the operator's team.
- Fix: state that condition in auto.

**m6. When failing tests are committed is ambiguous.**
- Where: plumb-auto/SKILL.md:16.
- What's wrong: "Otherwise" can be read as committing failing tests with no marker.
- Failure: a red commit, against plumb-ship step 5, breaking bisect.
- Fix: write "otherwise commit them with the code".

**m7. Operate puts a gate on reads that the charter leaves free.**
- Where: plumb-operate/SKILL.md:19 against plumb/SKILL.md:20.
- What's wrong: "a query on its stores" needs a yes, while the charter lists read-only commands as free.
- Fix: name the exception in the charter, or bound it in operate to queries that load what users meet.

**m8. The migration rehearsal may copy personal data.**
- Where: plumb-operate/SKILL.md:67.
- What's wrong: "A copy of the same size" says nothing about personal data.
- Fix: add "masked or synthetic where it holds personal data" (charter rule 17; GDPR Art. 5(1)(c)).

**m9. Proposed requirements under auto are unclear.**
- Where: plumb-plan/SKILL.md:105 against :128.
- What's wrong: it is unclear whether auto's plan yes covers requirements marked proposed.
- Fix: say so either way.

**m10. A hook comment cites a section that no longer exists.**
- Where: hooks/session-start.sh:53,55.
- What's wrong: the comments cite "charter Output, Record", which is now Report and Record.

## Sound

- plumb-jira (markup per Jira API version, CVSS groups, closing evidence), records.md (MADR 4.0), staging.md (rollback-safe at each step), retiring.md, runbooks.md (NIST SP 800-61r3, revoke first), reports.md and history.md hold; releases.md holds apart from M3.
- The hooks are proportionate: one denial per turn, the same call made again goes through, no network calls or writes, injected text built only from bounded values, and the README is honest about each host.
