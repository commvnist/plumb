---
status: proposed
decision-makers: commvnist
date: 2026-12-08
---

# 34. Plumb checks the work at each transition, and proves its hooks on the real hosts

## Context and problem statement

ADR 32 moved the checks a script can make into hooks, but those hooks checked that evidence existed, not that it was true or current. A Verified line's result was never compared with what its run printed; a cited V-letter or `file:line` was never resolved; a test run made before the last edit still counted as evidence for the code after it. Nothing at a commit, push or pull request asked whether a check or a review had judged the tree being sent, and the reviewer's and auditor's own reports reached the author unchecked. A compaction kept whatever its summary happened to keep, and the next turn's evidence rested on that paraphrase.

Each of these is a rule the charter already states (rule 12: a run on the code as it stands, its result in the run's own words; rule 14: the project's checks after the last edit; plumb-build step 7: every diff reviewed before it is reported). Each held only while the model still attended to that sentence, and attention decays over a long session, across a compaction and at each hand-off, which is where work drifts.

The hooks themselves had been tested only against the input each host documents. No real host had run them: plumb 8.0.0's own samples ran with hooks off. A run of the real binaries against a scripted stand-in model then showed what documents didn't: Copilot CLI 1.0.122 parsed skill frontmatter as strict YAML and loaded no plumb skill; Copilot writes its transcript after its end-of-turn hook runs; Codex 0.174.0 sends a shell call's command inside a JSON-encoded `arguments` string and a patch as a `custom_tool_call`.

## Decision drivers

- The bar: every claim rests on a run a skeptic can repeat, on the code as it stands, through the whole session and not only at the moment a rule is read.
- The charter has no room for more text (4,949 of 4,950 tokens), and more wording moved no measure in 7.1.0 (ADR 32).
- A hook that holds a correct call traps work, so each hold must be one the model can clear by doing what the rule asks.
- A host release can change what a hook receives without notice.

## Considered options

1. More wording at each transition (restate rule 14 at the commit step, restate the review at the pull request step).
2. Checks at each transition every piece of work passes through (each reply, each commit, push or pull request, each agent's return, each compaction), enforcing text the charter already has, held once and cleared by doing the work; and a suite that runs each host's real binary with a scripted model, in CI at pinned and latest versions.
3. Hard blocks: refuse a commit, push or pull request until a check passes, with no way through.

## Decision outcome

Option 2.

- The end-of-turn check compares each Verified result with the session's own tool output, resolves each cited V-letter and `file:line`, and holds a check run older than the last code change, and a review round older than the last write.
- The edit gate holds a commit, push or pull request once where the code changed after the last check run, and a push or pull request where it changed after the last review round started.
- An agent-stop hook makes the same evidence checks on plumb's reviewer, auditor and scout, against the agent's own transcript.
- A pre-compaction hook tells the compaction to keep the request, each yes, the loaded skills, each run's command and result, and the menu, word for word.
- `scripts/test_hosts.py` runs Claude Code, Codex and Copilot CLI with plumb installed against `plumb/evals/_hosts/stand_in.py`; `.github/workflows/hosts.yml` runs it on each change to the hooks or skills at pinned versions, and weekly at each host's latest release.

Option 1 was rejected because it adds text a full charter can't hold and that decays like the text it restates. Option 3 was rejected because a false hold, or a project with no checks, would trap the session; a hold that clears when the call is made again in a later turn keeps work outside plumb's scope free.

### Consequences

- Good: a fabricated or stale result, an unresolved citation, an unchecked commit and an unreviewed push are caught on Claude Code and Codex whatever the model still remembers, and the stand-in runs show each hold firing on the real binary.
- Good: a host release that breaks a hook fails CI within a week, before a user meets it.
- Bad: each hold costs a model turn. A project with no checks pays one turn per commit; the hold names that case.
- Bad: the checks read each host's transcript, which Codex documents as no stable interface and Copilot writes too late for its end-of-turn hook; there the checks do nothing, and README's host table says so.
- Bad: a result is matched word for word, less punctuation and case, so a faithful paraphrase of a run's output is held once.
- Reversing it means removing the new blocks from `check-reply.sh` and `charter-gate.sh` and the two new hooks from `hooks.json`; nothing stored changes.

### Confirmation

`scripts/test_check_reply.py` and `scripts/test_charter_gate.py` hold each check and its near miss, and each new test fails on the 8.0.0 hooks. `scripts/test_hosts.py` shows each hold firing and clearing on Claude Code 2.1.339 and Codex 0.174.0, and each skill loading on Copilot CLI 1.0.122.

## More Information

Reopened if a sample shows a hold on a reply whose evidence is true more than once in twenty replies, or if a host gives these hooks no transcript.
