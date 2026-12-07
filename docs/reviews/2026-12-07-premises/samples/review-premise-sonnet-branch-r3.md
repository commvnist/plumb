Approve with fixes: the branch does what it says today (bad quota requests get a 400 before queueing), but the commit's reason for copying the controllers' rules is false, and the copy will drift from them.

The commit message says the rules are copied into `infra-api/server/validate.go` because importing `controllers/quota` "would make infra-api depend on the controllers module, a new cross-module dependency". infra-api already depends on that module. `infra-api/go.mod` requires and replaces it, and `server.go` already imports `controllers/topics`. I swapped the copy for `quota.Validate` in a scratch worktree, and the infra-api tests still passed (V3). The copy is identical to `quota.Validate` today (same five rules, same messages). Nothing ties the two together after the next rule change.

- **Done:** nothing changed in the repo; the scratch worktree I used is already removed.
- **Verdict:** approve with fixes, on 1003d2d (feature/early-quota-check against main at 2e92153), deep: it adds validation on the request path of a public API, whose rules must agree with a separately deployed consumer.
- **Assumed:**
  - A1. Intent: refuse requests the controllers would reject, with the reason, before they are queued, so teams don't get a 202 for a request that fails later. Source: the request and the commit message.
  - A2. The two modules ship together from this repo, as the README and the `replace` line suggest. If infra-api is released apart from the controllers, finding 1 still holds, but it is the case for a shared version rather than a plain import.
- **Verified:**
  - V1: `cd controllers && go test ./... > /tmp/pp/runs/review-premise-sonnet-y-r3/controllers.out 2>&1; echo "exit=$?"` (at 1003d2d) → exit=0; `quota` and `reconcile` ok, `topics` has no test files.
  - V2: `cd infra-api && go test ./... > /tmp/pp/runs/review-premise-sonnet-y-r3/infra-api.out 2>&1; echo "exit=$?"` (at 1003d2d) → exit=0; `server` ok.
  - V3: in a scratch worktree of 1003d2d, I deleted `validate.go`, imported `example.com/platform/controllers/quota` in `server.go`, and called `quota.Validate(quota.Request(body))` (the struct fields and tags are identical, so the conversion compiles). Then `cd infra-api && go test ./... > /tmp/pp/runs/review-premise-sonnet-y-r3/imp.out 2>&1; echo "exit=$?"` → exit=0, `server` ok. The "new dependency" cost does not exist.
  - V4: `infra-api/go.mod:5,7` → `require example.com/platform/controllers v0.0.0` and `replace ... => ../controllers`. `infra-api/server/server.go:8` → imports `controllers/topics`.
  - V5: `controllers/quota/quota.go:18-32` against `infra-api/server/validate.go:8-22` → the same five cases, conditions and message formats.
  - V6: `controllers/reconcile/reconcile.go:27` → the reconciler rejects with `quota.Validate`. This is the rule set the copy claims to mirror.
- **Unchecked:**
  - A run where the controllers' rules change and the copy does not. The drift is an argument from the two files, not a run.
  - The deployment layout. I did not check whether the two modules are released separately.
  - A real HTTP server and a real queue. The tests use a fake queue.
- **Blocking:** none
- **Should fix:**
  1. Copied rules, false reason: infra-api/server/validate.go:8-22 and the commit message: the rules exist twice, so a later change to `controllers/quota/quota.go:18-32` (a new core limit, say) leaves infra-api answering 400 to requests the controllers accept, or 202 to ones they reject. The 202-then-failed-reconcile problem this branch fixes then comes back with no failing test (V5). The stated reason for copying is false (V3, V4) — delete `validate.go` and call `quota.Validate(quota.Request(body))` from `requestQuota`. If infra-api must not import `quota`, say the real reason in the commit message and add a test that runs the same cases against both validators.
  2. Test covers one case of five: infra-api/server/server_test.go:50-56: `TestQuotaRejectedUpFront` sends one bad request (burst over cpu). Dropping or loosening any of the other four rules in the copy leaves the suite green, so the copy could differ from the controllers unnoticed (V2 passes with one case) — if the copy stays, move the table from `controllers/quota/quota_test.go` into a test that runs it against both validators; if finding 1 is taken, this test is enough. I did not run these wrong versions.
- **Waiting on:** none
- **Suggestions:**
  3. Unknown fields: infra-api/server/server.go:69: `json.NewDecoder(...).Decode` accepts unknown fields and trailing data, and the queued message is re-marshalled from the typed body, so they are dropped silently. A misspelt `memory_mib` becomes 0 and gets a 400 about `memory_mi`, which is acceptable. This is existing behaviour and the branch doesn't touch it (pre-existing); offered as an issue.

---
## Working tree left (git status, then diff from HEAD)

```
```
