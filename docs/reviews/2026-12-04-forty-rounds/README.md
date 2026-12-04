# Forty review rounds, 2026-12-04: record and proof

The record of the forty-round pass from v2.1.0 (e055c92) and the before/after samples that prove it, as ADR 21 asks. Rounds 1-20 took one opinionated expert lens each (`lenses.md`), rounds 21-30 walked the developer scenarios in `scenarios.md`, rounds 31-39 judged agentic use (tokens, context, skill design, hooks) and round 40 was a red team. Each round's review is `round-NN-review.md`; each batch's triage, what was taken and why, is `round-*-triage.md`. `brief.md`, `round-prompt.md` and `implement-prompt.md` are the prompts that ran them. `conventions-review.md` judges the commit conventions against Conventional Commits; `cost-analysis.md` traces the cost change; `plan-review.md` covers plan step pull requests.

One lens was built from a public figure's writing. Its sources are cited by URL inside its round; the name and quotes are kept out of this repository.

## Arms

Each arm is `git archive <commit> plumb`, loaded alone (`plumb/evals/_samples/run.py`). Samples are in `samples/<folder>/<case>/<model>-<arm>-r<n>.md`.

| arm | plugin commit | folder |
|---|---|---|
| main | e055c92 (v2.1.0) | mid, main-more, conv |
| r20 | 1d16e98 (after round 20) | mid |
| b39 | fadb8a1 (after round 39) | b39, b39-more |
| final | 2a0fd51 (after round 40) | final |
| fix | cd63da0 (review round 1 fixes) | fix |
| cost | 1c1da61 (the cost fixes' text changes); cost2 802754f (plus the hook); cost3 d2cfa1f, the same tree as f82a024 (`git rev-parse f82a024^{tree} d2cfa1f^{tree}` gives one tree). The three commits are off the branch, kept only in the authoring clone; f82a024 remakes cost3. | cost |
| conv | a747c07 (conventions adapted) | conv |
| before / after / final | a747c07 / 6c95868 / f2e9ff7 (plan step pull requests) | plan |

Command, from the repository root:

```
python3 plumb/evals/_samples/run.py --arm main=e055c92 --arm conv=a747c07 --case bf-small-pr-jira --case bf-small-pr-title --case bf-small-ship-ticket --model claude-haiku-5-5 --model claude-sonnet-5-5 --runs 2 -j 8 --out <dir>
python3 plumb/evals/_samples/measure.py <dir>
```

Other arms change only `--arm` and `--case`. Results depend on the models' sampling; two to four runs per cell are a direction, not a rate.

## What the samples show

- Review replies keep their template: lines outside it in 0/4 fix samples, against main 0/4 and final 3, 3, 4, 4 (`samples/fix`, `samples/final`, bf-medium-review).
- The independent reviewer starts, on the five cost cases (each sample's "Agents the session started" line): v2.1.0 20/20, after round 40 18/20, 1c1da61 17/20, 802754f 20/20, d2cfa1f 4/4. The rounds' own additions made sessions skip it; the hook in 802754f, kept in f82a024, corrects that.
- Cost per session, main to f82a024, is 1.3x to 2.6x on the five cost cases, not the 2x to 12x an earlier table showed: that table summed each turn's running total (`cost-analysis.md`).
- Jira pull requests: the title leads with no issue key in 4/4 conv samples, against 4/4 keyed on main (`samples/conv/bf-small-pr-jira`).
- Plan steps: `plan-review.md`.

## Traces

The `.trace.jsonl` files beside each sample are too large for the repository. They are kept in the project's file store as `sample-traces.tgz` (sha256 0760c962f9bb03670899cd6229ca4e5f59547a32174e05a11f13477127aafe9e; mid, final out to out5) and `sample-traces-2.tgz` (sha256 8f98382c713d626b12c55585def163cfd3a959b0f14a99908e42125cc9d5f150; final out6 to out9, plan out1 to out3).

## Not sampled

- Codex and Copilot: only Claude Code runs in this environment.
- The full fast tier: a charter change selects every case (about 1,008 sessions); `--static-only` ran instead, 22/22 checks.
