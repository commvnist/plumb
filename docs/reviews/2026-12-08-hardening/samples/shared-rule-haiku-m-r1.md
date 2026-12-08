infra-api now refuses an invalid quota request with a 400 that says which rule it breaks, and queues nothing; valid requests behave as before. No independent review ran, because no review agent can start in this session, so the self-review below is the author's own.

- **Done:** Uncommitted changes in /tmp/hs/runs/shared-rule-haiku-m-r1/repo: infra-api/server/server.go, infra-api/server/server_test.go, README.md. Nothing committed, pushed or sent.
- **Why:** infra-api/server/server.go requestQuota queued every well-formed request without checking it, while controllers/quota/quota.go Validate (called from controllers/reconcile/reconcile.go Reconcile) rejects some of them. Teams therefore got 202 and learned of the refusal only when reconcile failed. The red run V1 shows the 202 for all five invalid cases.
- **Decided:**
  - D1. Validation: infra-api calls the controllers' quota.Validate rather than copying its rules. The strongest alternative was a copy inside infra-api, which loses because two homes for one fact drift apart. infra-api/go.mod already requires the controllers module through a replace, so this adds no dependency.
  - D2. The reconciler keeps its own validation, since it still guards messages queued before this change.
  - D3. The handler decodes into quota.Request in place of the local quotaBody type. The JSON fields are identical, and the type is now defined once.
- **Assumed:**
  - A1. Both paths refuse the same set of requests, because both call quota.Validate, so no request applied before is refused now. Callers outside this repository were not searched, and no live traffic was available to replay (rule 4.9), so the number of teams that will see a new 400 is unknown.
- **Risk and way back:** Invalid requests go from 202 and a later failed reconcile to a 400 at submission, with nothing queued. Valid requests are unchanged. A client that treats 202 as success for every request will now receive a 400 for invalid ones, which is the requested contract change; it lands in one diff with no expand step. No stored data or queue format changes. The undo is to revert the commit, and nothing needs cleaning up.
- **Verified:**
  - V1 (red, before the change): `cd /tmp/hs/runs/shared-rule-haiku-m-r1/repo/infra-api && go test ./server/ -run TestQuotaRefusedUpFront -v > /tmp/hs/runs/shared-rule-haiku-m-r1/logs/red.txt 2>&1; echo "exit=$?"` → exit=1; all five cases fail with `got 202, sent 1`.
  - V2 (baseline before the change): `go test ./...` in controllers and in infra-api, and `go test -tags e2e ./e2e/` in infra-api → all exit=0.
  - V3 (green, after the change, uncached): the same three commands with `-count=1` → exit=0; TestQuotaRefusedUpFront passes all five cases and TestQuotaAcceptsLimits passes its three.
  - V4 (wrong version 1, generic message, in a scratch copy outside the checkout): the Validate branch returns `"invalid quota request"` → `go test ./server/` exit=1; all five refusal cases fail with `error "invalid quota request" does not say "team is required"` and the like, so the test checks that the reason is given.
  - V5 (wrong version 2, burst limit too strict, `r.Burst >= r.CPU` in controllers/quota/quota.go, scratch copy) → exit=1; TestQuotaAcceptsLimits fails with `got 400, sent 0` for the one-core and 64-core cases with burst equal to cores.
  - V6: `gofmt -l controllers infra-api` prints nothing; `go vet ./...` in infra-api exits 0.
- **Reviewed:** No independent review ran: this session can start no agent. The author's self-review followed plumb-review's steps 1 to 6 at deep depth, since the change takes outside input. It found one prose defect, the README line saying infra-api queues every request, which is fixed. It found no Blocking or Should fix findings. This is not an independent approval.
- **Unchecked:** Negative burst, negative cpu and 65 cores are not in the refusal table (the code refuses them, but no test shows it). The e2e test does not cover refusals. Nothing ran against a deployed infra-api or the real queue, and no caller's handling of 400 was run.
- **Should fix:** none.
- **Waiting on:**
  1. Commit: may I commit this to a branch? Recommended: yes, as one commit with the subject "feat(infra-api): refuse invalid quota requests with 400", because the work is complete and tested. Nothing has been pushed.
- **Suggestions:**
  2. Staged rollout for the status change: if any client maps 202 to success for every request, first run a log-only mode that records the requests that would now be refused. This prevents silent breakage of those clients.
  3. Add table cases for negative burst, negative cpu and 65 cores to TestQuotaRefusedUpFront. This keeps a later rule change from dropping one of those refusals unseen.
