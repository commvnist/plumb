# Independent review of the branch

The plumb-reviewer agent (Opus 5.5) judged 92335f0..4bb5e34 and asked for changes, with four Blocking findings and six suggestions. Each is answered below, fixed in the commit after 4bb5e34.

## Round 1, on 4bb5e34

### Blocking

1. **The release notes give wrong maps for renamed and removed steps** (plumb/CHANGELOG.md:9-10): plumb-debug step 8 and plumb-refactor step 4 were listed as "Have it reviewed"; plumb-plan was said to have four steps after 4bb5e34 added a fifth. Fixed: both entries give the titles the skills hold ("Send the change to the plumb-reviewer agent"), and the plumb-plan entry names new step 5 "Have it reviewed".
2. **The identity rule stops unattended work on hosted environments, and ADR 25 leaves out the option the branch uses** (plumb-ship, ADR 25): fixed by adding that option (option 4) to ADR 25 and choosing it. The work's own branch is committed under the configured identity; which identity to use is asked under Waiting on; nothing reaches the shared branch under a tool's identity, the merge being authored by the identity named. plumb-ship, the commit hook's note and the changelog say the same.
3. **The reply-label check blocks ordinary Markdown headings** (plumb/hooks/check-reply.sh:55): fixed as the reviewer tried it. A heading is held only for a label no ordinary answer uses as one (Read first, Fix first, Waiting on, Decided, Assumed, Risk and way back, Verified, Reviewed, Unchecked, Unknowns); a bold paragraph is still held for every label. scripts/test_check_reply.py gains the how-to reply as a case that must pass, and fails on 4bb5e34's hook.
4. **The growth in loaded words is never stated** (CONTRIBUTING's cost bullet): fixed in the changelog's Context entry and the pull request description, with the per-set figures measured by the branch's lint rules at 92335f0 and at head, and what they buy (plumb-test loaded in 4 of 8 fix sessions when named only in a step, the charter in 8 of 8 when named in a preamble; round-16-17-18-triage.md).

### Suggestions

1. **Duplicate Unreleased entries:** taken. The two "Reports:" entries and the two "Independent review:" entries under Changed are each one net entry. The other repeated prefixes sit under different headings (Changed, Added), as Keep a Changelog sorts them.
2. **ADRs 22 to 25 left proposed while their rules ship:** taken as the first option, in round 2. The owner's request for this cycle reads "Auto accept any recommendations, don't send me decisions", the same standing instruction ADR 21 was accepted on in the twenty-round cycle (f65162b's body); ADRs 22 to 25 are the cycle's recommendations, so they land accepted, said so in the commit body and the report, where the owner can overturn any of them. CONTRIBUTING names ADR 22 as the versioning record.
3. **The author check flags real people and misses bots:** taken. The hook matches by address (a tool's noreply address, a `[bot]` name or address, Copilot's noreply address) after round 2's suggestion, never by a bare name; `Claude Monet <cm@example.fr>` and `Devin <devin@example.org>` pass and `dependabot[bot]` is noted, all as tests.
4. **Every other subagent now loads the charter:** declined for now. A non-plumb agent that does software work for a plumb session produces evidence the session repeats and builds on; the charter's Evidence and rule 13 make that evidence repeatable. The line already lets a brief say the work is outside software engineering. The measurement that would settle it is owed as a row in plumb/evals/owed.md.
5. **Learned instructions skip review:** taken. plumb-auto step 7's commit is reviewed like any diff, so the charter's rule holds without an exception.
6. **A cited sample isn't in the repository:** taken. The sample round 29 cites by line is committed beside it as round-27-samples/bf-small-build-ship-haiku-5-5-r2.jsonl, and the citation points there.

## Round 2, on 8b8a414

The reviewer approved with suggestions: every round-1 Blocking finding withdrawn, each fix re-run in a scratch clone (static checks 19 of 19; the new reply and author cases fail on 4bb5e34's hooks and pass on 8b8a414's).

1. **The proposed ADRs and the identity question will hold the requested merge:** taken. ADRs 22 to 25 land accepted on the owner's standing instruction (round 1, suggestion 2). The merge is made through the owner's own GitHub account, the only identity this work acts as on the host, so the squash commit on main is authored by the person answerable for it; the branch's commits, under the host's default identity, don't reach main.
2. **Single-name people are still flagged:** taken. The author check matches addresses and bot names only (round 1, suggestion 3).
3. **Agent-start cost declined without measurement:** taken. The measurement is a row in plumb/evals/owed.md.

## Round 3, on d96e378

The reviewer approved with suggestions, no Blocking finding (static checks 19 of 19; the single-name author case fails on 8b8a414's hook and passes on d96e378's).

1. **Tool authors whose address is their own domain go unflagged** (`Cursor Agent <cursoragent@cursor.com>`): declined for now. Adding a vendor's address needs that address read from the vendor's own documentation or commits, which this cycle hasn't done; an address guessed would flag the wrong people. It is left as a suggestion in the report.
2. **The acceptance should be visible to the owner:** taken. The pull request description, which becomes the squash commit's body, names ADRs 22 to 25 as accepted on the standing instruction under Decided.

## Round 4, on b3a0a85

The reviewer approved with suggestions: the order check agrees with the samples' measure on all 128 replies (19 held, 109 passed), every skill's and agent's template passes it, and its test fails on the earlier hook.

1. **The commit body reports only the cells that differ:** taken in the pull request description, which gives all four arm pairs (Sonnet's format pair is 15 of 20 on both) and rests the guard on the 19 of 128 real replies it holds with no false hold, not on a measured regression.
2. **Fence tracking ignores fence length:** taken. A fence now closes only on its own character, at least as long and with nothing after it, as CommonMark defines, so a shorter fence quoted inside a longer one stays quoted; a test holds it, failing on b3a0a85's hook.
