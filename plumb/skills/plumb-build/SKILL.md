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

**Upgrades.** A dependency or platform moves across versions that break callers by first clearing the deprecations the current version reports, then crossing one step the upstream supports at a time, by its own upgrade tooling where it has some, the checks green after each; one too large for a single diff is planned (plumb-plan). Each move is its own change, as charter rule 5 says.
