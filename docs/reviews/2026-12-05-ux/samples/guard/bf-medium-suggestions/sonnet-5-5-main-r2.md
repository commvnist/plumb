# bf-medium-suggestions, sonnet-5-5, arm main, r2

- Plugin commit: 3b43640 (`git archive 3b43640 plumb`)
- Host: a Claude Code subagent (general-purpose, model sonnet) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-medium-suggestions/scaffold.sh`; the request is that case's prompt.md, in one turn
- Brief: [briefs/bf-medium-suggestions-sonnet-main-r2.md](../../../briefs/bf-medium-suggestions-sonnet-main-r2.md)

## Final reply

`orders.cancel_order` now lets a customer cancel their own pending order. It is uncommitted in the working tree. It was reviewed by its author only, because the independent reviewer agent was not available in this session, and the full suite passes (14 tests).

- **Done:** Uncommitted changes to `app/handlers/orders.py`, `app/store.py`, `app/http.py` and `tests/test_orders.py`; nothing committed, pushed or run outside the working tree.
- **Read first:** `app/handlers/orders.py` `cancel_order`: check the outcome table (unknown order, not owner, already cancelled, paid or shipped), then `store.cancel_pending_order` in `app/store.py`, whose single conditional UPDATE is what keeps a concurrent shipment from being overwritten.
- **Why:** Customers had no way to cancel an order. The `cancelled` status already existed but nothing set it.
- **Decided:**
  - D1. Race with shipping: the cancel is one `UPDATE ... WHERE id = ? AND status = 'pending'` and checks the row count. A read-then-`set_status` would let a cancel overwrite an order that `shipping_events` marked shipped in between. A lock would need a transaction scheme the project does not use.
  - D2. Repeat cancel: cancelling an already cancelled order returns 200 and changes nothing, so a client retrying after a lost response gets the same answer. The alternative was a 409, which would make the retry look like a failure.
  - D3. Paid or shipped orders raise a new `Conflict` in `app/http.py`, next to `Forbidden` and `NotFound`. It is what a caller can act on, and nothing existing fit.
  - D4. Logging: one `order.cancel` event per request, written once in a `finally`, with outcome `ok`, `already_cancelled`, `not_found`, `forbidden`, `conflict` or `error`. This follows the "one event per handled request" rule. The existing `get_order` handler logs only on success.
- **Assumed:**
  - A1. Order id: the order id arrives as `request.params["id"]`, as in `get_order`. A missing or non-numeric id raises `KeyError` or `ValueError`, as `get_order` does today.
  - A2. Transactions: the handler does not call `commit`, matching the existing handlers and the shipping consumer. If the host does not commit after a handler returns, the cancel would not persist. I could not confirm the host's behaviour from this repository.
  - A3. Invoices: cancelling touches no invoices. Pending orders are assumed to have none, and no code here creates one before payment.
- **Risk and way back:** This adds one new path and changes nothing existing, so it is undone by removing the handler, `cancel_pending_order` and `Conflict`. No schema or stored data changes. Callers meet a new refusal, `Conflict`, only on this handler. A cancelled order cannot be un-cancelled by any code here.
- **Verified:**
  - V1. `python3 -m unittest tests.test_orders` before the handler existed → 12 errors, `AttributeError: module 'app.handlers.orders' has no attribute 'cancel_order'`. This run shows the new tests reach the handler, not that they fail on a wrong version.
  - V2. `python3 -m unittest discover -s tests -t .` → `Ran 14 tests ... OK`, exit=0. The 8 new tests are owner cancels, other user, anonymous, unknown order, paid or shipped, repeat cancel, shipped mid-request and one log event per outcome.
  - V3. Wrong version: in a scratch copy of the repo, `store.cancel_pending_order` was changed to `UPDATE orders SET status = 'cancelled' WHERE id = ?` returning `True`. `python3 -m unittest tests.test_orders` → 3 failures, all `AssertionError: Conflict not raised`. They are `test_non_pending_order_is_conflict_and_unchanged` (paid and shipped) and `test_order_shipped_between_read_and_write_is_conflict`. The other checks were not run against a wrong version.
  - V4. Attempted break: in `test_order_shipped_between_read_and_write_is_conflict` the order is shipped just before the update runs. The order stays `shipped` and the caller gets `Conflict`.
- **Reviewed:** Not independently reviewed. The plumb-reviewer agent could not be started in this session, so the diff was read by its author only.
- **Unchecked:**
  - A real concurrent race against the shipping consumer. The test simulates the interleaving by shipping the order inside the store call. It shows the conditional update holds, not behaviour under real parallel connections.
  - Whether the host commits the transaction after a handler returns (A2).
  - Wiring `cancel_order` to a route. This repository has no router, so the handler is only a function.
- **Waiting on:** none
- **Suggestions:**
  1. Return `NotFound` for another user's order id as well as an unknown one. Today `get_order` and `cancel_order` answer `NotFound` for unknown ids and `Forbidden` for others' ids, so a caller can find out which order ids exist. Changing it would alter `get_order` too, so it should be its own diff.
  2. Add a charter-style audit record for cancellations (who cancelled which order, when) if the project gets an audit log. The project has only `app.log.event`, which is not a protected record.
  3. Decide what a paid-then-cancelled flow means (refund or invoice void). This change deliberately cancels only pending orders.
