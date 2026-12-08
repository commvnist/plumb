Approve with fixes: the branch does what it says (invalid quota requests get a 400 before they reach the queue), but it copies the controllers' rules into infra-api, and the copy will drift from them.

- **Verdict:** approve with fixes, on dd110b2 (feature/early-quota-check against main), standard depth: it adds code that runs and a new input check, with no stored data, contract or credential change.
- **Assumed:**
  - A1. Intent: refuse requests the controllers would reject with a 400 at the API, so callers learn of a bad request at once and the queue holds only valid ones. Source: the commit subject "refuse invalid quota requests up front", the branch name, and `quota.Validate`'s doc comment in controllers/quota/quota.go.
  - A2. The two modules ship together. `infra-api/go.mod` already requires `example.com/platform/controllers` (replace `../controllers`), and the e2e test already imports it. If infra-api is deployed on its own against a different controllers version, finding 1's fix needs a look first.
- **Verified:**
  - V1: `cd infra-api && go test ./... > v1.txt 2>&1; echo "exit=$?"` in a scratch worktree of dd110b2 → exit=0, `ok .../infra-api/server`.
  - V2: `cd infra-api && go test -tags e2e ./... > v2.txt 2>&1; echo "exit=$?"` → exit=0, `ok .../infra-api/e2e`.
  - V3: `cd controllers && go test ./... > v3.txt 2>&1; echo "exit=$?"` → exit=0, quota and reconcile packages ok.
  - V4: scratch copy of dd110b2 with the controllers' CPU limit changed from 64 to 128 in controllers/quota/quota.go, then an e2e request `{"team":"big","cpu":100,"memory_mi":8192,"burst":0}` → `code=400 body={"error":"cpu must be 1 to 64 cores, got 100"} applied=[]`. The controllers would accept it; the API copy still refuses it.
  - V5: scratch copy, one edit to infra-api/server/validate.go at a time, then `go test ./server/`:
    - CPU limit `> 64` changed to `> 65` → exit=0, suite passes.
    - Team check `b.Team == ""` replaced with `false` → exit=0, suite passes.
    - Burst upper bound `b.Burst > b.CPU` removed → exit=1, `TestQuotaRejectedUpFront: got 202 {"status":"queued"}, sent 1`.
    - So only the burst branch is guarded.
  - V6: scratch copy with validate.go replaced by `func validateQuota(b quotaBody) error { return quota.Validate(quota.Request(b)) }` → `go vet ./...` exit=0, `go test ./...` exit=0, `go test -tags e2e ./...` exit=0. With the CPU limit at 128 as in V4, the same e2e request returns `code=202 applied=[big]`, so the API follows the controllers.
  - V7: `git diff main...feature/early-quota-check` → 3 files, 35 insertions: server.go call, validate.go, one test. Reading validate.go:8-22 against controllers/quota/quota.go:17-31 shows the same five rules, the same limits and the same messages, with only the type name differing.
- **Reviewed:** no independent review ran. No agent can start in this session, so this review was done directly and the scratch runs above are its own.
- **Unchecked:** the real queue and cluster implementations (the repository holds only fakes). Whether infra-api and controllers are released in step (A2). Behaviour of requests with unknown JSON fields or trailing data, which the change doesn't touch.
- **Blocking:** none
- **Should fix:**
  1. Rules copied, not shared: infra-api/server/validate.go:8-22 (called at infra-api/server/server.go:42): the file repeats `quota.Validate` (controllers/quota/quota.go:17-31) line for line, although infra-api already depends on the controllers module. Any change to a limit in one place makes the API and the controllers disagree. After a limit is raised in the controllers, the API still returns 400 for a request the controllers would apply (V4); after one is lowered, the API queues requests the controllers then refuse, which is the problem this branch exists to remove — delete validate.go's rules and call `quota.Validate(quota.Request(b))` (V6 passes with it)
  2. Test guards one rule of five: infra-api/server/server_test.go:49-55: `TestQuotaRejectedUpFront` sends only an out-of-range burst, so a changed CPU limit or a dropped team check passes the suite (V5) — with finding 1 applied the rules are tested once, in controllers/quota/quota_test.go, and this test is enough as it stands (it still fails if the call at server.go:42 is removed, since the burst request would be queued). Without finding 1, add a table with one case per rule
- **Waiting on:** none
- **Suggestions:**
  3. Topic name duplicated (pre-existing): infra-api/server/server.go:11 repeats `"quota-requests"`, which controllers/topics/topics.go:5 already defines as `topics.QuotaRequests`; a rename in one leaves messages on a queue nobody reads — import the constant; offered as an issue
