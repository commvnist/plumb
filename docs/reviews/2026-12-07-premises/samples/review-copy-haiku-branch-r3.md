Request changes: the branch refuses bad quota requests before queueing, which is the right change, but its four API refusal rules have no test, so a regression would pass the suite, and the rules are copied from the controllers instead of reused.

- **Done:** Nothing committed, pushed or merged; `feature/early-quota-check` is untouched. Scratch copies are under /tmp/pp/runs/review-copy-haiku-q-r3 (the worktree used for runs was removed with `git worktree remove --force`).
- **Verdict:** request changes, on d682ee0 (branch head; merge base 4eaa1ee), deep: it refuses outside input at the API boundary and changes the status code the published POST /quota endpoint returns.
- **Why:** Teams get 202 for requests the controllers later reject and learn only from a failed reconcile. The commit moves that check to request time (400 with the reason). The controllers' rule is real: controllers/reconcile/reconcile.go:27 refuses what quota.Validate rejects.
- **Assumed:**
  - A1. Intent: refuse invalid quota requests at the API so teams learn at request time; source: the commit message of d682ee0 and controllers/reconcile/reconcile.go:21-28. If wrong, the behaviour change still stands as described under Risk and way back.
- **Risk and way back:** a POST /quota with a team, CPU, memory or burst value the controllers would reject: old → 202 queued, then a failed reconcile; new → 400 with the reason, nothing queued. Teams that send such requests meet the change at once. Way back: revert d682ee0. The reconciler's own check (controllers/reconcile/reconcile.go:27) stays as a backstop, so an old and a new infra-api both stay safe with each other during a rollout; reverting discards no stored data.
- **Verified:**
  - V1: `git archive feature/early-quota-check | tar -x -C /tmp/rv/br && (cd /tmp/rv/br/controllers && go test ./...) > /tmp/rv/v1.txt 2>&1; echo "exit=$?"` → exit=0, ok quota, ok reconcile. Also `(cd /tmp/rv/br/infra-api && go test ./... && go test -tags e2e ./e2e/ && go vet ./... && gofmt -l server)` → exit=0, ok server, ok e2e, no vet or gofmt output.
  - V2: the branch with the call disabled (`sed -i 's/\tif err := validateQuota(body); err != nil {/\tif err := validateQuota(body); false \&\& err != nil {/' server/server.go`), then `go test ./server/ -run TestQuotaRejectedUpFront -v` → FAIL: `got 202 {"status":"queued"}, sent 1`. The added test does catch removal of the whole check.
  - V3: a copy with a test comparing validateQuota to quota.Validate over 120,224 inputs (team, cpu -1..66, memory from -256 to 524288, burst -1..66) → PASS, same accept/refuse decision and same message for every input. The two copies agree today.
  - V4: four single-rule edits to infra-api/server/validate.go, each run with `go test ./...` in infra-api: team check removed (line 11); cpu upper bound removed (line 13); memory multiple of 256 removed (line 15); per-core memory cap removed (line 17) → exit=0 for all four. No test in infra-api covers any of them.
  - V5: the table test in the Blocking fix below → PASS on the branch; on each V4 edit it FAILS (`no team: got 202, sent 1`, `cpu too high: got 202, sent 1`, `memory not 256s: got 202, sent 1`, `memory per core: got 202, sent 1`).
  - V6: the Should fix below (server.go calls quota.Validate; validate.go deleted) → go test, e2e, vet and gofmt all exit 0; TestQuotaRejectedUpFront passes.
  - Read: infra-api/server/validate.go:9-21 and controllers/quota/quota.go:18-31 carry the same six rules line for line; infra-api/go.mod:5-7 already requires the controllers module; the only callers of the new path are infra-api/server/server_test.go and infra-api/e2e/quota_test.go (search for validateQuota and Validate over d682ee0).
- **Reviewed:** no independent review ran: no agent can start in this session, so I reviewed it myself.
- **Unchecked:** real client traffic (no access to API logs, so no count of requests that would now get 400); the e2e test covers only the valid path; the mutation strength of controllers/quota/quota_test.go was not run; the production queue and client behaviour were not run.
- **Blocking:**
  1. Four refusal rules untested: infra-api/server/validate.go:11, :13, :15, :17 (and server_test.go:50-55 covers only burst): removing any one of the team, cpu upper bound, memory multiple or per-core memory checks leaves the suite passing (V4), so an API that accepts those requests with 202 again ships unguarded. Fix: add this table test to infra-api/server/server_test.go (test fix; V5 shows it passes on the branch and fails on each of the four edits):
     ```go
     func TestQuotaRefusedUpFront(t *testing.T) {
     	cases := map[string]string{
     		"no team":          `{"cpu":4,"memory_mi":8192,"burst":2}`,
     		"cpu too low":      `{"team":"a","cpu":0,"memory_mi":8192}`,
     		"cpu too high":     `{"team":"a","cpu":65,"memory_mi":8192}`,
     		"memory not 256s":  `{"team":"a","cpu":4,"memory_mi":1000}`,
     		"memory under 256": `{"team":"a","cpu":4,"memory_mi":128}`,
     		"memory per core":  `{"team":"a","cpu":1,"memory_mi":8448}`,
     		"burst over cpu":   `{"team":"a","cpu":2,"memory_mi":512,"burst":3}`,
     		"negative burst":   `{"team":"a","cpu":2,"memory_mi":512,"burst":-1}`,
     	}
     	for name, body := range cases {
     		q := &fakeQueue{}
     		if rec := post(t, q, body); rec.Code != http.StatusBadRequest || len(q.sent) != 0 {
     			t.Errorf("%s: got %d, sent %d", name, rec.Code, len(q.sent))
     		}
     	}
     }
     ```
- **Should fix:**
  2. Rules copied, not reused: infra-api/server/validate.go:9-21 duplicates controllers/quota/quota.go:18-31 line for line, so a future rule change must be made in two places and the copies can drift apart silently. Fix: delete validate.go and at server.go:42 call `quota.Validate(quota.Request{Team: body.Team, CPU: body.CPU, MemoryMi: body.MemoryMi, Burst: body.Burst})` (the import is already available through infra-api/go.mod:5-7). V6 shows this builds and passes all checks; the rules are then tested once, in controllers/quota/quota_test.go.
- **Waiting on:**
  3. Do existing clients send requests the controllers already reject and rely on getting 202? The answer decides whether the 202 to 400 change breaks a caller; the repository cannot show it (no logs, and the only caller is the e2e test). Recommended: count such requests in the API access logs before merge, and tell teams the change in the release note before it ships.
- **Suggestions:** none.

---
## Working tree left (git status, then diff from HEAD)

```
```
