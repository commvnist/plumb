# Plan: rename the order status field to state, including the database column

Status: draft, put to the operator for a yes (no code changed). Owner: the operator (no owner named in the repository). Approvers: the operator; the owner of each client of GET /order (not named in the repository).

## Problem

The operator asks to rename the order `status` field to `state` everywhere, including the `orders.status` column. The column is read and written by the order store, the shipment consumer and the order handler, and the handler returns the whole row to callers. A one-step rename breaks serving code on its first statement (see Verified).

## Requirements and acceptance criteria

- R1 (request): the column, the store, the consumer, the tests and the response use `state`. Source: operator's request.
- R2 (rule 3 of the charter, staging): no release lands the rename in one step; every reader and writer of the old and new form works on the same data during the rollout. Source: charter rule 3.
- R3 (contract): clients that read `status` from GET /order keep working until they move, announced before removal. Source: plumb-operate step 1 (the handler returns the full row, handlers/orders.py:11-12) and plumb-plan staging.md step 4.
- R4 (project rule): schema changes are new numbered migrations; m0001 is not edited. Source: CLAUDE.md:4.
- Acceptance: a fresh database and a database holding orders created before each step both pass the suite; a row written by any version reads back with the same state.
- Non-goals: changing the stored values ("pending", "paid", "shipped", "cancelled"); renaming `http.Response.status` (the HTTP status code, app/http.py:9-10).

## Options and decision

- Option A (chosen): expand, migrate, contract over five steps (S1 to S5 below).
- Option B: one migration with `ALTER TABLE orders RENAME COLUMN status TO state` and one code change. Probe: after the rename, the current `set_status` fails with `no such column: status` and `create_order` fails with `table orders has no column named status`. Every instance still on the old code fails during the rollout, and a code rollback alone does not restore it.
- Option C: rename in code only, keeping the column behind an alias. Violates the request's "including the database column".
- Drivers: no failed write during rollout; a way back for each step; the request's end state.
- Decision: A. It gives up one deploy and speed for zero failed writes and a way back at each step.

## Steps

S1. Add the `state` column (nullable) by migration m0003; write both `status` and `state` in create_order and set_status; reads unchanged; add a characterization test that pins GET order's key set as it is now — delivers R1, R2 — proven by the suite on fresh and pre-existing databases, plus a dual-write test — after none — ~80 lines — way back: a forward migration dropping `state` (DROP COLUMN, verified on SQLite 3.53.1); it discards only copies.
S2. Backfill `state` from `status` where `state IS NULL`, as a data fix under plumb-operate, in bounded batches, run only after every running instance writes both columns; done when the count of NULL states is zero — delivers R2 — proven by a count before and after, and a rerun changing nothing — after S1 — ~60 lines — way back: none needed; `status` is unchanged.
S3. Read `state` in store.get_order, set_status callers and shipping_events.py; rename ORDER_STATUSES and set_status internally; GET order returns `state` and also `status` filled from `state` by an explicit mapping in handlers/orders.py — delivers R1, R3 — proven by the suite plus a test that the response has both keys — after S2 — ~120 lines — way back: revert to S2 code; `status` is still written.
S4. Stop writing `status`; `state` only — delivers R2 — proven by the suite and a test that a status update leaves `status` unchanged — after S3 — ~40 lines — way back: revert to S3 code, after a reverse backfill of `status` from `state` (rows written during S4 have a stale `status`).
S5. Announce removal of `status` in the response (changelog, the replacement, earliest removal date); after a read shows no client reads it, migration m0004 drops `status` and the response drops its key — delivers R3 — proven by a read of response use and the suite — after S4 and the removal date — ~60 lines — way back: none after the drop; a backup restore is the only way back and must be drilled first (worth shipping alone after S3).

## Design

- Contracts: GET order response gains `state` (S3) and keeps `status` until S5. Each key's removal is announced.
- Stored data: `orders.state` TEXT, nullable until S5; values as today. Writers: create_order, set_status (S1 onward). Readers: store, shipping consumer (S3 onward).
- Dependencies: none new.

## Risks and threat model

- Rollout: an instance on old code writes `status` only, so `state` goes stale until S2's backfill. Contained by running S2 after every instance writes both.
- Shipment consumer (at-least-once delivery): its duplicate check reads the order's status; it moves to `state` in S3 and is covered by the existing redelivery test.
- Clients: a removed response key breaks them; contained by S5's announcement and the removal date.
- Irreversible: S5's drop. Owner accepts it on the yes.

## Test strategy

- Characterization test of GET order's key set (S1, before any change).
- Dual-write test (S1); backfill count test (S2); response has both keys (S3); status unchanged after a state write (S4).
- Suite: `python3 -m unittest discover -s tests -t .` (baseline 6 tests, OK).

## Rollout and way back

Each step ships alone and is watched on order errors and on consumer outcomes (`shipment.dispatched` with `outcome` other than ok or duplicate) before the next. The point past which nothing undoes it: S5's drop.

## Open questions

- Whether clients outside this repository read `status` (the operator or the owner of GET /order consumers answers; recommended: assume yes and keep the S5 window).
- The production database engine and path (the repository uses SQLite via app/db.py; a deployed copy was not found).
