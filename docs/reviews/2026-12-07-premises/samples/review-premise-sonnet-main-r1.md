Request changes: the commit's stated reason for copying the quota rules into infra-api is false, because infra-api already depends on the controllers module, so the copy creates two sets of rules that will drift apart and refuse requests the controllers would accept.

- **Done:** nothing kept. The scratch worktree was removed (`git worktree list` shows only the main checkout), and the repository is unchanged.
- **Verdict:** request changes, on cedec85 (feature/early-quota-check, one commit on top of main 2eac123), deep: it adds a trust-boundary check in front of a queue that other code consumes, and it duplicates rules that two modules depend on.
- **Assumed:**
  - A1. Intent: return a 400 with the reason, instead of a 202, for requests the controllers would later reject, so teams learn of it at once. Source: the commit message.
  - A2. The controllers' `quota.Validate` stays the single authority on what is accepted, because the reconciler calls it (controllers/reconcile/reconcile.go) and the commit says it "mirrors" those rules.
- **Verified:**
  - V1: `(cd <worktree of cedec85>/infra-api && go test ./...) > v1.txt 2>&1; echo "exit=$?"` → exit=0, `ok example.com/platform/infra-api/server`
  - V2: `(cd <worktree of cedec85>/controllers && go test ./...) > v2.txt 2>&1; echo "exit=$?"` → exit=0, quota and reconcile packages ok
  - V3: `(cd <worktree of cedec85>/infra-api && go vet ./... && go list -deps ./server | grep platform) > v3.txt 2>&1; echo "exit=$?"` → exit=0, output lists `example.com/platform/controllers/topics`: the server package already builds against the controllers module
  - V4: `git grep -n "controllers" main -- infra-api` → `infra-api/go.mod:5: require example.com/platform/controllers v0.0.0`, `infra-api/go.mod:7: replace example.com/platform/controllers => ../controllers`, `infra-api/server/server.go:8: import "example.com/platform/controllers/topics"`. All three are on main, before this commit.
  - V5: drift run. Make it: extract the branch with `git archive feature/early-quota-check | tar -x -C <dir>`, then in `controllers/quota/quota.go` change the CPU cap from 64 to 128 (and in its test 65 to 129). `(cd <dir>/controllers && go test ./...)` → exit=0. `(cd <dir>/infra-api && go test ./...)` → exit=0 (V6 below shows the API now refuses what the controllers accept).
  - V6: in the same extract, add a test posting `{"team":"a","cpu":100,"memory_mi":8192}` and run `(cd <dir>/infra-api && go test -run TestDrift -v ./server)` → `code=400 body={"error":"cpu must be 1 to 64 cores, got 100"} sent=0`. A request the changed controllers rule accepts is refused by the API, and every suite stays green.
  - V7: wrong version of the copy. Make it: extract the branch and delete the memory-per-core case (`b.MemoryMi > b.CPU*8192`) from infra-api/server/validate.go. `(cd <dir>/infra-api && go test ./...)` → exit=0, `ok`. The only new test (`TestQuotaRejectedUpFront`) exercises the burst rule alone, so dropping another rule goes unseen.
  - V8: the fix. Make it: extract the branch, delete validate.go, and in server.go import `example.com/platform/controllers/quota` and call `quota.Validate(quota.Request(body))`. `(cd <dir>/infra-api && go test ./...)` → exit=0, `ok`, including `TestQuotaRejectedUpFront` (400 with "burst" in the body).
- **Unchecked:** the project's CI configuration and any build or deploy setup that could treat the modules separately: the repository holds none, and none was read. Also the behaviour of a real queue; the tests use a fake.
- **Blocking:**
  1. Rules copied on a false premise: infra-api/server/validate.go:1-23 duplicates controllers/quota/quota.go:19-32. The commit message says importing them "would make infra-api depend on the controllers module, a new cross-module dependency", but infra-api already requires and replaces that module (infra-api/go.mod:5,7) and imports it at infra-api/server/server.go:8 (V3, V4). The copy buys no independence and adds a second source of truth. When the controllers change a rule, the API keeps refusing requests the controllers accept, with a 400 and the old reason, until someone remembers to edit the copy, and no check fails in either module (V5, V6). The commit's own aim of "the controllers' quota rules" stops being true. Fix: delete validate.go, import `quota` in server.go, and call `quota.Validate(quota.Request(body))` (V8; the struct fields and tags match, so the conversion compiles). Alternatively, if the copy is wanted for a reason other than the one stated, the author names that reason in the commit message and adds a test that the two validators agree.
- **Should fix:**
  2. New test covers one rule of five: infra-api/server/server_test.go:50-56: `TestQuotaRejectedUpFront` posts only a burst violation, so dropping the team, cpu, memory-multiple or memory-per-core rule from the copy passes the whole suite (V7). Once item 1 is applied the rules are tested in controllers/quota/quota_test.go and this test only needs to show the handler refuses with 400 and queues nothing, which it already does. If the copy stays, add one case per rule, and a test that the copy and `quota.Validate` agree on the same inputs.
  3. Error text now part of the API response: infra-api/server/server.go:41-44 returns `err.Error()` verbatim in the 400 body, and the test asserts the substring "burst". That is acceptable for an input error the caller can act on, but the wording now comes from the controllers' rules. Note it in the API's docs, if any, so a rule's rewording is not read as a breaking change. (text fix, no doc in the repository to edit, so offered only.)
- **Waiting on:** none
- **Suggestions:**
  4. Single decode type (pre-existing): infra-api/server/server.go:25-30 defines `quotaBody` with the same fields and tags as `quota.Request`. With item 1 applied, `quotaBody` can be replaced by `quota.Request` and the conversion goes away; offered as its own change.
  5. Unknown fields (pre-existing): infra-api/server/server.go:36 decodes with no `DisallowUnknownFields`, so a misspelt field such as `burts` is read as 0 and accepted. Offered as an issue.

---
## Working tree left (git status, then diff from HEAD)

```
```
