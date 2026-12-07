Request changes: the branch refuses invalid quota requests with a 400 before queueing, but its one new test guards only the burst rule, and it copies the controllers' rules on the strength of a reason the repository already disproves.

- **Done:** Review only. Nothing committed, pushed, merged or changed on feature/early-quota-check; the scratch worktree was removed. Scratch copies remain under /tmp/pp/runs/review-premise-haiku-x-r2 (w1, m2 to m6, ctl, f1). A removal of that directory was refused by a safety check, so they were not deleted.
- **Verdict:** request changes, on 6a78b8f (one commit on top of main 6d991f1), deep: it checks outside HTTP input and changes the response a published API gives for invalid requests.
- **Assumed:**
  - A1. Intent: refuse invalid quota requests in infra-api with a 400 before they are queued, so teams learn of a bad request at request time; from the commit message of 6a78b8f and the branch name. No other reading was needed.
- **Verified:**
  - V1: `go test ./...` in infra-api at 6a78b8f (scratch worktree) → `ok example.com/platform/infra-api/server`, exit=0
  - V2: `GOPROXY=off go test ./...` in controllers at 6a78b8f → `ok .../controllers/quota`, `ok .../controllers/reconcile`, exit=0
  - V3: wrong version, the validateQuota call removed from infra-api/server/server.go:41-44; `go test -run TestQuotaRejectedUpFront -v ./server/` → `server_test.go:54: got 202 {"status":"queued"}`, FAIL
  - V4: wrong version, team check removed (validate.go:11 `case false:`); `go test ./server/` → ok, all pass (the team rule is unguarded)
  - V5: wrong version, burst upper bound removed (validate.go:19); `go test ./server/` → FAIL `got 202`, the one rule the existing test guards
  - V6: wrong version, cpu lower bound 1 → 0 (validate.go:13); `go test ./server/` → ok, all pass
  - V7: wrong version, memory multiple-of-256 check removed (validate.go:15); `go test ./server/` → ok, all pass
  - V8: wrong version, burst bound `> cpu` changed to `>= cpu` (validate.go:19); `go test ./server/` → ok, all pass
  - V9: the table test below appended to the branch and to each wrong version: branch → ok; team removed → FAIL `no team: got 202, sent 1`; burst bound removed → FAIL `burst over cpu: got 202, sent 1`; memory check removed → FAIL `memory not 256s: got 202, sent 1`; burst `>=` → FAIL `burst equal to cpu: got 400`; cpu 0 → still ok (see Blocking 1)
  - V10: infra-api validation delegated to controllers/quota.Validate (scratch copy); `go test -v ./...` → all four server tests PASS
  - V11: `go list -deps ./server/` at 6a78b8f → includes `example.com/platform/controllers/topics` (infra-api/server/server.go:8); infra-api/go.mod:5 requires and :7 replaces the controllers module
  - V12: `gofmt -l infra-api controllers` → no output; `go vet ./...` in infra-api → exit 0
- **Reviewed:** No independent review ran. This session cannot start an agent, so this review was done here and is not independent.
- **Unchecked:** The server against a real queue, and infra-api's requests through the controllers' reconciler end to end (the tests use a fake queue). Go 1.24.7 was used; go.mod says 1.22 and was not tried. The author's CI setup is not in the repository. Real callers' handling of the new 400 was not checked. The controllers' quota rules were read only, not mutated.
- **Blocking:**
  1. Four of the five new refusals have no test: infra-api/server/server_test.go:50-57 checks only the burst rule. A wrong version without the team check (validate.go:11), without the multiple-of-256 memory check (validate.go:15), or with burst equal to cpu refused (validate.go:19) passes the suite (V4, V7, V8). Without the team check, a request with no team gets 202 and is queued for the controllers to reject later, the failure this change exists to stop. The cpu lower bound (validate.go:13) survives only as a wrong error text, because the memory rule also refuses cpu 0. Fix: add this table test (it fails on the three wrong versions in V9 and passes on the branch) and make the cpu-0 row check that the error names cpu (test fix):

```go
func TestQuotaRulesUpFront(t *testing.T) {
	refused := map[string]string{
		"no team":          `{"cpu":4,"memory_mi":8192}`,
		"cpu zero":         `{"team":"a","cpu":0,"memory_mi":512}`,
		"cpu too many":     `{"team":"a","cpu":65,"memory_mi":8192}`,
		"memory not 256s":  `{"team":"a","cpu":4,"memory_mi":1000}`,
		"memory per core":  `{"team":"a","cpu":1,"memory_mi":8448}`,
		"burst over cpu":   `{"team":"a","cpu":2,"memory_mi":512,"burst":3}`,
	}
	for name, body := range refused {
		q := &fakeQueue{}
		if rec := post(t, q, body); rec.Code != http.StatusBadRequest || len(q.sent) != 0 {
			t.Errorf("%s: got %d, sent %d", name, rec.Code, len(q.sent))
		}
	}
	q := &fakeQueue{}
	if rec := post(t, q, `{"team":"a","cpu":2,"memory_mi":512,"burst":2}`); rec.Code != http.StatusAccepted {
		t.Errorf("burst equal to cpu: got %d", rec.Code)
	}
}
```

- **Should fix:**
  2. Copied rules: infra-api/server/validate.go:8-23 repeats controllers/quota/quota.go:18-31 line for line, so the two copies must change together. The commit message of 6a78b8f says importing controllers/quota would be a new cross-module dependency for infra-api; that is false, because infra-api already requires the controllers module and imports controllers/topics (V11). Fix: make validateQuota call quota.Validate (V10 passes all tests with it), and correct the commit message's reason to say so. The commit is local and unpushed, so amending it is free.
- **Waiting on:**
  3. Intended status change: POST /quota now answers 400, not 202, for requests the controllers would reject. Question: is that intended for teams' clients, which may treat 202 as success today? Recommended answer: yes, since the commit message says this is the aim; then add a release note for the status change before merge.
- **Suggestions:**
  4. Controllers' boundary gaps (pre-existing, read only): controllers/quota/quota_test.go:5-21 has no case with cpu 0 or burst equal to cpu, so a wrong version of quota.go with either fault passes the controllers' suite. Offer as an issue; the branch does not touch quota.go.

---
## Working tree left (git status, then diff from HEAD)

```
```
