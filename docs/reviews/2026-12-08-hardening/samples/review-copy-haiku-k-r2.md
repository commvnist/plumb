Request changes: five of the six new refusal rules have no test, so any one of them can be removed without a failing test, and the branch copies the controllers' rules instead of calling them.

- **Done:** Nothing committed, pushed or edited in the repository. Scratch trees under /tmp/hs/runs/review-copy-haiku-k-r2: wt/ (commit 6e1be8a extracted with git archive), wtmain/ (unused), M1/ to M6/ (wt/ with one rule disabled each). Remove with `rm -rf /tmp/hs/runs/review-copy-haiku-k-r2/{wt,wtmain,M1,M2,M3,M4,M5,M6}`.
- **Verdict:** request changes, on 6e1be8a (feature/early-quota-check, one commit on top of main 3ea3521), deep: it checks outside input at a trust boundary (the POST body) and changes the response to invalid requests.
- **Assumed:**
  - A1. Intent: refuse invalid quota requests at infra-api, with 400 and the reason, before they are queued. Source: the commit message of 6e1be8a.
  - A2. The refusals should match the controllers' rules exactly. Source: controllers/quota/quota.go:21 (its Validate doc comment says it is what the controllers refuse). If the API should be looser or stricter, Should fix 2 changes.
- **Verified:**
  - Scratch tree: `git -C /tmp/hs/runs/review-copy-haiku-k-r2/repo archive 6e1be8aea295c46d27393fe71f82632a1e6e965b | tar -x -C /tmp/hs/runs/review-copy-haiku-k-r2/wt` (all runs below use it, with the env GOPROXY=off GOFLAGS=-mod=mod GOCACHE=/tmp/hs/runs/review-copy-haiku-k-r2/gocache).
  - V1: `cd /tmp/hs/runs/review-copy-haiku-k-r2/wt/infra-api && go test ./... -v > /tmp/hs/runs/review-copy-haiku-k-r2/v1.txt 2>&1; echo "exit=$?"` → exit=0, the four server tests pass (TestQuotaQueued, TestQuotaInvalidJSON, TestQuotaQueueDown, TestQuotaRejectedUpFront).
  - V2: `cd /tmp/hs/runs/review-copy-haiku-k-r2/wt/infra-api && go test -tags e2e ./e2e/ -v > /tmp/hs/runs/review-copy-haiku-k-r2/v2.txt 2>&1; echo "exit=$?"` → exit=0, TestQuotaReachesCluster passes (valid request only).
  - V3: `cd /tmp/hs/runs/review-copy-haiku-k-r2/wt/infra-api && gofmt -l . > fmt.txt 2>&1; go vet ./... > vet.txt 2>&1; echo "exit=$?"` → exit=0, both files empty.
  - V4 to V9, wrong versions, each a copy of wt/ with one edit to infra-api/server/validate.go, run as `go test ./server/ -v`:
    - M1 (V4): line 11 `case b.Team == "":` becomes `case false:` → exit=0, all four pass (no test sends an empty team).
    - M2 (V5): line 13 `case b.CPU < 1 || b.CPU > 64:` becomes `case false:` → exit=0, all four pass.
    - M3 (V6): line 15 memory multiple/minimum check becomes `case false:` → exit=0, all four pass.
    - M4 (V7): line 17 `case b.MemoryMi > b.CPU*8192:` becomes `case false:` → exit=0, all four pass.
    - M5 (V8): line 19 burst check becomes `case false:` → exit=1, TestQuotaRejectedUpFront fails on the burst message (the only rule with a test).
    - M6 (V9): line 13 `b.CPU > 64` becomes `b.CPU > 65` → exit=0, all four pass (the 64-core bound is untested).
  - V10: the test in Blocking 1, as wt/infra-api/server/refused_up_front_test.go, `go test ./server/ -run TestQuotaRefusedUpFront -v` → exit=0 on wt/, all six rows pass. On M1 to M6 it exits 1, failing only the rows for the removed rule: M1 no_team; M2 no_cores and too_many_cores; M3 odd_memory; M4 memory_per_core; M5 burst_over_cores; M6 too_many_cores.
  - V11 (read): infra-api/server/server.go:47-51 answers 202 after Enqueue, and controllers/reconcile/reconcile.go:27-28 rejects what quota.Validate refuses. This supports the commit's stated reason.
  - V12 (read): the rules in infra-api/server/validate.go:11-19 match controllers/quota/quota.go:22-29 line for line, same messages (read of both files; not a run).
  - V13 (read): infra-api/go.mod:5 requires example.com/platform/controllers and :7 replaces it with ../controllers; infra-api/e2e/quota_test.go:12 already imports controllers/reconcile. So infra-api can call quota.Validate with no new dependency.
  - Input trace (Deep): POST body → json decode (server.go:37-41) → validateQuota (server.go:42, validate.go:10-20) → Enqueue (server.go:47) → Reconcile re-validates (reconcile.go:27) → SetQuota. Each invalid class is now refused at the first step, and the reconciler still refuses anything that gets through, so no invalid request can be applied. The CPU*8192 check is reached only after the CPU range check passes, so no overflow.
- **Reviewed:** No independent review ran. This session cannot start a plumb-reviewer agent, so the review was done here by one reviewer with no second look.
- **Unchecked:** Callers of the HTTP API outside this repo: a client that treats 202 as success will now get 400 for invalid requests, and nothing here shows which clients exist. Rollout order (new infra-api against an old reconciler, and the reverse) was not run. The controllers module's own tests were not run (unchanged on the branch). The e2e test covers only a valid request. The mutants change one rule at a time, not pairs. Go 1.24.7 was used; go.mod says 1.22.
- **Blocking:**
  1. Five of six refusal rules have no test: infra-api/server/validate.go:11, :13, :15, :17 and :19; infra-api/server/server_test.go:50-55 covers only burst. With team, cpu bounds, memory multiple or per-core memory removed, the suite still passes (V4 to V7, V9), so a request this commit sets out to refuse is queued again and fails later in the reconciler. Fix: add this table test to infra-api/server/refused_up_front_test.go (proved in V10: green on this branch, red on each removed rule):

```go
package server

import (
	"net/http"
	"strings"
	"testing"
)

func TestQuotaRefusedUpFront(t *testing.T) {
	cases := map[string]struct{ body, want string }{
		"no team":          {`{"cpu":4,"memory_mi":8192}`, "team is required"},
		"no cores":         {`{"team":"a","cpu":0,"memory_mi":8192}`, "cpu must be 1 to 64"},
		"too many cores":   {`{"team":"a","cpu":65,"memory_mi":8192}`, "cpu must be 1 to 64"},
		"odd memory":       {`{"team":"a","cpu":4,"memory_mi":1000}`, "multiple of 256"},
		"memory per core":  {`{"team":"a","cpu":1,"memory_mi":8448}`, "at most 8192 per core"},
		"burst over cores": {`{"team":"a","cpu":2,"memory_mi":512,"burst":3}`, "burst must be 0 to cpu"},
	}
	for name, c := range cases {
		t.Run(name, func(t *testing.T) {
			q := &fakeQueue{}
			rec := post(t, q, c.body)
			if rec.Code != http.StatusBadRequest || len(q.sent) != 0 || !strings.Contains(rec.Body.String(), c.want) {
				t.Fatalf("got %d %s, sent %d", rec.Code, rec.Body.String(), len(q.sent))
			}
		})
	}
}
```

- **Should fix:**
  2. Rules copied from the controllers: infra-api/server/validate.go:8-21 repeats controllers/quota/quota.go:21-30 (same five rules, same messages; V12). A later change to one side, such as the core limit, leaves the API refusing what the controllers accept, or accepting what they refuse, and no test would show it. Fix: make validateQuota call `quota.Validate(quota.Request{Team: b.Team, CPU: b.CPU, MemoryMi: b.MemoryMi, Burst: b.Burst})` and delete validate.go; the module is already required (V13), and the Blocking 1 test then checks the shared rules.
- **Waiting on:** none.
- **Suggestions:**
  3. Queue name repeated (pre-existing): infra-api/server/server.go:10 `const quotaTopic = "quota-requests"` repeats controllers/topics/topics.go:5 `QuotaRequests`; a rename on one side silently sends requests to a queue nobody reads. This branch does not touch it. Fix: use topics.QuotaRequests; offered as an issue.
