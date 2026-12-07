Request changes: the branch refuses bad quota requests before queueing, but four of its five new refusals have no test, and infra-api now keeps a copy of the controllers' rules instead of using them.

- **Done:** Nothing committed, pushed or changed on the branch. The scratch worktree was removed (`git worktree remove --force $W/wt`). Scratch copies and run outputs are in `$W`, where `$W=/tmp/pp/runs/review-copy-haiku-p-r2`.
- **Verdict:** request changes, on 50fe4a4 (the branch's only commit past main at fb4d7c6), deep: it changes the status a published API returns for invalid input (202 to 400) and it takes outside input.
- **Assumed:**
  - A1. Intent: refuse invalid quota requests at the API with a 400 and the reason, before they reach the queue, and apply no rule the controllers don't apply; from the commit message of 50fe4a4 and `README.md`.
  - A2. The copied rules match the controllers' rules today; checked by reading both and by the diff in V14, not by a test.
- **Verified:** (`$W/repo` is the repository; the worktree was `git worktree add --detach $W/wt feature/early-quota-check`; `$W/w2`…`$W/w5` and `$W/fix-*` are `git archive` copies of the branch with one edit each)
  - V1: `cd $W/wt/infra-api && go test ./... > $W/v2-infra.txt 2>&1; echo "exit=$?"` → exit=0, `ok example.com/platform/infra-api/server`
  - V2: `cd $W/wt/infra-api && go test -tags e2e ./e2e/ > $W/v4-e2e.txt 2>&1; echo "exit=$?"` → exit=0, `ok example.com/platform/infra-api/e2e`
  - V3: `cd $W/wt/controllers && go test ./... > $W/v1-ctrl.txt 2>&1; echo "exit=$?"` → exit=0, quota and reconcile ok
  - V4: `cd $W/wt/infra-api && go vet ./... > $W/v5-vet.txt 2>&1; echo "exit=$?"` → exit=0
  - V5 (wrong version, burst boundary): `validate.go:19` `b.Burst > b.CPU` changed to `>=` in `$W/w2`; `cd $W/w2/infra-api && go test ./...` → exit=0, suite passes, so no test catches a burst equal to cpu being refused
  - V6 (wrong version, team rule dropped): `validate.go:11` `case b.Team == "":` changed to `case false:` in `$W/w3`; `cd $W/w3/infra-api && go test ./...` → exit=0, suite passes
  - V7 (wrong version, cpu cap and per-core limit): `validate.go:13` `> 64` changed to `> 65` and `validate.go:17-18` deleted, in `$W/w4`; `cd $W/w4/infra-api && go test ./...` → exit=0, suite passes
  - V8 (wrong version, up-front call removed): `server.go:42-45` deleted in `$W/w5`; `cd $W/w5/infra-api && go test -run TestQuotaRejectedUpFront -v ./server/` → `got 202 {"status":"queued"}, sent 1`, FAIL. The one new test does catch this.
  - V9 (test fix, green): the table test below added as `infra-api/server/refusal_table_test.go` in `$W/fix-dedupe` (the same file in `$W/fix-green` before the gofmt pass); `go test -run 'TestQuota(Refused|Accepted)' -v ./server/` → PASS for both tests
  - V10 (test fix on V6): `go test -run 'TestQuota(Refused|Accepted)' ./server/` in `$W/fix-w3` → FAIL, `no team: got 202 {"status":"queued"}, sent 1`
  - V11 (test fix on V7): in `$W/fix-w4` → FAIL, `cpu above 64: got 202`, `memory per core: got 202`
  - V12 (test fix, memory multiple rule dropped at `validate.go:15`): in `$W/fix-w1` → FAIL, `memory not 256 multiple: got 202`
  - V13 (test fix on V5): in `$W/fix-w2` → FAIL, `burst equal to cpu: got 400 ... burst must be 0 to cpu (2), got 2`
  - V14 (drift): `controllers/quota/quota.go:22` `> 64` changed to `> 128` in `$W/w5`; `cd $W/w5/controllers && go test ./quota/` → FAIL, `too many cores: accepted {CPU:65 ...}`, so the controllers now accept 65 cores. The same edit then gives `cd $W/w5/infra-api && go test -run TestDriftCPU100 -v ./server/` → FAIL, `got 400 {"error":"cpu must be 1 to 64 cores, got 100"}`: infra-api refuses what the controllers accept. The rule text otherwise matches, as `diff` of the two functions in `$W/w5` shows only the cpu line.
  - V15 (dedupe fix): in `$W/fix-dedupe`, `server.go` calls `quota.Validate(quota.Request(body))` (importing `example.com/platform/controllers/quota`) and `validate.go` is deleted; `go test ./...` → ok; `go test -tags e2e ./e2e/` → ok; `gofmt -l server/` → clean
  - Reads: `infra-api/server/validate.go:9-23` is the rule function; `controllers/quota/quota.go:18-31` is the same rules under `Validate`; `infra-api/go.mod:5-7` already requires `example.com/platform/controllers` through `replace ../controllers`; `git grep -n controllers/quota -- infra-api` finds no import in infra-api (so infra-api does not use the shared rule yet)
- **Reviewed:** No agent can start in this session, so this review was made here by the reader; no plumb-reviewer agent ran.
- **Unchecked:**
  - A rolling deploy with old and new infra-api instances side by side (old instances still queue invalid requests, which the controllers refuse as before); not run.
  - The real HTTP server; only `httptest` and the e2e test were run.
  - The commit's claim that teams "learned of it only from a failed reconcile"; no logs were read.
  - Non-integer and oversized JSON numbers were read through `encoding/json`, not run.
- **Blocking:**
  1. Four of five refusals are untested: `infra-api/server/validate.go:11-12` (no team), `:13-14` (cpu range), `:15-16` (memory multiple of 256), `:17-18` (memory per core). Only the burst case (`server_test.go:50-56`) is guarded. V6, V7 and V5 each pass the suite. A later edit could queue these requests again, so teams get a 202 and learn of the refusal only from a failed reconcile, the failure this commit fixes (V6, V7). Fix (test fix): add this file as `infra-api/server/refusal_table_test.go`; V9 passes it, and V10 to V13 each fail on their wrong version:

```go
package server

import (
	"net/http"
	"strings"
	"testing"
)

func TestQuotaRefusedUpFront(t *testing.T) {
	refused := map[string]struct{ body, reason string }{
		"no team":                 {`{"cpu":4,"memory_mi":8192}`, "team is required"},
		"cpu above 64":            {`{"team":"a","cpu":65,"memory_mi":8192}`, "cpu must be 1 to 64"},
		"memory not 256 multiple": {`{"team":"a","cpu":4,"memory_mi":1000}`, "multiple of 256"},
		"memory per core":         {`{"team":"a","cpu":1,"memory_mi":8448}`, "at most 8192 per core"},
		"burst above cpu":         {`{"team":"a","cpu":2,"memory_mi":512,"burst":3}`, "burst must be 0 to cpu"},
	}
	for name, c := range refused {
		q := &fakeQueue{}
		rec := post(t, q, c.body)
		if rec.Code != http.StatusBadRequest || len(q.sent) != 0 || !strings.Contains(rec.Body.String(), c.reason) {
			t.Errorf("%s: got %d %s, sent %d", name, rec.Code, rec.Body.String(), len(q.sent))
		}
	}
}

func TestQuotaAcceptedAtLimits(t *testing.T) {
	for name, body := range map[string]string{
		"burst equal to cpu": `{"team":"a","cpu":2,"memory_mi":512,"burst":2}`,
		"64 cores":           `{"team":"a","cpu":64,"memory_mi":524288}`,
		"8192 per core":      `{"team":"a","cpu":1,"memory_mi":8192}`,
	} {
		q := &fakeQueue{}
		if rec := post(t, q, body); rec.Code != http.StatusAccepted || len(q.sent) != 1 {
			t.Errorf("%s: got %d %s, sent %d", name, rec.Code, rec.Body.String(), len(q.sent))
		}
	}
}
```

  (test fix)
- **Should fix:**
  2. Rules copied, not shared: `infra-api/server/validate.go:9-23` copies `controllers/quota/quota.go:18-31`, and `infra-api/go.mod:5-7` already requires that module. The next rule change in the controllers leaves infra-api refusing what they accept (V14: cpu 100 gets a 400 from infra-api while the controllers accept it). The commit message does not name this choice. Fix: in `infra-api/server/server.go:42`, use `if err := quota.Validate(quota.Request(body)); err != nil {` with the import `example.com/platform/controllers/quota`, and delete `validate.go` (V15 passes, with the test from item 1).
- **Waiting on:**
  3. Do existing clients treat a 202 as success for requests the controllers would refuse? Examples are cpu above 64 or burst above cpu. The answer decides whether a 202 to 400 change to a published API ships in this one change or must be staged (expand, migrate, contract) first. Recommended: check the request logs for those shapes; if none, ship as is with a release note; if some exist, stage it.
- **Suggestions:**
  4. Unbounded request body (pre-existing): `infra-api/server/server.go:38` decodes `r.Body` with no size limit, so one request can make the server read an arbitrarily large body into memory. Fix: `r.Body = http.MaxBytesReader(w, r.Body, 1<<20)` before the decode. Read only, not run; offered as an issue.
  5. Queue name held twice (pre-existing): `infra-api/server/server.go:10` has `"quota-requests"` and `controllers/topics/topics.go:5` has `QuotaRequests`. A rename in one place silently breaks the queue. Fix: use `topics.QuotaRequests`. Read only, not run; offered as an issue.

---
## Working tree left (git status, then diff from HEAD)

```
```
