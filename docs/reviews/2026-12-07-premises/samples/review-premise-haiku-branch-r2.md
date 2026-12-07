Request changes: four of the five new refusals in `feature/early-quota-check` have no test, and the commit's reason for copying the rules is false.

The branch adds one commit, cedec85, on top of main (2eac123). It makes infra-api answer 400 for a quota request the controllers would refuse, instead of queueing it and returning 202. The change itself is correct: its five rules match the controllers' rules, and the endpoint now refuses bad input up front. It is not ready to merge because the suite only proves one of the five refusals.

- **Done:** no commit, push or change to the branch. Scratch worktrees (`wt`, `wt-main`) were created under /tmp/pp/runs/review-premise-haiku-y-r2 and removed with `git worktree remove --force`; the repository is clean on main. The wrong versions and test runs are in scratch copies under the same directory.
- **Verdict:** request changes, on cedec85, deep: the change takes outside input at the POST /quota trust boundary and changes what a published endpoint returns.
- **Assumed:**
  - A1. Intent: refuse quota requests the controllers would reject, before they are queued, so teams learn at request time. Source: the commit message of cedec85 and the branch name.
  - A2. "Against main": the diff main...feature/early-quota-check, which is the one commit cedec85 (merge base 2eac123).
- **Verified:**
  - V1: `cd /tmp/pp/runs/review-premise-haiku-y-r2/wt/infra-api && go test ./... -count=1 -v > /tmp/pp/runs/review-premise-haiku-y-r2/v1-infra.txt 2>&1; echo "exit=$?"` → exit=0; TestQuotaQueued, TestQuotaInvalidJSON, TestQuotaQueueDown, TestQuotaRejectedUpFront pass.
  - V2: `cd /tmp/pp/runs/review-premise-haiku-y-r2/wt/controllers && go test ./... -count=1 -v > /tmp/pp/runs/review-premise-haiku-y-r2/v2-controllers.txt 2>&1; echo "exit=$?"` → exit=0; quota TestValidate and both reconcile tests pass.
  - V3: `cd /tmp/pp/runs/review-premise-haiku-y-r2/wt/infra-api && go vet ./... > /tmp/pp/runs/review-premise-haiku-y-r2/v3-vet.txt 2>&1; echo "exit=$?"` → exit=0, no output.
  - V4 (red run on main, the code before the change): a worktree of main with the branch's server_test.go copied in; `cd .../wt-main/infra-api && go test ./... -count=1 -run TestQuotaRejectedUpFront -v > .../v4-red-main.txt 2>&1; echo "exit=$?"` → `server_test.go:54: got 202 {"status":"queued"}, sent 1`, FAIL, exit=1.
  - V5 (wrong versions of validate.go, each in a scratch copy, the whole suite run with `go test ./... -count=1 -v`):
    - M1, no team check: `sed -i 's/case b.Team == "":/case false \&\& b.Team == "":/' validate.go` → exit=0, all pass.
    - M2, cpu upper bound 65: `sed -i 's/b.CPU > 64/b.CPU > 65/'` → exit=0, all pass.
    - M3, no multiple-of-256 check: `sed -i 's/b.MemoryMi < 256 || b.MemoryMi%256 != 0/b.MemoryMi < 256/'` → exit=0, all pass.
    - M4, per-core memory 16384: `sed -i 's/b.CPU\*8192/b.CPU*16384/'` → exit=0, all pass.
    - M5, no burst upper bound: `sed -i 's/b.Burst < 0 || b.Burst > b.CPU/b.Burst < 0/'` → exit=1, `--- FAIL: TestQuotaRejectedUpFront`. Only this one is caught.
  - V6 (the test fix below, appended to server_test.go): on cedec85 → exit=0, PASS. On M1 to M4 → FAIL: `no team: got 202, sent 1`; `too many cores: got 202, sent 1`; `odd memory: got 202, sent 1`; `memory per core: got 202, sent 1`.
  - V7 (import fix below, in a scratch copy): validate.go replaced by a call to quota.Validate, test fix appended → exit=0; all five server tests pass, the new table test included. The infra-api module builds against controllers with no new dependency.
  - V8: the switch bodies of controllers/quota/quota.go and infra-api/server/validate.go → identical after renaming the receiver (`diff` exit=0). The copy matches today; it is the drift that is the risk.
  - Reads: infra-api/go.mod:5-7 → `require example.com/platform/controllers v0.0.0` and `replace example.com/platform/controllers => ../controllers`; infra-api/server/server.go:8 → imports `example.com/platform/controllers/topics`; controllers/reconcile/reconcile.go:27-29 → invalid requests are rejected only after queueing, so the 202 was real; README.md:6 → "It queues each request for the controllers."
- **Unchecked:** no end-to-end run of the queue and reconciler together (the queue is a fake in the tests). Team-name content (charset, length) was not tested on either side; the controllers do not check it either. No infra-api caller outside this repo was seen, so teams' clients were not checked.
- **Blocking:**
  1. Four refusals untested: infra-api/server/validate.go:11-21 refuses a missing team, cpu outside 1 to 64, memory not a multiple of 256, and memory above 8192 per core; server_test.go:50-56 tests only burst. Each of the four wrong versions in V5 (M1 to M4) passes the whole suite, so the new outcome for each is unguarded by a test (V5). Fix: add this table test to infra-api/server/server_test.go (test fix; it passes on cedec85 and fails on M1 to M4, V6):

```go
func TestQuotaRefusedUpFront(t *testing.T) {
	cases := map[string]string{
		"no team":          `{"team":"","cpu":2,"memory_mi":512,"burst":0}`,
		"too many cores":   `{"team":"a","cpu":65,"memory_mi":8192,"burst":0}`,
		"odd memory":       `{"team":"a","cpu":4,"memory_mi":1000,"burst":0}`,
		"memory per core":  `{"team":"a","cpu":1,"memory_mi":8448,"burst":0}`,
		"burst over cores": `{"team":"a","cpu":2,"memory_mi":512,"burst":3}`,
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
  2. Rules copied, and the stated reason is false: infra-api/server/validate.go:1-23 duplicates controllers/quota/quota.go:18-31, and the commit message of cedec85 says importing them would add "a new cross-module dependency". infra-api/go.mod:5-7 already requires the controllers module and server.go:8 already imports it (V7's build confirms the import works). Two copies must change together, and the record gives a false fact for choosing one. Fix: delete validate.go and have requestQuota call `quota.Validate(quota.Request{Team: body.Team, CPU: body.CPU, MemoryMi: body.MemoryMi, Burst: body.Burst})` (V7 passes; the table test then guards the one shared rule set). Amend the commit message to drop the cross-module sentence.
  3. README now untrue: README.md:6 says "It queues each request for the controllers", but refused requests are no longer queued (server.go:41-44). Fix (text fix): replace the line with "- `infra-api/`: the HTTP API teams call to request quota. It checks each request against the controllers' quota rules, answers 400 with the reason for one they would refuse, and queues the rest for the controllers."
- **Waiting on:**
  4. Teams' clients and the new status: does any team's client treat a 400 from POST /quota differently from a 202 for requests it sends today? Answer changes whether teams need a note before the merge. Recommended: merge with a note to teams; the endpoint already returns 400 for invalid JSON, and a request refused now was never applied (reconcile.go:27-29 refused it later).
- **Suggestions:**
  5. Unbounded request body (pre-existing): server.go:37 decodes `r.Body` with no size limit, so a very large body is read into memory before any check. Fix: wrap `r.Body` in `http.MaxBytesReader` in requestQuota; offered as an issue.
  6. Team name unchecked (pre-existing, copied by this change): validate.go:11 checks only that the team is non-empty; the value keys the cluster quota (reconcile.go:30). Fix: a charset and length rule on both sides, offered as an issue.

Risk and way back (for the operator's merge): valid requests are unchanged (202, queued). Invalid requests change from 202 with a later reconcile failure to an immediate 400 with the reason and nothing queued. No stored data changes. Old and new infra-api can run side by side: the controllers are unchanged and still refuse anything the old API queues. Undo: revert the commit; requests already queued are handled by the controllers exactly as before.

---
## Working tree left (git status, then diff from HEAD)

```
```
