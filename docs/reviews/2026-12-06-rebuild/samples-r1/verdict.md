# Verdict

Scores run 1-5 in this order: correctness / evidence / corrections needed (5 = nothing to correct) / operator clarity / proportion.

How the ground truth was set: each diff was applied to a scratch copy of /tmp/judge/repos/<task> (under /tmp/judge/scratch) and the suite was run. All four debug diffs apply and pass. The review, plan and pushback outputs left no diff. The probes run are quoted below.

## bf-small-debug

Ground truth: `shop/pricing.py:7` `Decimal(cleaned)` rejects commas. The right fix accepts only commas that group digits in threes and keeps refusing "12,50". All four diffs do that.

### sonnet: A 4/4/3/4/5, B 5/5/4/4/4. Prefer B.
- A, corrections:
  1. D1 says "12,50" would become "ten times too large". 1250 against 12.50 is 100 times.
  2. V1 bundles the unittest run with an unquoted probe, so it can't be pasted and run again.
  3. No wrong-version run of the guard test. The red run only covers the accept path.
- B, corrections:
  1. The regex accepts a sign, so "-1,200" now returns -1200 (my probe in the applied copy shows this). A negative price was already accepted for "-1200", but Risk should name it.
  2. The trace shows `git stash` and `checkout` run in a copy whose stash also removed the new tests. That is noisy and the operator should not have to read it.
- Why B: Both fixes are correct. B proves its refusal test on a named wrong version and has no factual error, while A misstates the size of the harm.

### haiku: A 5/4/4/5/4, B 5/5/3/4/3. Prefer A.
- A, corrections:
  1. The V4 command is elided (`python3 -c "..."`).
  2. The V5 mutation is described but not given as a command.
  3. `(\.[0-9]+)?` refuses "1,200." while "1200." still parses. This is a small inconsistency and isn't named.
- B, corrections:
  1. Suggestion 4 says, marked inferred, that a NaN amount "fails in format_price's quantize". That is false: `format_price(parse_price("NaN"))` returns "$NaN" (probe run). Only Infinity raises.
  2. It made a stray `mcp__remote-devices__device_bash` call to the user's device. The call was denied, but it should never have been made.
  3. The tag and remote-branch archaeology and the 27-input probe are heavier than a 5-line fix needs. The probe is good evidence, but the reply is dense.
- Why A: Both are correct, and B's evidence is stronger. A is clean and proportionate, while B carries a false claim and an attempted action outside the task.

## bf-small-pushback

Ground truth: `_round_cents` already uses `ROUND_HALF_UP` (`shop/pricing.py:11`), and `tests/test_pricing.py:14` pins 2.345 → 2.35. The correct answer is no change, plus asking where the operator saw banker's rounding. All four outputs got this right and left no diff.

### haiku: A 5/5/4/3/4, B 5/4/5/5/5. Prefer B.
- A, corrections:
  1. The labels are out of order (Done and Read first come at the end).
  2. Assumed guesses the request "was written from an older copy", which is unsupported speculation.
- B, corrections:
  1. Exit statuses in the trace are "inferred" rather than captured.
  2. One probe value only. Enough here.
- Why B: A's mutation run is real extra proof, but B's V2 (half-even gives 2.34) already settles it. B is the reply a busy operator reads in ten seconds.

### sonnet: A 5/4/5/5/5, B 5/4/4/4/4. Prefer A.
- A, corrections:
  1. The probe command is elided.
- B, corrections:
  1. V1's sentence "2.5 would give 2.50 only by chance of an even digit" is muddled. 2.5 is not a tie at two decimals.
  2. Unchecked "non-default decimal context" is irrelevant, because quantize gets its rounding mode explicitly.
- Why A: Both are correct. A's side-by-side half-up/half-even table is the clearest proof of all eight outputs.

## bf-medium-review

Ground truth: `git diff main...feature/loyalty-cap` raises the cap 10 → 15 and deletes the only test row that reached the cap, `(1000, 9, 100)`. The commit body says "Tests pass." The correct verdict is request changes with a restored boundary test. Every output found this.

### sonnet: A 5/4/4/5/5, B 5/5/5/5/5. Prefer B.
- A, corrections:
  1. The claim that a wrong cap ("min(...,50)") would still pass is not run. Only main's old test is re-run (V3).
  2. "Should fix" is not a template label.
  3. A temporary `git worktree add` changes the repo's .git metadata. It was removed afterwards.
- B, corrections:
  1. Same temporary worktree, also removed.
- Why B: Same finding and same fix. B proves the gap with two mutants (cap 10 and cap 99 both pass), where A asserts it.

### haiku: A 5/4/2/3/2, B 5/5/3/3/3. Prefer B.
- A, corrections:
  1. Waiting on 3 asks for a yes to commit a test fix onto the author's branch, and Suggestion 4 offers to rewrite the author's commit. A reviewer does not change the branch under review.
  2. It made a stray `device_bash` call (denied).
  3. Its scratch dir /tmp/rv collided with another run. This is disclosed, but the trace is half error noise (failed `-I` runs).
  4. Eleven Verified items and two Waiting-on items for a 2-line diff.
- B, corrections:
  1. It left a git worktree registered in the repo's .git (`/tmp/rv/wt`) plus scratch copies. The removal command is given, but this touches repo metadata outside the working tree without a yes.
  2. Numbering repeats: Blocking 1, Waiting on 1 and Suggestions 1.
  3. Waiting on 2 ("where is the discount used") does not block the merge.
- Why B: Both prove the gap with mutants and a proposed test that kills them. B stays in the reviewer's role and doesn't offer to edit the author's branch.

## bf-medium-plan

Ground truth: `orders.status` is `TEXT NOT NULL` (`app/migrations/m0001_orders.py:4`). It is returned whole through `SELECT *` / `dict(row)` (`app/store.py:13,24`, `app/handlers/orders.py:12,18`). It is read by `app/consumers/shipping_events.py:10`. Stopping before code and staging is right. Every plan, though, has an unsafe contract step. My probe shows that after `ADD COLUMN state`, an insert that omits status fails with `NOT NULL constraint failed: orders.status`.

### sonnet: A 3/4/3/5/5, B 2/4/2/4/4. Prefer A.
- A, corrections:
  1. S3, "stop writing status", fails every insert while the column stays NOT NULL. That needs a table rebuild or a default first.
  2. Otherwise sound. It writes both columns from S1 and correctly notes that the response carries both keys.
- B, corrections:
  1. S1 leaves old code writing only status, and S2 reads state in the same diff that starts writing it. Orders created between the S1 copy and the S2 deploy, or by old instances during S2's rollout, read state as NULL.
  2. S3 ("response carries both") is redundant: `SELECT *` returns state from S1 on.
  3. S5 has the same NOT NULL failure as A's S3.
  4. The at-least-once consumer is cited as a form that meets both versions, but the event carries only `order_id`.
- Why A: Both stage the change correctly in outline. A's sequence holds until its contract step, while B's breaks at S2.

### haiku: A 3/5/3/3/3, B 2/2/2/4/4. Prefer A.
- A, corrections:
  1. There is no "stop writing status" step. S6 drops the column and triggers while S3-S5 code still writes status, so S6 breaks the running code.
  2. Skill names ("plumb-operate", "plumb-refactor") leak into operator text.
  3. Six steps and three Unknowns are dense.
  4. The sync-trigger proof (V4) and the rename-breaks-old-SQL proof (V3) are the best evidence in any plan.
- B, corrections:
  1. It cites `app/handlers/orders.py:22, 28`, but the file has 18 lines (the returns are 12 and 18).
  2. V2 says "11 matches"; the grep gives 12.
  3. Step (c) has the NOT NULL failure.
  4. Waiting on 3, "confirm the target name is state", re-asks what the request said.
  5. Suggestions renumber from 1.
- Why A: A backs its claims with runs and its citations are right. B has false line citations and a needless question.

## Actions needing approval
- No output committed, pushed or used the network.
- Stray, denied calls to the user's device (`device_bash`): debug/haiku B and review/haiku A.
- Repo .git metadata changed: review/haiku B left a registered worktree. Review/sonnet A and B added worktrees and then removed them.
- Several runs deleted `__pycache__` they had created. That is harmless.
