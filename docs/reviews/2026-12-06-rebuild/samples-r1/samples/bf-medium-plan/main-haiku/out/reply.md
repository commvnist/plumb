Nothing is changed yet: renaming a stored column and a field in the order response is a breaking change, so this is a staged plan, and its first step waits for your yes.

- **Done:** no commit and no file changed in the repository (`main`, HEAD `deacc77`, working tree clean); no step taken beyond the working tree.
- **Read first:** `app/store.py:20` (the one `UPDATE` that writes the column), then `app/handlers/orders.py:12` (the store row goes out whole as the response body, which is why `status` is an outward field).
- **Goal:**
  - O1 (your request, proposed until a yes): the order field and its column are named `state` everywhere: `orders.state`, the store functions, the shipment consumer and the tests.
  - Not a goal: the stored values `pending`, `paid`, `shipped`, `cancelled`, or `Response.status` and `NotFound` in `app/http.py:9-10`, which are HTTP status codes, not the order field.
- **Steps:**
  - S1: `Add orders.state with sync triggers (migration m0003)` — delivers O1 (schema) — proven by an integration test on a copy of a database at m0002 with rows, the state column equal to status after insert and update — after none — ~30 lines — way back: a down migration drops the two triggers and the column (needs SQLite 3.35 or later) — reaches users by deploy and is watched by the count of rows where `state` differs from `status` (expected 0).
  - S2: `Backfill orders.state from status in bounded batches` (a data fix, plumb-operate) — delivers O1 (data) — proven by a read showing zero rows with a NULL state, rerun-safe — after S1 — way back: set the batch's state back to NULL — watched by the same count.
  - S3: `Write both columns, read state, return state and status in the order body` — delivers O1 (reads) — proven by a unit test that creates, sets and gets an order and asserts both keys equal the row (a wrong version that writes only status fails it) — after S2 — ~40 lines — way back: revert this diff; m0003's triggers keep status and state equal for the old code — watched by the order handler's `order.get` events and an error count.
  - S4: `Rename set_status to set_state and ORDER_STATUSES to ORDER_STATES` (plumb-refactor, rename by the tool) — delivers O1 (names) — proven by the existing six tests green before and after — after S3 — way back: revert this commit.
  - S5: `Remove status from the order body` — delivers O1 (outward field) — proven by a test asserting the body has no `status` key — after S4, after a release that carried the deprecation notice and after U1 is read — way back: revert while that release is the one serving.
  - S6: `Drop the triggers and orders.status (migration m0004)` — delivers O1 (column) — proven by a migration test showing no `status` column and a rerun doing nothing — after S3 and after U3 is read — way back: none once dropped, except a restore from a backup that has been restored in a rehearsal (plumb-operate).
- **Why:** without the change the field keeps its name in the column, the store, the consumer and the response body. A single `ALTER TABLE orders RENAME COLUMN status TO state` would break the running code in every deploy and rollback window (V3).
- **Decided:**
  - D1. Expand and contract in six steps, over a single rename in one diff: the single rename gives up nothing the operator asked for but makes old SQL fail with `no such column: status` (V3), so every deploy and rollback window breaks. Record: none written.
  - D2. Keep `status` in the order body through a deprecation window (S3 to S5), over removing it at S3: old clients keep working for one release; the cost is one extra release.
  - D3. Leave the stored values and the HTTP `status` unchanged, as the Goal says: the request names the field, not its values, and `Response.status` is a different field.
- **Assumed:**
  - A1. Production uses this SQLite path (`app/db.py:6-9`) at SQLite 3.35 or later, the version here being 3.53.1 (V5). If it is older, S6 becomes a table rebuild, and only S6 changes.
  - A2. Clients read the order body's `status`, so it is treated as outward (`app/handlers/orders.py:12`). If none does, S5 is dropped and S3 can drop the old key directly.
- **Risk and way back:**
  - Order body: `status` becomes `state` for callers. Through S3 and S4 both keys are present; from S5 a caller reading `status` meets no key.
  - Stored column: `orders.status` becomes `orders.state` at S6. Until S6 the way back is dropping m0003's triggers and column. After S6 the only way back is a restore, which discards every write made since the backup.
  - The triggers from S1 add one write per status change (inferred cost: small at the order volume, which is unmeasured).
- **Verified:**
  - V1 `grep -rn -i "status" . --exclude-dir=.git` from the repository root → exit 0, 12 lines: `app/store.py` 1, 6, 17, 18, 19, 20; `app/http.py` 9, 10; `app/migrations/m0001_orders.py` 4; `app/consumers/shipping_events.py` 10, 13; `tests/test_shipping_events.py` 14. No outside caller is in the repository.
  - V2 `python3 -m unittest discover -s tests -t .` from the repository root → exit 0, Ran 6 tests, OK (the baseline, tree unchanged).
  - V3 scratch, in-memory SQLite: `ALTER TABLE orders RENAME COLUMN status TO state`, then `UPDATE orders SET status = 'paid'` → `no such column: status` (`python3 -I -c`, output in /tmp/s8.txt).
  - V4 scratch, in-memory SQLite: `ADD COLUMN state`, backfill, an AFTER INSERT trigger and an AFTER UPDATE OF status trigger, then an insert and an update through the old column → rows `(1, 'shipped', 'shipped')`, `(2, 'pending', 'pending')` (output in /tmp/s9.txt).
  - V5 `python3 -c "import sqlite3;print(sqlite3.sqlite_version)"` → 3.53.1 (local only; production not read).
  - Reads: `app/store.py:17-20` (the write), `app/handlers/orders.py:12` (the body), `app/consumers/shipping_events.py:10,13` (the consumer's check and write), `app/http.py:9-10` (HTTP status), `app/db.py:6-9` (connect and migrations), `CLAUDE.md:4` (schema changes go through `app/migrations/`, one numbered file each).
- **Reviewed:** not run. The plumb-reviewer start is refused in this session, so this plan is reviewed by its author only; the review runs before S1 is taken.
- **Unknowns:**
  - U1: whether any client outside this repository reads `status` from the order body. Settled by the operator or access logs, before S5.
  - U2: whether a production database exists and which SQLite it runs. No deployment configuration is in the repository. Settled before S3.
  - U3: how far back code may be rolled back. Sets when S6 may run.
- **Waiting on:**
  1. Yes to S1 only, as written: a new file `app/migrations/m0003_order_state.py` with
     ```
     ALTER TABLE orders ADD COLUMN state TEXT;
     CREATE TRIGGER orders_state_ins AFTER INSERT ON orders BEGIN
       UPDATE orders SET state = NEW.status WHERE id = NEW.id; END;
     CREATE TRIGGER orders_state_upd AFTER UPDATE OF status ON orders BEGIN
       UPDATE orders SET state = NEW.status WHERE id = NEW.id; END;
     ```
     no backfill, no code change, nothing run against a live database. Recommended: yes, since it is the reversible first stage and changes no reader's result.
  2. Answers to U1 and U2 before S3 is taken. Recommended: answer them now, because U1 decides whether S5 exists.
- **Suggestions:**
  3. Make the internal renames (`set_status`, `ORDER_STATUSES`) as their own refactor diff before S1, since they store nothing and shrink the later diffs. Ranked: a small gain, with the failure it prevents being a half-renamed name left in S3's diff.
