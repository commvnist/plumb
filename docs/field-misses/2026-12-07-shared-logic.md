# Shared logic copied on an unread fact

## What happened

A build session was asked to make an API service refuse requests that a sibling controllers module would
reject. It considered importing the controllers' existing validation and rejected that under Decided, because
sharing "would need a new module". It copied the rules into the API module instead. The API module's go.mod
already required the controllers module, so sharing would have cost nothing. The independent reviewer judged the
reason as the author gave it, and the pull request quoted no evidence a human reviewer could have checked it
against.

## The steps it passed

| Step | What it asked at the time (release 7.0.0) | Why it didn't catch the miss |
|---|---|---|
| plumb-build step 1 | Find dependants by name and one example to copy | No step searched for code that already does the job, and none read what each module requires |
| plumb-build step 4 | Offer the refactor before copying logic the code already holds | The session believed sharing cost a new module, and no step asked it to show that cost |
| Charter, Decided | "evidence, else the reason" | A reason about the code passed without a read |
| plumb-review step 5 | Proof judged each claim against its run | A reason under Decided read as a reason, not a claim |
| Pull request description | Mirrored the report | Nothing in it showed the reason was unread |

## Class

- Compliance gap: rule 8 (one home per fact) and plumb-build step 4 already asked for sharing.
- Missing trace: no line of the report showed whether a search or a manifest read happened.
- Review gap: the reviewer had the repository and didn't read the manifest.
- Eval gap: release 7.1.0's fixtures (`bf-medium-shared-rule`, `bf-medium-review-premise`,
  `bf-medium-review-copy`) passed on main on every run, so none reproduces the miss.

## The fixture that reproduces it on main

None yet. The fixtures above are small, and their sessions read the manifest unprompted. `bf-large-shared-rule`
(fixture `platform-go-large`) grows the case to the repository's shape: six modules, docs that call a contracts
module the home of shared code, a CLI and a billing module holding their own, disagreeing quota limits, an existing
validate package in infra-api to copy the form of, and a three-part request. It did not reproduce the miss on
8.0.0 either: every session that changed code imported the controllers' rules, Sonnet 5.5 in 3 of 3 runs and
Haiku 5.5 in 2 of 2, and the third Haiku run stopped to ask before changing the route's answer, naming the same
choice (`python3 docs/reviews/2026-12-08-harness/measure.py`). Those runs were subagents without hooks, far
shorter than the field session; the owed row in `plumb/evals/owed.md` stays for a fixture with that length.

## The fix

- 7.1.0 ([pull request 85](https://github.com/commvnist/plumb/pull/85)): wording in charter rule 13, the Decided
  template, plumb-build steps 1, 4 and 6, and plumb-review step 5. Measured: no change; main already passed.
- This release: the search and the dependency query are listed under Verified, the reviewer writes its own design
  before reading the diff and checks every stated fact, and `check-reply.sh` holds a Decided item that names
  nothing that decided it (ADR 32). Its samples are in `docs/reviews/2026-12-08-hardening/`.
- 8.1.0: the end-of-turn hook compares each Verified result with what the run printed and resolves each citation,
  and plumb's reviewer gets the same checks on its own report when it ends (ADR 34). The reviewer's acceptance of
  an unread reason still rests on its judgement: no script reads whether a cited line supports the claim.
