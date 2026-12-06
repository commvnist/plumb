# plumb

One engineering philosophy across the whole development lifecycle.

Plumb is not for vibe coding. It is a way of working between an agent and its operator: the operator stays on top of every line, decision and reason, can overturn any choice the agent made, and becomes a better engineer from the suggestions it offers.

**Plumb is plumb: work done with plumb is true to the line.** It is correct; every claim rests on a run a skeptic can repeat; every choice names what it beat and why. A principal engineer who reviews it finds nothing to correct, and the operator who reads it understands all of it and can overturn any of it. That is the bar every rule, step and format in plumb is held to.

Every change is the smallest complete diff that does the job, proven by evidence rather than claims, with one purpose per diff. Everything else (cleanups, extra tests, refactors, hardening) is offered as suggestions.

## Usage

No command starts plumb: ask for the work in plain words, in any session where plumb is installed, and the session loads the charter and the skill for each phase the work reaches. Asked "Prices typed with thousands separators, like 1,200.50, crash checkout. Fix parse_price.", it fixes the code, has the change reviewed and ends with the report shown under [Flow](#flow); answer its Waiting on line first.

## Skills

| Skill | Phase | Does |
|---|---|---|
| `plumb` | all | The charter: the rules every other skill inherits |
| `plumb-plan` | design | Decides what to build and how (requirements, design, choices made in the open, threats) and breaks it into small, independently mergeable diffs |
| `plumb-build` | implement | Smallest complete change, proof, independent review, suggestions |
| `plumb-test` | test | When a test should exist and what a good one is |
| `plumb-debug` | fix | Evidence to root cause to origin fix to a regression test |
| `plumb-refactor` | maintain | Behaviour-preserving restructuring in small green steps |
| `plumb-review` | review | Verdict plus concrete, ranked findings; changes nothing |
| `plumb-ship` | release | Commits, pull requests, review feedback, merges, hotfixes, changelogs and releases, only when asked |
| `plumb-operate` | operate | Deploys, rollouts, flags, data fixes, alerts, runbooks, rotations, incidents, postmortems and retirement of a running system, one watched, reversible step at a time |
| `plumb-docs` | document | READMEs, guides, reference, architecture docs, data-built reports and skills agents load, every example run on the commit it describes |
| `plumb-audit` | maintain | Read-only repository or test-suite audit, ranked |
| `plumb-jira` | track | Issues, comments and updates in one format, in Jira or any other tracker, written only when asked |
| `plumb-explain` | any | Walks you through code, a diff or a decision, traced through one real case; changes nothing |
| `plumb-auto` | all | Runs a whole task without stopping, checks pinned first and an independent review last, then one report of every commit, choice and assumption |

## Agents

| Agent | Used by | Why a separate agent |
|---|---|---|
| `plumb-scout` | build, auto | Maps what a change touches without flooding the main context |
| `plumb-reviewer` | every diff and plan the work writes, whatever skill writes it; review on request | Fresh eyes: never sees the author's reasoning |
| `plumb-auditor` | audit | One per area, run in parallel |

All three are told to change nothing, and Claude Code gives them no edit tools, but each can run shell commands (to run checks and read history), so "read-only" is an instruction for the shell.

## Flow

```
plan → build → (test · debug · refactor as needed) → review → ship (commit, pull request, merge, release) → operate (deploy, watch, restore)
                 audit · explain · docs · jira any time · auto runs the whole line
```

Every reply has one layout: a plain sentence with the result, then the body where the work needs one, then labelled lines that end the reply, in this order:

- the format's head lines: Done (what now exists; anything left is in the opening sentence) and Read first (where to start reading); a plan's Goal and Steps; a review's Verdict and Intent; an audit's Tests
- **Why:** what is wrong or missing without the change
- **Decided:** each choice left open, what rests on it, the strongest alternative and what decided it
- **Assumed:** each reading taken without asking you, and what changes if it's wrong
- **Risk and way back:** each outcome the change alters for callers or users, old → new, and who meets it (never a rating), how it's undone at each stage, and where that stops
- **Verified:** the runs behind each claim, lettered V1, V2 so other lines cite them
- **Reviewed:** who reviewed the work independently, on the state you find, what each finding came to, or why no one did (agents off, or none could start)
- **Unchecked:** what nothing that ran exercised
- a review's Blocking findings; an audit's Fix first findings and Delete items
- **Waiting on:** only what the work stopped for, the next step first, each step shown whole with the answer recommended and why, and any text to be posted in full under it
- **Suggestions:** ranked, yours to take or leave

A line holds only what you would act on or check beyond the opening sentence, never a project default, a rule followed or a step you didn't ask for; a line whose template gives a none says exactly none when it has nothing (Waiting on; Reviewed says why no review ran); the charter's Output (`skills/plumb/SKILL.md`) is the full definition.

Work that reaches a second review round, a second diff or a wait on you keeps its state (the step reached, the next action, the tree it is at) and its runs, choices, assumptions and each yes, with what it showed, in a file in git's shared directory of the repository the session runs in (`.git/plumb/<branch>`, outside your working tree and never committed; `plumb_records/` under the system's temporary directory where the host refuses writes there), even when the work changes a repository elsewhere, which the file names. The report is written from it; after a compaction a session reads it back instead of the summary, repeating any run it doesn't hold for the tree reported; it is removed when the work ends.

An answer, explanation or diagnosis changes nothing, so it has no Done, Read first, Risk and way back or Reviewed to write, and every pull request description uses the same labels as headings, Reviewed aside. The last lines are the menu of what you can order: a review's or audit's findings, then Waiting on's items, then Suggestions', numbered in one run from 1, so "do 1 3" names each once. A later reply keeps each earlier item's number and title and numbers new items on from the highest the session has used, so a number you send names one item for the whole session, whichever reply you read it in. On Claude Code, each request you send carries the session's 20 highest menu numbers, with their titles, to the agent, so that "do 3" can still name its item after a long session has compacted the reply that gave it, while 3 is among those 20, which no session that compacted has yet been run to show. Every other item carries its line's letter (D1 a choice, A1 an assumption, V1 a run; O1, S1 and T1 a plan's outcomes and steps and an explanation's trace), so you overturn a choice by its letter (D2). Each item you can answer opens with a short title. A line holding several items gives each its own line.

A report for a small change reads like this:

Typed prices with thousands separators, like 1,200.50, now parse instead of crashing.

- **Done:** fix(pricing): accept thousands separators in typed prices (uncommitted)
- **Read first:** shop/pricing.py:10, the one new step: that it removes a comma only before a group of three digits
- **Why:** `Decimal("1,200.50")` raises; `parse_price` passed the text to `Decimal` with the comma still in it (V2).
- **Decided:** D1. Grouping commas only: `parse_price` (shop/pricing.py:4, :10) accepts a comma only before a group of three digits, over stripping every comma, since stripping would read "1,50" (a European decimal comma) as 150 (V3).
- **Assumed:** A1. Dot decimals: a typed price never uses a comma as its decimal mark; the request's own example, 1,200.50, uses a dot. If some do, "1,50" keeps raising rather than reading as 1.50.
- **Risk and way back:** a typed price with grouping commas, such as 1,200.50, raised and now parses, for customers at checkout; a price without a comma reaches `Decimal` as the same text as before, since the only new step (shop/pricing.py:10) removes grouping commas alone (argued; V1 runs four such prices); reverting the commit undoes it
- **Verified:**
  - V1: `python3 -m unittest` → `Ran 6 tests`, `OK`
  - V2: `git stash push shop/pricing.py && python3 -m unittest tests.test_pricing.PricingTest.test_parses_thousands_separator; git stash pop` → `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]`, `FAILED (errors=1)`
  - V3: `sed -i 's/_GROUPED.sub("", cleaned)/cleaned.replace(",", "")/' shop/pricing.py && python3 -m unittest tests.test_pricing.PricingTest.test_rejects_decimal_comma; sed -i 's/cleaned.replace(",", "")/_GROUPED.sub("", cleaned)/' shop/pricing.py` → `AssertionError: InvalidOperation not raised`, `FAILED (failures=1)` (it read 150)
  - new test `test_parses_thousands_separator`: red with the fix reverted (V2)
  - new test `test_rejects_decimal_comma`: red with shop/pricing.py:10 stripping every comma (V3)
- **Reviewed:** the plumb-reviewer agent, on the session's model: approve, on the uncommitted change exactly as it stands (judged as 4e1c0d2, on no branch); nothing to fix
- **Unchecked:** the checkout form that calls `parse_price`, which no test drives
- **Waiting on:** 1. Commit: commit the change with this message; recommended, since the suite (V1) and the review pass on it as it stands.

  ```text
  fix(pricing): accept thousands separators in typed prices

  Without this, a typed price with grouping commas, such as 1,200.50,
  raises decimal.InvalidOperation: parse_price passed the text to
  Decimal with the commas still in it.

  A comma is accepted only before a group of three digits. Stripping
  every comma would read "1,50", a European decimal comma, as 150.

  Typed prices are taken to use a dot as their decimal mark, as
  1,200.50 does; "1,50" keeps raising rather than reading as 1.50.
  ```
- **Suggestions:** 2. Format hint: the price field accepts any text; showing the expected format beside it would stop "1,50" before it reaches `parse_price`.

The reply ends with everything you can order, numbered once: reply "do 1 2" to commit and take the format hint. Nothing moves until you answer Waiting on; overrule a choice or an assumption by its letter (D1, A1).

Every change's report has a `Decided` line for each choice the request, the project's rules and plumb left open, each with the strongest alternative it beat and what decided it, and an `Assumed` line for each reading taken without asking you; overturn either by its letter and the work built on it is redone. Decisions that are expensive to reverse are kept as decision records (ADRs in MADR's form in `docs/adr/`, proposed until their owner accepts them, kept when rejected, unless the project has its own format), and work that touches an accepted record reads it first and departs from it only by a superseding record. Commits follow Conventional Commits, and commits and pull requests carry what the diff can't show, for a reviewer deciding whether to merge (see plumb-ship).

## What surprises people

Each of these is on purpose:

- **It writes fewer tests than you asked for.** A general "add tests" gets the tests that would catch a realistic break, plus a line naming what it left untested and why. Name a test and you get it.
- **It goes on only through the diffs you named.** Diffs your request names, or an accepted plan's steps, are built in order, each its own commit, reviewed before the next builds on it, with no stop between them unless a rule needs your word; a diff it proposes itself (a refactor first) waits for you. Ask for `plumb-auto` and it runs a whole task to the end, one commit per diff on a new branch in a worktree of its own, leaving your checkout alone, and reports every assumption it made in place of asking. It still stops wherever a rule needs your word (a push, a new dependency, running code you haven't vouched for, a breaking change, a costly guess, among others), finishing what doesn't depend on it first. A run that stops part way leaves its state in `.git/plumb/`; each later session names it to you, and resumes it only when you ask.
- **It offers instead of fixing.** Cleanups, refactors and hardening come as suggestions, each with the failure it prevents. None lands until you pick it.
- **Nothing it writes says an AI wrote it.** Code, comments, commits and pull requests are written in a neutral technical voice, never "I" or "we" unless you ask for your own voice on a given text, never mention AI help or the agents, models or sessions behind the work (unless the work is itself about AI), carry no co-author or generated-by lines, and are committed under the identity of the person answerable for the work: where the configured git identity names a tool or a model, plumb asks you which identity to use before its first commit.
- **It won't commit, push or deploy unasked,** and won't add a dependency without a yes.
- **It starts `docs/adr/` itself** in a project that keeps no decision records, in the record's own diff, and says so under Decided; decline it and the record goes in the commit body instead.
- **It doesn't fold when you push back.** Question a choice and it checks again: if you're right it says what was wrong and where else the same mistake appears. If what you ask rests on a fact about the code that isn't true, it shows you the line and waits. Ask for something it can see failing and it follows you, naming the risk once.

## Tuning it

The project's written rules (CLAUDE.md, contributing guides, tool configuration) outrank the charter, and an explicit request outranks both. To change a default for a project, say so in the instruction file every tool your team uses reads (AGENTS.md, with CLAUDE.md holding `@AGENTS.md` for Claude Code), for example:

```
- plumb: decision records live in design/decisions/, in MADR format.
```

### Choosing models

Plumb names no model for its agents. Unless you choose, each one runs on your tool's default for subagents (in Claude Code, `CLAUDE_CODE_SUBAGENT_MODEL` if you set it, otherwise your session's model; in Codex, see [installing on Codex](../README.md#codex); in Copilot CLI, your `/subagents` setting if you set one). To choose per role, add a `plumb agents:` line with a model, and optionally a reasoning effort, for any role; use whatever model names your tool accepts:

```
- plumb agents: scout haiku low, auditor haiku, reviewer opus high
```

What each role needs, to help you spend where it counts:

- **Scout and auditor** read, search and map. A small, fast model usually does this well, and an audit starts one auditor per area, so their cost multiplies.
- **Reviewer** is the last independent check before you merge, and runs on every change plumb-build, plumb-debug or plumb-refactor makes, and on each plan and branch under plumb-auto, unless agents are off, each Blocking round a further pass. This is where a stronger model pays off, if your budget has one, and a model other than your session's judges its work with less bias toward it.

Every reply that started an agent says which model each ran on, or that it ran on your tool's default when the tool doesn't report which, so you can see what a run cost and spot a setting that didn't take.

A model choice that is yours rather than the project's (your budget, your subscription) can go in your own instruction file instead of the shared one: `CLAUDE.local.md` in the project or `~/.claude/CLAUDE.md` (Claude Code), `~/.codex/AGENTS.md` (Codex), `~/.copilot/copilot-instructions.md` (Copilot CLI). Plumb reads the line wherever your tool loads it.

To run without subagents, because your budget or tool has none, write `- plumb agents: off`. Plumb then does each agent's work in the session and says so, except when you name an agent yourself: it then starts that one. Asking for a skill that uses an agent (plumb-auto, plumb-audit) doesn't count as naming it.

## Status

Each change to plumb's text is proven by the authority it cites and before/after samples of real output ([ADR 21](../docs/adr/0021-a-change-is-proven-by-authority-and-real-output.md)); seeded tasks in [evals/](evals/README.md) add measured evidence where a case reproduces the failure, and CI checks that every numbered rule and step reference still points at the right target (`python3 scripts/check_refs.py`). See [CHANGELOG.md](CHANGELOG.md) for what changes between versions; a change in wording is a change in behaviour.

To change plumb itself, see [CONTRIBUTING.md](../CONTRIBUTING.md): rules are general principles, never case-specific patches, and their reasons go in the commit, changelog or ADR that adds them.

## License

GPL-3.0-or-later. See [LICENSE](LICENSE).
