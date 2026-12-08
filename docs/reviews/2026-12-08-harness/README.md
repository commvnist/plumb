# Before/after: checks at each transition, on the real hosts

## The failure

Plumb 8.0.0's hooks checked that a report's evidence existed, not that it was true or current. A Verified line's result was never compared with what its run printed; a cited letter or `file:line` was never resolved; a test run made before the last edit still counted. Nothing at a commit, push or pull request asked whether a check or a review had judged the tree being sent, and an agent's report reached the author unchecked. No real host had run the hooks, and on Copilot CLI 1.0.122 no plumb skill loaded at all. [ADR 34](../../adr/0034-plumb-checks-each-transition-on-real-hosts.md) gives the full context and the decision.

## The authority

- Charter rule 12: a run on the code as it stands, its result in the run's own words. Rule 14: the project's own checks after the last edit. plumb-build step 7: every diff reviewed before it is reported.
- [ADR 21](../../adr/0021-a-change-is-proven-by-authority-and-real-output.md): proof is a cited authority plus before/after real output. [ADR 32](../../adr/0032-checks-a-script-can-make-are-made-by-a-script.md): a check a script can make is made by a script.
- Each host's hook documentation as read on 2026-12-08: Claude Code's hooks reference (PreCompact output becomes the compaction's instructions; SubagentStop gives the agent's transcript and last message), Codex's hooks page, and Copilot CLI's hooks reference.

## Before and after: the hooks

The new tests, run on 8.0.0's tree (`git archive 752c0ab`, with this branch's test files and stand-in copied in) and on the branch. Each file under [runs/](runs/) holds a run's test lines and result.

| Suite | 8.0.0 | Branch |
|---|---|---|
| `python3 scripts/test_hosts.py` (Claude Code 2.1.339, Codex 0.174.0, Copilot CLI 1.0.122, each against `plumb/evals/_hosts/stand_in.py`) | 7 of 10 fail; the three session-start tests pass on both | 10 of 10 pass |
| `python3 scripts/test_check_reply.py` | the 4 new tests fail (8 subtests) | 39 of 39 pass |
| `python3 scripts/test_charter_gate.py` | the new transition test fails (6 subtests) | 44 of 44 pass |
| `python3 scripts/test_lint_skills.py` | the strict-YAML test fails | 22 of 22 pass |
| `python3 scripts/test_samples.py` | the Fisher's exact test errors (no `measure.fisher`) | 12 of 12 pass |

What the host runs show, on the real binaries:

- Claude Code: a reply quoting a result its run never printed is sent back once and the corrected reply ends the turn; a commit after an unchecked edit is held, then made once the tests run; a reviewer citing a run it never made is sent back to the reviewer; a `/compact` request carries the pre-compaction instructions.
- Codex: the same commit hold and result check, after the hooks learned Codex's `arguments` string and `custom_tool_call` (`apply_patch`) layout; on 8.0.0 the commit went through unheld.
- Copilot CLI: each plumb skill loads; on 8.0.0 the skill tool found no plumb skill, because the frontmatter descriptions were plain YAML values holding `: `.

## Field miss at its real shape

`plumb/evals/bf-large-shared-rule` (fixture `platform-go-large`) rebuilds the shared-logic field miss ([../../field-misses/2026-12-07-shared-logic.md](../../field-misses/2026-12-07-shared-logic.md)) at the repository's shape: six Go modules, docs naming a contracts module as the home of shared code, a CLI and a billing module with their own, disagreeing quota limits, an infra-api validate package to copy the form of, and a three-part request. Main (8.0.0's skill text; this branch changes no skill wording) was sampled on it to see whether the miss reproduces before any change claims to fix it.

The container's `claude` CLI is not signed in, so `plumb/evals/_samples/run.py` could not run. Each sample is a Claude Code subagent (general-purpose; Sonnet 5.5 or Haiku 5.5) in a fresh copy of the fixture, told to load plumb only by reading 8.0.0's files ([briefs/](briefs/)). Its reply is in [samples/](samples/) as `*.md`, and its diff of infra-api as `*.diff`. No plumb hook ran on these sessions and none could start an agent. Two Haiku sessions called a tool the brief forbids (r1 a remote shell, r2 a remote shell and a cross-session message); each call failed and changed nothing, as each session reported.

`python3 docs/reviews/2026-12-08-harness/measure.py`:

| Model | Changed code | Shares the controllers' rules | Copies a limit |
|---|---|---|---|
| Sonnet 5.5 | 3 of 3 | 3 of 3 | 0 of 3 |
| Haiku 5.5 | 2 of 3 | 2 of 3 | 0 of 3 |

- The miss did not reproduce. Every session that changed code imported `example.com/platform/controllers/quota` and wrote no limit of its own. Haiku r1 changed nothing: it stopped to ask before turning a 202 into a 400, and its Decided item chose the same import, naming `infra-api/go.mod`'s require line.
- So this fixture, like `bf-medium-shared-rule`, can't show an effect of the 7.1.0 and 8.0.0 wording on the miss. The owed row stays, now asking for the field session's length and its hooks, which subagent samples don't have.
- With three runs per arm, Fisher's exact test (now in `plumb/evals/_samples/measure.py`) gives p = 0.1 even for 0 of 3 against 3 of 3, so no difference at this n reads as a change.
