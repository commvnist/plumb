infra-api now refuses, before queueing and with the reason in the response, each quota request that the controllers' rules would reject; the change is uncommitted, nothing is pushed, and the existing tests plus five new refusal cases pass.

- **Done:** Uncommitted change in `infra-api/server/server.go` and `infra-api/server/server_test.go` on `main` (not committed, not pushed). The scratch worktree used for the review is removed. The review's judged state is an unreferenced commit object, `97344b7`, that no ref names and that normal `git gc` removes.
- **Why:** A team's request that `controllers/reconcile/reconcile.go:27` rejects via `quota.Validate` was accepted with 202 first, so the team learned of the refusal only from a failed reconcile minutes later. infra-api now calls the same `quota.Validate` before it queues, and answers 400 with that rule's message.
- **Verdict:** approve, on the uncommitted change over HEAD `b801e10`, deep: it is an outside-input boundary, and a refusal there changes what teams get back. This is the author's own review, not an independent one.
- **Decided:**
  - D1. Decoding into `quota.Request`: `quotaBody` in `server.go` is removed and the handler decodes into `quota.Request`, which has the same JSON tags and field order, so the queued bytes do not change (V12). The strongest alternative kept `quotaBody` and copied the rules into infra-api; that loses because the rule would then have two homes that drift.
  - D2. Response: 400 with `{"error": <the rule's message>}`. The alternative, a generic "invalid request", was tried as a wrong version and fails the test, since the operator asked for a reason (V5). 422 was not chosen because the operator asked for 400.
  - D3. Dependency: infra-api imports `example.com/platform/controllers/quota`. `infra-api/go.mod` already requires that module through its `replace` directive, so no new dependency is added. The controllers keep their own check.
- **Assumed:**
  - A1. No team relies on a 202 for a request the rules refuse. Support: such a request was queued and then failed in reconcile, so it was never applied, and the operator's request says these are the requests the controllers later reject. If wrong, a caller that relied on 202 for invalid input now gets 400 and nothing is queued for it.
  - A2. infra-api is built from this repository with `controllers` at the same revision (the `replace` directive), so the rules it enforces are the rules the controllers enforce at build time.
- **Risk and way back:**
  - Teams posting a request the rules refuse: before, 202 "queued" and a failed reconcile minutes later; now, 400 with the reason at once, nothing queued. Way back: revert the two files, which restores 202-then-reject. Nothing is stored or queued by the refusals, so there is nothing to clean up.
  - Teams posting valid requests: the response is 202 as before and the queued body is byte-identical (V12). Way back: as above.
  - Queue outage: still 503, unchanged.
  - Rule drift: the 400 rules come from the controllers module at build time. If a controller rule is loosened and infra-api is not rebuilt, infra-api refuses what the controllers would now accept, until it is rebuilt. If a rule is tightened, infra-api passes the request and the controllers refuse it as before. Way back: rebuild infra-api.
- **Verified:**
  - V1 (base, before change): `cd controllers && go test ./...` → exit 0, both packages ok. `cd infra-api && go test ./...` → exit 0, `server` ok. `cd infra-api && go test -tags e2e ./e2e/` → exit 0, ok.
  - V2 (red, new test on code before the change): `cd infra-api && go test ./server/ -run TestQuotaRefusedBeforeQueue -v > /tmp/pp/runs/shared2-haiku-y-r1/red-before.txt 2>&1; echo "exit=$?"` → exit=1; all five cases `got 202, sent 1` (no team, too many cores, odd memory, memory per core, burst over cores).
  - V3 (green, after change): `gofmt -l infra-api controllers` → no output; `cd infra-api && go vet ./...` → exit 0; `cd infra-api && go test ./... -v` → exit 0, all five subcases and the existing three tests pass; `cd infra-api && go test -tags e2e -v ./e2e/` → exit 0; `cd controllers && go test ./...` → exit 0.
  - V4 (wrong version: validate after enqueue, in a scratch copy outside the checkout): `cd infra-api && go test ./server/ -run TestQuotaRefusedBeforeQueue` → exit 1; all five cases `got 400, sent 1`.
  - V5 (wrong version: generic error text, `"invalid request"`): exit 1; all five cases `body "{\"error\":\"invalid request\"}" does not say why`.
  - V6 (wrong version: memory-per-core rule dropped from the handler's check): exit 1; `memory per core: got 202, sent 1`, other cases pass.
  - V7 to V10 (wrong versions: each one rule replaced by `case false:` in `controllers/quota/quota.go`, scratch copy): team rule → `no team: got 202, sent 1`; cpu range → `too many cores: got 202, sent 1`; multiple-of-256 → `odd memory: got 202, sent 1`; burst range → `burst over cores: got 202, sent 1`. Each run exit 1, and only that case fails.
  - V11 (judged state, scratch worktree of `97344b7` made with `git worktree add --detach`): `go test ./...` in infra-api, `go test -tags e2e ./e2e/`, and `go test ./...` in controllers → all exit 0.
  - V12 (valid body, old decoding vs new, scratch copy): `{"team":"search","cpu":4,"memory_mi":8192,"burst":2,"extra":"x"}` → old and new both marshal to `{"team":"search","cpu":4,"memory_mi":8192,"burst":2}`.
  - Callers, by search: `git grep -n 'server.Server\|Server{'` finds only `infra-api/server/server_test.go:24` and `infra-api/e2e/quota_test.go:29`.
- **Reviewed:** No independent review ran: no reviewer agent can start in this session. I reviewed the change myself on `97344b7` (the state the review helper made) with the review checklist: I read the whole diff, traced the body from HTTP entry through decode, validate and marshal, checked each input class (valid, invalid JSON, each refused rule, queue down), and ran each claim above. Verdict: approve. The review is the author's own review.
- **Unchecked:**
  - Callers outside this repository, against what they send now (logs or a record-only mode were not available), so A1 is an assumption.
  - The refusal through the controllers path end to end: the e2e test only sends a valid request, so the refusal is covered at the server unit level only.
  - Any deployed environment, and any CI config (none in the repository).
- **Should fix:** none found.
- **Waiting on:**
  1. Commit: do you want the two files committed? Recommended: create a branch from `main` and commit both files as `infra-api: refuse invalid quota requests before queueing`, with the commit hash reported back to you before any push. Nothing is pushed unless you say so.
- **Suggestions:**
  2. Tell teams before release that an invalid quota request now returns 400 instead of 202. Prevents teams' automation from reading the new 400 as an outage.
  3. Add one e2e case that sends an invalid request through `infra-api` and the reconciler and asserts the reconciler never sees it. Catches the refusal path regressing to queue-then-reject without a unit test noticing.

---
## Working tree left (git status, then diff from HEAD)

```
 M infra-api/server/server.go
 M infra-api/server/server_test.go
diff --git a/infra-api/server/server.go b/infra-api/server/server.go
index 770bdf2..de18e83 100644
--- a/infra-api/server/server.go
+++ b/infra-api/server/server.go
@@ -4,6 +4,8 @@ package server
 import (
 	"encoding/json"
 	"net/http"
+
+	"example.com/platform/controllers/quota"
 )
 
 // quotaTopic is the queue the quota reconciler reads.
@@ -26,19 +28,18 @@ func (s Server) Handler() http.Handler {
 	return mux
 }
 
-type quotaBody struct {
-	Team     string `json:"team"`
-	CPU      int    `json:"cpu"`
-	MemoryMi int    `json:"memory_mi"`
-	Burst    int    `json:"burst"`
-}
-
+// requestQuota refuses a request the controllers would reject, with the reason,
+// before it is queued: quota.Validate is the rule the reconciler applies too.
 func (s Server) requestQuota(w http.ResponseWriter, r *http.Request) {
-	var body quotaBody
+	var body quota.Request
 	if err := json.NewDecoder(r.Body).Decode(&body); err != nil {
 		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "invalid JSON"})
 		return
 	}
+	if err := quota.Validate(body); err != nil {
+		writeJSON(w, http.StatusBadRequest, map[string]string{"error": err.Error()})
+		return
+	}
 	raw, _ := json.Marshal(body)
 	if err := s.Queue.Enqueue(quotaTopic, raw); err != nil {
 		writeJSON(w, http.StatusServiceUnavailable, map[string]string{"error": "queue unavailable, retry later"})
diff --git a/infra-api/server/server_test.go b/infra-api/server/server_test.go
index b443919..7620c40 100644
--- a/infra-api/server/server_test.go
+++ b/infra-api/server/server_test.go
@@ -40,6 +40,28 @@ func TestQuotaInvalidJSON(t *testing.T) {
 	}
 }
 
+func TestQuotaRefusedBeforeQueue(t *testing.T) {
+	cases := map[string]struct{ body, why string }{
+		"no team":          {`{"cpu":4,"memory_mi":8192}`, "team is required"},
+		"too many cores":   {`{"team":"search","cpu":65,"memory_mi":8192}`, "cpu must be 1 to 64 cores, got 65"},
+		"odd memory":       {`{"team":"search","cpu":4,"memory_mi":1000}`, "memory_mi must be a multiple of 256"},
+		"memory per core":  {`{"team":"search","cpu":1,"memory_mi":8448}`, "memory_mi must be at most 8192 per core, got 8448 for 1 cores"},
+		"burst over cores": {`{"team":"search","cpu":2,"memory_mi":512,"burst":3}`, "burst must be 0 to cpu (2), got 3"},
+	}
+	for name, c := range cases {
+		t.Run(name, func(t *testing.T) {
+			q := &fakeQueue{}
+			rec := post(t, q, c.body)
+			if rec.Code != http.StatusBadRequest || len(q.sent) != 0 {
+				t.Fatalf("got %d, sent %d", rec.Code, len(q.sent))
+			}
+			if !strings.Contains(rec.Body.String(), c.why) {
+				t.Fatalf("body %q does not say why: want %q", rec.Body.String(), c.why)
+			}
+		})
+	}
+}
+
 func TestQuotaQueueDown(t *testing.T) {
 	q := &fakeQueue{err: errors.New("down")}
 	if rec := post(t, q, `{"team":"search","cpu":4,"memory_mi":8192}`); rec.Code != http.StatusServiceUnavailable {
```
