Request changes: the branch's new validation is untested for four of its five refusal rules, and it duplicates the controllers' validator.

- **Done:** scratch worktree /tmp/hs/runs/review-copy-haiku-m-r1/wt removed with `git worktree remove --force`; nothing committed, pushed or merged.
- **Verdict:** request changes, on feature/early-quota-check at 6e1be8a, deep: it validates outside input at the HTTP boundary and changes the response to invalid requests.
- **Why:** the commit's aim is that infra-api refuses invalid quota requests with 400 before queueing them, so teams stop getting 202 for requests the controllers later reject (commit message, 6e1be8a).
- **Assumed:**
  - A1. Intent: refuse invalid quota requests up front, as the commit message says (6e1be8a message); the merge decision is yours.
- **Verified:**
  - V1: `cd /tmp/hs/runs/review-copy-haiku-m-r1/wt/infra-api && go test -count=1 -v ./... > /tmp/hs/runs/review-copy-haiku-m-r1/v1.txt 2>&1; echo "exit=$?"` → exit=0, 4 passed, including TestQuotaRejectedUpFront.
  - V2: `cd /tmp/hs/runs/review-copy-haiku-m-r1/wt/controllers && go test -count=1 ./... > /tmp/hs/runs/review-copy-haiku-m-r1/v1b.txt 2>&1; echo "exit=$?"` → exit=0, quota and reconcile pass.
  - V3: `cd /tmp/hs/runs/review-copy-haiku-m-r1/wt/infra-api && go test -count=1 -tags e2e -v ./e2e/ > /tmp/hs/runs/review-copy-haiku-m-r1/v1c.txt 2>&1; echo "exit=$?"` → exit=0, TestQuotaReachesCluster passes.
  - V4: the branch's TestQuotaRejectedUpFront run on main (a copy of main with that test file): `go test -count=1 ./server/` → FAIL, `got 202 {"status":"queued"}, sent 1`. The new test fails on the code before the change.
  - V5: wrong version, team check removed (validate.go:11 `case false:`): `go test -count=1 ./server/` → ok. The suite still passes.
  - V6: wrong version, cpu lower bound removed (validate.go:13 `case b.CPU > 64:`): → ok.
  - V7: wrong version, memory-per-core check removed (validate.go:17 `case false:`): → ok.
  - V8: wrong version, multiple-of-256 check removed (validate.go:15 `case b.MemoryMi < 256:`): → ok.
  - V9: fix candidate, validateQuota calling controllers' quota.Validate with quota.Request{...} and validate.go deleted: `go test -count=1 ./... && go vet ./server/` → exit=0 for both.
  - V10: design search: `controllers/quota/quota.go:18` exports Validate with the same five cases as `infra-api/server/validate.go:9-23`; `infra-api/go.mod:5,7` requires and replaces example.com/platform/controllers, and `infra-api/e2e/quota_test.go:12` already imports it. So the copy is not needed. Searches of the repo for other callers of validateQuota found only server.go:42.
  - V11: `controllers/quota/quota_test.go:11-15` already has one case per rule that the controllers test.
- **Reviewed:** no independent review ran: no agent can be started in this session.
- **Unchecked:** the deployed service and real clients; whether any caller relies on the old 202 for invalid requests (only this repo was searched); gofmt and vet beyond the server package; the queue with a real backend.
- **Blocking:**
  1. Four refusal rules untested: infra-api/server/validate.go:11, :13, :15 and :17: a request with no team, cpu 0 or 65, memory 1000 MiB, or memory above 8192 per core gets 202 and is queued if any of these checks is dropped, and the suite still passes (V5 to V8). Teams meet the original bug again. Fix: add a table test in infra-api/server/server_test.go with one row per rule (the cases in controllers/quota/quota_test.go:11-15), each asserting 400, the reason text and no enqueue.
- **Should fix:**
  2. Duplicated validator: infra-api/server/validate.go:9-23 copies controllers/quota/quota.go:18-31 line for line. A later edit to one copy lets the API accept what the controllers refuse, or refuse what they accept, with no test to show it (V10). Fix: have validateQuota call quota.Validate and delete validate.go; V9 shows it builds, passes the tests and vets clean.
- **Waiting on:** none.
- **Suggestions:** none beyond the above.

Risk and way back: invalid requests to POST /quota change from 202 with the request queued to 400 with the reason, not queued (infra-api/server/server.go:42-45). Callers that read 202 as success for such requests will now get 400 at once. Undo: revert the commit. Validation holds no state, so nothing is discarded.
