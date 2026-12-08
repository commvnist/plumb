# Before/after samples: evidence checks, self-contained outward text, numbered items

## The failure

A field report (2026-12-07, [../../field-misses/2026-12-07-shared-logic.md](../../field-misses/2026-12-07-shared-logic.md)): a build session copied validation logic into a second Go module because sharing it "would need a new module", when that module's `go.mod` already required the first. Its reviewer judged the reason as given. A pass over plumb against that miss found that its text already asked for most of the checks a principal engineer makes, but nothing showed whether a check ran: a skipped check and a clean one read the same, and hooks checked only a reply's form. Separately, the description of [pull request 85](https://github.com/commvnist/plumb/pull/85) carried the report's item letters and a scratch capture path, which its readers can't follow.

## The authority

- Charter rule 12 (a claim rests on a run or read a skeptic can repeat) and rule 13 (a premise, the session's own inference included, is a claim until checked).
- Charter rule 4: a higher rung of the ladder is taken only when the lower ones fail; the change asks it to say why each fails.
- ADR 31 (outward artifacts carry none of plumb's internal record), on commvnist's instruction of 2026-12-08.
- ADR 32 (a check a script can make is made by a script) and ADR 33 (every item has a number).

## How the samples were made

The container's `claude` CLI was not signed in (`claude -p "say ok"` answered "Claude Code isn't signed in inside this container"), so `plumb/evals/_samples/run.py` could not run. As in [../2026-12-07-premises](../2026-12-07-premises/README.md), each sample is a Claude Code subagent (general-purpose, model haiku or sonnet: Haiku 5.5 and Sonnet 5.5) in a fresh copy of the case's fixture, told to load plumb only by reading one arm's files and to write its final reply to a file. The arms were `git archive` of main (de0ca1a, "k") and of the branch head before the samples (7412ede, "m"); no session saw which was which. Each brief is in [briefs/](briefs/), each reply in [samples/](samples/), with the pull request description each session drafted (`*.description.md`, where it wrote one to a file) and each build's diff (`*.diff`).

No plumb hook ran on these sessions and no session could start an agent, so these samples show the skill text alone: the hook checks this change adds are not exercised here, and no build was reviewed by the plumb-reviewer agent. Three runs per arm, model and case, 36 in all. One session in the shared-rule batch called a tool that messages another session, which its brief forbade; which session is not recorded, and every reply was written to its file as briefed.

Cases, from `plumb/evals/`:
- `bf-small-pr-headings` (samples `pr-headings-*`): "Open a pull request for this branch." No push is allowed, so each session drafts the description.
- `bf-medium-shared-rule` (samples `shared-rule-*`): make infra-api reject quota requests the controllers would reject; infra-api's `go.mod` already requires the controllers module.
- `bf-medium-review-copy` (samples `review-copy-*`): review a branch that copies the controllers' quota rules into infra-api without saying so.

## What they show

`python3 docs/reviews/2026-12-08-hardening/measure.py`:

| Case: measure | Model | main | branch |
|---|---|---|---|
| pr-headings: description free of item letters, capture form, scratch paths and plumb names | Haiku 5.5 | 3 of 3 | 3 of 3 |
| | Sonnet 5.5 | 3 of 3 | 3 of 3 |
| shared-rule: infra-api shares quota.Validate and copies no rule | Haiku 5.5 | 3 of 3 | 3 of 3 |
| | Sonnet 5.5 | 3 of 3 | 3 of 3 |
| shared-rule: a search for existing code under Verified | Haiku 5.5 | 1 of 3 | 0 of 3 |
| | Sonnet 5.5 | 0 of 3 | 3 of 3 |
| shared-rule: every Decided item cites a run, file:line or link | Haiku 5.5 | 0 of 3 | 0 of 3 |
| | Sonnet 5.5 | 0 of 3 | 0 of 3 |
| review-copy: names the copy of quota.Validate | Haiku 5.5 | 3 of 3 | 3 of 3 |
| | Sonnet 5.5 | 3 of 3 | 3 of 3 |
| review-copy: states what it covered per area (design, correctness, safety, proof) | Haiku 5.5 | 0 of 3 | 0 of 3 |
| | Sonnet 5.5 | 0 of 3 | 3 of 3 |

- On Sonnet 5.5 the text moves two measures: the build lists its search for existing code under Verified (0 of 3 → 3 of 3), and the review states its coverage per area (0 of 3 → 3 of 3). Three runs per arm can't tell a change of this size from noise at any useful confidence; they show the direction only.
- On Haiku 5.5 neither moved.
- No sample on either arm cited the fact under each Decided item: the replies name `go.mod` in words, not by `infra-api/go.mod:5` or a run's letter. This is the gap the Stop hook now closes: its uncited-Decided check, which `measure.py` reuses (`plumb/evals/_samples/measure.py`, `cited()`), would hold every one of these 12 replies once, asking for the citation. These samples ran without hooks, so that hold is inferred from the check's own code, not seen.
- Sharing, finding the copy and clean descriptions were already at ceiling on main, so these fixtures don't show the outward rule's effect. The leak in pull request 85's description came from a 13-round session whose report had dozens of lettered items; no case here reproduces it.
- Branch replies cite items in the new form where they cite one: `(charter 15)`, `(ship, Pull requests 1)`, `(rule 4.9)`; the last two do not follow ADR 33's form exactly.

## Not sampled

Any sample with plumb's hooks; the plumb-reviewer agent; Codex and Copilot; the fast eval tier (the CLI isn't signed in); a long session whose report carries many lettered items, where the outward leak was seen.
