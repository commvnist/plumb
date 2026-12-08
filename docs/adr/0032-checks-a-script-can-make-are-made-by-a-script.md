---
status: proposed
decision-makers: commvnist
date: 2026-12-08
---

# 32. Checks a script can make are made by a script, and the bar is a measured rate

## Context and problem statement

A field session copied shared logic because sharing "would need a new module". One read of the API module's go.mod would have shown that false. The session cited nothing for the reason, and its independent reviewer judged the reason as given. Release 7.1.0 answered with wording: charter rule 13 named "your own inference" as a premise to check, Decided asked for "evidence for each fact", plumb-build searched by behaviour, and plumb-review checked each fact a choice rests on. Its samples ([docs/reviews/2026-12-07-premises](../reviews/2026-12-07-premises/README.md)) measured no change. Main already passed on every fixture, and Sonnet 5.5 cited go.mod under Decided in 2 of 3 runs on main against 0 of 3 on the branch. A branch reply still stated "the controllers module is already a dependency" without citing the read.

Every check plumb asked for was wording the model might follow. Every report was the model's own account, and no script compared it with what the session did. Hooks checked a reply's form and a commit's voice, never whether a claim had evidence. Plumb's own bar, "a principal engineer reviewing it finds nothing to correct", had no test. Between 2026-12-02 and 2026-12-07, seven major releases rewrote the text without measuring its effect on that bar ([plumb/CHANGELOG.md](../../plumb/CHANGELOG.md)).

## Decision drivers

- Every claim rests on a run or read a skeptic can repeat (the bar); the model's own report is not such a run.
- A check that holds whether or not the model remembers a sentence: adherence falls as context grows, and the charter is at its token cap.
- A change to plumb's text is proven by its effect on real output (ADR 21, ADR 24); a miss from the field is reproduced before its fix.
- Text users cite (rules, steps, labels) changes rarely, and only with a measured reason.

## Considered options

1. More wording: restate each check more strongly in the skills.
2. Scripts make the checks a script can make, on the reply and on what the session did. Wording keeps the judgement no script can make. The bar becomes a rate measured on samples.
3. Scripts block the turn or the commit outright on any failed check.

## Pros and cons of the options

### 1. More wording

- Good, because it costs nothing to run and reaches judgement a script can't.
- Bad, because 7.1.0's wording moved no measure, and each sentence adds to a charter with 3 tokens to spare.

### 2. Scripts where they can, measured

- Good, because a Decided item with no evidence, a Verified run the session never made, and an artifact that points into the reply are caught on every host that fires the hook, whatever the model recalls.
- Good, because the bar becomes a number a change can move or not: `plumb/evals/_samples/measure.py` counts, per sample, each rule a script can judge, and a sample meets the bar only where every counted measure passes.
- Bad, because a pattern check passes a citation that is present but wrong. Whether a cited read supports the claim stays the reviewer's judgement.
- Bad, because a hook holds the turn once and then lets it through, so a model that ignores the note still ends its turn.

### 3. Hard blocks

- Good, because nothing unchecked gets through.
- Bad, because a false hold on a correct reply would trap the session, and a hook's error would refuse work outside plumb's scope.

## Decision outcome

Option 2, because it adds enforcement where wording alone moved nothing, without trapping a session on a false hold.

- `check-reply.sh` holds a reply once where a Decided item names nothing that decided it, a Verified command isn't among the session's tool calls, or text quoted to send carries plumb's internal record (ADR 31). `check-commit.sh` notes the internal record in commits and posted text.
- `measure.py` adds `decided-cited`, `outward-clean` and `bar`. A change claims to move the bar only where its arms differ by more than repeated runs of one arm vary (CONTRIBUTING). Otherwise its changelog entry says the change is unmeasured.
- A miss from the field gets a record under `docs/field-misses/` before its fix. The record traces the miss through each step it passed, names its class, and names the fixture that reproduces it on main.
- Breaking renames and renumbers wait for a change that needs them and land together, each with its measured reason.

### Consequences

- Good: the field miss's shape (a choice on an unread fact, unreported) is caught at the end of the turn on Claude Code and Codex, which give the hook the reply and a transcript.
- Bad: Copilot CLI gives no transcript, so there the run check doesn't apply and the hook says nothing. README's host table states it.
- Bad: each reply that cites nothing for a choice costs one more turn.
- Reversing it means removing the three checks from `check-reply.sh` and the measures from `measure.py`. Neither changes stored data.

### Confirmation

`scripts/test_check_reply.py`, `scripts/test_check_commit.py` and `scripts/test_samples.py` hold each check and its near miss, and each new test fails on a hook with its check removed. Before and after samples on the shared-logic fixture count `decided-cited` and `bar` per model and arm.

## More Information

Reopened if the run check's false holds (a quoted run the session made under another form) exceed one in twenty replies in samples, or if a host gives the hook no reply or transcript.
