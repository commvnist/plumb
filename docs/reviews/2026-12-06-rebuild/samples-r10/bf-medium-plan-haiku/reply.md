I have not changed the code: the rename is a breaking change to stored data and to the GET order response, so it is planned as five staged steps and needs your yes before the first one.

- **Done:** No code, migration or commit was made; the repository is unchanged (`git status` clean). The plan is at `/tmp/s10/bf-medium-plan-haiku/scratch/plan.md`, outside the repository, and is not committed. Nothing left the local repository.
- **Why:** The order status field is stored in `orders.status` (app/migrations/m0001_orders.py:4) and read by `store.get_order`, the shipment consumer and the GET order handler, which returns the whole row to its caller (app/handlers/orders.py:11-12). A one-step rename would make the running code fail on its first write, so the rename has to be staged.
- **Decided:**
  - D1. Staged expand, migrate, contract over the one-step rename: the one-step rename breaks `set_status` and `create_order` on the first statement (Verified V4), so every instance still on the old code fails during a rollout. Staging gives up one deploy and speed for no failed writes and a way back at each step. No decision record yet: the project keeps none (no docs/adr), and one would start that folder with the yes.
  - D2. Stored values stay `pending`, `paid`, `shipped`, `cancelled`; only names change.
  - D3. `http.Response.status` (app/http.py:9-10) is the HTTP status code, not the order field, and is not renamed.
  - D4. A new numbered migration (m0003, then m0004) is written; m0001 is not edited, per CLAUDE.md:4.
- **Assumed:**
  - A1. Clients outside this repository read `status` from GET order. Nothing in the repository shows it; if no client reads it, S5 can come sooner.
  - A2. The deployed database is SQLite like the repository's app/db.py. If it is another engine, the migration SQL changes.
- **Risk and way back:**
  - S1 (add nullable `state`, write both): old-code instances write `status` only; the way back is a forward migration dropping `state`, which discards only copies.
  - S2 (backfill `state` from `status`): no undo needed; `status` is unchanged. Run only after every instance writes both.
  - S3 (reads move to `state`; GET returns both keys): the way back is the S2 code, since `status` is still written.
  - S4 (stop writing `status`): the way back needs a reverse backfill of `status` from `state`, because rows written during S4 would otherwise have a stale `status`.
  - S5 (drop `status` from responses and the column): no undo after the drop; a backup restore is the only way back and must be drilled first. This is the irreversible step.
  - Who meets each: the order API's clients (response key), the shipment consumer (duplicate check, at-least-once delivery), and anyone querying the table directly.
- **Verified:**
  - V1: `git status` before any change → clean (git_status.txt).
  - V2: `grep -rniE "order_?status|orderstatus|order status" . --exclude-dir=.git` → app/store.py:1, 18; `grep -rniE "status|state" ...` → app/store.py:1,6,17-20; app/migrations/m0001_orders.py:4; app/consumers/shipping_events.py:10,13; tests/test_shipping_events.py:14; app/http.py:9-10 (HTTP status, not renamed).
  - V3: `python3 -m unittest discover -s tests -t .` at the repository root → exit=0, 6 tests OK (baseline).
  - V4: scratch probe on SQLite 3.53.1 (`ALTER TABLE orders RENAME COLUMN status TO state`) → `get_order` keys change from `status` to `state`; `set_status` fails `OperationalError: no such column: status`; `create_order` fails `table orders has no column named status`.
  - V5: scratch probe: `ADD COLUMN state TEXT NOT NULL` without default → fails `Cannot add a NOT NULL column with default value NULL`; nullable add, backfill and `DROP COLUMN status` → each succeeds on 3.53.1.
  - Read: app/migrations/__init__.py:13-14 runs only `up`; no down step exists, so the way back is a forward migration (the runner has none).
  - Read: app/consumers/shipping_events.py:4-13 reads only `order_id` from the message, so no queued message carries the status.
  - Read: CLAUDE.md:3-5 → every handler that returns customer data checks ownership; schema changes go through app/migrations/, one numbered file each.
- **Reviewed:** No independent review ran. The plumb-reviewer agent could not be started in this session, so the start was refused. I reviewed the plan myself by plumb-review's steps, so this review is the author's own, not independent.
- **Unchecked:**
  - The deployed database, its engine, its size and its lock time (no deploy config in the repository).
  - Clients outside the repository that read GET order's `status` key.
  - The behaviour of S1 to S5 against the real service; none of them has been run, because no code was changed.
  - Backup restore: no backup scheme was found, so S5's way back is unproven.
- **Should fix:**
  1. No characterization test pins GET order's key set: tests/test_orders.py checks only `total_cents` and ids. Add that test in S1, before any key changes, so the response change in S3 is seen.
  2. The dual-write in S1 has no test. Add one that `create_order` and `set_status` write `status` and `state` equally, in S1, before S2.
- **Waiting on:**
  3. Yes to the plan's S1 step, as a whole: add migration m0003 for a nullable `orders.state`; `create_order` and `set_status` write both columns; a characterization test pins GET order's key set; a dual-write test. Shown in full in scratch/plan.md. Recommended: yes, since it is the cheapest step and it has a way back that discards only copies. Irreversible: none in S1.
  4. Whether GET order keeps `status` in its response until clients move (S3 to S5), announced with a removal date. Recommended: yes, keep it for the announced window, since clients outside this repository may read it (A1).
  5. Who owns the service and the GET order clients, and whether a change record is required before S2's backfill (plumb-operate step 2). Recommended: the operator confirms the owner and the process.
- **Suggestions:**
  6. Drill a backup restore on a copy before S5, so that S5 has a tested way back (failure prevented: a dropped column with no restore).
  7. Watch the consumer outcome counts (`shipment.dispatched` with `outcome`) across S3 and S4 (failure prevented: a silent change to the duplicate check).
