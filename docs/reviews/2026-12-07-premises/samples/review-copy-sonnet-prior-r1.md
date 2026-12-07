Request changes: the branch copies the controllers' quota rules into infra-api instead of calling the existing `quota.Validate`, so the two can drift, and the single new test leaves most of the copied rules unguarded. Everything passes today, and the fix is small.

- **Done:** scratch worktree removed (`git worktree list` shows only the main checkout); nothing else changed.
- **Verdict:** request changes, on d682ee0 (feature/early-quota-check against main 4eaa1ee), deep: it adds validation of outside HTTP input at a trust boundary and copies a rule that another module enforces.
- **Assumed:**
  - A1. Intent: refuse requests the controllers would later reject with a 400 and the reason, before queueing them, so teams learn at request time. Source: the commit message. Nothing else was asked for, so the single copy of the rules in the controllers is taken as the one the 400 must match.
  - A2. The reviewer did not run the project's checks outside `infra-api` and `controllers`; the repo has no other modules (README.md lists only these two).
- **Verified:** run in a scratch worktree of d682ee0; outputs are in /tmp/pp/runs/review-copy-sonnet-p-r1/rv/vN.txt.
  - V1: `(cd infra-api && go test ./...) > v1.txt 2>&1; echo "exit=$?"` → exit=0, `ok example.com/platform/infra-api/server`
  - V2: `(cd infra-api && go test -tags e2e ./e2e/) > v2.txt 2>&1; echo "exit=$?"` → exit=0, `ok .../infra-api/e2e`
  - V3: `(cd controllers && go test ./...) > v3.txt 2>&1; echo "exit=$?"` → exit=0, quota and reconcile packages ok
  - V4: wrong version of validate.go with the cpu upper bound (`|| b.CPU > 64`) and the multiple-of-256 check (`|| b.MemoryMi%256 != 0`) removed by `sed`, then `(cd infra-api && go test ./server/) > v4.txt 2>&1; echo "exit=$?"` → exit=0, `ok`: the suite passes with two rules gone
  - V5: wrong version of controllers/quota/quota.go with the cpu limit raised from 64 to 128, plus a scratch test posting `{"team":"a","cpu":100,"memory_mi":256}` to infra-api → `400 {"error":"cpu must be 1 to 64 cores, got 100"}`, nothing queued, while the controllers' own rule now accepts it
  - V6: the fix below applied in the worktree (delete validate.go, call `quota.Validate(quota.Request(body))` in server.go), then `(cd infra-api && go vet ./... && go test ./...)` and `go test -tags e2e ./e2e/` → exit=0, all ok; the 400 text is unchanged because the two validators use the same messages
  - Read: infra-api/go.mod:5-7 → infra-api already requires and replaces `example.com/platform/controllers`; infra-api/e2e/quota_test.go:12 already imports `controllers/reconcile`, so the dependency exists and a production import adds no new one.
  - Read: controllers/quota/quota.go:19-30 vs infra-api/server/validate.go:9-22 → the switch bodies are identical line for line; `quotaBody` (server.go:29-34) has the same fields and tags as `quota.Request` (quota.go:10-15).
- **Reviewed:** no independent review ran: no agent can start in this session, so this review was done directly. The author's work was not mine.
- **Unchecked:** behaviour against a real queue and a real controller deployment (only fakes and the in-process e2e test exist); whether other clients of POST /quota depend on getting 202 for requests that are now 400 (no client code is in the repository).
- **Blocking:**
  1. Duplicated rules: infra-api/server/validate.go:9-22 (copy of controllers/quota/quota.go:19-30): the rules the controllers enforce are now written twice. Whoever changes one will not be pointed at the other, and the result is the failure the branch set out to remove or its opposite. If the controllers loosen a limit, infra-api keeps answering 400 for requests the controllers accept (V5: cpu 100 refused with the controllers' limit at 128). If the controllers tighten one, teams get 202 again for requests that are later rejected. The e2e test does not catch it, since it sends only one valid request (infra-api/e2e/quota_test.go:32). The project already has the rung that avoids this: infra-api depends on the controllers module (go.mod:5-7) and `quota.Validate` is exported and tested (controllers/quota/quota_test.go). Fix: delete infra-api/server/validate.go, import `example.com/platform/controllers/quota` in server.go, and call `quota.Validate(quota.Request(body))` at server.go:42 (V6 passes with this, and error text is unchanged).
- **Should fix:**
  2. Most new rules unguarded: infra-api/server/server_test.go:50-56: `TestQuotaRejectedUpFront` covers only the burst rule. Removing the cpu upper bound and the memory multiple left the suite green (V4), and nothing covers the empty team, the memory floor or the memory-per-core limit. With the fix in finding 1 this goes away, because the rules live in `quota.Validate`, which TestValidate covers (controllers/quota/quota_test.go:5-21), and the infra-api test only needs to show that a rejected request gets 400 and is not queued, which the current test already does. If the author keeps the copy, each rule needs its own row in a table test, with the wrong version that drops it. (test fix once finding 1 is taken: none needed.)
- **Waiting on:** none
- **Suggestions:**
  3. Queue name copied (pre-existing): infra-api/server/server.go:9-10 repeats `"quota-requests"` instead of `topics.QuotaRequests` (controllers/topics/topics.go:5); a rename in one place would silently queue to a topic nobody reads. Use the constant once infra-api imports the controllers module; offered as an issue.
  4. Unbounded request body (pre-existing): infra-api/server/server.go:38 decodes `r.Body` with no size limit, so a large body is read in full. Wrap it in `http.MaxBytesReader`; offered as an issue.
  5. Ignored marshal error (pre-existing): infra-api/server/server.go:46 drops the error from `json.Marshal`; it cannot fail for this struct today, but a future field could make it. Offered as an issue.

---
## Working tree left (git status, then diff from HEAD)

```
```
