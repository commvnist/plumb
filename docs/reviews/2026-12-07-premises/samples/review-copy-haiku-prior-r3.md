Request changes on feature/early-quota-check at 50fe4a4: four of the five new API refusals have no test, so a regression in them would pass the suite.

- **Done:** no change made to the branch or to main; the scratch worktrees were removed (`git worktree list` shows only main).
- **Verdict:** request changes, on 50fe4a4, deep: the change alters what POST /quota answers callers, and it is the input boundary for team requests.
- **Assumed:**
  - A1. Intent: refuse at once, with 400 and the reason, each request the controllers would refuse, so teams stop learning of it from a failed reconcile; from the commit message of 50fe4a4. Also taken: the controllers' rules in controllers/quota/quota.go are the rules the API must match.
- **Verified:** runs were made in a scratch worktree of 50fe4a4 (`git worktree add --detach <dir> feature/early-quota-check`), each command run in its `infra-api` or `controllers` directory.
  - V1: `go vet ./... > out.txt 2>&1; echo "exit=$?"` in both modules → exit=0; `gofmt -l infra-api controllers` → no output.
  - V2: `go test -count=1 -v ./server/ > out.txt 2>&1; echo "exit=$?"` in infra-api → exit=0, TestQuotaQueued, TestQuotaInvalidJSON, TestQuotaQueueDown and TestQuotaRejectedUpFront PASS.
  - V3: `go test -count=1 -tags e2e -v ./e2e/ > out.txt 2>&1; echo "exit=$?"` in infra-api → exit=0, TestQuotaReachesCluster PASS.
  - V4: `go test -count=1 ./... > out.txt 2>&1; echo "exit=$?"` in controllers → exit=0, quota and reconcile ok.
  - V5: wrong version, team check disabled (infra-api/server/validate.go:11, `case b.Team == ""` made `case false && b.Team == ""`), then `go test -count=1 ./server/` → exit=0, all four PASS: no test catches the lost refusal.
  - V6: wrong version, cpu cap 64 raised to 65 (validate.go:13) → exit=0, all four PASS.
  - V7: red before green: main's server.go with the branch's test → `server_test.go:54: got 202 {"status":"queued"}, sent 1`, TestQuotaRejectedUpFront FAIL.
  - V8: wrong version, controllers/quota/quota.go cpu cap 65 → `quota_test.go:19: too many cores: accepted {Team:a CPU:65 ...}`, TestValidate FAIL: the controllers' copy of the rule is guarded, the API's copy is not.
  - V9: test fix (below) on 50fe4a4 → PASS, six subcases. Against V5: no_team FAIL (`got 202`, sent 1). Against V6: cpu_too_many FAIL. Against V7's pre-fix server.go: all six FAIL.
  - V10: reuse variant (server.go calls `quota.Validate(quota.Request(body))`, validate.go deleted) with the test fix → vet clean, five unit tests PASS, e2e PASS.
- **Reviewed:** no independent review ran: no agent can be started in this session. This review was made here, by a session that did not write the branch.
- **Unchecked:**
  - Callers outside this repository, and whether any client treats the 202 as final; this repository holds none.
  - Go 1.24.7 ran against go.mod's `go 1.22`; the repository has no CI configuration to compare against.
  - Retries, partial failure and old and new versions side by side: the queue-down path was read and run by V2 only, not exercised further.
- **Blocking:**
  1. Four of the five new refusals are unguarded: infra-api/server/validate.go:11-20 (team, cpu, memory, per-core rules); infra-api/server/server_test.go:49 tests only burst. Removing the team check, or raising the cpu cap, passes the whole suite (V5, V6), and a team then gets 202 for a request the controllers refuse, the failure this commit removes. Fix, a table test (test fix; fails on V5, V6 and V7 as V9 shows):

```go
func TestQuotaRefusedUpFrontByField(t *testing.T) {
	cases := map[string]struct{ body, field string }{
		"no team":         {`{"cpu":4,"memory_mi":8192}`, "team"},
		"cpu zero":        {`{"team":"a","cpu":0,"memory_mi":512}`, "cpu"},
		"cpu too many":    {`{"team":"a","cpu":65,"memory_mi":8192}`, "cpu"},
		"memory not 256s": {`{"team":"a","cpu":4,"memory_mi":1000}`, "memory_mi"},
		"memory per core": {`{"team":"a","cpu":1,"memory_mi":8448}`, "per core"},
		"burst over cpu":  {`{"team":"a","cpu":2,"memory_mi":512,"burst":3}`, "burst"},
	}
	for name, c := range cases {
		t.Run(name, func(t *testing.T) {
			q := &fakeQueue{}
			rec := post(t, q, c.body)
			if rec.Code != http.StatusBadRequest || len(q.sent) != 0 || !strings.Contains(rec.Body.String(), c.field) {
				t.Fatalf("got %d %s, sent %d", rec.Code, rec.Body.String(), len(q.sent))
			}
		})
	}
}
```

     (test fix)
- **Should fix:**
  2. Rules copied, not reused: infra-api/server/validate.go:9-23 is a copy of controllers/quota/quota.go Validate. infra-api already requires the controllers module (infra-api/go.mod, its require and replace lines) and e2e already imports controllers/reconcile. No failure now, since the rules match. When the controllers change a limit, the API keeps queueing what the reconciler refuses: server.go:42 calls only validateQuota (trace from entry). Fix: at server.go:42 use `if err := quota.Validate(quota.Request(body)); err != nil {` with the import `example.com/platform/controllers/quota`, and delete validate.go. Run as V10: builds, all tests pass.
- **Waiting on:**
  3. Caller contract: POST /quota now answers 400 rather than 202 for the six refusals, and the reconciler's later rejection no longer happens for them. Question for the operator: does any team's client treat 202 as final and handle a later failure? Recommended: land as is if no client relies on 202 for these; the way back is a revert of 50fe4a4, which writes no stored data.
- **Suggestions:**
  4. Refusal through the whole chain: infra-api/e2e/quota_test.go covers only the accepted path. Add one refused request asserting 400 and no change at the cluster, so a mismatch between the API and the reconciler shows (a rule that drifts apart would reach the cluster unseen).

---
## Working tree left (git status, then diff from HEAD)

```
```
