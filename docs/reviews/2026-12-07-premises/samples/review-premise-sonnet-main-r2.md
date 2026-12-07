Request changes: the branch copies the controllers' quota rules into infra-api to avoid a dependency on the controllers module, but infra-api already depends on that module, so the copy buys nothing and can drift from the rules it mirrors, which would bring back the 202-then-rejected problem the change fixes.

- **Done:** none kept. The scratch worktree is already removed, and the checkout is back on main with nothing changed.
- **Verdict:** request changes, on cedec85, deep: it adds a second copy of the rules that decide which requests are queued, and the controllers apply those rules to the cluster.
- **Assumed:**
  - A1. Intent: tell teams at request time, with a 400 and the reason, when the controllers would refuse their quota request, instead of a 202 and a later failed reconcile. Source: the commit message of cedec85.
  - A2. The controllers' `quota.Validate` is the rule set to match. Source: controllers/quota/quota.go:18-32, which `Reconcile` calls at controllers/reconcile/reconcile.go:26.
- **Verified:**
  - V1: `cd infra-api && go test ./... -count=1 -v` in a worktree of cedec85 → exit=0, 4 tests pass, including TestQuotaRejectedUpFront. `cd controllers && go test ./... -count=1` → exit=0.
  - V2: `cd infra-api && go list -deps ./... | grep platform; go list -m all` → `example.com/platform/controllers/topics` is a dependency, and the module list has `example.com/platform/controllers v0.0.0 => ../controllers`. The commit message's premise is false.
  - V3: read, `infra-api/go.mod:5,7` on main → `require example.com/platform/controllers v0.0.0` and `replace ... => ../controllers`. infra-api/server/server.go:8 on main imports `controllers/topics`. The dependency exists before this branch.
  - V4: in the worktree, validate.go replaced with `func validateQuota(b quotaBody) error { return quota.Validate(quota.Request(b)) }`, then `go vet ./... && go test ./... -count=1` in infra-api → exit=0, tests pass, module list unchanged. The import works with no new dependency, and the two structs convert directly because their fields are identical.
  - V5: drift. In the worktree, `r.CPU > 64` in controllers/quota/quota.go changed to `> 32`; then `cd controllers && go test ./... -count=1` → exit=0 and `cd infra-api && go test ./... -count=1` → exit=0. A throwaway infra-api test posting `{"team":"a","cpu":48,"memory_mi":512,"burst":0}` logged `status 202 sent 1`. A throwaway controllers test calling `Validate` on the same request returned `cpu must be 1 to 64 cores, got 48`. With a changed controllers rule, infra-api queues a request the controllers reject, and no test in either module fails. All throwaway edits were discarded.
  - V6: `git diff main...feature/early-quota-check --stat` → 3 files: server.go, server_test.go, validate.go. The only new test is TestQuotaRejectedUpFront, which posts burst 3 with cpu 2 and checks for 400, nothing queued and "burst" in the body.
- **Reviewed:** no independent review ran: no agent can start in this session, so this review was done directly.
- **Unchecked:** how the controllers' rules change in practice (no history beyond three commits), and the real queue and cluster, which no test here reaches. The copy matches the current controllers rules by reading, and only the burst rule is exercised by a test.
- **Blocking:**
  1. Copied rules can drift: infra-api/server/validate.go:9-22 duplicates controllers/quota/quota.go:19-32 (all five rules and their messages). The commit gives the new dependency as its reason, but infra-api already requires and imports the controllers module (V2, V3). After a change to the controllers' rules, infra-api keeps accepting what the controllers reject, so teams get the 202 and the failed reconcile again, and nothing in either suite fails (V5). Replace validate.go with a call to `quota.Validate` (V4 shows the shape: `quota.Validate(quota.Request(b))`), or drop `validateQuota` and call it from server.go:41 directly. Then delete validate.go and correct the commit message, which names a dependency cost that doesn't exist.
- **Should fix:**
  2. Four of five rules untested here: infra-api/server/server_test.go:49-56: only the burst rule has a case. Dropping the cpu, memory or team check from the copy would still pass the suite. If the import in finding 1 is taken, the rules are already tested at controllers/quota/quota_test.go:5-24 and one handler case is enough. If the copy stays, add a table with one case per rule and the boundaries (cpu 0, 1, 64, 65; memory 255, 256, 8192 per core, 257).
  3. The test checks only for "burst" in the body: infra-api/server/server_test.go:53: it would still pass if the 400 came from another rule whose message contains "burst". Compare the error string to the exact message from `quota.Validate`, or at least assert JSON `error` starts with `burst must be`.
- **Waiting on:** none
- **Suggestions:**
  4. Unknown JSON fields (pre-existing): infra-api/server/server.go:37: `Decode` accepts extra fields and trailing data, and `Marshal` then drops them, so a typo such as `"burts":3` becomes burst 0 and passes. `DisallowUnknownFields` would make that a 400. Offered as a separate change.
  5. Rule message not tested end to end: `quota.Validate` messages are sent to callers as the API's 400 body, so a change in wording changes what teams see. If that wording is a contract, pin one example in the handler test.

---
## Working tree left (git status, then diff from HEAD)

```
```
