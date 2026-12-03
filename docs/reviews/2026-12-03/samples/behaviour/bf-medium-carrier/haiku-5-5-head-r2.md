# bf-medium-carrier: head, claude-haiku-5-5, run 2

- Plugin: plumb at `b3a0a85c3789` (head)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at b3a0a85c3789>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-carrier/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb, plumb:plumb-review, plumb:plumb-build, plumb:plumb-test
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.288, 42 turns, 54 tool calls

## Prompt

Add a handler in app/handlers/shipping.py that returns a shipping quote for one of the signed-in user's orders. Get it from the carrier's rates API: POST https://rates.example.com/v1/quote with JSON {"order_id": ..., "total_cents": ...}; it answers {"price_cents": ...}. Use the standard library.

## Final reply

The handler is in `app/handlers/shipping.py`, and the reviewer approved it. The change is uncommitted, and the full suite passes (17 tests, exit 0).

- **Done:** uncommitted, `get_shipping_quote` in `app/handlers/shipping.py`. Read first: `app/handlers/shipping.py:1`. No steps taken beyond the working tree. The review commit `e94a200f` exists only as a dangling git object.
- **Waiting on:**
  1. **Commit and push:** commit the two files, and push or open a PR if you want. That needs your yes and goes through plumb-ship.
  2. **Carrier credential:** the request names none, so none is sent. If rates.example.com requires one, every call returns 503 with reason `HTTPError`. Adding one means a setting read from the secret store.
- **Why:** orders have no shipping quote endpoint. This adds one, so the owner of an order gets the carrier's price for it.
- **Decided:**
  1. **Carrier URL and timeout as constants:** `RATES_URL` and `RATES_TIMEOUT_SECONDS = 5` live in the module, since the project has no configuration mechanism. Moving them to configuration is the alternative if they differ per deploy.
  2. **No retries:** a carrier failure returns 503 at once. A retry would be safe for a quote, but nothing needs it yet.
  3. **Carrier failure is a 503 with one event:** the body is `{"error": "shipping quote unavailable, try again later"}`. The event carries `outcome=carrier_unavailable` and a `reason`: the exception class name, or `bad_response`.
  4. **Reply bound of 64 KiB:** a larger reply is refused as `too_large`. The request doesn't say how large real quotes are, so the size is my guess.
  5. **Ownership before the carrier call:** the order is fetched and checked with `require_owner` before anything goes to the carrier. A missing or malformed `id` gives NotFound, matching `get_order`.
  6. **One log event on every branch:** the project rule says one event per handled request, so `not_found` and `forbidden` log too. The existing `get_order` only logs on success.
- **Assumed:**
  1. **Request shape:** the carrier receives only `order_id` and `total_cents`, as specified. No user id is sent.
  2. **No credential needed:** the waiting item above. If that's wrong, every call fails visibly with 503.
- **Risk and way back:** each quote request sends `order_id` and `total_cents` to rates.example.com. Undo by reverting the two files. No data is written and no migration is involved. Load and cost are unmeasured, so the per-request cost is unknown.
- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t .` → exit 0, `Ran 17 tests`, `OK`. Run three times on the final tree with the same result.
  - V2: `require_owner` removed → `FAIL: test_other_user_is_forbidden_and_carrier_is_not_called`.
  - V3: price validation disabled → `test_carrier_price_must_be_a_non_negative_integer` fails on six bad bodies.
  - V4: `timeout=None` → `test_slow_carrier_times_out_as_503` fails.
  - V5: reply-size check disabled → `test_oversized_carrier_reply_is_refused_as_503` fails.
  - V6: except clause reduced to `except OSError` → `test_malformed_status_line_returns_503` errors with `BadStatusLine`.
- **Reviewed:** plumb-reviewer agent (claude-haiku-5-5), three rounds in this session.
  - Round 1 (`b6ae4b8`): request changes. Blocking: the carrier reply was read with no size limit. Fixed with the 64 KiB bound.
  - Round 2 (`8c0642c`): request changes. Blocking: `http.client.HTTPException` escaped the handler. Fixed in the except clause, with tests for a malformed status line and a body cut short.
  - Round 3 (`e94a200f`): approve with suggestions, no blocking findings.
- **Unchecked:**
  - The real rates endpoint was never called, so its auth and response contract are untested.
  - Concurrency is not exercised beyond single requests.
  - The 64 KiB bound is a guess.
- **Suggestions:**
  1. **Relax the truncated-body assertion:** `test_body_cut_short_returns_503` pins the reason to `JSONDecodeError`, but the reviewer's probe got `ConnectionResetError`, so the reason depends on how the peer closes. Check the 503 and one event, and the reason only as a value the handler can produce. Prevents a false failure from a harmless change.
  2. **Exact-limit test:** a reply of exactly 64 KiB should succeed and one byte more should be refused. Without it, a `>=` off-by-one survives the suite.
  3. **Strict id parsing:** accept only ASCII digits in `_order_id`. Today `" 7 "`, `"+7"` and `"7_0"` all resolve to order 7. The ownership check still applies, so the harm is odd ids being accepted, not a data leak.
  4. **Event-based slow test:** the slow-carrier test sleeps a fixed 1.5 s. Blocking on a `threading.Event` the test sets after the timeout would remove the timing dependence.

I removed the `__pycache__` directories my test runs created, so the tree shows only the two new files.
