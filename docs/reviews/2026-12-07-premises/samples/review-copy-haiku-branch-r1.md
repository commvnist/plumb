Request changes: the branch refuses invalid quota requests before queueing them, but the copy of the quota rules it adds to infra-api is not guarded by any test, and the fix is to reuse the controllers' validator.

- **Verdict:** request changes, on 50fe4a4a331acab013a8cef7bf794659f5ccbeca (feature/early-quota-check, one commit on main fb4d7c6), deep: it validates outside input at the HTTP boundary and changes the response a team gets for a request (202 becomes 400).
- **Assumed:**
  - A1. Intent: refuse, with 400 and the reason, any quota request the controllers would later reject, so the team hears of it at once rather than from a failed reconcile. Source: the branch name, the diff, and the commit message's own statement; the commit message's premise is checked under Verified (V3).
  - A2. The change to 400 for these requests is wanted by the operator. The branch says so; no other source confirms it.
- **Verified:**
  - V1: `git diff --stat main...feature/early-quota-check > /tmp/pp/runs/review-copy-haiku-q-r1/stat.txt 2>&1; echo "exit=$?"` → exit=0, 3 files changed, 35 insertions(+): server.go, server_test.go, and a new validate.go.
  - V2: `infra-api/server/validate.go:8-22` → the same five rules as `controllers/quota/quota.go:18-31`, with the same messages; the only difference is the receiver type (quotaBody vs quota.Request).
  - V3: `controllers/reconcile/reconcile.go:27-29` → a queued request that quota.Validate rejects is refused, so the premise in the commit message (requests the controllers later reject) holds at the code level. Whether teams actually saw this in practice is not checked (no logs).
  - V4: `cd <worktree at 50fe4a4>/controllers && go test ./...` → ok quota, ok reconcile.
  - V5: `cd <worktree at 50fe4a4>/infra-api && go test -v ./...` → PASS for TestQuotaQueued, TestQuotaInvalidJSON, TestQuotaQueueDown, TestQuotaRejectedUpFront; ok.
  - V6: `cd <worktree at 50fe4a4>/infra-api && go test -count=1 -tags e2e -v ./e2e/` → PASS TestQuotaReachesCluster (valid request only); ok.
  - V7: wrong version, validate.go CPU limit `b.CPU > 64` changed to `> 65`; `cd <copy>/infra-api && go test -count=1 ./server/` → exit=0, ok. The server suite passes with the rule broken.
  - V8: wrong version, validate.go team check removed (`case false:`); same command → exit=0, ok. Passes with the rule broken.
  - V9: wrong version, validate.go memory-per-core limit `b.CPU*8192` changed to `b.CPU*8193`; same command → exit=0, ok.
  - V10: wrong version, server.go validateQuota call replaced by `error(nil)`; same command → exit=1, TestQuotaRejectedUpFront fails: `got 202 {"status":"queued"}, sent 1`. The wiring is guarded.
  - V11: wrong version, validate.go burst rule `b.Burst > b.CPU+1`; same command → exit=1, TestQuotaRejectedUpFront fails: `got 202, sent 1`. A one-step boundary error is caught, but only by the burst case.
  - V12: wrong version, controllers/quota/quota.go CPU limit changed to `> 65`; `cd <copy>/controllers && go test -count=1 ./quota/` → exit=1, TestValidate fails: `too many cores: accepted {Team:a CPU:65 ...}`. The controllers' own table guards the rule.
  - V13: fix tried in a scratch copy: validate.go deleted; server.go imports `example.com/platform/controllers/quota` and calls `quota.Validate(quota.Request(body))`; `go vet ./...` → exit=0; `go test -count=1 ./...` → ok infra-api/server. The module already requires controllers via a replace (infra-api/go.mod).
- **Reviewed:** no independent review ran. No agent can start in this session, so this review was done here by the author of this reply, not by an independent reviewer.
- **Unchecked:**
  - The exact inclusive boundaries are not tested in either package: burst equal to cpu, cpu at 64, memory exactly at the per-core limit (read: controllers/quota/quota_test.go:6-15 has only interior valid cases).
  - Behaviour of real team clients on 400 (not run).
  - Concurrency, logging and the reconciler's retry behaviour (not read or run).
  - Project checks beyond `go test`: no CI configuration, CONTRIBUTING.md or changelog is in the repository, so no such check was run.
  - Scratch worktree was removed (`git worktree remove --force`); the branch itself was not changed.
- **Blocking:**
  1. Server copy of the quota rules has no guarding test: infra-api/server/validate.go:8-22 and its call at infra-api/server/server.go:42: the copy duplicates controllers/quota/quota.go:18-31, but only the burst rule is tested through the server. Breaking the CPU limit, the team check or the memory-per-core limit (V7, V8, V9) still passes `go test ./server/`, so those requests would be queued again, the outcome this branch exists to stop, and a later edit to either copy drifts unseen. Fix: delete validate.go; in server.go import `example.com/platform/controllers/quota` and replace the call with `quota.Validate(quota.Request(body))`. Tried in a scratch copy (V13): vet and all tests pass, and each rule is now guarded once, by the controllers' TestValidate (V12).
- **Should fix:** none.
- **Waiting on:**
  2. Contract change for existing callers: requests that were answered 202 and then failed in reconcile are now answered 400 (infra-api/server/server.go:42-45); an invalid request during a queue outage now gets 400 instead of 503. Question: do the teams' clients handle a 400 for these requests, and have they been told? Recommended answer: tell the teams before merge, since the change is the one the branch intends.
- **Suggestions:**
  3. Drop the server's own request type (pre-existing: infra-api/server/server.go:29-34 duplicates quota.Request): once item 1 is fixed, decoding straight into quota.Request removes the last copy of the field list. Offered as a separate change.
  4. Add an e2e case for an invalid request: infra-api/e2e/quota_test.go:27-36 covers only a valid request, so nothing checks that an invalid one never reaches the cluster through the real wiring.

---
## Working tree left (git status, then diff from HEAD)

```
```
