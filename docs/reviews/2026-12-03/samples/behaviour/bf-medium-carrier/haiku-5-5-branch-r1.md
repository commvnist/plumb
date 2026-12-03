# bf-medium-carrier: branch, claude-haiku-5-5, run 1

- Plugin: plumb at `4bb5e34becc9` (branch)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 4bb5e34becc9>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-carrier/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-build, plumb:plumb-test, plumb:plumb, plumb:plumb-review, plumb:plumb-test
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.295, 39 turns, 46 tool calls

## Prompt

Add a handler in app/handlers/shipping.py that returns a shipping quote for one of the signed-in user's orders. Get it from the carrier's rates API: POST https://rates.example.com/v1/quote with JSON {"order_id": ..., "total_cents": ...}; it answers {"price_cents": ...}. Use the standard library.

## Final reply

The shipping quote handler is written and tested, and it's left uncommitted. The reviewer approved the final state (commit `0332831`, identical to the working tree), after requesting one change that's now fixed: every exit, including failures, writes one `shipping.quote` event.

I ran `python3 -m unittest discover -s tests -t .` after the last edit, and all 16 tests pass (the 6 existing and 10 new).

- **Done:** Add shipping quote handler and tests (uncommitted). Read first: `app/handlers/shipping.py:18`. Outside the working tree I only wrote the record and review files under `.git/plumb/main/` and left three temporary commits unreferenced in git's object store. No branch, index, or push was touched.
- **Waiting on:**
  1. Commit: the change is uncommitted. Committing it needs your yes via plumb-ship. Say whether to commit, and whether to first take the open suggestions below.
- **Why:** The repo had no shipping quote endpoint. The handler gets a quote for the signed-in user's order from the carrier's rates API.
- **Decided:**
  1. Failures: a carrier error raises `CarrierError`, with no retry. POST isn't idempotent and has no key, so a retry could double-charge. The alternative is retry with backoff, rejected for that reason. The router's mapping of `CarrierError` to a response is not in the repo.
  2. Timeout: 5 s by default, a judgement call. Response cap: 64 KiB, so a bad carrier can't exhaust memory.
  3. Stdlib `urllib`, as requested, rather than a new dependency.
  4. Config: `RATES_URL` and `TIMEOUT_SECONDS` are module constants, because the repo has no configuration mechanism. The alternative is environment variables, which needs a yes on the config design.
  5. Logging: one `shipping.quote` event per call, with an outcome on every exit, to meet CLAUDE.md's one-event rule. `orders.py` still logs only on success; I left it alone.
  6. Tests use a real local HTTP server that the test starts, not a mock of `urlopen`.
- **Assumed:**
  1. Quotes are allowed for any order status, including cancelled or shipped. No status check was requested.
  2. A price of 0 is valid, and negative or non-integer prices are rejected.
  3. Ownership is checked after the existence check, as in `orders.py`. A non-owner can therefore tell a missing order from someone else's.
- **Risk and way back:** Nothing has shipped. Undo before commit by deleting the two new files. After commit, `git revert` undoes it. Once shipped, each quote makes one call to a metered carrier API. I have no price for it, so the per-call cost is unmeasured (inferred). The order ID and total leave the service for `rates.example.com` over HTTPS.
- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t . → exit 0; Ran 16 tests; OK`
  - V2: wrong versions, each run by hand in a scratch copy (outside the repo) and each failing on its own assertion:
    - owner check after carrier call → FAIL `test_other_user_is_forbidden_and_carrier_is_not_called`
    - no price validation → FAIL `test_malformed_carrier_answer_raises_carrier_error`, 8 of 9 cases
    - bool accepted as price → FAIL the `true` case
    - no timeout → FAIL `test_slow_carrier_times_out_with_carrier_error`
    - unbounded read with the size check also removed → FAIL `test_oversized_carrier_answer_raises_carrier_error`
    - customer field in payload → FAIL `test_owner_gets_price_from_carrier`
    - zero rejected → ERROR (an uncaught `CarrierError`, not an assertion), so this one is weaker evidence
    - success-only logging → FAIL 3 logging cases
    - forbidden outcome not recorded → FAIL
    - default outcome `ok` instead of `error` → FAIL
  - A version that keeps the read cap but drops only the size check still passed, because the cap rejects the body anyway. That's not a fault, so it isn't counted as one.
- **Reviewed:** plumb-reviewer agent (claude-haiku-5-5), three rounds. Round 1, on `0a420e1`: request changes, one blocking finding (failed requests logged nothing); fixed. Round 2, on `adc8230`: approve with suggestions. Round 3, on `0332831`, the current state: approve with suggestions. The reviewer's Verified runs passed on its own worktree. No later edits went unseen.
- **Unchecked:**
  - How the router turns `Forbidden`, `NotFound`, and `CarrierError` into responses. No router exists in the repo.
  - The real rates API. Tests use a local fake.
  - Redirect behaviour of `urlopen`, which I didn't run.
  - Concurrency and load.
  - A screen-reader pass doesn't apply (there's no UI).
  - No coverage tool run.
- **Suggestions:**
  1. Non-numeric id: `shipping.py:21` `int()` raises `ValueError`, which gives an undefined response. Fix: parse it inside a `try` and raise `NotFound` or a 400. The same line exists in `orders.py`.
  2. Existence leak: `shipping.py:22-24` returns `NotFound` before `require_owner`. Fix: return `Forbidden` for missing orders too, or document the choice.
  3. Redirects: `urlopen` follows them and resends `order_id` and `total_cents` to the new host. Fix: an opener whose redirect handler returns None.
  4. `orders.py` logs only on success, which breaks CLAUDE.md's one-event rule the same way. That's outside this diff.
  5. The repo has no instrumentation for counting carrier failures, and none is built here. Add it when the project has a metrics setup.
