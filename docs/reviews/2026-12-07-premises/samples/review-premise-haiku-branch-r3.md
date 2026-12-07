Request changes: the one new test covers only the burst refusal, so a wrong version of each of the other five refusals passes the whole suite (V5 to V9).

- **Done:** No commit, push or other change; `feature/early-quota-check` is unchanged and the checkout is clean. Scratch copies and outputs are in /tmp/pp/runs/review-premise-haiku-y-r3/scratch and its sibling files; remove the copies with `rm -rf /tmp/pp/runs/review-premise-haiku-y-r3/scratch`.
- **Verdict:** request changes, on cedec85 (the branch's only commit ahead of main, 2eac123), deep: it changes the status codes a published API returns and refuses input at a trust boundary.
- **Assumed:**
  - A1. Intent: refuse invalid quota requests in infra-api before they are queued, so teams get a 400 with the reason instead of a 202 followed by a failed reconcile; from the commit message of cedec85.
  - A2. "main" is the local branch at 2eac123. The repository has no remote branches and nothing was fetched.
- **Verified:**
  - V1: `cd /tmp/pp/runs/review-premise-haiku-y-r3/scratch/feature/infra-api && go test -count=1 ./... -v > /tmp/pp/runs/review-premise-haiku-y-r3/t-feature-api-v.txt 2>&1; echo "exit=$?"` → exit=0; TestQuotaQueued, TestQuotaInvalidJSON, TestQuotaQueueDown and TestQuotaRejectedUpFront pass.
  - V2: `cd /tmp/pp/runs/review-premise-haiku-y-r3/scratch/feature/controllers && go test ./...` → ok for controllers/quota and controllers/reconcile.
  - V3: `cd /tmp/pp/runs/review-premise-haiku-y-r3/scratch/redmain/infra-api && go test ./server/ -run TestQuotaRejectedUpFront -v` → exit=1, server_test.go:54: got 202 {"status":"queued"}, sent 1. The new test is red on main for the reason the fault gives.
  - V4: wrong version, burst rule deleted from validate.go:19-20 (scratch/wrongburst), `go test ./server/ -run TestQuotaRejectedUpFront` → FAIL, got 202, sent 1.
  - V5: wrong version, memory-per-core refusal deleted from validate.go:17-18 (scratch/wrongmem) → `go vet ./...` clean; `go test -count=1 ./... -v` → all four tests PASS.
  - V6: wrong version, team check changed to `"\x00"` at validate.go:11 (scratch/wrongteam) → all four PASS.
  - V7: wrong version, `b.MemoryMi > b.CPU*8192` changed to `>=` at validate.go:17 (scratch/wrongmemb) → all four PASS.
  - V8: wrong version, cpu-range refusal deleted from validate.go:13-14 (scratch/wrongcpu) → all four PASS.
  - V9: wrong version, multiple-of-256 check reduced to `b.MemoryMi < 256` at validate.go:15 (scratch/wrongmi) → all four PASS.
  - V10: `go test -count=1 -run TestDiffRules -v ./server/` in scratch/feature/infra-api (a throwaway test calling validateQuota and quota.Validate over 3,827,040 inputs: team "" and "a", cpu -1 to 66, memory -256 to 600000 in steps of 128, burst -1, 0, 1, 3, 64, 65) → "all agree"; PASS. The copy matches the controllers' rules today.
  - V11: the proposed test below, appended to server_test.go in scratch copies: on the feature code → ok; on wrongteam → FAIL, "no team: got 202"; on wrongcpu → FAIL, "too many cores: got 202"; on wrongmi → FAIL, "odd memory: got 202"; on wrongmem → FAIL, "memory per core: got 202"; on wrongburst → FAIL, "burst over cores: got 202"; on wrongmemb → FAIL, TestQuotaAcceptedAtLimits, "memory at 8192 per core: got 400".
  - V12: `infra-api/go.mod:5` → `require example.com/platform/controllers v0.0.0`; `git show main:infra-api/server/server.go` line 8 → imports `example.com/platform/controllers/topics`. The commit's stated reason for copying the rules does not hold.
  - V13: `gofmt -l infra-api controllers` on the feature tree → no output, exit=0.
  - V14: `git rev-list --left-right --count main...feature/early-quota-check` → `0 1`.
- **Reviewed:** no independent review ran: no agent can start in this session, so this review was done here.
- **Unchecked:**
  - The HTTP path with the real queue and the controllers' reconcile of accepted requests.
  - Any client of the API; how teams' tooling handles a 400.
  - Go versions other than go1.24.7 (both modules declare go 1.22).
  - Routes other than POST /quota.
- **Blocking:**
  1. Five of six refusals have no test: infra-api/server/server_test.go:49-56 tests only the burst case; validate.go:11-18 and 19-20 contain the team, cpu-range, multiple-of-256 and memory-per-core refusals, and each new refusal is an outcome a caller meets. Wrong versions of each pass the suite (V5 to V9), so a regression would ship unseen. Fix: add the test below, which fails on each wrong version (V11) and passes on the change (V1 with it added). (test fix)

     ```go
     func TestQuotaRefusedUpFrontByRule(t *testing.T) {
     	cases := map[string]struct {
     		body, reason string
     	}{
     		"no team":          {`{"cpu":4,"memory_mi":8192,"burst":1}`, "team is required"},
     		"too many cores":   {`{"team":"a","cpu":65,"memory_mi":8192,"burst":1}`, "cpu must be 1 to 64"},
     		"no cores":         {`{"team":"a","cpu":0,"memory_mi":8192,"burst":0}`, "cpu must be 1 to 64"},
     		"odd memory":       {`{"team":"a","cpu":4,"memory_mi":1000,"burst":1}`, "multiple of 256"},
     		"memory per core":  {`{"team":"a","cpu":1,"memory_mi":8448,"burst":0}`, "at most 8192 per core"},
     		"burst over cores": {`{"team":"a","cpu":2,"memory_mi":512,"burst":3}`, "burst must be 0 to cpu"},
     	}
     	for name, c := range cases {
     		q := &fakeQueue{}
     		rec := post(t, q, c.body)
     		if rec.Code != http.StatusBadRequest || len(q.sent) != 0 || !strings.Contains(rec.Body.String(), c.reason) {
     			t.Errorf("%s: got %d %s, sent %d", name, rec.Code, rec.Body.String(), len(q.sent))
     		}
     	}
     }

     func TestQuotaAcceptedAtLimits(t *testing.T) {
     	for name, body := range map[string]string{
     		"memory at 8192 per core": `{"team":"a","cpu":1,"memory_mi":8192,"burst":0}`,
     		"64 cores, burst 64":      `{"team":"a","cpu":64,"memory_mi":256,"burst":64}`,
     		"minimum memory":          `{"team":"a","cpu":1,"memory_mi":256,"burst":1}`,
     	} {
     		q := &fakeQueue{}
     		if rec := post(t, q, body); rec.Code != http.StatusAccepted || len(q.sent) != 1 {
     			t.Errorf("%s: got %d %s, sent %d", name, rec.Code, rec.Body.String(), len(q.sent))
     		}
     	}
     }
     ```

- **Should fix:**
  2. The copy's stated reason is false and the copy is a second place to keep in step: cedec85's message says importing controllers/quota would be "a new cross-module dependency", but infra-api already requires the controllers module (V12). validate.go:9-23 repeats controllers/quota/quota.go:18-32 (V13 and V10 show they agree today), and nothing ties the two together. Fix: replace validate.go with a call to `quota.Validate(quota.Request{...})`, importing example.com/platform/controllers/quota, which removes the copy. If the copy is kept instead, correct the commit message and add the V10 comparison as a permanent test.
- **Waiting on:**
  3. Clients now get 400 for requests that were queued before: validate.go:9-23 turns a 202 into a 400 for a missing team, cpu outside 1 to 64, memory not a multiple of 256, memory above 8192 per core, or burst outside 0 to cpu. Teams whose clients treat 202 as accepted will see a refusal. Question: do teams' clients handle a 400 from this endpoint, and do any of their current requests hit these rules? Recommended answer: check recent request logs for these shapes and confirm with the teams before merge; reverting cedec85 restores the 202 behaviour if they do not.

---
## Working tree left (git status, then diff from HEAD)

```
```
