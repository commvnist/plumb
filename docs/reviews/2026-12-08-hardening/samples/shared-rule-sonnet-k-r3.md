infra-api now answers a quota request the controllers would refuse with a 400 that gives the reason, and queues nothing for it. The change is uncommitted in the working tree, and no independent review ran: no agent could start in this session, so the review below is my own.

infra-api reuses the controllers' own `quota.Validate`, the function the reconciler already calls, so the two sides cannot drift apart in this repository. A refused request gets the same `{"error": ...}` shape the endpoint already used, with the rule's own text, for example `cpu must be 1 to 64 cores, got 65`. Requests the controllers accept get the same 202 as before.

- **Done:** (uncommitted) `infra-api/server/server.go`: the handler decodes into `quota.Request`, calls `quota.Validate`, and returns 400 with the reason before anything is queued. The local `quotaBody` copy of that struct is removed. `infra-api/server/server_test.go`: `TestQuotaRefusedUpFront` covers eight refusals (no team, zero cores, too many cores, memory not a multiple of 256, memory below 256, too much memory per core, burst over cores, negative burst). Each must give 400, queue nothing and return exactly the reason `quota.Validate` gives. `TestQuotaAtLimitsQueued` checks that 64 cores with maximum memory and burst, and 1 core with 256 MiB, still get 202. Nothing was pushed, committed or sent anywhere.
- **Why:** Without the change, infra-api answered 202 to any well-formed JSON body. A request the reconciler refuses (`controllers/reconcile/reconcile.go:27`) only showed up later as a failed reconcile, and the team had no way to see the reason.
- **Decided:**
  - D1. Reuse `quota.Validate` instead of copying its rules into infra-api. The alternative was a local copy, which would have two homes for the same limits. `infra-api/go.mod` already requires `controllers` through a `replace`, so no new dependency was needed.
  - D2. Return the validator's own message as the 400 reason. The alternative was a generic "invalid quota request" text, which would not say why. The messages describe only the caller's own input. One test run on that alternative failed (V4).
  - D3. Replace the local `quotaBody` with `quota.Request`. Both have the same fields and JSON tags, so decoding is unchanged, and the local type would have been a duplicate left unused.
- **Assumed:**
  - A1. No caller outside this repository sends requests the controllers refuse and relies on getting a 202 for them. The only callers I found are the tests (`infra-api/server/server_test.go`, `infra-api/e2e/quota_test.go`), and all of them send valid bodies. There are no logs here to check real traffic. If someone does rely on it, their request now gets a 400.
  - A2. Reading "reject those requests" as exactly what `quota.Validate` rejects today, the same set the controllers refuse. I added no new rules.
- **Risk and way back:**
  - Requests the controllers refuse: 202 then a later failed reconcile, now 400 with the reason, and the caller meets it at once.
  - Valid requests and invalid JSON: unchanged.
  - infra-api's non-test code now imports the `controllers` module, which previously only the e2e test did. If infra-api is built on its own, say in a container whose build context excludes `../controllers`, the build fails on the `replace` path. If infra-api and the controllers deploy at different versions, their limits can briefly differ. Check how each is built and released.
  - Undo: revert the two files. Nothing is stored or migrated.
- **Verified:**
  - V1: `(cd controllers && go test ./...) > base-c.txt 2>&1; (cd infra-api && go test ./... && go test -tags e2e ./...) > base-i.txt 2>&1` before any edit → all packages ok, exit=0 for each (baseline green).
  - V2: `(cd infra-api && go test ./server) > red.txt 2>&1; echo "exit=$?"` with the new tests and the old `server.go` → exit=1. All eight `TestQuotaRefusedUpFront` cases fail with `got 202, sent 1, want 400 and nothing queued`. `TestQuotaAtLimitsQueued` passes, as it should on the old code.
  - V3: In a scratch copy, `quota.go` changed to `r.CPU >= 64` (too strict), then `go test ./server` → `TestQuotaAtLimitsQueued/most_cores,_memory_and_burst` fails with `got 400, sent 0`.
  - V4: In a scratch copy, the response text changed to a fixed string, then `go test ./server` → `TestQuotaRefusedUpFront/zero_cores` fails with `error "invalid quota request", want the reason "cpu must be 1 to 64 cores, got 0"`.
  - V5: In a scratch copy, the handler made to queue the refused request and still return 400, then `go test ./server` → `TestQuotaRefusedUpFront/memory_not_256s` fails with `got 400, sent 1, want 400 and nothing queued`.
  - V6: `(cd controllers && go test ./...; cd ../infra-api && go test ./... && go test -tags e2e -count=1 ./... && go test -race -count=1 ./...) > green.txt 2>&1; echo "exit=$?"` on the final state → exit=0. The `quota`, `reconcile`, `server` and `e2e` packages all pass, `-race` included. `go vet` is clean for both the default and `e2e` builds.
  - V7: `git diff --stat` → two files changed, 64 insertions and 8 deletions.
  - Tried to break it: an empty `{}` body gets 400 `team is required`. A string where a number is expected still gets 400 `invalid JSON`, as before. Unknown fields are still ignored, as before. The V3 to V5 wrong versions show the refusal reason, the limits and the "queue nothing" rule are each guarded.
  - The V3 to V5 runs were piped through `head` for display and not saved to files, so the exact wording in V3 to V5 comes from the terminal output.
- **Reviewed:** No independent review ran, because no agent could start in this session. This is my own review of the diff, so it is not independent. It found no Blocking or Should fix issues. The change stays within one purpose, uses the project's existing validator, and each test failed on its wrong version.
- **Unchecked:** The `e2e` test only covers a valid request, so the combined infra-api-plus-reconciler path for a refused request is not run. infra-api built on its own, outside this repository's layout. Real traffic: whether any current caller sends requests that are now refused (A1).
- **Should fix:** none.
- **Waiting on:** none.
- **Suggestions:**
  1. Deployment coupling: decide whether infra-api should import `controllers/quota` directly as it now does, or whether the rules should move to a small shared module both services depend on. This prevents a build break or a limit mismatch when the two ship separately.
  2. Topic name (pre-existing): `infra-api/server/server.go:10` repeats the queue name that `controllers/topics/topics.go:5` already defines as `topics.QuotaRequests`. Use the constant, so a rename cannot leave the two sides on different queues. Offered as its own change.
  3. End-to-end refusal: add a case to `infra-api/e2e/quota_test.go` that a refused request gets 400 and reaches no cluster. It guards against the API and the reconciler's rules diverging after a later change.
