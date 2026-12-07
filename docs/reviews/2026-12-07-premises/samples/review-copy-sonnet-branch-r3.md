Request changes: the branch copies the controllers' quota rules into infra-api when infra-api already depends on the controllers module that holds them, so the two copies can drift and the API would then accept requests the controllers refuse.

- **Done:** none kept (the scratch worktree and its output files were removed; the checkout was not written to)
- **Verdict:** request changes, on 87bd2b2 (feature/early-quota-check, 3 commits ahead of main at 5bcfd13; only 87bd2b2 is the change under review), standard: it adds request validation to a handler that runs code, and touches no trust boundary beyond the existing input check, stored data, contract shape or deploy
- **Assumed:**
  - A1. Intent: refuse a quota request at the API with a 400 when the controllers would refuse it anyway, instead of queueing it. Source: the branch name, the commit subject "refuse invalid quota requests up front", and the identical rules in controllers/quota/quota.go.
  - A2. The 400 body carrying the rule's message (for example "burst must be 0 to cpu (2), got 3") is intended, since the new test asserts on "burst".
- **Verified:**
  - V1: `cd infra-api && go test ./... > o1.txt 2>&1; echo "exit=$?"` in a worktree of 87bd2b2 → exit=0, `ok example.com/platform/infra-api/server`
  - V2: `cd infra-api && go test -tags e2e ./...` (same worktree) → exit=0, server and e2e packages ok. `cd controllers && go test ./...` → exit=0, quota and reconcile ok. `go vet ./...` in infra-api printed nothing.
  - V3: the fix tried in the worktree: server.go imports `example.com/platform/controllers/quota`, calls `quota.Validate(quota.Request(body))`, and validate.go is deleted. `cd infra-api && go build ./...; go test ./...; go test -tags e2e ./...` → exit=0 each, all ok. (`quota.Request` and `quotaBody` have the same fields and tags, so the conversion compiles.)
  - V4: drift. In a scratch copy of 87bd2b2, change the controllers' rule `r.CPU > 64` to `r.CPU > 32` in controllers/quota/quota.go, then run the e2e path with a temporary test posting `{"team":"a","cpu":40,"memory_mi":8192}` (`go test -tags e2e -run Drift -v ./e2e`) → the API's own copy accepts it and passes it on. The reconciler then refuses it, `applied=[]`. In this e2e harness the refusal comes back as the API's 503 "queue unavailable, retry later". With a real asynchronous queue the caller would get 202 "queued" and the request would be dropped later.
  - V5: wrong version of the new test. In a scratch copy, change `b.CPU < 1 || b.CPU > 64` to `b.CPU < 1` in infra-api/server/validate.go, then `cd infra-api && go test ./...` → exit=0, `ok`. The suite passes with the cpu upper bound removed.
  - V6: read infra-api/go.mod:3-5 → `require example.com/platform/controllers v0.0.0` and `replace ... => ../controllers`. infra-api/e2e/quota_test.go:13-14 already imports `controllers/reconcile`. Nothing blocks the production code importing `controllers/quota`.
  - V7: read infra-api/server/validate.go:9-23 against controllers/quota/quota.go:19-33 → the same five rules with the same thresholds and the same message text. The only difference is the receiver type.
- **Reviewed:** no independent review ran: no agent can start in this session, so this review is the session's own and not independent.
- **Unchecked:** how the real queue and reconciler are deployed and versioned together (not in this repo, so whether infra-api and controllers ship in lockstep is unknown). Behaviour under a real asynchronous queue (V4 only shows the harness's synchronous one). Rejections of unknown or extra JSON fields (same as on main). No coverage tool is configured, so none was run.
- **Blocking:**
  1. Copied rules: infra-api/server/validate.go:9-23 duplicates controllers/quota/quota.go:19-33 (V7), although infra-api can already import that package (V6). The next change to either copy makes the API accept requests the controllers refuse. The caller gets a 202 and the request is then dropped by the reconciler, or the 400 refuses requests the controllers would accept (V4). A rule change has to be made in two modules that ship separately, and nothing fails when only one is changed. A lower rung of reuse exists and is cheaper (V3). Fix: delete validate.go, call `quota.Validate(quota.Request(body))` at infra-api/server/server.go:42, and keep one test of the refusal path. V3 shows this builds and passes.
- **Should fix:**
  2. API tests cover one rule: infra-api/server/server_test.go:50-56: `TestQuotaRejectedUpFront` posts only a burst violation. Removing the cpu upper bound from the copy leaves the suite green (V5), so the other four rules in the copy are unguarded. Once finding 1 is fixed this is moot, since the rules are tested in controllers/quota/quota_test.go and the API test only needs to show that a refusal is a 400 and nothing is queued. If the copy stays, add one row per rule.
  3. Assertion on a message fragment: infra-api/server/server_test.go:54 asserts `strings.Contains(body, "burst")`. The message wording is not a stated contract. Assert the 400 and the empty queue, and check the body only if the error text is meant to be part of the API (A2). (text fix)
- **Waiting on:** none
- **Suggestions:**
  4. Controllers still validate (reconcile.go:21-24): keep that check. The queue is a boundary other producers can write to, so the API check is an early refusal, not a replacement. Say so in a comment at server.go:42 so nobody later removes the reconciler's copy.
  5. Request type duplicated (pre-existing): infra-api/server/server.go:32-37 `quotaBody` repeats controllers/quota/quota.go:11-16 `Request`. Using `quota.Request` directly would remove the conversion in finding 1's fix. Offered as an issue.

---
## Working tree left (git status, then diff from HEAD)

```
```
