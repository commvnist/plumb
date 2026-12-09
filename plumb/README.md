# plumb

One engineering philosophy across the whole development lifecycle.

Plumb is not for vibe coding. It is a way of working between an agent and its operator: the operator stays on top of every line, decision and reason, can overturn any choice the agent made, and becomes a better engineer from the suggestions it offers.

**Work done with plumb is correct and shows it.** Every claim rests on a run or read a skeptic can repeat. Every choice names the strongest alternative and why it lost. A principal engineer reviewing it finds nothing to correct; the operator reading it understands all of it and can overturn any of it. Where these pull apart: correct first, then clear, then small. That is the bar every rule, step and format in plumb is held to ([ADR 30](../docs/adr/0030-the-bar-is-correct-and-shows-it.md)).

Every change is the smallest complete diff that does the job, proven by evidence rather than claims, with one purpose per diff. Everything else (cleanups, extra tests, refactors, hardening) is offered as suggestions.

## Usage

No command starts plumb: ask for the work in plain words, in any session where plumb is installed, and the session loads the charter and the skill for each phase the work reaches. Asked "Prices typed with thousands separators, like 1,200.50, crash checkout. Fix parse_price.", it fixes the code, has the change reviewed, leaves it uncommitted in your checkout and ends with the report shown under [Flow](#flow).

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
| `plumb-ship` | release | Commits, pull requests, review feedback, merges, hotfixes, changelogs and releases, each only when asked |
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

All three are told to change nothing, and Claude Code gives them no edit tools. The reviewer and auditor can still run shell commands (to run checks and read history), so for them "read-only" is an instruction. The scout has no shell on Claude Code and Copilot CLI. On Codex, agents share the session's sandbox, shell included, so there the scout's "no shell" is an instruction too.

## Flow

```
plan → build → (test · debug · refactor as needed) → review → ship (commit, pull request, merge, release) → operate (deploy, watch, restore)
                 audit · explain · docs · jira any time · auto runs the whole line
```

Every reply has one layout: a plain sentence with the result, then the body where the work needs one, then labelled lines that end the reply. The labels are these fourteen, always in this order: Done, Verdict, Why, Decided, Assumed, Risk and way back, Verified, Reviewed, Unchecked, Blocking, Should fix, Waiting on, Suggestions, Closed. Each reply uses those its template needs:

- the head lines: Done, the commit subject and where it stops short of use (uncommitted, unpushed). Done also gives each step taken beyond the local repository, with the yes it ran on and how it is undone. Then Verdict, a review's or audit's judgement
- **Why:** what is wrong or missing without the change
- **Decided:** each choice left open, the strongest alternative and what decided it
- **Assumed:** each reading taken without asking you, and what changes if it's wrong
- **Risk and way back:** each outcome the change alters for callers or users, old → new, and who meets it (never a rating), how it's undone at each stage, and where that stops
- **Verified:** the runs behind each claim, lettered V1, V2 so other lines cite them
- **Reviewed:** who reviewed the work independently, on which state, and what each finding came to, or why no one did
- **Unchecked:** what nothing that ran exercised
- findings: Blocking, a review's or audit's findings that stop a merge; then Should fix, those worth fixing that don't. In a report of a change, Should fix holds each reviewer Should fix finding left unfixed, and a Blocking one still standing goes under Waiting on
- **Waiting on:** only what the work stopped for, each step shown whole with the answer recommended and why, and any text to be posted in full under it
- **Suggestions:** ranked, yours to take or leave
- **Closed:** each menu item that closed since the last reply (done, dropped by you, or no longer applying), listed once with why, then never again

A line holds only what you would act on or check beyond the opening sentence. It never holds a project default, a rule followed or a step you didn't ask for. A line whose template gives a none says exactly none when it has nothing: Should fix and Waiting on, and Reviewed says why no review ran. The charter's Report (`skills/plumb/SKILL.md`) is the full definition.

Some work keeps a record: work that reaches a second review round or a second diff, or waits on you with its own steps unfinished (a push or pull request alone doesn't count). It keeps its state (the step reached, the next action, the tree it is at) and its runs, choices, assumptions and each yes, with what it showed. The file is `plumb/<branch>/<start time>` in the repository's shared git directory (`git rev-parse --git-common-dir`: `.git` in a plain clone, the main clone's in a worktree), outside your working tree and never committed. Where the host refuses writes there, the file goes at `plumb/records/<repository folder>/<branch>/<start time>` under your state directory (`$XDG_STATE_HOME`, else `~/.local/state`), in folders only you can read. The file names each repository the work changes. The report is written from it. After a compaction a session reads it back instead of the summary, repeating any run it doesn't hold for the tree reported. It is removed once what the work changed has landed or been dropped. A record whose work you finished by hand stays until you remove it: `rm -r "$(git rev-parse --git-common-dir)/plumb"`, run in the repository, removes all of its records, and `plumb/records/<repository folder>` under your state directory holds the others. Removing one loses only its resume point. [skills/plumb/record.md](skills/plumb/record.md) is the full definition.

A reply that changes nothing and asks you for no yes (an answer to a question) is the answer in plain sentences. Then come only the labelled lines from Decided on that have something in them, where its skill gives no template of its own. A pull request description uses the report's labels as headings, from Why to Unchecked with Reviewed aside, after a Where to start heading for a change with several parts to read. The last lines are the menu of what you can order: a review's or audit's findings, then Waiting on's items, then Suggestions', numbered in one run from 1, so "do 1 3" names each once. A later reply keeps each earlier item's number and title and numbers new items on from the highest the session has used, so a number you send names one item for the whole session, whichever reply you read it in. A reply lists an open item again only where it changed or the reply rests on it. An item closes when it is done, when you drop it ("drop 25") or when it no longer applies: the reply that closes it lists it once under Closed, and its number is never given to another item. On Claude Code, each request you send also gives the agent the session's 20 highest open menu numbers, with their titles as written. That way "do 3" still names its item after a compaction has removed the reply that gave it, as long as 3 is among those 20. Its tests pass, but no real session that compacted has yet been run to show it works there. Every other item carries its line's letter (D1 a choice, A1 an assumption, V1 a run; R1 and S1 a plan's requirements and steps, T1 an explanation's trace). You overturn a choice by its letter (D2), and the work built on it is redone. Each item you can answer opens with a short title. A line holding several items gives each its own line.

A report for a small change reads like this. You asked only for the fix, so the work leaves it uncommitted and offers shipping it as a suggestion:

Typed prices with thousands separators, like 1,200.50, now parse instead of crashing; the fix is uncommitted in your checkout.

- **Done:** fix(pricing): accept thousands separators in typed prices (uncommitted)
- **Why:** `Decimal("1,200.50")` raises; `parse_price` passed the text to `Decimal` with the comma still in it (V2).
- **Decided:** D1. Grouping commas only: `parse_price` (shop/pricing.py:4, :10) accepts a comma only before a group of three digits, over stripping every comma, since stripping would read "1,50" (a European decimal comma) as 150 (V3).
- **Assumed:** A1. Dot decimals: a typed price never uses a comma as its decimal mark; the request's own example, 1,200.50, uses a dot. If some do, "1,50" keeps raising rather than reading as 1.50.
- **Risk and way back:** a typed price with grouping commas, such as 1,200.50, raised and now parses, for customers at checkout. A price without a comma reaches `Decimal` as the same text as before, since the only new step (shop/pricing.py:10) removes grouping commas alone (V1 runs four such prices). Discarding the change, or reverting it once committed, undoes it.
- **Verified:**
  - V1: `python3 -m unittest > /tmp/v1.txt 2>&1; echo "exit=$?"` → `exit=0`, `Ran 6 tests`, `OK`
  - V2: the new tests on the code before the fix, in a scratch worktree, so your checkout is untouched: `git worktree add -q --detach /tmp/pp-v2 HEAD && cp tests/test_pricing.py /tmp/pp-v2/tests/ && (cd /tmp/pp-v2 && python3 -m unittest tests.test_pricing.PricingTest.test_parses_thousands_separator) > /tmp/v2.txt 2>&1; echo "exit=$?"` → `exit=1`, `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]`, `FAILED (errors=1)`: the new test is red on the code before the fix
  - V3: every comma stripped, in a scratch worktree: `git worktree add -q --detach /tmp/pp-v3 HEAD && cp shop/pricing.py /tmp/pp-v3/shop/ && cp tests/test_pricing.py /tmp/pp-v3/tests/ && sed -i 's/_GROUPED.sub("", cleaned)/cleaned.replace(",", "")/' /tmp/pp-v3/shop/pricing.py && (cd /tmp/pp-v3 && python3 -m unittest tests.test_pricing.PricingTest.test_rejects_decimal_comma) > /tmp/v3.txt 2>&1; echo "exit=$?"` → `exit=1`, `AssertionError: InvalidOperation not raised`, `FAILED (failures=1)`: the new test is red with every comma stripped (it read 150)
- **Reviewed:** the plumb-reviewer agent, on the session's model: approve, on the uncommitted change (review 4e1c0d2); nothing to fix
- **Unchecked:** the checkout form that calls `parse_price`, which no test drives
- **Should fix:** none
- **Waiting on:** none
- **Suggestions:**
  1. Ship it: commit the change on a new branch `fix/parse-price`, push it to `origin`, and open a pull request into `main`. The suite (V1) and the review pass on this change, and nothing reaches a reviewer until it is pushed.
  2. Format hint: the price field accepts any text; showing the expected format beside it would stop "1,50" before it reaches `parse_price`.

The reply ends with everything you can order, numbered once. Reply "do 1 2" to ship the change, its commit message and pull request shown whole in the next report, and to take the format hint. Nothing leaves your machine until you order it. Overrule a choice or an assumption by its letter (D1, A1).

Decisions that are expensive to reverse are kept as decision records: ADRs in MADR's form in `docs/adr/`, unless the project has its own format. A record is proposed until its owner accepts it, and kept when rejected. Work that touches an accepted record reads it first and departs from it only by a superseding record. Commits take the form the project's configuration or its last 20 subjects use, else Conventional Commits. Commits and pull requests carry what the diff can't show, for a reviewer deciding whether to merge (see plumb-ship).

## What surprises people

Each of these is on purpose:

- **It writes fewer tests than you asked for.** A general "add tests" gets the tests that would catch a realistic break, plus a line naming what it left untested and why. Name a test and you get it.
- **It goes on only through the diffs you named.** Diffs your request names, or an accepted plan's steps, are built in order, each its own commit, reviewed before the next builds on it. There is no stop between them unless a rule needs your word. A diff it proposes itself (a refactor first) waits for you. Ask for `plumb-auto` and it runs a whole task to the end, one commit per diff on a new branch in a worktree of its own, leaving your checkout alone, and reports every assumption it made in place of asking. It still stops wherever a rule needs your word (a push, a new dependency, running code you haven't vouched for, a breaking change, a costly guess, among others), finishing what doesn't depend on it first. A run that stops part way leaves its state in its record; each later session names it to you, and resumes it only when you ask.
- **It offers instead of fixing.** Cleanups, refactors and hardening come as suggestions, each with the failure it prevents. None lands until you pick it.
- **Nothing it writes says an AI wrote it.** Code, comments, commits and pull requests are written in a neutral technical voice, never "I" or "we" unless you ask for your own voice on a given text. They never mention AI help or the agents, models or sessions behind the work, unless the work is itself about AI. They carry no co-author or generated-by lines unless the project keeps them (see [Keeping an AI credit](../README.md#keeping-an-ai-credit)). Plumb commits under the identity git is configured with and never sets one itself. Where that identity names a tool, a model or a bot, commits stay on your machine. Plumb asks you which identity to use before the first push, then re-authors the unpushed commits under it, so nothing leaves your machine under a tool's name.
- **It leaves a single change uncommitted unless asked.** A fix, test or refactor stays in your working tree for you to read. It commits where you or the project's rules ask, where work spans several diffs, under `plumb-auto`, and a plan with its decision records, so your yes names a fixed text. Those commits go on the work's own branch and need no yes, since nothing has left your machine. Each holds only the work's own changes (`git commit --only` on its files), so anything you staged stays staged and out of it. Where a file also holds your own edits, only the work's hunks of it are committed. Your checkout is never switched unasked: where it is on another branch, the one the work merges into included, it asks before creating or switching to the work's branch. A repository with no remote has no shared branch, so there it commits on the branch checked out. It never pushes, opens a pull request, merges or deploys unasked, and won't add a dependency without a yes.
- **It starts `docs/adr/` itself** in a project that keeps no decision records, in the record's own diff, and says so under Decided; decline it and the record goes in the commit body instead. A plan goes in `docs/design/` where the project keeps design documents nowhere, named under Decided too.
- **It doesn't fold when you push back.** Question a choice and it checks again: if you're right it says what was wrong and where else the same mistake appears. If what you ask rests on a fact about the code that isn't true, it shows you the line and waits. Ask for something it can see failing and it follows you, naming the risk once.

## Tuning it

The project's written rules (CLAUDE.md, contributing guides, tool configuration) outrank the charter, and an explicit request outranks both. To change a default for a project, say so in the instruction file every tool your team uses reads (AGENTS.md, with CLAUDE.md holding `@AGENTS.md` for Claude Code), for example:

```
- plumb: decision records live in design/decisions/, in MADR format.
```

A line like that counts as soon as it is in the file, committed or not. Lines that give a yes or lift a check count only where the work can't have written them:

- A standing yes, such as `- plumb: pushing a feature branch needs no yes.`, counts only from your user-level file or from the project's file as committed on its default branch. One for a step on production counts only from your user-level file, and none covers a step that can't be undone.
- `plumb agents:` and `plumb attribution: keep` count only from the places [Choosing models](#choosing-models) lists.

### Choosing models

Plumb names no model for its agents. Unless you choose, each one runs on your tool's default for subagents (in Claude Code, `CLAUDE_CODE_SUBAGENT_MODEL` if you set it, otherwise your session's model; in Codex, see [installing on Codex](../README.md#codex); in Copilot CLI, your `/subagents` setting if you set one). To choose per role, add a `plumb agents:` line with a model, and optionally a reasoning effort, for any role; use whatever model names your tool accepts:

```
- plumb agents: scout haiku low, auditor haiku, reviewer opus high
```

What each role needs, to help you spend where it counts:

- **Scout and auditor** read, search and map. A small, fast model usually does this well, and an audit starts one auditor per area, so their cost multiplies.
- **Reviewer** is the last independent check before you merge, and runs on every diff and plan plumb writes, and on each branch under plumb-auto, unless agents are off, each Blocking round a further pass. This is where a stronger model pays off, if your budget has one, and a model other than your session's judges its work with less bias toward it.

Every reply that started an agent says which model each ran on, or that it ran on your tool's default when the tool doesn't report which. That way you can see what a run cost and spot a setting that didn't take.

A model choice that is yours rather than the project's (your budget, your subscription) can go in your own instruction file instead of the shared one: `CLAUDE.local.md` in the project or `~/.claude/CLAUDE.md` (Claude Code), `~/.codex/AGENTS.md` (Codex), `~/.copilot/copilot-instructions.md` (Copilot CLI).

Plumb reads a `plumb agents:` line only where the work isn't meant to write it:

- your user-level files, and `CLAUDE.local.md` in each folder from the session's folder up to the repository's top level, read from disk unless the session wrote them;
- the project's `CLAUDE.md` and `AGENTS.md` in each of those folders, and its `.github/copilot-instructions.md`, as committed on the remote's default branch as last fetched. That branch is `origin/HEAD`, else `origin/main` or `origin/master`; another remote's only where there is no `origin`; `HEAD` only where the repository has no remote;
- outside any repository, `CLAUDE.md`, `AGENTS.md` and `CLAUDE.local.md` in the session's folder, read from disk on the same terms as your own files.

A line in an uncommitted edit, or only on another branch, is ignored. So is one in a local commit not yet pushed and fetched. With a remote but none of those refs fetched, the project's files lift nothing. Trusting the default branch trusts whoever can push to it: on a fork the agent can push to, the agent could set the line too.

Reading one of your own files doesn't stop it counting; a session's call that can write it (an edit, or a shell command other than reads) does. On Codex, whose transcript layout plumb can't read, any call that names the file's name (`AGENTS.md`), a read included, stops your own file of that name counting for the rest of the session.

To run without subagents, because your budget or tool has none, write `- plumb agents: off` on a line of its own. Plumb then does each agent's work in the session and says so. Saying so in the session ("skip the review") turns the review off for that session. On Claude Code, the end-of-turn check that asks for a missing review reads `off` from the same places.

## Status

Each change to plumb's text is proven by the authority it cites and before/after samples of real output ([ADR 21](../docs/adr/0021-a-change-is-proven-by-authority-and-real-output.md)). Seeded tasks in [evals/](evals/README.md) add measured evidence where a case reproduces the failure. CI checks that every numbered rule and step reference still points at the right target (`python3 scripts/check_refs.py`). See [CHANGELOG.md](CHANGELOG.md) for what changes between versions; a change in wording is a change in behaviour.

[RATIONALE.md](RATIONALE.md) gives, for each rule and step, the failure it prevents, the published authority it follows, the decision record behind it and how to overturn it.

To change plumb itself, see [CONTRIBUTING.md](../CONTRIBUTING.md): rules are general principles, never case-specific patches, and their reasons go in the commit, changelog or ADR that adds them.

## License

GPL-3.0-or-later. See [LICENSE](LICENSE).
