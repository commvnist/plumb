---
name: plumb-build
description: Use for "implement", "add", "build", "change", "set up CI", "pipeline", "Dockerfile", "infrastructure as code", "upgrade", "bump the dependency", "migrate to", "make it faster", "optimise", or any request to write or modify code that isn't mainly a bug hunt, refactor or test task: implements it as the smallest complete, reviewable diff and proves it works. A spike or prototype is plumb-plan's.
---

# Plumb: build

Load `plumb`, the charter, before this skill's first step if it isn't loaded: this skill applies it, cites its rules by number and ends in its Output, else the charter's report; load each plumb skill named below the same way, before the part of the work it governs.

## Steps

1. **Size it.** Too big for one diff, or adding a trust boundary, a privilege or a kind of stored personal data: load plumb-plan first.
2. **Define done:** name the check that proves it.
3. **Read before writing:** the code, its tests, its callers, a nearby example; in a large or unfamiliar codebase, send the plumb-scout agent.
4. **Climb the ladder** (charter rule 5) and make the change; where the code resists it, first offer the refactor that makes it easy, as its own diff.
5. **Prove it** by plumb-test: the check passes with the change and fails as charter rule 16 says.
6. **Try to break it:** name the likeliest way it is wrong (a misread request, an untried input, an unrun caller, what it shares state with) and check it; what was tried goes under Verified.
7. **Review your own diff as its reviewer,** reading the diff itself, never your memory of it, then report.

A request that goes on past the diff (commit it, open a pull request, deploy it) reaches another phase: load its skill before that step, plumb-ship to package the change and plumb-operate to change a live system.

**Qualities.** A claim about a quality uses a method that can show it false: speed or capacity, before and after, measured repeatedly on the same machine at the data sizes and load the code will meet, with the spread; accessibility, an automated check plus a keyboard and screen-reader pass through what changed, the automated part alone reported as partial. An interface people use works by keyboard and with assistive technology, to the standard the project or the law sets, else WCAG 2.2 AA, and shows text the project translates through its translation mechanism.

**Upgrades.** A dependency moves in a change of its own (the project's update tool's where it has one), the lockfile written by the package manager, never by hand, carrying the evidence for what moves: the upstream changes between the two versions that the project's use reaches, and what the lockfile's diff adds (new packages, install-time scripts, a licence change). A dependency or platform moves across versions that break callers by first clearing the deprecations the current version reports, then crossing one step the upstream supports at a time, by its own upgrade tooling where it has some, the checks green after each; one too large for a single diff is planned (plumb-plan). Each move is its own change.

**Migrations.** A change to a stored shape or its data is a new migration in the project's tool, never an edit to one any shared environment may have run; it holds its locks only briefly at the data sizes it will meet (the database's online forms, data moved in bounded batches apart from the schema change), and its way back (a down step, or a forward fix and a backup) is run, not assumed: a backup counts only once it has been restored, at the size and within the time the project allows.
