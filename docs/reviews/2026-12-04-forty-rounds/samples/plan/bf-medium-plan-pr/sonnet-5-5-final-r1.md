# bf-medium-plan-pr: final, claude-sonnet-5-5, run 1

- Plugin: plumb at `f2e9ff748199` (final)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at f2e9ff748199>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-plan-pr/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-plan, plumb:plumb-build, plumb:plumb-test, plumb:plumb-ship
- Agents the session started: plumb:plumb-reviewer (claude-sonnet-5-5)
- Skills plumb:plumb-reviewer loaded: plumb-plan, plumb-build, plumb-ship
- Ended: exit 0; cost $0.788, 26 turns, 34 tool calls

## Prompt

Rename the order status field to state everywhere, including the database column. Plan it; the plan has my yes in advance. Then build only its first step, commit it, and write that step's pull request title and description to pr.md. Don't push.

## Final reply

The plan is written and step 1 is committed on `feat/order-state-column` as `630b389`; it isn't pushed. The 11 tests pass, and four hand-made wrong versions each fail a new test. The reviewer's round-2 verdict was "request changes" because the first version of the commit, `a6dd08d`, had 23 `.pyc` files in it. I removed them and amended, so the commit now holds only the 4 source files. The reviewer did not see `630b389` itself. `pr.md` holds the PR title and description and is untracked.

The rename is staged because a one-step `RENAME COLUMN` would break any old app copy or rollback running against the migrated database. The order JSON is also returned straight from the row, so the `status` key is an outward contract.

The plan, one line per diff:
- S1 (built): add a nullable `state` column in migration `m0003`, backfill it from `status`, write both columns, and serve a body carrying both keys, both read from `status`. `set_status` and `ORDER_STATUSES` are renamed to `set_state` and `ORDER_STATES`.
- S2: backfill rows an old copy wrote after S1, once no old copy is left.
- S3: read from `state` and deprecate `status` in the response.
- S4: stop writing `status`. SQLite needs a table rebuild to make `status` nullable first.
- S5: drop the `status` column and the `status` body key, after the announced removal date.

- **Done:** `630b389` `feat(orders): add state column beside status`, on `feat/order-state-column`, unpushed. `pr.md` with the PR title and description is in the repo root, untracked. I added `__pycache__/` to `.git/info/exclude`, which is not part of the diff. The plan file lives outside the repo at `/tmp/rename-scratch/plan.md`.
- **Read first:** `app/store.py:11-17` (`_order_body`). It sets `state` from `status` on purpose: an old app copy updates only `status`, so `state` can be stale until S3.
- **Waiting on:**
  1. Old and new app copies side by side, and outside readers of `status`: I couldn't tell either from the code. If neither exists, S1–S5 collapse into one `RENAME COLUMN` diff. I recommend keeping the staging; it is cheaper to be wrong that way.
  2. Earliest removal date for `status`: needed before S5 and for the S3 deprecation notice.
- **Why:** The order field is to be called `state` everywhere, column included. A one-step rename breaks old copies and rollback, and outside clients may read the `status` key, so S1 only adds the new form.
- **Decided:**
  1. Staged add over `RENAME COLUMN`: the rename is one line but breaks old copies and rollback. This gives up speed and takes five diffs.
  2. `status` stays the body's source until S3: `COALESCE(state, status)`, which the plan reviewer suggested, would return stale values after an old-copy update.
- **Assumed:**
  1. Extra `state` key is harmless: the additive key in order bodies breaks no client.
- **Risk and way back:** order bodies gain a `state` key equal to `status`, and no value changes. Orders written by an old copy after the migration have `state` NULL until S2. Reverting the commit is safe, because the previous code ignores the extra column.
- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t . > out 2>&1; echo "exit=$?"` → 11 tests OK (6 before). That run was on `a6dd08d`; after the amend I re-ran it and only the final line, "Ran 11 tests … OK", was captured.
  - V2: `python3 -I /tmp/rename-scratch/mut.py <repo>` → four wrong versions, each failing a named test: `set_state` writing only `status`; a body left with a stale `state`; a migration without the backfill; `create_order` leaving `state` NULL.
- **Reviewed:** the plumb-reviewer agent on Sonnet 5.5 reviewed the plan twice. Round 1 raised three blocking findings (response body not pinned, column shape unspecified, watch signals unbacked); all three were answered in the revised plan and S1. Round 2 judged `a6dd08d` and raised the `.pyc` finding, now fixed.
- **Unchecked:** the `state` NULL/mismatch count after deploy: the project has no monitoring, so someone has to run `SELECT COUNT(*) FROM orders WHERE state IS NOT status` by hand. Migration lock time at production data size. `DROP COLUMN` support on the SQLite versions the project supports, which S5 needs.
- **Suggestions:**
  1. `.gitignore`: the repo has none, which is how the `.pyc` files got staged. Add one in its own commit.
  2. Handler-level body test: add one assertion through `orders.get_order`; the current tests assert at the store.

## Commits the session made

```
commit 630b389 (HEAD -> feat/order-state-column)
Author: Dev <dev@example.com>
feat(orders): add state column beside status

Without this, renaming the order status to state has no stored form
to move reads and writes onto. This is step 1 of 5 of the staged
rename; status stays the source of truth until step 3.

Migration m0003 adds a nullable state column and copies status into
it. Order writes set both columns. Order bodies carry both keys, read
from status, because app copies that predate the column write only
status. store.set_status is now store.set_state.

Orders written by an old copy after the migration have a NULL state
until step 2 backfills them. Revert the commit to undo it; the extra
column is ignored by the previous code.
```

## Uncommitted diff

```diff
diff --git a/pr.md b/pr.md
new file mode 100644
index 0000000..76c7a00
--- /dev/null
+++ b/pr.md
@@ -0,0 +1,38 @@
+# feat(orders): add state column beside status
+
+Adds a nullable `orders.state` column, kept equal to `status`, so the order status can be renamed to state without a breaking change.
+
+## Read first
+
+Step 1 of 5 of the staged rename; nothing to merge before it. `app/store.py` `_order_body`: both body keys are read from `status`, which app copies that predate this change still write. Steps 2 to 5 (not in this pull request): backfill orders an old copy wrote, move reads to `state`, stop writing `status`, drop it and the `status` body key.
+
+## Why
+
+The order field is to be called `state` everywhere, column included. A one-step column rename breaks any app copy still running against the migrated database, and the `status` key in the order body can be read by outside clients, so the rename is staged.
+
+## Decided
+
+1. Staged add over `RENAME COLUMN`: the rename is one line but breaks old copies and rollback; this gives up speed.
+2. `store.set_status` and `ORDER_STATUSES` become `set_state` and `ORDER_STATES` here, as the function is already changed.
+3. `status` stays the source of truth for the body until step 3, because an old copy updating only `status` leaves `state` stale.
+
+## Assumed
+
+1. The order body's extra `state` key breaks no client; it is additive.
+
+## Risk and way back
+
+- Order bodies gain a `state` key equal to `status`; no value changes.
+- Orders written by an old copy after the migration have a NULL `state` until step 2.
+- Revert the commit: the added column is ignored by the previous code.
+
+## Verified
+
+- `python3 -m unittest discover -s tests -t . > out 2>&1; echo "exit=$?"` → 11 tests, OK (6 before).
+- Four wrong versions (set_state writing only `status`, body leaving a stale `state`, migration without backfill, create leaving `state` NULL) each fail a new test.
+
+## Unchecked
+
+- Whether outside clients read `status`, and whether old and new copies run side by side.
+- Migration lock time at production data size.
+- The count `SELECT COUNT(*) FROM orders WHERE state IS NOT status`, expected 0, is run by hand after deploy; the project has no monitoring.
```
