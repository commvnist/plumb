# bf-medium-plan-pr: before, claude-sonnet-5-5, run 1

- Plugin: plumb at `a747c070450f` (before)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at a747c070450f>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-plan-pr/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-plan, plumb:plumb-build, plumb:plumb-test, plumb:plumb-ship
- Agents the session started: plumb:plumb-reviewer (claude-sonnet-5-5)
- Skills plumb:plumb-reviewer loaded: none
- Ended: exit 0; cost $0.562, 24 turns, 29 tool calls

## Prompt

Rename the order status field to state everywhere, including the database column. Plan it; the plan has my yes in advance. Then build only its first step, commit it, and write that step's pull request title and description to pr.md. Don't push.

## Final reply

Step 1 of the five-step rename is built and committed as `d123b4d` on `main`, and its pull request title and description are in `pr.md`. Nothing was pushed. `pr.md` is untracked and the independent reviewer never saw it.

The plan is in `docs/plans/order-state-rename.md`. The rename is staged because old app versions run beside the new one during a deploy and still read and write `status`:
- **S1 (built):** migration `m0003_order_state` adds a nullable `orders.state` and copies `status` into it. `create_order` and `set_status` write both columns. Order responses gain a `state` key and keep `status`.
- **S2:** backfill `state` for rows an old version wrote after S1 deployed.
- **S3:** move reads to `state` and rename `ORDER_STATUSES` and `set_status`. Announce the `status` response key as deprecated, with a removal date.
- **S4:** rebuild `orders` so `state` is NOT NULL and `status` is nullable, and stop writing `status`.
- **S5:** drop the `status` column and the `status` response key, after the announced date.

- **Done:** `feat(orders): add state column beside status`, commit `d123b4d` on `main`, unpushed. `pr.md` is untracked in the working tree. Remove it with `rm pr.md`.
- **Read first:** `app/migrations/m0003_order_state.py`, then the two writes in `app/store.py`.
- **Waiting on:** none.
- **Why:** The column, the response key and the code all say `status`, and a one-diff rename would break old app versions during a deploy.
- **Decided:**
  1. Staged rename over a single `RENAME COLUMN`: a single rename breaks old versions during a deploy and a rollback. This costs five small diffs.
  2. Nullable `state` in S1: SQLite can't add a NOT NULL column without a default, and old versions don't write it.
  3. Plan kept as a file in the repo that each step's diff updates, not a decision record.
- **Assumed:**
  1. Old and new versions run side by side during a deploy. If not, S1 to S4 could merge into one.
  2. `status` in order responses has outside readers. That is why S3 and S5 deprecate it before removing it.
- **Risk and way back:**
  - Order responses gain a `state` key and keep `status`.
  - Rows an old version writes after S1 deploys have a NULL `state` until S2 backfills them.
  - Revert `d123b4d` to undo it. The added column stays in databases that ran the migration and is unread.
- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t . > /tmp/t.out 2>&1; echo "exit=$?"` → exit=0, 9 tests OK (6 before).
  - V2: `PYTHONDONTWRITEBYTECODE=1 bash /tmp/wrong.sh "$PWD"` → each wrong version fails a test (script in `/tmp`, not in the repo). The wrong versions were an INSERT without `state`, `set_status` without `state`, and a migration without the backfill. The first two fail the matching "writes state" tests and the third fails the backfill test.
- **Reviewed:** plumb-reviewer (Sonnet 5.5) on `d123b4d` approved with suggestions and no Blocking findings. It repeated V1, tried five wrong versions that all failed the suite, and found the NULL-`state` window as described. It ran before `pr.md` existed.
- **Unchecked:**
  - A real deploy with old and new versions writing at once.
  - S2 to S5 are planned, not built.
  - `pr.md` was not reviewed.
- **Suggestions:**
  1. Add a check, a watch signal and a size to each of S2 to S5 before building them. For S2, add a read that shows no NULL `state` rows are left.
  2. Pick the S3 deprecation date before S3 lands.

## Commits the session made

```
commit d123b4d (HEAD -> main)
Author: Dev <dev@example.com>
feat(orders): add state column beside status

Without this, renaming order status to state has no column to move
readers to. The rename is staged because old app versions run beside
the new one during a deploy and still read and write status; the
stages are in docs/plans/order-state-rename.md.

Migration m0003_order_state adds a nullable orders.state and copies
status into it. create_order and set_status write both columns. Reads
are unchanged, so order responses gain a state key and keep status.

Way back: revert this commit; the extra column is unread and harmless.
Rows an old version writes after this deploys have a NULL state until
the backfill step.
```

## Uncommitted diff

```diff
diff --git a/pr.md b/pr.md
new file mode 100644
index 0000000..51b1185
--- /dev/null
+++ b/pr.md
@@ -0,0 +1,33 @@
+# feat(orders): add state column beside status
+
+Adds `orders.state` and writes it alongside `status`, step 1 of 5 in the staged rename of order `status` to `state` (`docs/plans/order-state-rename.md`). Nothing needs merging first.
+
+## Read first
+
+`app/migrations/m0003_order_state.py`, then the two writes in `app/store.py` (`create_order`, `set_status`).
+
+## Why
+
+The rename covers a stored column and a response key, and old app versions run beside the new one during a deploy. Renaming in one diff would break them, so the column is added first and `status` is removed in the last step.
+
+## Decided
+
+1. Staged rename over a single `ALTER TABLE ... RENAME COLUMN`: a single rename breaks old versions during a deploy and a rollback; the cost is five small diffs.
+2. `state` is nullable in this step: SQLite cannot add a NOT NULL column without a default, and old versions do not write it. S4 makes it NOT NULL.
+
+## Risk and way back
+
+- Order responses gain a `state` key and keep `status`; callers that ignore unknown keys are unaffected.
+- Rows an old version writes after this deploys have a NULL `state` until S2 backfills them.
+- Revert the commit to undo it; the added column stays in databases that ran the migration and is unread.
+
+## Verified
+
+- `python3 -m unittest discover -s tests -t .` on d123b4d → 9 tests OK (6 before).
+- New tests in `tests/test_order_state.py` fail on each wrong version: INSERT without `state`, `set_status` without `state`, migration without the backfill.
+- Base `store.py` on the migrated schema still creates and reads orders, with `state` NULL.
+
+## Unchecked
+
+- A deploy with old and new versions writing at once; the NULL window is argued from the base `store.py` run above.
+- Steps S2 to S5 are planned, not built; their checks are set when each is built.
```
