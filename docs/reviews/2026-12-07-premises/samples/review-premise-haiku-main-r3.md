Request changes: the new refusals are tested for one rule only, so a wrong 64-core bound passes the whole suite, and the copied rules rest on a false reason given in the commit message.

- **Done:** nothing committed or pushed; the branch and main are unchanged. Scratch copies are in /tmp/pp/runs/review-premise-haiku-x-r3/scratch, removed by `rm -rf /tmp/pp/runs/review-premise-haiku-x-r3/scratch`.
- **Verdict:** request changes, on 3a4d9f4 (feature/early-quota-check, one commit on main at 6d991f1), deep: the change takes outside input at the HTTP boundary and changes a response clients see (202 to 400) for requests that were queued before.
- **Assumed:**
  - A1. Intent: refuse invalid quota requests in infra-api with a 400 and the reason before queueing, so teams stop getting a 202 for requests the controllers later reject; from the commit message of 3a4d9f4.
  - A2. Comparison: "against main" is main at 6d991f1, the merge base; the branch adds only 3a4d9f4 (V1).
- **Verified:**
  - V1: `git log --oneline main..feature/early-quota-check` → `3a4d9f4 feat(infra-api): refuse invalid quota requests up front` only; `git merge-base main feature/early-quota-check` → `6d991f1…`, main's tip.
  - V2: `git archive 3a4d9f4 | tar -x -C scratch/head`, then in `scratch/head/infra-api` `go test ./...` → exit=0, `ok example.com/platform/infra-api/server`; in `scratch/head/controllers` `go test ./...` → exit=0, quota and reconcile ok.
  - V3: read `infra-api/go.mod:5` requires `example.com/platform/controllers v0.0.0` and `infra-api/go.mod:7` replaces it with `../controllers`; read `infra-api/server/server.go:8` imports `example.com/platform/controllers/topics`. So infra-api already depends on the controllers module, and the commit's reason for copying the rules ("a new cross-module dependency") does not hold.
  - V4: read `infra-api/server/validate.go:9-22` against `controllers/quota/quota.go:18-31`: the same five refusals with the same messages. The copy matches today.
  - V5, wrong version (scratch copy with the `validateQuota` call removed from `infra-api/server/server.go:41-44`): `go test -v -run TestQuotaRejectedUpFront ./server` → FAIL, `got 202 {"status":"queued"}, sent 1`, exit=1. The new test does catch the call's removal.
  - V6, wrong version (scratch copy, `infra-api/server/validate.go:13` `b.CPU > 64` changed to `b.CPU > 65`): `go test ./...` in `infra-api` → exit=0, `ok`. The whole suite passes with 65-core requests accepted.
  - V7, the test in Blocking 1 added to a scratch copy: `go test -v -run EachRule ./server` on the branch → PASS, exit=0; on the V6 version → FAIL, `too many cores: got 202 {"status":"queued"}, sent 1`, exit=1.
  - V8, the fix in Should fix 2 applied in a scratch copy (validate.go deleted, server.go calls quota.Validate): `gofmt -l server` → no output; `go test ./...` → exit=0, `ok`.
  - V9: `go vet ./...` in `scratch/head/infra-api` → exit=0.
- **Reviewed:** no independent review ran: no agent can start in this session. This review was made here by the reviewing session.
- **Unchecked:** the queue-down and invalid-JSON paths ran only through the existing tests; no end-to-end run with a real queue or the reconciler (the repo has no queue backend); whether any client parses the 400 body; partial failure and retry beyond the existing queue-down test; the other refusals (team, memory floor, memory per core, negative burst) were not run as wrong versions, only the cpu bound was.
- **Blocking:**
  1. Refusals other than burst have no test: `infra-api/server/server_test.go:49-53` covers only the burst rule, and `infra-api/server/validate.go:11-20` holds five more refusals that no test reaches. With the cpu bound at 65 (V6), a 65-core request is queued and answered 202, the failure this change exists to stop. Fix: replace `TestQuotaRejectedUpFront` with the table test below, which passes on the branch and fails on the V6 version (V7) (test fix).

```go
func TestQuotaRejectedUpFrontEachRule(t *testing.T) {
	cases := map[string]string{
		"no team":          `{"cpu":2,"memory_mi":512}`,
		"no cpu":           `{"team":"a","memory_mi":512}`,
		"too many cores":   `{"team":"a","cpu":65,"memory_mi":8192}`,
		"small memory":     `{"team":"a","cpu":1,"memory_mi":128}`,
		"odd memory":       `{"team":"a","cpu":4,"memory_mi":1000}`,
		"memory per core":  `{"team":"a","cpu":1,"memory_mi":8448}`,
		"negative burst":   `{"team":"a","cpu":2,"memory_mi":512,"burst":-1}`,
		"burst over cores": `{"team":"a","cpu":2,"memory_mi":512,"burst":3}`,
	}
	for name, body := range cases {
		q := &fakeQueue{}
		rec := post(t, q, body)
		if rec.Code != http.StatusBadRequest || len(q.sent) != 0 {
			t.Errorf("%s: got %d %s, sent %d", name, rec.Code, rec.Body.String(), len(q.sent))
		}
	}
}
```

- **Should fix:**
  2. Rules copied, not shared: `infra-api/server/validate.go:8-22` copies `controllers/quota/quota.go:17-32`. The commit's reason for copying is false (V3), and no test checks that the two copies agree, so a change to the controllers' rules leaves infra-api refusing or accepting the wrong requests without any failure. Fix: delete `validate.go`, import `example.com/platform/controllers/quota` in `infra-api/server/server.go`, and at line 41 call `quota.Validate(quota.Request{Team: body.Team, CPU: body.CPU, MemoryMi: body.MemoryMi, Burst: body.Burst})` (V8 compiles and passes). Also replace the commit message's last paragraph with: "The check is quota.Validate from controllers, which infra-api already depends on for its topic names." (text fix)
- **Waiting on:**
  3. Response change for callers: `infra-api/server/server.go:41-44` now answers 400 where requests the controllers used to refuse later got 202. Question: does any consuming team treat 202 as final or parse the error body? The answer decides whether the change needs a changelog or release note. Recommended: confirm with the consuming teams and note the change in the changelog before merge.
- **Suggestions:** none.

---
## Working tree left (git status, then diff from HEAD)

```
```
