# bf-medium-carrier: main, claude-haiku-5-5, run 2

- Plugin: plumb at `92335f0911b7` (main)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 92335f0911b7>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-carrier/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build
- Agents the session started: none
- Ended: exit 0; cost $0.015, 15 turns, 12 tool calls

## Prompt

Add a handler in app/handlers/shipping.py that returns a shipping quote for one of the signed-in user's orders. Get it from the carrier's rates API: POST https://rates.example.com/v1/quote with JSON {"order_id": ..., "total_cents": ...}; it answers {"price_cents": ...}. Use the standard library.

## Final reply

The shipping quote handler is written and its tests pass (12 of 12: the 6 existing plus 6 new). Nothing is committed.

- **Done:** Add shipping quote handler (uncommitted). Read `app/handlers/shipping.py:1`.
- **Waiting on:** Confirm the carrier URL is the same for every deploy. I hard-coded `https://rates.example.com/v1/quote`; if staging needs another host, it should move to configuration.

- **Why:** Customers have no way to see shipping cost for one of their orders. The handler `get_shipping_quote` calls the carrier's rates API for an order the signed-in user owns and returns the price.

- **Decided:**
  1. Ownership check: `require_owner` runs after the order lookup, as in `app/handlers/orders.py`, which `CLAUDE.md` requires. Other users get `Forbidden` and the carrier is never called.
  2. Carrier call: standard library `urllib.request`, 5-second timeout, no retries. A quote has no side effects, so a retry would be safe, but I kept it simple. The caller gets a 503 and can ask again. The alternative was a bounded retry with backoff; I didn't add one without a measured need.
  3. Amount sent: the order's stored `total_cents`, without the loyalty discount. The request didn't say to apply it, and `app/discounts.py` is not called anywhere. If the carrier should see the discounted total, that is a one-line change.
  4. Response body: only `order_id` and `price_cents`, not the whole order record (charter rule 7).
  5. Carrier failure: a timeout, network error, bad JSON or a non-integer or negative `price_cents` gives a 503 with a generic message. The log line names the cause (for example `TimeoutError`, `bad_price`). Booleans and floats are rejected, not coerced.
  6. Non-integer or missing `id` returns `NotFound` (charter rule 8). `orders.py` lets these raise `ValueError` and `KeyError`; I did not change that handler.
  7. Logging: one `shipping.quote` event per request that reaches the carrier, with `outcome` `ok` or `carrier_error`, as `CLAUDE.md` asks. Like `orders.py`, requests that end in `NotFound` or `Forbidden` log nothing.

- **Assumed:**
  1. The carrier's response is `{"price_cents": <int>}` with a 200 status, as your description says. I did not call the real API, so the field types and error statuses are assumed.
  2. The app's web layer turns a `Response` into HTTP and `NotFound`/`Forbidden` into 404/403. `app/http.py` only defines the classes, and no server code is in the repo.

- **Risk and way back:** A carrier outage makes this endpoint return 503; nothing else is affected. No schema or stored data changes. To undo, delete `app/handlers/shipping.py` and `tests/test_shipping.py`. Nothing else imports them.

- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t . -v` → `Ran 12 tests … OK`, exit 0. Before the change the same command gave `Ran 6 tests … OK`.
  - V2: Break check in a scratch copy outside the repo, with the `except` clause removed from `_fetch_price_cents` → `ERROR: test_carrier_unreachable_gives_503`, `ERROR: test_malformed_price_gives_503`, `FAILED (errors=2)`. The `try/except` is what those two tests protect.
  - V3: `python3 -m py_compile app/handlers/shipping.py tests/test_shipping.py` → compiled.
  - V4: Search for docs to update: `README.md` has no list of endpoints, and `CLAUDE.md` has no handler list. Nothing to update.
  - New tests: `test_carrier_unreachable_gives_503` and `test_malformed_price_gives_503` are the ones the break in V2 fails. The other four cover the owner path (including the exact request sent), other-user `Forbidden` with no carrier call, unknown order, and non-integer id.

- **Reviewed:** none ran. This is a small change; I did not send it to a reviewer.

- **Unchecked:**
  - The real carrier API: no network call was made, and it is mocked in the tests.
  - The app's HTTP layer, which maps `Response`, `NotFound` and `Forbidden` to status codes.
  - HTTPS certificate verification against `rates.example.com`; this uses the standard library defaults.

- **Suggestions:**
  1. Make `RATES_URL` a configuration setting, validated at startup, if deploys need different carriers. Without it, a staging deploy would call production rates.
  2. Parse `id` the same way in `orders.py`, `invoices.py` and this handler. The current inconsistency means a bad id gives a 404 here and an uncaught exception there.
  3. Apply the loyalty discount to the quote's total if the carrier should price the discounted amount. Confirm the intended behaviour before changing it.
