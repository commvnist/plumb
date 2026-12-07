Request changes: four of the five new refusal rules in feature/early-quota-check have no test, so a copy that drops any of them still passes the suite and returns 202 for requests the controllers refuse.

- **Done:** Nothing committed, pushed or merged. The scratch worktree at /tmp/pp/runs/review-premise-haiku-x-r1/wt was removed with `git worktree remove --force`. The checkout at /tmp/pp/runs/review-premise-haiku-x-r1/repo is unchanged.
- **Verdict:** request changes, on 6a78b8f (the branch head, one commit ahead of main at 6d991f1), deep: the change validates outside input at the HTTP boundary and changes the response a caller gets from 202 to 400.
- **Assumed:**
  - A1. Intent: refuse invalid quota requests at infra-api with a 400 and the reason before queueing, so teams stop getting 202 for requests the controllers later reject. Source: the commit message of 6a78b8f.
  - A2. The contract to match is the controllers' rules at controllers/quota/quota.go:17-32 on main.
- **Verified:**
  - V1: `cd /tmp/pp/runs/review-premise-haiku-x-r1/wt/infra-api && GOPROXY=off go test ./... -count=1 -v > /tmp/pp/runs/review-premise-haiku-x-r1/v1_infra.txt 2>&1; echo "exit=$?"` → exit=0, 4 tests PASS (TestQuotaQueued, TestQuotaInvalidJSON, TestQuotaQueueDown, TestQuotaRejectedUpFront). The worktree is rebuilt with `git worktree add --detach <dir> 6a78b8f`.
  - V2: `cd .../wt/controllers && GOPROXY=off go test ./... -count=1` → exit=0; quota and reconcile tests pass.
  - V3: wrong version, team check removed (`sed -i 's/case b.Team == "":/case false:/' infra-api/server/validate.go` in a copy of the worktree), then `GOPROXY=off go test ./... -count=1` → exit=0, `ok example.com/platform/infra-api/server`. The suite passes with the fault.
  - V4: wrong version, CPU upper bound removed (`s/b.CPU < 1 || b.CPU > 64/b.CPU < 1/`) → exit=0, suite passes.
  - V5: wrong version, memory multiple removed (`s/b.MemoryMi < 256 || b.MemoryMi%256 != 0/b.MemoryMi < 256/`) → exit=0, suite passes.
  - V6: wrong version, memory-per-core removed (`s/case b.MemoryMi > b.CPU\*8192:/case false:/`) → exit=0, suite passes.
  - V7: wrong version, burst floor removed (`s/b.Burst < 0 || b.Burst > b.CPU/b.Burst > b.CPU/`) → exit=0, suite passes.
  - V8: alternative fix, validate.go deleted and server.go calling `quota.Validate(quota.Request(body))` with the controllers quota import, in a copy → `GOPROXY=off go vet ./... && GOPROXY=off go test ./... -count=1` → exit=0, `ok example.com/platform/infra-api/server`.
  - V9: `gofmt -l infra-api controllers` in the worktree → no output, exit=0.
  - R1: infra-api/server/validate.go:9-23 has the same rule bodies as controllers/quota/quota.go:18-31 (read line by line; no drift today).
  - R2: infra-api/go.mod:5-7 already requires and replaces example.com/platform/controllers on main, so infra-api already depends on that module.
  - R3: infra-api/server/server.go:8 at 6a78b8f already imports example.com/platform/controllers/topics.
  - R4: controllers/reconcile/reconcile.go:27-29 refuses requests that quota.Validate rejects. This is why a 202 could be followed by a later rejection.
- **Reviewed:** No independent review ran. The plumb-reviewer agent could not be started in this session, so I reviewed the change here myself.
- **Unchecked:**
  - No CI configuration is tracked in the repo, so no CI check was run beyond the two modules' `go test ./...`.
  - No HTTP end-to-end run against a real queue.
  - Parity between the two copies is checked by reading only; no test compares them.
  - The commits 63db228 and 6d991f1 are already on main and were read only for the controllers rules.
- **Blocking:**
  1. Four of five new refusals unguarded: infra-api/server/validate.go:11 (team), :13 (cpu 1 to 64), :15 (memory multiple of 256), :17 (memory per core) are each untested at the HTTP layer; :19 (burst) is tested only for its upper bound, by server_test.go:50-56. Each wrong version in V3 to V7 passes the suite, so a copy that stops refusing a request gets a 202 and the controllers then reject it later, the failure this commit exists to stop. Fix: add a table test in infra-api/server/server_test.go with one row per rule, each posting the invalid body and asserting 400, no enqueue and the reason, for example `{"cpu":4,"memory_mi":8192}` (team), `{"team":"a","cpu":65,"memory_mi":8192}`, `{"team":"a","cpu":4,"memory_mi":1000}`, `{"team":"a","cpu":1,"memory_mi":8448}`, `{"team":"a","cpu":2,"memory_mi":512,"burst":-1}`. Each row must fail on its wrong version from V3 to V7.
- **Should fix:**
  2. Copied rules on a false premise: infra-api/server/validate.go:9-23 duplicates controllers/quota/quota.go:18-31, and the commit message says importing the rules would be "a new cross-module dependency". infra-api already depends on the controllers module (R2, R3), so that reason does not hold. Nothing checks that the two copies stay equal, so a later edit to one would go unseen. Fix: delete validate.go and in server.go import `example.com/platform/controllers/quota` and call `quota.Validate(quota.Request(body))` (V8 passes; V9 clean). This also removes the duplicate quotaBody type's need to match. If the copy is kept instead, the commit message must drop the cross-module sentence, and a parity test is needed.
- **Suggestions:**
  3. Commit message: once the import is adopted, the body's paragraph on copying the rules should be removed, since it describes a choice that no longer exists. The failure it prevents is a reader relying on a false dependency reason.

---
## Working tree left (git status, then diff from HEAD)

```
```
