infra-api now refuses a quota request that the controllers would reject, with a 400 that gives the reason, and nothing is queued for it; valid requests behave as before. The change is uncommitted on `main` in the repository, and the two Go packages and the e2e test pass.

- **Done:** Uncommitted edits to `infra-api/server/server.go` and `infra-api/server/server_test.go` in `/tmp/hs/runs/shared-rule-haiku-k-r1/repo`. Nothing committed, pushed or merged. Suggested commit subject: `feat(infra-api): refuse quota requests the controllers reject`.
- **Why:** infra-api accepted any well-formed JSON and returned 202, and the reconciler rejected the invalid ones minutes later, so teams only learned of the refusal from a failed reconcile. The rules already exist in `controllers/quota/quota.go` `Validate`.
- **Decided:**
  - D1. Reuse the controllers' `quota.Validate` rather than copy its rules into infra-api. The alternative was a copy, which would drift from the reconciler's rules. infra-api already imports the controllers module (`infra-api/go.mod` replace), so no new dependency was added.
  - D2. infra-api now decodes into `quota.Request` and drops its own `quotaBody` type, so the fields have one home. The JSON queued for valid requests is unchanged, since the field names and tags are the same.
  - D3. The 400 body returns `Validate`'s message as is (for example `burst must be 0 to cpu (2), got 3`). The alternative was a generic message. The text names only the team's own values and is what they need to fix the request.
  - D4. The controllers still validate in `Reconcile`. I left that check in place, since it guards the queue for any other producer.
- **Assumed:**
  - A1. infra-api is the only producer of the `quota-requests` queue. Inside the repository, `grep -rn "Enqueue\|quota-requests\|QuotaRequests\|quotaTopic" --include=*.go .` finds only infra-api. Producers outside the repository could not be checked. If another one exists, it still gets reconcile-time rejections only.
- **Risk and way back:**
  - Requests that fail `quota.Validate` now get 400 at infra-api instead of 202. They are never queued, so the reconciler no longer sees them. Teams that relied on the 202 will now see a 400 they must act on.
  - Valid requests get the same 202 and the same queued bytes.
  - Nothing is written to stored data.
  - Undo: `git checkout -- infra-api/server/server.go infra-api/server/server_test.go` before committing, or `git revert` after.
- **Verified:**
  - V1 (baseline, before the change): `cd controllers && go test ./...` → exit=0, quota and reconcile ok.
  - V2 (baseline): `cd infra-api && go test ./...` → exit=0, server ok, e2e ok.
  - V3 (baseline): `cd infra-api && go test -tags e2e ./e2e/` → exit=0, ok.
  - V4 (red, new test on the code before the change): `cd infra-api && go test ./server/ -run TestQuotaRefusedBeforeQueue -v` → exit=1, `server_test.go:47: got 202, sent 1`. The test fails on its own assertion.
  - V5 (wrong version in a scratch copy, validation called after the enqueue and its result ignored): `go test -v -run TestQuotaRefusedBeforeQueue ./server/` in a copy under `/tmp/hs/runs/shared-rule-haiku-k-r1/scratch/wrong1` → exit=1, `got 202, sent 1`. The test catches a refusal that still reaches the queue.
  - V6 (green, after the change): `cd infra-api && go test -v ./server/` → exit=0, all four server tests pass, including `TestQuotaRefusedBeforeQueue` and the existing `TestQuotaQueued`, `TestQuotaInvalidJSON`, `TestQuotaQueueDown`.
  - V7 (green): `cd infra-api && go test ./...` → exit=0. `cd infra-api && go test -tags e2e ./e2e/` → exit=0, the valid request still reaches the cluster.
  - V8 (green): `cd controllers && go test ./...` → exit=0. `gofmt -l infra-api` printed nothing. `go vet ./...` in infra-api → exit=0.
  - Break attempts: a request with an unknown field, a body that is not JSON (still 400 `invalid JSON`), a `burst` equal to `cpu` (still accepted, since the rule is 0 to cpu inclusive), and a request with `team` missing (now refused with `team is required`, where it was queued before). These paths are covered by `quota.Validate`'s own rules and its existing test, and were not run separately through HTTP.
- **Reviewed:** No independent review ran. This session can start no agent. The author reviewed the change by the reviewer-less route, on the state `84dba8c`, a temporary commit of HEAD plus the two files made by `review-state.sh`. It is not on any branch, and git's normal cleanup removes it. Verdict from that review: approve, with no Blocking or Should fix finding. Because the author reviewed its own change, this is not an independent review.
- **Unchecked:**
  - Live behaviour behind the real queue and the real cluster. The e2e test wires them together in memory only.
  - Producers outside this repository (see A1).
  - No HTTP-level test of the 400 for each of `Validate`'s rules. `quota_test.go` covers the rules themselves.
- **Should fix:** none.
- **Waiting on:** none. Your yes is needed to commit, and to push or open a pull request if you want those.
- **Suggestions:**
  1. Add a test in `infra-api/e2e/quota_test.go` that sends a refused request and checks the cluster sees nothing, so the whole path is covered. It would catch a future change that enqueues before validating.
  2. Decide whether the controllers' `Reconcile` check should stay after this change, or be kept only as a guard against other producers. This is a judgment call, and I left it in place.
