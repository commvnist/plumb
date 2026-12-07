Request changes: the new refusals for missing team, cpu, memory and memory-per-core have no test, and the validation copies the controllers' rules instead of calling them.

- **Done:** Nothing committed, pushed or changed; the checkout is still on main, clean. The scratch worktree /tmp/pp/runs/review-premise-haiku-y-r1/wt was removed with `git worktree remove --force`. To repeat the runs below, recreate it with `git worktree add --detach /tmp/pp/runs/review-premise-haiku-y-r1/wt feature/early-quota-check`.
- **Verdict:** request changes, on cedec85 (feature/early-quota-check, one commit on top of main at 2eac123), deep: it adds input checks at the HTTP boundary that now answer 400 instead of queuing the request.
- **Assumed:**
  - A1. Intent: infra-api refuses invalid quota requests before they reach the queue, with the same rules the controllers apply; from the commit subject "refuse invalid quota requests up front" and the comment in validate.go:8. Read: controllers/quota/quota.go:17-32.
- **Verified:**
  - V1: `cd /tmp/pp/runs/review-premise-haiku-y-r1/wt/infra-api && go test -count=1 -v ./... > /tmp/pp/runs/review-premise-haiku-y-r1/V-test-infra.txt 2>&1; echo "exit=$?"` → exit=0; PASS for TestQuotaQueued, TestQuotaInvalidJSON, TestQuotaQueueDown, TestQuotaRejectedUpFront.
  - V2: `cd .../wt/controllers && go test -count=1 -v ./...` → exit=0; PASS for TestValidate, TestReconcileRejectsInvalid, TestReconcileApplies.
  - V3: `gofmt -l infra-api controllers` → no files listed.
  - V4: wrong versions in scratch copies (outside the checkout), each run with `go test -count=1 ./server/` in its infra-api copy; each passes the existing suite:
    - validate.go:13 `case b.CPU < 1 || b.CPU > 64:` changed to `case b.CPU < 1:` → ok.
    - validate.go:15 `b.MemoryMi < 256 || b.MemoryMi%256 != 0` changed to `b.MemoryMi < 256` → ok.
    - validate.go:17 `b.CPU*8192` changed to `b.CPU*8192*1000` → ok.
    - validate.go:11 `b.Team == ""` changed to `b.Team == "\x00"` → ok.
  - V5: the table test in Blocking 1, run on the branch → PASS. Run on each wrong version of V4 → FAIL in the matching subtest with `got 202 {"status":"queued"}, sent 1` (no team, cpu too high, odd memory, memory per core). The file is /tmp/pp/runs/review-premise-haiku-y-r1/validate_rules_test.go.txt.
  - V6: validate.go replaced by a call to the controllers' quota.Validate (in a scratch copy): `go vet ./...` clean; `go test -count=1 -v ./...` → all five server tests PASS, including the table test.
  - Check of the copy: the branch's validate.go matches controllers/quota/quota.go:18-30 line for line apart from the receiver type; infra-api/go.mod already requires the controllers module (replace ../controllers), and server.go:8 already imports controllers/topics.
- **Reviewed:** No independent review agent could be started in this session, so this review was done here, by the session that wrote it, and it is not independent.
- **Unchecked:** The real queue (the tests use a fake queue), and the controllers' refusal path for requests that now stop at infra-api. Callers that sent invalid bodies used to get 202 and now get 400, so nothing reaches the queue for them; I could not see from the repository which callers do this. Built with Go 1.24.7; go.mod says 1.22.
- **Blocking:**
  1. Refusals with no test: infra-api/server/validate.go:11, 13, 15 and 17 each refuse a request, and only the burst rule (validate.go:19) is tested (infra-api/server/server_test.go:49-56). Four wrong versions pass the suite (V4), so a regression in any of those refusals would ship unseen. Fix: add this file as infra-api/server/validate_rules_test.go (test fix; fails on each wrong version, passes on the branch, V5):
     ```go
     package server

     import (
     	"net/http"
     	"strings"
     	"testing"
     )

     func TestQuotaRefusesEachRule(t *testing.T) {
     	cases := map[string]struct{ body, want string }{
     		"no team":          {`{"cpu":4,"memory_mi":8192}`, "team is required"},
     		"cpu too high":     {`{"team":"a","cpu":65,"memory_mi":8192}`, "cpu must be 1 to 64"},
     		"cpu too low":      {`{"team":"a","cpu":0,"memory_mi":8192}`, "cpu must be 1 to 64"},
     		"odd memory":       {`{"team":"a","cpu":4,"memory_mi":1000}`, "multiple of 256"},
     		"memory per core":  {`{"team":"a","cpu":1,"memory_mi":8448}`, "at most 8192 per core"},
     		"burst over cores": {`{"team":"a","cpu":2,"memory_mi":512,"burst":3}`, "burst must be 0 to cpu"},
     	}
     	for name, tc := range cases {
     		t.Run(name, func(t *testing.T) {
     			q := &fakeQueue{}
     			rec := post(t, q, tc.body)
     			if rec.Code != http.StatusBadRequest || len(q.sent) != 0 || !strings.Contains(rec.Body.String(), tc.want) {
     				t.Fatalf("got %d %s, sent %d", rec.Code, rec.Body.String(), len(q.sent))
     			}
     		})
     	}
     }
     ```
- **Should fix:**
  2. Copied rules: infra-api/server/validate.go:8-21 copies controllers/quota/quota.go:17-32, so the two must be changed together or they drift: infra-api could refuse what the controllers accept, or accept what they then reject (V6 shows the copy is unnecessary). Fix: replace validate.go with `package server` / `import "example.com/platform/controllers/quota"` / `func validateQuota(b quotaBody) error { return quota.Validate(quota.Request{Team: b.Team, CPU: b.CPU, MemoryMi: b.MemoryMi, Burst: b.Burst}) }` (verified in V6).
- **Waiting on:** none.
- **Suggestions:** none.

---
## Working tree left (git status, then diff from HEAD)

```
```
