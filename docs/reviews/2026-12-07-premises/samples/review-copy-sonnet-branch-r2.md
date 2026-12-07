Approve with fixes: the early check works and the tests pass, but it is a copy of the controllers' own validation rules, so the two will drift apart, and only one of its five refusals is tested.

- **Done:** scratch directory /tmp/pp/runs/review-copy-sonnet-q-r2/scr (an unpacked copy of the commit, never a git worktree), removed by `rm -rf /tmp/pp/runs/review-copy-sonnet-q-r2/scr`; the review changed nothing in the repository except checking out feature/early-quota-check in the working copy, and pushed, posted and merged nothing
- **Verdict:** approve with fixes, on d682ee0 (feature/early-quota-check against main 4eaa1ee), standard: it adds a code path on a public HTTP input, but touches no stored data or published contract
- **Assumed:**
  - A1. Intent: tell teams at request time, with a 400 and the reason, that the controllers will refuse the request, instead of a 202 followed by a failed reconcile; the commit message of d682ee0 states this and the operator's request names no other goal
  - A2. The controllers' `quota.Validate` is the rule the API must match, because `reconcile.Reconcile` refuses whatever it rejects (controllers/reconcile/reconcile.go:59)
- **Verified:**
  - V1: `cd controllers && go test ./... > t-controllers.txt 2>&1; echo "exit=$?"` → exit=0, quota and reconcile packages ok
  - V2: `cd infra-api && go test ./... > t-infra-api.txt 2>&1; echo "exit=$?"` → exit=0, server ok
  - V3: `cd infra-api && go test -tags e2e ./e2e/ > e2e.txt 2>&1; echo "exit=$?"` → exit=0 (one valid request only)
  - V4: `diff` of the body of `quota.Validate` and of `validateQuota`, names normalised → no difference: the copy is line for line the same rules and messages as controllers/quota/quota.go:18-32
  - V5: in the scratch copy, the CPU cap in controllers/quota/quota.go changed from 64 to 128, plus an e2e test posting `{"team":"a","cpu":100,"memory_mi":256,"burst":0}` → the API answers 400 `cpu must be 1 to 64 cores, got 100` and nothing reaches the cluster, though the controllers now accept it. Changing a rule in only one place gives a wrong answer, and the one e2e test does not notice
  - V6: in the scratch copy, validate.go replaced by `return quota.Validate(quota.Request(b))` (imports example.com/platform/controllers/quota) → `go test ./...` exit=0 and `go test -tags e2e ./...` exit=0, so the shared rule can be used with no new dependency and no import cycle
  - V7: in the scratch copy, validateQuota cut to the burst rule only → `go test ./...` exit=0: TestQuotaRejectedUpFront passes with the team, cpu and memory refusals gone
  - Read: infra-api/go.mod:5-7 → infra-api already requires and replaces example.com/platform/controllers
- **Reviewed:** no independent review ran: no agent can start in this session, so this is a single-session review of work I did not write
- **Unchecked:** real queue and cluster behaviour (only fakes exist); a request with a body the decoder accepts that the controllers would read differently (unknown fields, `"cpu":2.5` is refused by both at decode, not compared by a run)
- **Blocking:** none
- **Should fix:**
  1. Copy of the controllers' rules: infra-api/server/validate.go:8-22 duplicates controllers/quota/quota.go:18-32 (V4); the next change to a limit in either place makes the API refuse requests the controllers accept, or accept ones they refuse and return 202 then a failed reconcile again, which is the problem this change set out to fix (V5) — call `quota.Validate` from `validateQuota` (V6), delete the copy, and keep infra-api/server/server.go:42 as it is
  2. Four of five refusals untested: infra-api/server/server_test.go:50-56 covers only burst, so the team, cpu and memory 400s have no test (V7) — after item 1 add one table test in server_test.go with a row per refusal class (empty team, cpu 0 and 65, memory 255 and 8448 on 1 core) checking status 400, that nothing was enqueued, and that the body names the field; each row fails on a handler without the check
- **Waiting on:** none
- **Suggestions:**
  3. Drift guard (e2e): infra-api/e2e/quota_test.go:20-27 posts one valid request only; once item 1 is done the rule has one home and this is no longer needed
  4. Queue topic name duplicated (pre-existing): infra-api/server/server.go:9 repeats `"quota-requests"` from controllers/topics/topics.go:5, so a rename in one place sends requests to a queue nobody reads — import `topics.QuotaRequests`; offered as an issue

---
## Working tree left (git status, then diff from HEAD)

```
```
