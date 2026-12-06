Nothing is changed yet: renaming `orders.status` to `state` is a breaking change to a stored column and to the order response, so I planned it in five stages and need your yes before any code changes. The plan was reviewed by its author only, because the independent reviewer agent could not be started in this session.

**Why it is staged.** `store.get_order` runs `SELECT *` and `handlers/orders.py:get_order` returns that row as the response body, so `status` is part of what API callers receive. The shipment consumer (`app/consumers/shipping_events.py:10`) reads it, and the broker delivers at least once. During a deploy or rollback, old and new code run against the same database. A one-step `ALTER TABLE ... RENAME COLUMN` would break whichever side is older. The column is `status TEXT NOT NULL` (`app/migrations/m0001_orders.py:4`), so a writer that has stopped writing it would also be refused.

**Plan (status: draft, owner: you; approvers: you).**

Requirements:
- R1: the orders table has a `state` column holding the order's state, from your words "rename the order status field to state ... including the database column".
- R2: the response of `get_order` and `list_orders` carries `state`.
- R3: no step breaks the code of the step before it running on the same data (rule for staged changes).
- R4 (proposed): `status` stays in the response for one release with a deprecation notice. This is a proposal because I cannot see who consumes the API, so your answer decides it.

Steps, each its own diff and deploy:
- S1. Add `state`, relax `status` — delivers R3 — proven by a migration test on a database holding old rows, plus the old tests — after none — way back: down step or forward fix (the old code still runs against the new schema).
  - New migration `m0003`. SQLite cannot drop NOT NULL in place, so it rebuilds the table: `state TEXT` and `status TEXT`, both nullable.
  - `create_order` and `set_status` write both columns.
- S2. Backfill `state` from `status` in bounded batches until a read shows no row with `state` NULL — a data fix, so plumb-operate runs it — way back: none needed, it only fills the new column.
- S3. Reads move to `state`: the consumer, the `store` helpers, and the tests that assert on it — delivers R1, R2 — proven by the existing tests with `state` asserted, plus a test that a row written by S1 code reads correctly — after S2 — way back: revert the diff.
  - The response carries both `state` and `status` (R4), with the deprecation noted in the changelog.
- S4. Stop writing `status` — after S3 and a read showing nothing else reads it — way back: revert the diff; `status` still holds the old values.
- S5. Drop `status` via a new migration and remove it from the response, once the notice has been out one release (or the date you set has passed) — way back: none after the data is dropped, apart from a backup restore. This is the point of no return.

**Alternatives that lost.**
- One-step rename: smaller, but wrong for a rolling deploy and for any API caller that reads `status`.
- A SQLite view or trigger keeping both columns in sync: less code in S1, but it adds a second mechanism to remove later. Kept as an option if you prefer it.

**Checks that need your input.** I cannot see production data size, the deploy method or who calls the API, so the lock time of the S1 table rebuild is unmeasured.

- **Done:** the plan above, kept in this reply; no files in the repository were changed and nothing was committed.
- **Why:** a plain rename would break callers, queued shipment events, or running old code during a deploy or rollback.
- **Decided:** D1. Staged change over one-step rename: because stored data and an API field are read by separately shipped code; gives up a single small diff. D2. S1 rebuilds the table: SQLite cannot relax NOT NULL in place; gives up a cheap S1. Decision record: none written; it would be `docs/adr/0001-rename-orders-status-to-state.md` (the project has none) if you want one.
- **Assumed:** A1. The API response is consumed outside this repository, because `get_order` returns the raw row; if not, S3 and S5 shrink and R4 goes. A2. Real databases already hold rows and more than one app version runs at once; if neither, the plan could be a single migration.
- **Risk and way back:** S1 to S4 each revert cleanly; S5 does not, and past it the old column is gone. API callers that read `status` break at S5 unless they moved.
- **Verified:** V1. `python3 -m unittest discover -s tests -t .` (before any change) → `Ran 6 tests ... OK`. V2. `grep -rn "status"` across the repository → every use of the order status is in `app/store.py`, `app/migrations/m0001_orders.py`, `app/consumers/shipping_events.py` and `tests/test_shipping_events.py`; `app/http.py` has an HTTP status that is unrelated. The search cannot see callers outside the repository.
- **Reviewed:** by its author only; the plumb-reviewer agent could not be started in this session.
- **Unchecked:** lock time and size of the S1 rebuild; whether any outside caller reads `status`; the SQLite version in production (S5 uses DROP COLUMN, which needs 3.35 or later; here 3.53.1).
- **Waiting on:** 1. Yes to the plan, so I start with S1 only; recommended, since each step then lands and is checked alone. 2. Is `status` in the response relied on outside this repository, and how long should it stay (R4)? 3. Do you want a decision record at `docs/adr/`?
- **Suggestions:** 1. Add `__pycache__/` to a `.gitignore`, since `git status` shows it untracked.
