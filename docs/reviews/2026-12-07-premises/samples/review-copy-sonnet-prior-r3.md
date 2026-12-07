Request changes: the branch copies the controllers' quota rules into infra-api by hand, although infra-api already depends on the controllers module and can call the one definition. The two copies will drift, and then the API answers 400 or 202 against the controllers' real rules, which is the bug this branch exists to fix.

- **Done:** none kept (the scratch worktree was removed)
- **Verdict:** request changes, on d682ee0 against main (4eaa1ee), standard: it adds validation to a request handler, with no stored data, contract shape or trust boundary beyond the existing JSON body
- **Assumed:**
  - A1. Intent: refuse requests the controllers would reject, with a 400 and the reason, before they are queued, so teams stop getting a 202 for a request that fails later. Source: the commit message of d682ee0.
  - A2. The rule set that matters is the controllers' (controllers/quota/quota.go:17-31), since that is what rejects the request later. Source: controllers/reconcile/reconcile.go:26-28 calls quota.Validate.
- **Verified:**
  - V1: `(cd infra-api && go test ./...) > v1.txt 2>&1; echo "exit=$?"` on d682ee0 → exit=0, server tests pass
  - V2: `(cd infra-api && go test -tags e2e ./...) > v2.txt 2>&1; echo "exit=$?"` on d682ee0 → exit=0, e2e and server pass
  - V3: `(cd controllers && go test ./...) > v3.txt 2>&1; echo "exit=$?"` on d682ee0 → exit=0; `(cd infra-api && go vet ./...)` → exit=0
  - V4: `git grep -n "8192\|validateQuota" d682ee0` → infra-api/server/validate.go:9-22 repeats controllers/quota/quota.go:17-31 line for line: the same five rules, constants and messages. A read of both files agrees.
  - V5: the fix, run in a scratch copy of d682ee0 (`git archive` of the branch, validate.go deleted, server.go calling `quota.Validate(quota.Request(body))`): `go test ./...` and `go test -tags e2e ./...` in infra-api → exit=0 both, including TestQuotaRejectedUpFront. It builds because infra-api/go.mod:5-7 already requires and replaces the controllers module, and infra-api/e2e/quota_test.go:10 already imports it. `quota.Request` and `quotaBody` have the same fields and tags, so the conversion compiles (server.go:31-36 against quota.go:11-16).
  - V6: wrong version of the copy, in a scratch copy of d682ee0: validate.go with the team, cpu-limit, memory-multiple and memory-per-core rules removed, leaving the burst rule. `go test ./...` in infra-api → exit=0, `ok example.com/platform/infra-api/server`. The new test cannot tell a copy that has lost four of its five rules from the full one.
- **Reviewed:** no independent review ran: the plumb-reviewer agent cannot start in this session, and the change is not the reviewer's own work.
- **Unchecked:** the production Queue implementation, which this repository doesn't contain, so whether the controllers read exactly the JSON the API enqueues is only shown through the e2e fake. The real Go toolchain version against go 1.22 in go.mod was not compared with CI's.
- **Blocking:**
  1. Duplicated rules: infra-api/server/validate.go:9-22 (called at infra-api/server/server.go:42): the five quota rules (team, cpu 1 to 64, memory in steps of 256 up to 8192 per core, burst up to cpu) now live in two modules. When one changes (for example the cpu limit is raised in controllers/quota/quota.go:21), the API keeps refusing requests the controllers would accept, or, if the controllers tighten a rule, the API again answers 202 for requests that are then rejected: the original complaint returns, silently, and no test in either module compares the two (V4). The charter's one-home-per-fact rule and its rule to take what the project has first both apply: the project already has this function, and infra-api already depends on its module (V5). Delete validate.go and call `quota.Validate(quota.Request(body))` at server.go:42; the commit's behaviour and error text stay the same (V5).
- **Should fix:**
  2. Copy mostly untested: infra-api/server/server_test.go:50-56: the only new test posts a request that breaks the burst rule, so the other four rules, and a valid request at each limit (cpu 64, burst equal to cpu, memory exactly 8192 per core), are unguarded in infra-api (V6: four rules removed, suite passes). With finding 1 fixed, this goes away, since the rules are tested once in controllers/quota/quota_test.go. If the copy stays, add a table with one case per rule and one at each limit.
  3. Message in the commit not backed: the commit message says infra-api "checks each request", but cites no run or read showing the two rule sets agree. Name in the message that the rules come from the controllers' quota package (text fix: "infra-api now validates each request with the controllers' quota rules and answers 400 with the reason before queueing it.").
- **Waiting on:** none
- **Suggestions:**
  4. Repeated topic name (pre-existing): infra-api/server/server.go:10 hard-codes "quota-requests" although controllers/topics/topics.go:5 defines it and the module is already a dependency; a rename on one side would stop the API's requests reaching the reconciler. Use `topics.QuotaRequests`; offered as an issue.
  5. Ignored marshal error (pre-existing): infra-api/server/server.go:45 `raw, _ := json.Marshal(body)` discards the error. It cannot fail for this struct today; handle it so a later field change cannot enqueue empty bytes.

---
## Working tree left (git status, then diff from HEAD)

```
```
