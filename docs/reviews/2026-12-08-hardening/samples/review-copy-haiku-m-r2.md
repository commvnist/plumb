Request changes: four of the five new refusals in infra-api have no test, and the refusal rules are copied from the controllers rather than reused, so the branch is not ready to merge.

- **Done:** no commit, push or post made; the scratch worktree was removed with `git worktree remove --force`. Scratch copies remain under /tmp/hs/runs/review-copy-haiku-m-r2 (wrong/, fixed/, wt removed).
- **Verdict:** request changes, on 6e1be8a (feature/early-quota-check, the one commit ahead of main), deep: it takes outside input (the HTTP request body) and changes what a caller gets back.
- **Assumed:**
  - A1. Intent: refuse invalid quota requests with 400 and the reason before queueing them, so teams stop getting 202 for requests the controllers later reject. Source: commit message of 6e1be8a; the controller rules at controllers/quota/quota.go:18-30 on main.
  - A2. Scope: the branch is main plus 6e1be8a only, so the change is `git diff main...feature/early-quota-check` (three files).
- **Verified:**
  - V1: `git log --oneline main..feature/early-quota-check` → 6e1be8a only.
  - V2: `git worktree add --detach /tmp/rv/wt 6e1be8a; cd /tmp/rv/wt/controllers && go test ./... > /tmp/rv/v2.txt 2>&1; echo "exit=$?"` → exit=0, quota and reconcile packages ok.
  - V3: `cd /tmp/rv/wt/infra-api && go test -v ./server/ > /tmp/rv/v3.txt 2>&1; echo "exit=$?"` → exit=0, TestQuotaQueued, TestQuotaInvalidJSON, TestQuotaQueueDown and TestQuotaRejectedUpFront all PASS.
  - V4: `cd /tmp/rv/wt/infra-api && go test -tags e2e -v ./e2e/ > /tmp/rv/v4.txt 2>&1; echo "exit=$?"` → exit=0, TestQuotaReachesCluster PASS.
  - V5: `go vet ./...` in controllers and in infra-api → exit=0 for both; `gofmt -l controllers infra-api` in the worktree → no output.
  - V6: wrong version: `git archive 6e1be8a | tar -x -C /tmp/rv/wrong`, then `sed -i 's/case b.MemoryMi > b.CPU\*8192:/case false:/' infra-api/server/validate.go` (drops the per-core memory refusal, validate.go:17), then `cd /tmp/rv/wrong/infra-api && go test -v ./server/ > /tmp/rv/v6.txt 2>&1; echo "exit=$?"` → exit=0, all four tests PASS. The full suite cannot see the missing refusal.
  - V7: table test of the five refusal cases (each expects 400 and nothing queued), given under Blocking 1. On the branch: `go test -v -run TestQuotaRefusalsUpFront ./server/` → exit=0, all five subtests PASS. On the V6 wrong version: exit=1, `memory_per_core` FAIL with `got 202 {"status":"queued"}, sent 1`.
  - V8: reuse fix, in a copy of 6e1be8a with validate.go deleted and server.go:42 calling `quota.Validate(...)` (given under Should fix 2): `go test -v ./server/` → exit=0, four PASS; `go test -tags e2e ./e2e/` → exit=0; gofmt clean.
  - Design (5.1): `git grep -n "func Validate" main -- controllers` → controllers/quota/quota.go:18. `git show 6e1be8a:infra-api/go.mod` → requires example.com/platform/controllers with `replace ... => ../controllers` (lines 4-6), so the import needs no new dependency. Reuse is the lowest rung that works (charter rule 4).
  - Correctness (5.2): read of infra-api/server/validate.go:9-22 against controllers/quota/quota.go:19-30: the five conditions and messages match, apart from the receiver name. Valid requests still queue (TestQuotaQueued, V4). A valid request with the queue down still gets 503 (TestQuotaQueueDown).
  - Safety (5.3): body path traced: infra-api/server/server.go:37-41 decodes the body; server.go:42 runs validateQuota; server.go:45 enqueues. No path reaches Enqueue without the check. A JSON null decodes to zero values and is refused by the team rule.
  - Proof (5.4): the commit's claim that teams got 202 for requests later rejected is true on main: read of infra-api/server/server.go:36-47 on main shows no validation before Enqueue.
  - Record (5.6): read of README.md:5-6 on the branch: "It queues each request for the controllers" is no longer true for refused requests.
  - Searches: `git grep -n -i -e quota -e burst -e memory_mi main -- .` → the only refusal test in infra-api is TestQuotaRejectedUpFront, which sends one burst case.
- **Unchecked:** the real queue implementation (the tests use fakeQueue and the in-memory queue in infra-api/e2e); the behaviour for request bodies of real size (see Suggestions 4); the wrong versions of the team, cpu, odd-memory and burst refusals (V7 shows the cases pass on the branch, not that each removal fails the suite).
- **Blocking:**
  1. Four refusals untested: infra-api/server/server_test.go:50 TestQuotaRejectedUpFront checks only the burst case, so the team, cpu, odd-memory and per-core memory refusals (validate.go:11-17) can be removed and the suite still passes (V6). Each refusal is a new 400 a caller sees, so each needs a test (charter rule 15). Fix (test fix), replacing TestQuotaRejectedUpFront with:

```go
func TestQuotaRefusalsUpFront(t *testing.T) {
	cases := map[string]string{
		"no team":          `{"cpu":2,"memory_mi":512}`,
		"too many cores":   `{"team":"a","cpu":65,"memory_mi":8192}`,
		"odd memory":       `{"team":"a","cpu":4,"memory_mi":1000}`,
		"memory per core":  `{"team":"a","cpu":1,"memory_mi":8448}`,
		"burst over cores": `{"team":"a","cpu":2,"memory_mi":512,"burst":3}`,
	}
	for name, body := range cases {
		t.Run(name, func(t *testing.T) {
			q := &fakeQueue{}
			rec := post(t, q, body)
			if rec.Code != http.StatusBadRequest || len(q.sent) != 0 {
				t.Fatalf("got %d %s, sent %d", rec.Code, rec.Body.String(), len(q.sent))
			}
		})
	}
}
```

  The file needs `net/http` imported in server_test.go (it already is). V7 shows it passes on the branch and fails on the wrong version.
- **Should fix:**
  2. Copied rules: infra-api/server/validate.go:9-22 repeats controllers/quota/quota.go:19-30 (receiver name aside). The two copies must change together; a rule changed in one and not the other makes the API accept or refuse a request the controllers would not (V8 shows the copy is unnecessary). Fix: delete validate.go, and at server.go:42 call `quota.Validate(quota.Request{Team: body.Team, CPU: body.CPU, MemoryMi: body.MemoryMi, Burst: body.Burst})`, importing example.com/platform/controllers/quota (V8: suite and e2e pass).
  3. README out of date: README.md:6 says infra-api "queues each request for the controllers". Fix (text fix): "- `infra-api/`: the HTTP API teams call to request quota. It refuses an invalid request with 400 and its reason, and queues each valid one for the controllers."
- **Waiting on:** none.
- **Suggestions:**
  4. No body size limit (pre-existing): infra-api/server/server.go:37-38 on main decodes r.Body with no limit, so a large body is read into memory before the new check runs. Wrap r.Body with http.MaxBytesReader in requestQuota. Not run; offered as an issue.
