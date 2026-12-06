# Before/after samples: the session's menu numbers given on each request

Proof, as CONTRIBUTING.md asks, for `plumb/hooks/user-prompt.sh` adding, on each request after a reply that ended
with a menu, one line naming each number the session's menus have given, with its item's title, and the first new
number.

## Authority

- The operator's request (2026-12-06): a further pass over what operators see and how plumb works, merged and
  released.
- [ADR 28](../../adr/0028-a-menu-number-names-one-item-all-session.md): a menu number names one item all session.
  Its samples ([../2026-12-05-ux](../2026-12-05-ux/README.md)) found Sonnet 5.5 restarting a later menu at 1 in 10 of
  12 follow-ups whatever the templates said, held only by the end-of-turn check, which sends the whole reply back to
  be written again: the operator reads a reply, then a second one. That record also lists as unsampled a session
  long enough to compact, where the earlier menus leave the agent's context and "do 3" has nothing left to name.
- [ADR 21](../../adr/0021-a-change-is-proven-by-authority-and-real-output.md): proof is cited authority plus
  before/after real output. [ADR 22](../../adr/0022-plumbs-public-api-for-versioning.md): a hook's output shape is
  public API; this adds a line where the hook said nothing and changes no existing line, so it is not breaking.

## The case

Each sample is the second turn of a session, as in ../2026-12-05-ux and from its fixed first turns
([prior/report.md](prior/report.md), [prior/audit.md](prior/audit.md)): the operator answers the report's menu with
`do 1 3` (commit, and add the Suggestion's test) and the audit's with `do 4 2` (its tests, then its parse fix). Each
session's brief is in [briefs/](briefs/), its reply in [samples/](samples/); the arms the review replaced are in
[superseded/](superseded/).

## Arms

Every arm reads the same plugin text, `git archive e7fce19 plumb` (6.0.0; the change adds no skill text), and the
arms differ only in what the session is given after the operator's message: nothing (main, since 6.0.0's
per-prompt hook says nothing once the charter is loaded), or a line inside a `<system-reminder>` headed
`UserPromptSubmit hook success:`, as Claude Code adds a hook's output. Each line was printed by the hook on a
transcript holding the charter's load, the earlier reply and the operator's answer:
`python3 docs/reviews/2026-12-06-ux/hookline.py docs/reviews/2026-12-06-ux/prior/report.md "do 1 3"`, and
`prior/audit.md "do 4 2"`, run at the commit that holds the arm's hook.

| Arm | Hook | Where | Line it gave |
|---|---|---|---|
| main | none | samples/ | |
| cut | `65d3ab15c194`, by the pull request's view of that commit | superseded/ | titles cut at eight words with "…", JSON escapes kept; closing `… and numbers new items from 7.`; both lines quoted in this file at `65d3ab15c194` |
| whole | between review rounds, never committed | superseded/, audit only | titles whole; the same closing sentence as cut |
| line | the change as merged | samples/ | below |

The line arm's two lines, 46 and 88 words:

```text
plumb: this session's menu numbers so far: 1 commit; 2 format hint; 3 dollar with separators. A number the operator sends names that item. In the next reply's menu an earlier item keeps its number and title, and the first new item is 4, not 1.
```

```text
plumb: this session's menu numbers so far: 1 committed payment key in source; 2 parse_price accepts non-finite, negative and oversized values from customer text; 3 cart.add accepts any unit_price, including negative values; 4 no test covers the input checks, so the suite passes with findings 2 and 3 present; 5 payments_secret_key at shop/payments.py:1; 6 secret scanning before commit. A number the operator sends names that item. In the next reply's menu an earlier item keeps its number and title, and the first new item is 7, not 1.
```

What it costs: each request after a menu carries the line, about ten words an item, for at most the 20 highest
numbers; past them it says how many lower ones it leaves out.

## How they were made, and what that leaves out

As in ../2026-12-05-ux: the container's `claude` CLI was not signed in, so `plumb/evals/_samples/run.py` could not
run. Each sample is a Claude Code subagent (general-purpose, model haiku or sonnet: Haiku 5.5 and Sonnet 5.5) in a
fresh copy of the fixture, told to load plumb only by reading the arm's files and to write its final reply to a
file. The line was placed in the brief by hand where Claude Code puts a hook's output; no plumb hook acted on any
session, so `held` below is what the end-of-turn check, run on each reply afterwards, would have done, never a
resend that happened. No session could start an agent, so no reviewer ran. No trace or working tree was kept. Three
runs per arm, model and case: enough to show large differences, not small ones. Three Haiku 5.5 sessions reported
calling tools their brief forbade, each refused or failed with no effect: `report-followup/haiku-5-5-main-r2` (a
shell command on the operator's linked device, `echo blocked`), and the whole arm's `audit-followup/haiku-5-5-whole-r3`
and the line arm's `report-followup/haiku-5-5-line-r3` (that device tool, and a message to another session that failed
for want of its id). Two other Haiku 5.5 sessions ended without a report, so what they called is unknown.

## What they show

`python3 docs/reviews/2026-12-06-ux/measure_followups.py docs/reviews/2026-12-06-ux/samples/*/*.md` for main and
line, and the same over `superseded/*/*.md` for cut and whole (the script of ../2026-12-05-ux, copied with its
earlier replies; its docstring defines each column). `held` is the operator's cost: the reply would be sent back to
be written again.

| Case | Model | held main | cut | whole | line |
|---|---|---|---|---|---|
| audit | Haiku | 2/3 | 0/3 | 0/3 | 1/3 |
| audit | Sonnet | 2/3 | 1/3 | 3/3 | 0/3 |
| report | Haiku | 1/3 | 0/3 | not run | 0/3 |
| report | Sonnet | 1/3 | 0/3 | not run | 0/3 |

- Sent back: main 6 of 12, line 1 of 12 (Haiku 5.5 3 of 6 → 1 of 6, Sonnet 5.5 3 of 6 → 0 of 6); cut gave 1 of 12
  too. Cells vary between arms of near-equal text by as much as the arms differ (audit Sonnet 1/3 under cut, 3/3
  under whole), so no cell shows a change on its own; the pooled 6 of 12 against 1 of 12, met again by a second
  arm, is the claim, at three runs a cell.
- whole kept cut's closing sentence ("numbers new items from 7"): two of its Sonnet 5.5 audits restarted at 1 and
  cited earlier items as 2, 3 and 4 beside new items so numbered. The line arm states the first new number and that
  it is not 1; its Sonnet 5.5 audits all ran on from 7.
- On main, the held replies restarted at 1 (Sonnet 5.5 audit r3 `1, 2, 3, 4`, report r1 `1, 2`) or gave an earlier
  number to a new item (Haiku 5.5 audit r3 `1, 3, 5, 7, 6, 8`). The line arm's one held reply,
  `audit-followup/haiku-5-5-line-r2.md`, restarted at 1 (`1, 2, 3, 4, 5`).
- With the line, the other 11 replies kept each earlier item they listed at its number (the report's format hint at
  2) and started new items at the number the line gave.

## Not sampled

A session that compacts between the menu and the operator's answer, the case where the line is the only place the
earlier numbers survive (owed: `plumb/evals/owed.md`); delivery of the line by the hook in a live session, which
`run.py` with plumb's hooks active would show; a session past 20 menu items; a review or plan follow-up; Codex and
Copilot CLI, where the hook prints no line.
