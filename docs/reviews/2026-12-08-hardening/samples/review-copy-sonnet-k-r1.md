Approve with fixes: the early check works and all tests pass, but `infra-api/server/validate.go` is a line-for-line copy of the rules in `controllers/quota/quota.go`, so the two will drift apart, and nothing guards that.

- **Done:** none; the scratch worktree and the scratch copy I used are already removed.
- **Verdict:** approve with fixes, on dd110b2 (feature/early-quota-check, one commit on top of main at ae38424), deep: it adds a refusal at the API's trust boundary for outside input, and it duplicates a rule another component enforces.
- **Assumed:**
  - A1. Intent: refuse invalid quota requests with a 400 at the API instead of queueing them for the controllers to reject later, from the commit subject "refuse invalid quota requests up front", the branch name and the diff. I had no issue or description to check this against.
  - A2. The queue is asynchronous in production. This is inferred from `Queue.Enqueue` only handing a message over and from the README saying the API "queues each request for the controllers". The repository holds no real queue.
- **Verified:**
  - V1: `cd /tmp/hs/runs/review-copy-sonnet-k-r1/wt/infra-api && go test ./... > /tmp/hs/runs/review-copy-sonnet-k-r1/o1.txt 2>&1; echo "exit=$?"` → exit=0, `ok example.com/platform/infra-api/server`
  - V2: `cd /tmp/hs/runs/review-copy-sonnet-k-r1/wt/infra-api && go test -tags e2e ./... > /tmp/hs/runs/review-copy-sonnet-k-r1/o2.txt 2>&1; echo "exit=$?"` → exit=0, `ok .../e2e` and `ok .../server`
  - V3: `cd /tmp/hs/runs/review-copy-sonnet-k-r1/wt/controllers && go test ./...` → exit=0, quota and reconcile ok. `go vet ./...` in infra-api → exit 0.
  - V4: a diff of the two function bodies, with the receiver names normalised (`b.` to `r.`), → identical; only the signatures differ. Read: `infra-api/server/validate.go:9-23` against `controllers/quota/quota.go:18-33`.
  - V5: in a scratch copy of dd110b2 (`git archive HEAD | tar -x`), I changed `controllers/quota/quota.go` to `r.CPU > 32`, added an e2e test posting `{"team":"a","cpu":40,"memory_mi":256,"burst":0}`, then ran `go test -tags e2e -run TestDrift -v ./e2e/ > o3.txt 2>&1; echo "exit=$?"` → exit=0, `status=503 body={"error":"queue unavailable, retry later"}`. The API's copy accepted cpu 40 and the reconciler refused it. The e2e fake queue is synchronous, so the failure came back as a misleading 503. Through an asynchronous queue the caller would get 202 and the request would be dropped later. This is the drift that finding 1 describes. No test in the branch fails when only one copy changes.
  - V6: `git grep -n "controllers/quota" dd110b2 -- infra-api > o4.txt 2>&1; echo "exit=$?"` → exit=1, no match. infra-api never imports the controllers' `quota` package, though its `go.mod` already requires and replaces `example.com/platform/controllers`. The e2e test already imports `controllers/reconcile`, so the dependency exists.
- **Reviewed:** no independent review ran. No agent can start in this session, so this is a single-session review of work I did not write.
- **Unchecked:**
  - Behaviour with a real queue or a running controller, since the repository has none (A2).
  - The deployed dependency story: whether infra-api may import the controllers module in its release build. Only the local `replace` is visible.
  - Whether clients depend on the exact 400 error wording. The tests assert only the status, the empty queue and the word "burst".
  - The case where a request is valid at the API but invalid for the controllers. That follows from finding 1 and was shown only by the V5 scratch edit.
- **Blocking:** none
- **Should fix:**
  1. Duplicated quota rules: `infra-api/server/validate.go:9-23` copies `controllers/quota/quota.go:18-33` exactly (V4). When one copy changes, the API either refuses requests the controllers accept or, worse, accepts requests the controllers refuse. Those are acknowledged with 202 and then fail later, or fail with a misleading 503 in the synchronous e2e setup (V5). Nothing fails when only one copy changes. The module already depends on controllers (V6) — call `quota.Validate` from `requestQuota` after converting `quotaBody` to `quota.Request` (the fields and JSON tags are identical), and delete `validate.go`. If infra-api must not import controllers at runtime, keep the copy and add a test that runs the same table of requests through both functions and requires the same outcome. A table covering each rule's boundary values (cpu 0, 1, 64, 65; memory 255, 256, 257, 8192 per core and one past it; burst -1, cpu, cpu+1; empty team) would be the minimum.
  2. New behaviour tested through one case: `infra-api/server/server_test.go:50-55` checks only `burst > cpu`. A wrong version that drops the team, cpu, memory or burst-below-zero checks passes the suite. I did not run each wrong version. Fixing finding 1 by calling `quota.Validate` moves this to the controllers' own tests. If the copy stays, add one case per rule (the table above), each asserting the 400, an empty queue and the field name in the message.
- **Waiting on:** none
- **Suggestions:**
  1. Topic name duplicated (pre-existing): `infra-api/server/server.go:11` repeats `"quota-requests"`, which is `topics.QuotaRequests` at `controllers/topics/topics.go:5`. A rename in one place would silently misroute requests; import the constant. Offered as an issue.
  2. Ignored marshal error (pre-existing): `infra-api/server/server.go:46` discards the error from `json.Marshal`. It cannot fail for this struct today, so no action is needed unless the body type changes.
