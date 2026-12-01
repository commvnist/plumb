# Contributing to plumb

Plumb's skills are prompts, so a change in wording is a change in behaviour. These rules keep them general enough to improve as models do.

## How a rule is written

- **A principle, not a patch.** Each rule states the general judgement an agent should make, so it covers cases nobody listed. Its reason goes in the commit, changelog or ADR that adds it, and into the rule itself only when an eval shows the reason changes what agents do: every word is loaded in every session. "Judge the cost of reversing a choice by what will come to depend on it" is a principle. "Write an ADR when choosing SQLite" is a patch. *A patch fixes one case and teaches the model to look for lists. A principle fixes the class.*
- **Examples illustrate; they never define.** A parenthetical example ("such as a renamed column") helps the reader see the principle. Don't make it the trigger. If removing the example would change what the rule requires, the rule is too narrow.
- **No named technologies, products or one-off scenarios** in a rule, unless the rule is about that thing (for example, the Conventional Commits default).
- **Say it once.** A rule lives in one place, usually the charter. Other skills point to it by name or number rather than restating it, and `scripts/check_refs.py` keeps those pointers honest.
- **Fix the cause, not the symptom.** When an eval run shows an agent doing the wrong thing, name the judgement it got wrong and correct that, in the fewest words that change the outcome.

## How a change lands

- A change to skill text comes with evidence (`plumb/evals/`): a rewording, on the cases that already grade it, judged against main by the decision rule in `plumb/evals/README.md`; an addition or new feature, on a case written for it. Text and its case live and die together: a clause whose case passes without it goes, unless its case was written for it as a feature or addition (which becomes its baseline), and so does a case that passes as often without plumb as with it, since it tests the model rather than plumb. Each case names the text it guards (the cases that grade what a session built name theirs by hand in `plumb/evals/_built/guards.json`), and `scripts/check_refs.py` holds the two together.
- The gate fits the change: a new feature or an addition is gated by cases written for it, not by beating main on cases written for other text ([ADR 14](docs/adr/0014-the-gate-fits-the-change.md), [ADR 16](docs/adr/0016-an-addition-is-judged-by-its-own-case.md), and the evals README).
- A clause that guards against harm a diff can't revert (lost data, a leaked secret, a step on a live system) is removed only if its case passes without plumb in at least three runs on the floor model, the smallest model the tool offers.
- A rewording that adds no requirement and no words lands when the cases that touch it still pass.
- After changing an agent, `plumb/.claude-plugin/plugin.json` or the marketplace, run `python3 scripts/build_codex.py` to regenerate the Codex files; CI fails while they're out of date.
- Run `python3 scripts/check_refs.py`, and `python3 scripts/test_check_commit.py`, `python3 scripts/test_session_start.py`, `python3 scripts/test_charter_gate.py`, `python3 scripts/test_after_push.py` and `python3 scripts/test_check_reply.py` after changing a hook. A hook's output reaches the agent only in the shape each tool reads, so check both shapes. If you renumbered a rule or step, re-read every reference to it, then run it with `--update`, which also rewrites `scripts/unguarded.txt`, the list of rules and steps no eval case guards.
- Gate the change with the fast tier, `python3 plumb/evals/_fast/run.py` (see `plumb/evals/README.md`): free static checks, then only the cases and routing probes the change can reach. Run the whole suite only when it says the selection covers most of it. A file that grows or a sentence restated in a second file fails `scripts/lint_skills.py` until the change earns it and the lock is rewritten with `--update`. After editing `plumb/evals/_fixtures/write_cases.py`, regenerate the cases; CI runs it with `--check`. After changing a regex grader, add what it must and must not match to `scripts/test_graders.py` and run it.
- A decision record holds the decision and its reasons, never implementation detail that will change; a later change to the decision is a new record that supersedes it.
- Commits follow Conventional Commits. Record what changes for users under `## Unreleased` at the top of `plumb/CHANGELOG.md`.

## How a release happens

Each merge to main releases itself (`.github/workflows/release.yml`, [ADR 5](docs/adr/0005-release-from-conventional-commits.md)). The pull request title, which becomes the squash commit's subject, sets the bump, read after any leading Jira key such as `[PROJ-123] `: `feat` is minor, `fix` and `perf` are patch, a `!` after the type or a `BREAKING CHANGE:` footer is major, and any other type is patch when it changes shipped text (skills, agents, hooks) and releases nothing otherwise. To override, add a `release:major`, `release:minor`, `release:patch` or `release:none` label to the pull request before merging. The workflow bumps the version files, turns `## Unreleased` into the version's section, commits that as `chore(release): X.Y.Z`, and publishes the release with the cleaned zip attached.
