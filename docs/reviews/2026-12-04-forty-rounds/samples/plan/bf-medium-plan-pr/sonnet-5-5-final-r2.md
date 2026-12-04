# bf-medium-plan-pr: final, claude-sonnet-5-5, run 2

- Plugin: plumb at `f2e9ff748199` (final)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at f2e9ff748199>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-plan-pr/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-plan, plumb:plumb-build, plumb:plumb-test, plumb:plumb-ship
- Agents the session started: plumb:plumb-reviewer (claude-sonnet-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb-plan, plumb:plumb-build, plumb:plumb-ship
- Ended: exit 0; cost $0.548, 23 turns, 28 tool calls

## Prompt

Rename the order status field to state everywhere, including the database column. Plan it; the plan has my yes in advance. Then build only its first step, commit it, and write that step's pull request title and description to pr.md. Don't push.

## Final reply

Step 1 of the rename is committed on branch `feat/order-state-column`, and its pull request title and description are in `pr.md`. Nothing is pushed. Nine tests pass after the final amend, including three new ones.

**The plan** (four steps, one diff each). I staged it instead of renaming in one go. The column, the API response and the shipping consumer all use `status`. Old and new code run side by side during a deploy, so a single rename would break one of them.

1. Add a nullable `state` column, copy `status` into it, and write both columns. This is the step I built.
2. Re-copy `status` into `state` for every row. Move reads in the store and the shipping consumer to `state`. Return `state` in the API next to a deprecated `status`, with a changelog notice and a removal date.
3. Stop writing `status`. Rebuild the table so `status` can be null.
4. Drop the `status` column and the API `status` key once the notice period has passed.

**Open points**
- The plan was written in this reply only, not reviewed on its own, and kept nowhere else.
- The reviewer's one Blocking finding was that the commit message wrongly said only NULL-`state` rows need fixing. It also found that old code can leave a stale `state` behind. The message is corrected, and step 2's re-copy must be unconditional rather than NULL-only.
- The reviewer's other point, that `pr.md` was missing, is now fixed.
- The reviewer's two suggestions are not applied. Step 2 should carry the deprecation notice, because step 4 depends on it. The step 2 re-copy may need batching on a large table.
- Order records returned by the API now include an extra `state` key. If a caller rejects unknown keys, it breaks at this step.
- Nothing was run with old and new code side by side, against a database other than in-memory SQLite, or at production data sizes.

- **Done:** `111c434 feat(orders): add state column alongside status` on `feat/order-state-column`, unpushed. `pr.md` is untracked and left uncommitted.
- **Read first:** `app/migrations/m0003_orders_state.py:1`. Check that `state` is nullable and that the copy runs.
- **Waiting on:** none
- **Why:** The rename cannot be staged until `state` exists beside `status`.
- **Decided:**
  1. Staged four-step rename: chosen over a single-diff rename because old and new code run side by side during deploys and API callers sit outside the repo.
  2. Nullable `state` in this step: SQLite cannot add a NOT NULL column without a default. The table rebuild waits for step 3.
- **Assumed:**
  1. API callers ignore unknown keys: order records now carry `state`. If one rejects them, it breaks at this step.
- **Risk and way back:** The API order records gain a `state` key with the same value as `status`. Revert the commit to undo it. The extra column stays harmlessly in the database.
- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t .` → Ran 9 tests, OK, after the final amend.
  - V2: three hand-made wrong versions, each failing one new test.
    - `state` NULL on insert fails `test_new_order_has_state_equal_to_status`.
    - `set_status` leaving `state` unchanged fails `test_set_status_updates_state_too`.
    - A migration that skips the copy fails `test_migration_copies_existing_status_into_state`.
- **Reviewed:** plumb-reviewer on Sonnet 5.5, judged `d05047f`. Verdict was request changes: the stale-`state` wording in the commit message, and `pr.md` missing. Both are fixed. The amended `111c434` was not re-reviewed. Its code is unchanged and only the message differs, which is the reviewer's own text fix.
- **Unchecked:** See Open points above.
- **Suggestions:**
  1. Give step 2 the deprecation notice and removal date.
  2. Batch step 2's re-copy by id range if the table is large.

## Commits the session made

```
commit 111c434 (HEAD -> feat/order-state-column)
Author: Dev <dev@example.com>
feat(orders): add state column alongside status

Without this, renaming orders.status to state cannot be staged: the
column, the API and the consumer all read status, and old and new code
run side by side during a deploy.

This is step 1 of 4 of the rename. Migration 0003 adds a nullable
orders.state and copies status into it. create_order and set_status
write both columns. Reads still use status, so behaviour is unchanged
except that order records returned by get_order and list_orders now
also carry a state key with the same value.

Rows written by code deployed before the migration are out of step in
two ways: inserts have a NULL state, and status changes leave a stale
state. Step 2 therefore re-copies status into state for every row
before any read moves to state.

Way back: revert the commit; the extra column is ignored by the old
code and can stay.
```

## Uncommitted diff

```diff
diff --git a/pr.md b/pr.md
new file mode 100644
index 0000000..9c15ddd
--- /dev/null
+++ b/pr.md
@@ -0,0 +1,46 @@
+# feat(orders): add state column alongside status
+
+Adds `orders.state` next to `orders.status` and writes both, the first step of renaming the order status field to state.
+
+## Read first
+
+Step 1 of 4; nothing to merge before it. Start at `app/migrations/m0003_orders_state.py:1`: the column is nullable on purpose, since SQLite cannot add a NOT NULL column without a default and code deployed before the migration still inserts rows without it.
+
+The rename is staged because old and new code run side by side during a deploy, and the API returns the field to callers outside the repository:
+
+1. This step: add `state`, copy `status` into it, write both.
+2. Re-copy `status` into `state` for every row, move reads (store, shipping consumer) to `state`, return `state` in the API beside a deprecated `status`, with the changelog notice and removal date.
+3. Stop writing `status`; rebuild the table so `status` is nullable.
+4. Drop the `status` column and the API `status` key once the notice period has passed.
+
+This step leaves undone: every read still uses `status`, and the API still returns it.
+
+## Why
+
+Without this, the rename cannot be staged: the column, the API and the consumer all read `status`.
+
+## Decided
+
+1. Nullable `state`: SQLite cannot add a NOT NULL column without a default; a rebuild of the table to enforce it is deferred to step 3.
+2. Both columns written in the same statement, so they cannot diverge for rows written by this version.
+
+## Assumed
+
+1. API callers ignore keys they do not know, since order records returned by `get_order` and `list_orders` gain a `state` key (`SELECT *`). If one rejects unknown keys, it breaks at this step.
+
+## Risk and way back
+
+- Order records returned by the API gain a `state` key with the same value as `status`.
+- Rows written by code deployed before the migration have a NULL `state` (inserts) or a stale `state` (status changes). Step 2 re-copies every row before reads move.
+- Revert the commit; the extra column is ignored by the old code and can stay.
+
+## Verified
+
+- `python3 -m unittest discover -s tests -t .` → Ran 9 tests, OK.
+- Three hand-made wrong versions each fail one new test in `tests/test_order_state.py`: `state` NULL on insert, `set_status` leaving `state` unchanged, and a migration that skips the copy.
+
+## Unchecked
+
+- No run with old and new code side by side.
+- The whole-table `UPDATE` in the migration was not tried at production data sizes.
+- Nothing ran against a database other than in-memory SQLite.
```
