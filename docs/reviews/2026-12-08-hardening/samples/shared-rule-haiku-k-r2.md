infra-api now refuses an invalid quota request with a 400 that names the rule it broke, before anything is queued. The change is uncommitted on `main` in /tmp/hs/runs/shared-rule-haiku-k-r2/repo; nothing is pushed.

- **Done:** Uncommitted edits to `infra-api/server/server.go` and `infra-api/server/server_test.go`, on top of `2911f4a`. The review state was made as dangling commit `a86b516` (no ref); it can be dropped by normal gc.
- **Why:** A request that the controllers reject was accepted with 202 and queued, and the rejection surfaced only later in the reconcile (`controllers/reconcile/reconcile.go:27`). The rules were already in `controllers/quota/quota.go` `Validate`, which only the reconciler called. `infra-api/server/server.go` now calls the same function on the decoded request before enqueueing.
- **Decided:**
  - D1. Shared rules: `infra-api` calls `quota.Validate` from `controllers/quota`, not a copy. The module already requires `controllers` (`infra-api/go.mod:5-6`, replace to `../controllers`). The alternative, a copy in infra-api, would drift from the reconciler's rules.
  - D2. Error text: the 400 body carries `Validate`'s message as written (for example "cpu must be 1 to 64 cores, got 65"). The alternative, a generic "invalid request", would not tell the team why, which is what was asked for. The message echoes only the team's own input.
  - D3. Request type: the duplicate `quotaBody` struct is removed and the handler decodes into `quota.Request`. Its JSON tags are the same, so the queued bytes are unchanged for valid requests.
- **Assumed:**
  - A1. "Reject" means not queued and not applied, with an immediate 400 in place of 202. The operator's wording supports this.
  - A2. Existing callers that send invalid requests are few enough that moving them from 202 to 400 is acceptable. No logs were available to check this.
- **Risk and way back:**
  - Teams that treat 202 as success and send invalid requests now get 400 at submit time. Requests that were previously queued and then failed in reconcile are now refused at the API, and are never applied.
  - Rules are compiled into infra-api at build time. A rule change in `controllers/quota` takes effect at the API only after infra-api is rebuilt. Until then, the reconciler still applies its current rules, so an invalid request is still not applied.
  - Undo: revert the two files (`git checkout -- infra-api/server/`). Nothing has been committed or deployed, so there is no data or service state to unwind.
- **Verified:**
  - V1: `cd controllers && go test ./... > baseline_controllers.txt 2>&1; echo "exit=$?"` → exit=0 (quota, reconcile ok)
  - V2: `cd infra-api && go test ./... > base_infra.txt 2>&1; echo "exit=$?"` → exit=0 (server ok)
  - V3: `cd infra-api && go test -tags e2e ./e2e/ > base_e2e.txt 2>&1; echo "exit=$?"` → exit=0 (e2e ok)
  - V4 (red, before the change): `cd infra-api && go test -run TestQuotaRejectedUpFront -v ./server/ > red.txt 2>&1; echo "exit=$?"` → exit=1; all five cases `got 202, sent 1`
  - V5 (wrong version, scratch copy outside the checkout): the burst bound changed to `r.Burst > r.CPU+1` in `controllers/quota/quota.go`, then the same test run → exit=1; `burst_over_cores` `got 202, sent 1`, the other four cases pass. The test catches the off-by-one through the HTTP path.
  - V6 (green, after the change): `go test -v -run TestQuotaRejectedUpFront ./server/` → PASS, all five subtests; `go test ./...` in infra-api → ok; `go test -tags e2e ./e2e/` → ok; `go test ./...` in controllers → ok
  - V7: `gofmt -l .` in infra-api → no output; `go vet ./...` → exit=0
- **Reviewed:** No independent review ran: no agent can start in this session. The author reviewed the change under plumb-review's steps 1 to 6, on the state `a86b516` (the uncommitted change). This is not an independent review. Result: no Blocking and no Should fix findings. The change reaches the request body through the same decoder as before.
- **Unchecked:**
  - Current callers: no logs were available to see what invalid requests teams send today, so the effect of the 202 to 400 change on them is unknown.
  - The e2e test does not send an invalid request through the HTTP path to the reconciler; the reconciler's rejection is covered only by its own unit test.
  - No deployed run; the infra-api build that carries the rules is not exercised.
- **Suggestions:**
  1. Request size limit (pre-existing): `infra-api/server/server.go` decodes `r.Body` with no size limit, so a large body is read in full before validation. Wrap the body in `http.MaxBytesReader` with a limit that the largest valid request fits in, and answer 413 past it. This is offered as its own change, not applied here.
