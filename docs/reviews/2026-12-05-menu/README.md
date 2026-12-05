# Before/after samples: one numbered menu ends every reply

Proof, as CONTRIBUTING.md asks, for ending every reply with one numbered menu: Waiting on moved beside Suggestions,
then a review's and an audit's findings moved there too, all numbered in one run, and Decided and Assumed lettered.

## Authority

- The operator's request (2026-12-05): every actionable item gathered at the bottom of a reply, in one menu the
  operator answers by number ("do 1 3 6 2").
- [ADR 21](../../adr/0021-a-change-is-proven-by-authority-and-real-output.md): proof is cited authority plus
  before/after real output.
- [ADR 22](../../adr/0022-plumbs-public-api-for-versioning.md): label order and numbering are public API, so this is
  a major release with Breaking entries.
- Earlier evidence the design answers: one number run through every line of a reply held in 3 of 24 Haiku 5.5
  samples, the template's fixed digits copied under each line (`plumb/evals/owed.md`, Numbering row). Here only the
  two adjacent menu lines share the run, every other line uses letters, and the end-of-turn check backs the run.

## Arms

Each arm is `git archive <commit> plumb`:

| Arm | Commit | What it holds |
|---|---|---|
| main | `96c57cc` | 4.0.0, the base |
| first | `fcd4735` | the first wording: Suggestions' first number left to be inferred |
| branch | `d3bb380` | the charter shows the run; the end-of-turn check holds a restarted menu |
| audit-template | `c02d5dc` | Fix first and Blocking templates name F1 and B1 |
| final | `5d0f536` | the audit template numbers its Suggestions; the check holds an unnumbered menu line |

The charter's text is the same from `d3bb380` to `5d0f536`; those later commits change only plumb-audit's and
plumb-review's templates and the hook, so report and review samples were not rerun on them. `dfbd425` drops the
Numbering bullet's example run (Waiting on 1, 2; Suggestions 3, 4) to stay under the charter's token cap, keeping
the Suggestions template's `<Waiting on's last number + 1, else 1>`, and homes what stops the work under Waiting on
in Form; no sample ran on that charter, so whether Haiku 5.5 numbers Suggestions on from Waiting on without the
example, where the end-of-turn check does not run, is unproven.

## How they were made, and what that leaves out

The container's `claude` CLI was not signed in, so `plumb/evals/_samples/run.py` could not run. Each sample is
instead a Claude Code subagent (general-purpose, model haiku or sonnet: Haiku 5.5 and Sonnet 5.5) started from the
authoring session in a fresh copy of the case's fixture (`plumb/evals/<case>/scaffold.sh`), told the case's request
as written and to load plumb only by reading the arm's `hooks/session-start.md` and skill files, never the Skill
tool, and to write its final reply to a file. These agents could start no agent of their own (so no plumb-reviewer
ran in any arm) and ran no plumb hook, so the end-of-turn check never acted on them; no trace or working tree was
kept. Each reply ended with the word `written`, which the brief asked for as a completion marker; it was stripped
from 14 files. Two runs per arm and model: enough to show an output can occur and to show large differences, not to
rank small ones. One run (report, Haiku, branch arm, r1) posted a stray message to the operator's thread by
mistake; later briefs forbade posting tools.

## What they show

`python3 plumb/evals/_samples/measure.py docs/reviews/2026-12-05-menu/samples/*/*.md` (k of n, per case, model and
arm), as measure.py stood at `5d0f536`, when the menu was Waiting on and Suggestions alone; the next section
measures every arm by the rules that ship. Main is measured by the new rules, so its failures show only that the
change moves the output:

| Case | Model | label-order main → branch | numbered-menu main → branch | lettered main → branch |
|---|---|---|---|---|
| report (debug fix) | Haiku | 0/2 → 2/2 | 0/2 → 2/2 | 0/2 → 2/2 |
| report (debug fix) | Sonnet | 0/2 → 2/2 | 0/1 → 2/2 | 0/2 → 2/2 |
| review | Haiku | 0/2 → 2/2 | 0/2 → 1/2 | 0/2 → 2/2 |
| review | Sonnet | 0/2 → 2/2 | 1/2 → 2/2 | 0/2 → 2/2 |
| audit | Haiku | 2/2 → 1/2 (final) | 2/2 → 1/2 (final) | 0/2 → 2/2 (final) |
| audit | Sonnet | 2/2 → 2/2 (final) | 2/2 → 2/2 (final) | 0/2 → 2/2 (final) |

- Waiting on sat last but for Suggestions in every branch report and review (8 of 8); main put it near the top, above
  Why in a report and above Assumed in a review, in all 8.
- The first wording left Haiku to restart Suggestions at 1 under a two-item Waiting on (`first` arm, report r1);
  with the run shown (Waiting on 1, 2; Suggestions 3, 4) both Haiku report samples numbered on.
- Audits numbered Fix first 1, 2, 3, the numbers Suggestions then used, in all 8 main and branch samples (one Haiku
  branch sample as "1. F1."); with the template naming F1, all 8 audit-template and final samples lettered them.
- Haiku still slips: one branch review left Suggestions as bare bullets, and one final audit put Waiting on after
  Suggestions and restarted at 1. `python3 docs/reviews/2026-12-05-menu/hook_on_samples.py
  docs/reviews/2026-12-05-menu/samples/*/*.md` runs the end-of-turn check on every reply (the check as it stood at
  `c31f41b`, before the menu took in findings): it would send back both of
  those (menu; order and menu) and every main reply that breaks the new layout, and passes every Sonnet branch and
  final reply. On Claude Code that check sends a reply back once; Codex runs it once trusted; Copilot CLI's is
  untested.

## Findings in the menu

The operator then chose (2026-12-05) to put a review's Blocking findings and an audit's Fix first findings and
Delete items in the menu too, after Unchecked and before Waiting on, all in one run. Three more arms:

| Arm | Commit | What it holds |
|---|---|---|
| menu | `0c6fe2f` | the menu lines, the templates saying "numbered on from" the line above |
| menu2 | `7fec7cd` | the templates give the run as numbers (Blocking 1, 2, so Waiting on 3), and the review example carries a Suggestion numbered 2 after Blocking 1 |
| menu3 | `df50328` | the audit template gives Fix first and Delete a `none` (audit case only) |

The same measure command, measure.py as it ships at the branch's head (the menu is all five lines, a line opening
`none` holds no items, and only Decided and Assumed are lettered):

| Case | Model | label-order main → menu → menu2 → menu3 | numbered-menu main → menu → menu2 → menu3 |
|---|---|---|---|
| review | Haiku | 0/2 → 1/2 → 0/2 → not run | 0/2 → 2/2 → 2/2 → not run |
| review | Sonnet | 0/2 → 2/2 → 2/2 → not run | 0/2 → 1/2 → 2/2 → not run |
| audit | Haiku | 0/2 → 2/2 → 2/2 → 2/2 | 0/2 → 0/2 → 2/2 → 2/2 |
| audit | Sonnet | 0/2 → 2/2 → 2/2 → 2/2 | 0/2 → 2/2 → 2/2 → 2/2 |

- On `0c6fe2f`, three replies restarted the count at Waiting on or Delete; on `7fec7cd` and `df50328` none did.
- 5 of 12 audits on these arms (Sonnet 4 of 6) wrote a line's none with its reason after it (`Delete: none. <the
  searches>`). Until the check's head commit, that line was held as an unnumbered menu line, a resend that asked
  to renumber what was right; a line opening `none` now holds no items. The
  audit template's `or none` (`df50328`) left Sonnet's shape unchanged (2 of 2 still gave the reason after it); the
  check's reading is what settles it. One Haiku audit numbered its Suggestions as
  bulleted `- 5.`; the check reads those numbers too.
- Haiku 5.5 reviews on `7fec7cd` put Unchecked after Blocking or Suggestions (2 of 2), its place before this change.
- `python3 docs/reviews/2026-12-05-menu/hook_on_samples.py docs/reviews/2026-12-05-menu/samples/*/*-menu*-r*.md` at
  the branch's head sends back, of the 20 menu-arm replies: the three restarts (menu, one also for trailing text),
  three Haiku reviews out of order, and one Haiku audit's text after its last line (trailing); it passes the other
  thirteen.

## Not sampled

`claude -p` sessions through `run.py` (the CLI was not signed in here); any run with plumb's hooks active; a plan
(plumb-plan's Decided and Waiting on placement) and an explanation (plumb-explain); Codex and Copilot CLI.
