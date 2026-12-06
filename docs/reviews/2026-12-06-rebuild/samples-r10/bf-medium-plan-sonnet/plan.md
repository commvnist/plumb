# Plan: rename the order status field to state

Status: draft, 2026-12-06. Owner: the operator. Approvers: the operator.

## Problem

The request: "Rename the order status field to state everywhere, including the database column." The field is stored (`orders.status`, app/migrations/m0001_orders.py:4), exposed to API callers (handlers return the stored row, app/handlers/orders.py:14,19), and written by a consumer that the broker delivers to at least once (app/consumers/shipping_events.py:4,10,13). A one-diff rename leaves old code failing against the renamed column and API callers losing `status`. Signal that it is done: no code or response reads or writes `status`, and the column is gone.

Non-goals: changing the set of values (`ORDER_STATUSES`), or the invoice and HTTP `Response.status` fields, which are a different thing.

## Requirements and acceptance criteria

- R1. The stored column is `state` and `status` is gone (request: "including the database column").
- R2. Code, tests and docs say `state` (request: "everywhere"); `ORDER_STATUSES` and `set_status` follow (proposed: they are names of the field, so renamed to `ORDER_STATES` and `set_state`).
- R3. No order loses its value: every row has `state` equal to its old `status` before reads move (charter rule on staging).
- R4. Old code and new code both run correctly against the schema at every step (rollback, rolling deploy).
- R5. API responses carry `status` until callers have moved, equal to `state` (proposed: the response is a contract, rule on deprecation; removal date is the operator's).
- R6. The consumer stays idempotent under redelivery throughout.

Examples: a row created by old code after the expand step has `state` filled by the backfill (R3); an order marked shipped twice stays shipped with one write (R6); `GET order` after step S3 returns `state` and `status`, equal (R5).

## Options and decision

Drivers: R3 to R6. Options: in-place rename (fails R4, R5: probe run `ALTER TABLE orders RENAME COLUMN status TO state` then the old insert gave `table orders has no column named status`); staged expand, migrate, contract (meets all, five diffs); do nothing (fails R1). Chosen: staged. Record: docs/adr/0001-rename-orders-status-by-expand-migrate-contract.md (proposed).

## Design

Stored data, by step:
- Expand: add nullable `state TEXT` (run: `ADD COLUMN state TEXT NOT NULL` is refused by SQLite 3.53.1 with "Cannot add a NOT NULL column with default value NULL", so it is nullable, and later new-only writers need `status` relaxed). Relax `status` to nullable: run on SQLite 3.53.1, `ALTER TABLE orders ALTER COLUMN status DROP NOT NULL` succeeded and an insert without `status` succeeded; before the relax, an insert with only `state` failed with `NOT NULL constraint failed: orders.status`.
- The project's migration runner applies only `up` (app/migrations/__init__.py:10-17, no down step), so each way back is a forward migration or a restore.
- Writers: during expand, code writes both columns; reads still use `status`.
- Backfill: `UPDATE orders SET state = status WHERE state IS NULL`, in bounded batches (a data fix, run by an operations step with a yes, not part of a migration).
- Contract: drop `status` once a read shows no reader or writer.

Contracts: API order objects carry both `status` and `state` from S3 to S5, built by an explicit field mapping in the handler, not by `SELECT *`.

## Risks and threat model

- A row written by old code between the expand and the backfill has `state` NULL. Contained by running the backfill after every writer dual-writes (S1 fully deployed), and a check that `COUNT(*) WHERE state IS NULL` is 0 before S3.
- Redelivered shipment messages during the staged period: the consumer's duplicate check reads the field the step reads (R6); a test per step.
- No trust boundary, privilege or personal data is added or widened (checked: no new input, no new caller).

## Test strategy

Unit tests on an in-memory database: after S1 an insert by old-form SQL and by new code both yield equal `state` and `status` after backfill; S3 handler test asserts both fields equal; consumer test keeps the redelivery case at each step; S5 test asserts the column is absent. Each uses a wrong version (a dual-write omitted; a mapping that drops `status`).

## Rollout and way back

Order S1 to S5, a deploy each, the signal after S2 being the NULL count, after S4 a read of logs or query counts showing no `status` use. Past S5 the old column's data exists only in backups.

## Steps

- S1. Add `state` and relax `status`; write both columns — delivers R4, R6 — proven by unit tests on old and new inserts and the consumer — after none — ~40 lines — way back: forward migration dropping `state` (nothing reads it yet)
- S2. Backfill `state` from `status` — delivers R3 — proven by a run showing NULL count 0 — after S1 deployed — ~10 lines, run by plumb-operate steps — way back: set `state` NULL again
- S3. Read `state`, return both fields — delivers R2 (reads), R5 — proven by handler and consumer tests — after S2 — ~40 lines — way back: revert the diff — worth shipping alone
- S4. Stop writing `status`; rename identifiers (`set_state`, `ORDER_STATES`) — delivers R2 — proven by the suite and a search for `status` — after S3 — ~30 lines — way back: revert, `status` still exists but stale (refill by backfill)
- S5. Drop `status` and the response's `status` — delivers R1, R5 end — proven by a schema test — after S4 and callers moved — ~15 lines — way back: none for the data (restore from backup)

## Open questions

1. Which SQLite versions must the project support? The relax step needs 3.53; older needs a table rebuild. Settled by the deployment's runtime; recommended: read it from the deployment before S1.
2. Do API callers outside the repository read `status`, and by when may it be removed? Recommended: keep it until their owners confirm (the operator names them).
3. Rename `set_status` and `ORDER_STATUSES` (R2, proposed)? Recommended yes: leaving them contradicts "everywhere".
