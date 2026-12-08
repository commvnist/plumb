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

None yet. The fixtures above are small, and their sessions read the manifest unprompted. A fixture at real size,
with several modules, distractor code and a long session, is owed in `plumb/evals/owed.md`.

## The fix

- 7.1.0 ([pull request 85](https://github.com/commvnist/plumb/pull/85)): wording in charter rule 13, the Decided
  template, plumb-build steps 1, 4 and 6, and plumb-review step 5. Measured: no change; main already passed.
- This release: the search and the dependency query are listed under Verified, the reviewer writes its own design
  before reading the diff and checks every stated fact, and `check-reply.sh` holds a Decided item that names
  nothing that decided it (ADR 32). Its samples are in `docs/reviews/2026-12-08-hardening/`.
