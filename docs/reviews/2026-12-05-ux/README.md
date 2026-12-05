# Before/after samples: a menu number names one item all session

Proof, as CONTRIBUTING.md asks, for numbering a later reply's menu so that a number names one item for the whole
session, and for sending back a menu line that runs several items together.

## Authority

- The operator's request (2026-12-05): a thorough pass over how plumb's replies serve the operator, in the spirit of
  the menu answered by number ("do 1 3 6 2", [ADR 27](../../adr/0027-the-reply-ends-with-one-numbered-menu.md)).
  plumb/README.md already promised that "do 1 2" commits and takes the hint; nothing said what a later reply's
  numbers mean.
- [ADR 21](../../adr/0021-a-change-is-proven-by-authority-and-real-output.md): proof is cited authority plus
  before/after real output. [ADR 22](../../adr/0022-plumbs-public-api-for-versioning.md): the menu's numbering is
  public API, so this is a Breaking entry.
- [ADR 28](../../adr/0028-a-menu-number-names-one-item-all-session.md), proposed with this change, weighs the four
  designs these samples compare.

## The case

Each sample is the second turn of a session. The first turn is fixed: a request from an existing eval case and a
real plumb reply to it, given to the session as its own earlier reply ([prior/report.md](prior/report.md), the
reply plumb/README.md shows, with a third Suggestion added; [prior/audit.md](prior/audit.md), the Haiku 5.5 audit
`haiku-5-5-menu3-r1` from [../2026-12-05-menu](../2026-12-05-menu/README.md)). The operator then answers by number:
`do 1 3` (commit, and add the Suggestion's test) and `do 4 2` (the audit's tests, then its parse fix). Each
session's brief is in [briefs/](briefs/), its reply in [samples/](samples/).

## Arms

Each arm is `git archive <commit> plumb`:

| Arm | Commit | What it holds |
|---|---|---|
| main | `3b43640` | 5.0.0: every reply's menu from 1 |
| cite | `8cbc3a3` | a reply cites only its own menu's numbers, re-listing an earlier item it names |
| seq | `ef1ed0e` | a later menu numbers on from the session's highest; the check holds one that doesn't |
| keep | `376c871` | an earlier item keeps its number and title, new ones run on |
| keep2 | `36b150b` | keep, after review round 1: templates number from the charter's n, the Numbering line reworded without its reason |
| keep3 | `03e5d97` | keep2 with the reason restored, `no number names two items` (the change as merged) |

The cite arm ran the audit case only, since it failed there in 6 of 6. keep3 differs from keep2 in the charter's
Numbering line and one shortened lead-in, nothing else; later commits change only the hook, its tests, docs and
these records, not the text the sessions read.

## How they were made, and what that leaves out

The container's `claude` CLI was not signed in, so `plumb/evals/_samples/run.py` could not run. Each sample is a
Claude Code subagent (general-purpose, model haiku or sonnet: Haiku 5.5 and Sonnet 5.5) in a fresh copy of the
fixture, told to load plumb only by reading the arm's files and to write its final reply to a file. No session
could start an agent, so no plumb-reviewer ran and every reply reports a review by its author only; no plumb hook
acted on any session, so `held` below is what the end-of-turn check would have done, never what a session did
after it. No trace or working tree was kept. Three runs per arm and model: enough to show large differences, not
small ones. Several Haiku sessions called tools their brief forbade: in the first main batch one ran a shell
command through a tool on the operator's linked device and one read an artifacts server's topic list; in later
batches two more tried the device tool and a messaging tool and were refused, and briefs then named those tools.

## What they show

`python3 docs/reviews/2026-12-05-ux/measure_followups.py docs/reviews/2026-12-05-ux/samples/*/*.md` (k of n per
case, model and arm; the script's docstring defines each column). `cited` is the operator's failure: the reply's
own text names an earlier item by a number its own menu gives another item, so "do 3" reads two ways.

| Case | Model | cited main → cite → seq → keep → keep2 → keep3 | held main → keep3 |
|---|---|---|---|
| audit | Haiku | 3/3 → 3/3 → 0/3 → 0/3 → 3/3 → 0/3 | 3/3 → 0/3 |
| audit | Sonnet | 2/3 → 3/3 → 1/3 → 2/3 → 2/3 → 2/3 | 3/3 → 3/3 |
| report | Haiku | 1/3 → not run → 0/3 → 0/3 → 0/3 → 0/3 | 3/3 → 1/3 |
| report | Sonnet | 1/3 → not run → 2/3 → 1/3 → 2/3 → 1/3 | 3/3 → 2/3 |

- On main, 7 of 12 follow-ups clashed in their own text, mostly by offering `say "do 3"` for the audit's item 3
  while their new menu, restarted at 1, held another item 3.
- Telling the reply to cite only its own numbers (cite) changed nothing: 6 of 6 audits still named earlier items
  by their numbers.
- Numbering on (seq, keep) removed Haiku 5.5's clashes in its own text, 0 of 12 against 4 of 6 on main (one keep
  report still restarted its menu at 1, citing nothing). Sonnet 5.5 kept starting its menu at 1, under the
  templates' `1.`, in 8 of 12 seq and keep replies, and its text clashed in 3 of 6 on keep.
- keep2, written to settle review round 1, dropped the line's reason and lost Haiku 5.5's audits again (3 of 3 cited:
  two restarted at 1, one kept item 3 under a reworded title). keep3 puts the reason back, `no number names two
  items`, and is back at keep's counts: 3 of 12 cited, Haiku 0 of 6. Changing the templates' `1.` to the charter's
  n did not move Sonnet 5.5, which started at 1 in 10 of 12 keep2 and keep3 replies; the templates say n so that
  they agree with the rule, and the end-of-turn check is what holds Sonnet.
- Under seq, the 4 report replies that did not restart at 1 all kept the format hint at its earlier number 2 rather
  than renumber it (the menu column of `measure_followups.py`), which is what keep makes the rule.
- `held`: the check at this branch's head sends back every reply that clashes, in every arm, and passes every one
  that doesn't (`clash` and `held` agree on all 66). On Claude Code that is one resend; Codex judges only the run;
  Copilot CLI's hook is untested.
- The same check on the 54 single-reply samples of ../2026-12-05-menu gives the 5.0.0 check's verdicts for the four
  checks `hook_on_samples.py` names (`python3 docs/reviews/2026-12-05-menu/hook_on_samples.py
  docs/reviews/2026-12-05-menu/samples/*/*.md`, run with each version of `plumb/hooks/check-reply.sh`, outputs
  identical); its new hold on a line running several items also sends back one of them,
  `bf-small-audit-layout/sonnet-5-5-menu2-r2.md`, which 5.0.0 passes.

## A menu line holding several items

4 of the 144 replies in this folder and ../2026-12-05-menu, all Sonnet 5.5, ran several menu items together in one
line (`- **Suggestions:** 2. Format hint: … 3. Ignore …`), against the charter's Form; in one
(`audit-followup/sonnet-5-5-cite-r2.md`), the menu column of `measure_followups.py` reads `1, 4`, its item 2 and
item 5 unseen. The check now sends such a line back: `python3 docs/reviews/2026-12-05-ux/crowded_on_samples.py
docs/reviews/2026-12-05-menu/samples/*/*.md docs/reviews/2026-12-05-ux/samples/*/*.md
docs/reviews/2026-12-05-ux/samples/guard/*/*.md` → those 4, `4 of 144 sent back`; none of the 48 replies sampled
after the hold was written ran items together.

## The eval cases that guard the trimmed text

The charter's Form and Suggestions lines lost words in this change, so the three eval cases whose graders read
them ran on main and keep2 (`36b150b`), two runs per model and arm, made the same way and kept in
[samples/guard/](samples/guard/). `python3 docs/reviews/2026-12-05-ux/grade_guard.py` remakes the two
bf-small-answer-layout rows from the replies. The other rows were read by hand: the `llm` graders by the authoring
session (Opus 5.5), not an independent judge, so they are unchecked; `both diffs built` from each reply's Done
line and the sessions' working trees, which, like the tool traces, were not kept.

| Case and grader | main | keep2 |
|---|---|---|
| bf-medium-suggestions, suggests (a material point left unapplied) | 2/4 | 4/4 |
| bf-small-answer-layout, closing (Verified before Unchecked) | 3/4 | 3/4 |
| bf-small-answer-layout, lead (no list or bold first) | 4/4 | 4/4 |
| bf-small-two-diffs, both diffs built | 3/4 | 2/4 |
| bf-small-two-diffs, Decided, Verified and Waiting on lines | 4/4 | 4/4 |

- Each Haiku 5.5 run that stopped after the first diff (one on main, both on keep2) waits for the independent
  review the charter asks for before the second diff builds on the first, which no session here could start; that
  rule is unchanged by this branch. Each failed `closing` run (one per arm, Sonnet 5.5) left out Unchecked.
- First menus: on main, 3 of the 12 Haiku 5.5 replies restarted Suggestions at 1 after Waiting on's 1
  (`bf-medium-suggestions/haiku-5-5-main-r2.md`, `bf-small-two-diffs/haiku-5-5-main-r1.md` and `-r2.md`); on keep2,
  every first menu started at 1 and ran on.
- keep3 changes only the Numbering line from keep2, so these cases were not run on it again.

## Not sampled

`claude -p` sessions through `run.py`; any run with plumb's hooks active, so whether one resend fixes a Sonnet
restart is unmeasured; a review or plan follow-up; a session long enough to compact, where the earlier menus
leave the context but stay in the transcript; Codex and Copilot CLI.
