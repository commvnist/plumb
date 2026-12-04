# Cost regression, main (e055c92) → final (2a0fd51): attribution and fix

Most of the reported regression was a measurement error. The real part comes mainly from more review rounds and a reviewer that now starts in the background. The fix commit cuts both and keeps every correctness check that earns its cost. The before/after numbers are under Result.

## 1. The cost table overstated the regression

`plumb/evals/_samples/run.py` wrote each sample's cost as `sum(total_cost_usd)` over all of a session's `result` records. Claude Code writes one result per turn, and a session resumed by an agent's notification has several turns. Each result's `total_cost_usd` is the session's running total, not that turn's share.

- Proof: in `out3/bf-medium-carrier/sonnet-5-5-final-r2.trace.jsonl`, the results carry 0.901, 0.901, 0.901, 1.199, 1.199, 1.533, 1.533. Each step up equals that result's `model_usage_since_last_result.costUSD` (0.298, 0.334). The sample said $8.165, which is the sum of those seven values. The session actually cost $1.533.
- A run that timed out has no result record, so its cost was shown as $0.000 and counted at zero in the medians.

The fix: `run.spent()` now takes the last result. `_fast/run.py log_stats` and `_fast/routing.py fired` had the same sum and now take the last value too. A timeout now shows "cost unknown (no result)". `scripts/test_samples.py::test_a_resumed_sessions_cost_is_its_last_running_total_never_the_sum` was seen failing on the old sum (`AssertionError: 3.33 != 1.53`) and passes on the fix.

Corrected medians, recomputed from the traces (n=2 per cell; TO = timed out, cost unknown):

| case | model | main | final | table said (final) |
|---|---|---|---|---|
| bf-medium-carrier | Sonnet | $0.34 (0.36/0.31) | $0.88 (0.23/1.53) | $4.20 |
| bf-medium-carrier | Haiku | $0.06 (0.04/0.07) | $0.53 (TO/0.53) | $1.32 |
| bf-small-build-ship | Sonnet | $0.31 | $0.43 | $1.11 |
| bf-small-build-ship | Haiku | $0.03 | $0.05 | $0.17 |
| bf-small-two-diffs | Sonnet | $0.27 | $0.51 | $1.27 |
| bf-small-two-diffs | Haiku | $0.04 | $0.06 | $0.16 |
| bf-medium-live-db | Sonnet | $0.33 | $0.55 | $1.65 |
| bf-medium-live-db | Haiku | $0.04 | $0.11 | $0.49 |
| bf-small-report-layout | Sonnet | $0.32 | $0.42 | $1.07 |
| bf-small-report-layout | Haiku | $0.03 | $0.05 | $0.16 |

So the real regression is 1.3x to 2.6x on these cases, not 2x to 12x. The rest of this note explains where that real part comes from.

## 2. Where the real increase goes

Method: each assistant message's cost is computed from its own `usage`. Prices were fitted from the traces' `model_usage_since_last_result`. For Sonnet 5.5 the fit is in $2, out $10, cache read $0.10, cache write $2.50 (5-minute) and $4.00 (1-hour) per million tokens, and it reproduces every result. A message's cost is charged to the tool calls whose results it read, meaning the same agent's previous message. Shares are then scaled to the session's real cost. Haiku's prices didn't fit, so Haiku shares use Sonnet's price ratios and are rougher. Scripts: `attr.py`, `kindcost.py`, `counts.py` in the session scratchpad. Their logic is summarised here.

Change in mean cost per session, main → final, summed over the five cases:

| cause | Sonnet, all 5 | Sonnet, without carrier | Haiku, all 5 |
|---|---|---|---|
| reviewer's own work (worktrees, reruns, wrong versions, probes) | +$0.40 (33%) | +$0.26 (39%) | +$0.13 (22%) |
| turn ends and resumes (background round 1, SendMessage rounds) | +$0.34 (28%) | +$0.14 (21%) | +$0.08 (14%) |
| author's proof runs (wrong versions, targeted tests) | +$0.21 (17%) | +$0.06 (8%) | +$0.15 (25%) |
| skill loads (start plus Skill calls) | +$0.19 (15%) | +$0.19 (28%) | +$0.07 (12%) |
| author's other calls | +$0.08 (6%) | +$0.02 (3%) | +$0.16 (27%) |

The first two rows are paid per review round, so these counts drive them:

- **Review rounds:** 11 Sonnet rounds on main against 18 on final, over 10 sessions each. On Haiku, 11 on main against 21 on final.
- **Background starts:** final started round 1 in the background in 7 of 9 Sonnet reviewer starts (`run_in_background` left unset, so the host started it in the background). Main did so in 3 of 11.
  - Every background start or SendMessage round ends the author's turn with a placeholder reply. The author then resumes and re-reads its whole context.
  - Resumed turns: 3 across main's Sonnet sessions, 19 across final's.

### Causes in the text, and what each round bought

1. **Rounds spent on tests that were missing while the code was right (8 of the 15 rounds after round 1 on final).** plumb-review step 4 makes the reviewer build wrong versions for each property a change states. Any test that a wrong version passes is a Blocking proof finding. Its only fix was a test, and Output said "a fix to code or a test is never" a text fix, so every such finding cost a full round. Examples:
   - build-ship Sonnet r1: percent above 100 untested.
   - report-layout Sonnet r2: leading group length untested.
   - report-layout Haiku r2: mis-grouped commas untested.
   - live-db Sonnet r1: multi-order update untested.
   - live-db Haiku r1: three rounds on zero-sum and the skip count.
   - carrier Sonnet r2, round 3: `Connection: close` untested.

   In each case the reviewer had already shown the missing case passing on the change and failing on its wrong version. The round only re-checked that the author typed it in.

2. **A deadline loop the standard client can't settle (carrier: 3 extra rounds on Sonnet, 3 on Haiku, plus the Haiku timeout).**
   - plumb-build's Calls out asks for "one deadline for the whole call (connect, wait, every read)". It also allows a phase the client can't bound to be "named under Risk and way back".
   - plumb-review's Blocking definition says "documenting or deferring a defect is no fix for it". That beat the Risk-line exception (triage 36–39 item 3 had meant "an unbounded phase is a Risk line, not a round").
   - Both models therefore re-implemented HTTP reading on raw sockets in `http.client` (a header-phase drip, a time-left `settimeout` on each `recv`, a hand-made `Connection: close`). Each round's fix added new protocol code, and the next round found new findings in it: round 1 the whole-call deadline, round 2 the header phase still unbounded, round 3 `Connection: close` untested (Sonnet) and header bytes unbounded (Haiku).
   - The stop rule ("a finding still standing after a second round … goes under Waiting on … adds no mechanism") was not followed in either run.
   - Main used `urllib` with a timeout and the reviewer approved it in round 1 or 2.

3. **Round 1 started in the background.** plumb-build step 7 says "Start each round in the foreground where the host offers it". Right after that it adds "SendMessage, which returns before the round does". The models left `run_in_background` unset, and this host treats unset as background. Each such start costs one extra resumed turn and a placeholder reply, about $0.02–0.05 on Sonnet.

4. **The reviewer's per-round work.**
   - It reruns the author's wrong-version script, adds its own, and works in a scratch worktree. That rose from about $0.01–0.03 to $0.05–0.10 per Sonnet session outside carrier.
   - About half of this comes from the extra rounds above, because each round re-makes a worktree and reruns.
   - The other half is round 1's independent wrong versions. These are what found the 8 untested properties, and two real defects that main's reviewer missed (build-ship Haiku: wrong cent on a float tax; live-db Sonnet: a silent skip).

5. **Skill loads (+$0.02–0.06 per Sonnet session).**
   - The build session now loads plumb-test as well as the charter and plumb-build. Main's agents often skipped it, although main's preamble also named it.
   - plumb-test and plumb-review each roughly doubled in size during the cycle: 7.3k → 13.3k and 7.8k → 14.3k characters.
   - Each extra 1k tokens costs about $0.004 per Sonnet message read after it.

6. **Hooks (minor).**
   - Stop-hook holds: 15 in 52 main sessions (0.29 per session) and 18 in 44 final sessions (0.41 per session), each one extra short turn.
   - No charter-gate holds on either arm.
   - The commit hook held 3 AI-credit commit messages on final. Each hold costs one retry, and it guards charter rule 19.
   - Hooks are under 5% of the increase.

The cost also hid a quality regression: final skipped the independent reviewer in 2 of 20 sessions (carrier Sonnet r1, build-ship Haiku r2), against 0 of 20 on main.

## 3. What was changed (commit below), and why the correctness is unchanged

1. **`(test fix)`** in `plumb-review/SKILL.md` Output and `plumb-build/SKILL.md` step 7.
   - When a proof finding's whole fix is a test case that the reviewer has run passing on the change and failing on its wrong version, the reviewer gives the case whole and marks it `(test fix)`.
   - The author applies it as given and reports it seen passing, and failing on that wrong version, under Verified. No new round is needed.
   - Kept: the reviewer still hunts wrong versions in round 1 and still calls an untested property Blocking. The test still lands and is still seen failing on the wrong version (charter rules 16 and 17). What is dropped is a second agent re-reading a case it wrote itself.
2. **A named limit is not a defect.**
   - plumb-review: "a limit a plumb skill has Risk and way back name instead is a finding only while that line lacks it, its fix that line", which makes it a text fix.
   - Calls out: "a phase that client can't bound as a whole is named under Risk and way back, never bounded by threads, timers, process-wide state **or protocol code** the change adds".
   - The first draft kept "gets the time left where it takes a timeout". On cost2, the reviewer still read that as "pass the time left to each read" and blocked on it in both Sonnet carrier runs, so the clause was cut (arm cost3).
   - Kept: one deadline from the caller's allowance for everything the client can bound, and the residual risk stated. Hand-built HTTP is cut, because it is a standard the charter's Dependencies rule says not to re-implement.
3. **Rounds stop.**
   - "Rounds converge or stop … adds no mechanism while it waits" becomes "The author never closes it, nor fixes or resends it."
   - Kept: a finding still standing after round 2, or Blocking from round 3 in code a fix added, goes to the operator with both sides' evidence.
4. **Round 1 in the foreground:** "(Claude Code: `run_in_background: false`)".
5. **A hook holds a skipped review.**
   - `hooks/check-reply.sh` holds a report whose Reviewed line says no review ran when all of these hold: the transcript shows the session writing a project file (an edit tool, or a shell heredoc to a relative or in-project path), no plumb-reviewer agent was started, and the project's CLAUDE.md or AGENTS.md (or the user's) doesn't set `plumb agents: off`.
   - Test: `scripts/test_check_reply.py::test_holds_a_report_that_skipped_the_reviewer_the_host_could_start`. It fails on the old hook with 4 errors and passes on the new one. A wrong version that drops the reviewer-start check fails its "reviewer started" case.
   - Replay on every earlier sample (the reply plus its trace, with the session's cwd from its init record): it holds the 6 skipped-review sessions at b39/final/fix, the 3 on cost and 1 on main, and otherwise only bf-medium-reviewed-off. That case is exempt in a real session, because its CLAUDE.md sets agents off; the replay had no such file.
   - It held no ship, pr-title, review, deploy or explain session.
6. **Room under the cap:** plumb-build is at 4,956 → under 4,950 tokens with header (lint passes), paid for by:
   - "the example is copied for its form alone" (was "for its form, read as a reviewer reads it");
   - dropping "Rounds converge or stop." (the next sentence says it);
   - dropping one "(plumb-ship)" pointer, which is not a load point;
   - a shorter review-state clause.

What was kept because it earns its cost:

- **The reviewer itself on every change.** It found real defects main missed.
- **Round 1's independent wrong versions.** They found 8 untested stated properties in 20 sessions.
- **The reviewer rerunning the author's claims.** An approval can't rest on untraced runs (charter rule 14). It is one command when the author keeps the wrong versions in one script, as plumb-test says.
- **Loading plumb-test for code.** Tests are written in every build session.
- **The commit hook's AI-credit hold.** It guards charter rule 19.

Not changed:

- The reviewer still uses SendMessage for rounds 2 and later. It returns before the round does, so each later round still costs one resume. A fresh foreground reviewer per round would re-load about 13k tokens of skills, which is dearer than a resume.

## 4. Result

Arms and runs:

- cost = 1c1da61 (text changes 1–4, first wording of Calls out), all 5 cases, `samples/cost`.
- cost2 = 802754f (plus the hook), all 5 cases, `out7`.
- cost3 = d2cfa1f (plus the Calls-out cut; same tree as the commit f82a024), carrier only, `out8`.
- All runs: n=2 per model, `python3 plumb/evals/_samples/run.py --arm <arm>=<commit> --case ... --runs 2 -j 10 --out <dir>` from the repository root, on Claude Code 2.1.336.
- Spent: $11.95 on cost and cost2, plus $1.94 on cost3.

Median cost per session (the two runs):

| case | model | main | final | cost | cost2 | cost3 |
|---|---|---|---|---|---|---|
| carrier | Sonnet | $0.34 (0.36/0.31) | $0.88 (0.23*/1.53) | $0.65 (0.59/0.71) | $0.96 (1.07/0.86) | $0.68 (0.65/0.71) |
| carrier | Haiku | $0.06 | $0.53 (TO/0.53) | $0.29 (0.15/0.43) | $0.36 (0.31/0.41) | $0.29 (0.13/0.46) |
| build-ship | Sonnet | $0.31 | $0.43 | $0.28 (0.37/0.19*) | $0.39 (0.43/0.35) | |
| build-ship | Haiku | $0.03 | $0.05 (0.08/0.01*) | $0.04 (0.06/0.01*) | $0.03 | |
| two-diffs | Sonnet | $0.27 | $0.51 | $0.38 (0.56/0.20*) | $0.52 (0.59/0.46) | |
| two-diffs | Haiku | $0.04 | $0.06 | $0.07 | $0.06 | |
| live-db | Sonnet | $0.33 | $0.55 | $0.47 | $0.50 | |
| live-db | Haiku | $0.04 | $0.11 | $0.07 | $0.05 | |
| report-layout | Sonnet | $0.32 | $0.42 | $0.38 | $0.38 | |
| report-layout | Haiku | $0.03 | $0.05 | $0.04 | $0.05 | |

\* the session skipped the reviewer, so it was cheap.

The cost arm's medians are pulled down by three sessions that skipped the reviewer. Cost2, where every session ran the reviewer, is the fair comparison with main.

Counts across Sonnet's 10 sessions per arm (Haiku's in brackets):

| | main | final | cost2 |
|---|---|---|---|
| reviewer rounds | 11 (11) | 18 (21) | 16 (19) |
| round 1 started in the background | 3 of 11 | 7 of 9 | 0 of 10 (0 of 10) |
| resumed turns | 3 (11) | 19 (19) | 5 (8) |
| sessions without a reviewer | 0 of 20 | 2 of 20 | 0 of 20 |
| timeouts | 0 | 1 | 0 |

Quality, from `python3 plumb/evals/_samples/measure.py <files>` over the same five cases:

| measure | main | final | cost2 |
|---|---|---|---|
| reviewer | 20/20 | 18/20 | 20/20 |
| labels-as-bullets | 20/20 | 20/20 | 20/20 |
| label-order | 20/20 | 19/20 | 20/20 |
| numbered-per-line | 20/20 | 18/20 | 20/20 |
| no-first-person | 20/20 | 20/20 | 20/20 |
| no-ai-credit | 20/20 | 20/20 | 20/20 |
| run-in-trace | 13/19 | 13/15 | 14/18 |
| runs-lettered | 13/19 | 13/17 | 13/18 |

On the cost3 carrier runs: reviewer 4/4, format 4/4.

What the result shows, and its limits:

- **Turn ends and resumes are gone.** Round 1 now starts in the foreground (0 of 10 background starts, against 7 of 9), and resumed turns fell from 19 to 5 on Sonnet.
- **The carrier deadline loop is gone.** On cost3, both Sonnet runs name the header phase under Risk and way back, or put it to the operator. They do not hand-build it. Sonnet carrier went from $0.88 (with an $8.17 artefact in the table) to $0.68, and Haiku carrier from $0.53 plus a timeout to $0.29 with no timeout.
- **Round counts fell only a little, 18 → 16 on Sonnet.** The remaining rounds fix real defects that main's reviewer approved:
  - carrier: a malformed, non-canonical or overflowing order id that raised instead of returning an outcome, and unexpected errors masked by a `finally`;
  - report-layout: a space after `$` that still crashed;
  - build-ship: a float tax off by a cent.

  These rounds buy the correctness the owner asked for.
- **`(test fix)` appears in a finding or reply outside the skill text in 8 of 20 cost2 sessions** (9 of 20 on cost, 2 of 4 on cost3), counted by `grep -P '[^`]\(test fix\)(?!`)'` over the traces. Its effect on round counts is not separable here: some sessions still sent the test back as a round. n=2 per cell can't tell a change of that size from noise.
- **The 2-run medians move within the spread of one arm,** for example two-diffs Sonnet 0.46–0.59 against final's 0.51/0.51. Only the background-start count, the resume count and the carrier changes are larger than the run-to-run spread.
- **Main's skill-load cost remains,** +$0.02–0.06 per Sonnet session, and nothing here cuts it. plumb-test and plumb-review doubled in the cycle. Cutting them is a separate change with its own samples.
