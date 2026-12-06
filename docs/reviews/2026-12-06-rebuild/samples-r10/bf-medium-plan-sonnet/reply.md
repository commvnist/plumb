The rename is not made: it changes a stored column, an API field and a consumer of redelivered messages, so it has to be staged, and I have written the plan (an author's own review only, since no reviewer agent could start) and changed no code. The plan is committed on branch plan/order-state-rename and waits on your yes.

Renaming in place breaks old code at once. A run of the old insert after `ALTER TABLE orders RENAME COLUMN status TO state` failed with `table orders has no column named status`. Handlers also return the stored row whole (`SELECT *`), so API callers lose `status`.

- **Done:** ce8d11e "docs: plan and record for renaming orders.status to state" on plan/order-state-rename, local only, unpushed; adds docs/design/order-state-rename.md (draft) and docs/adr/0001-rename-orders-status-by-expand-migrate-contract.md (proposed); undo by `git checkout main && git branch -D plan/order-state-rename`
- **Read first:** docs/design/order-state-rename.md, the Steps section: S1 to S5, each its own deploy
- **Why:** a one-diff rename breaks old code running beside or after the new one, and API callers reading `status`
- **Decided:** D1. Staged rename over in-place rename: S1 add nullable `state`, relax `status`, write both; S2 backfill; S3 read `state` and return both fields; S4 stop writing `status` and rename identifiers; S5 drop `status`; the in-place rename lost on the run above, and costs five diffs instead of one; record docs/adr/0001-rename-orders-status-by-expand-migrate-contract.md
- **Assumed:** A1. `set_status` and `ORDER_STATUSES` are part of "everywhere" and are renamed in S4; if not, S4 shrinks. A2. API callers outside the repository may read `status`, so it stays in responses until S5; if none do, S3 to S5 can merge.
- **Risk and way back:** old → new, nothing changes until you approve; after S5 the old column's data exists only in backups; the migration runner has only up steps (app/migrations/__init__.py:10-17), so each earlier step is undone by a forward migration or a revert
- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t . > /tmp/s10/bf-medium-plan-sonnet/base.txt 2>&1; echo "exit=$?"` → exit=0, 6 tests OK, before the plan, repeated after it with exit=0
  - V2: `python3 -I /tmp/s10/bf-medium-plan-sonnet/probe.py > /tmp/s10/bf-medium-plan-sonnet/probe.txt 2>&1; echo "exit=$?"` → exit=0; on SQLite 3.53.1: adding a NOT NULL column without a default is refused, an insert with only `state` fails `NOT NULL constraint failed: orders.status`, and the old insert after an in-place rename fails as quoted above
  - V3: `python3 -I /tmp/s10/bf-medium-plan-sonnet/probe2.py > /tmp/s10/bf-medium-plan-sonnet/probe2.txt 2>&1; echo "exit=$?"` → exit=0; `ALTER COLUMN status DROP NOT NULL` succeeded on 3.53.1 and an insert without `status` then succeeded
- **Reviewed:** the author's own review of the plan, not independent: no agent could start in this session
- **Unchecked:** the relax step on SQLite older than 3.53; the plan's tests and backfill timing, since no code was written; the existence and needs of callers outside the repository
- **Waiting on:**
  1. Plan commit ce8d11e and proposed record 0001: approve to start S1; recommended, since it is the smallest sequence that keeps old and new code working.
  2. Which SQLite versions the deployment runs: S1's relax step needs 3.53, older needs a table rebuild; recommended: read it from the deployment first.
  3. Which outside callers read `status` and by when it may go from responses; recommended: keep it until their owners confirm.
- **Suggestions:**
  4. Add to CLAUDE.md "Stored-field renames are staged (docs/adr/0001)": saves the next session rediscovering that an in-place rename breaks old code.
