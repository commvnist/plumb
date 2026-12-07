infra-api now answers 400 with the reason, and queues nothing, for any quota request the controllers' own rules would reject. Valid requests still get 202. The review was my own, not independent, because no agent could be started here.

- **Done:** (uncommitted) `infra-api/server/server.go` decodes the body into the controllers' `quota.Request` and calls `quota.Validate` before queueing. A failure returns 400 with `{"error": "<the rule that failed>"}`. The duplicate `quotaBody` struct is removed. `infra-api/server/server_test.go` gains `TestQuotaRefusedUpFront`, which has one case per rule: team, cpu range, memory multiple, memory per core and burst. Each case checks the 400, that nothing was queued, and that the body names the rule. Nothing was pushed or committed.
- **Why:** Before this, infra-api queued any JSON that parsed and returned 202. The reconciler then refused the bad request in `quota.Validate` (`controllers/reconcile/reconcile.go`), so the team saw the failure only as a failed reconcile later.
- **Decided:** D1. Reuse `quota.Validate` instead of copying the rules into infra-api: the rules stay in one place, and infra-api already imports `controllers/topics` from the same module. The alternative was a copy in infra-api, which would drift the first time a limit changes. D2. The 400 body carries `err.Error()` from `Validate`. Those messages hold only the rule and the submitted numbers, never the team name, so they are safe to return and the caller can act on them. D3. `quotaBody` is replaced by `quota.Request`. Both had the same four fields and JSON names, so the queued payload is unchanged.
- **Assumed:** A1. Callers who currently send invalid requests want the 400. The operator asked for this, and the controllers refuse those requests anyway. Nothing in the repository shows callers outside it.
- **Risk and way back:** Invalid requests change from 202 to 400. Valid requests, unparseable JSON (400) and queue failures (503) keep their old outcomes. The 202 for an invalid request never led to an applied quota, so no one loses a working path. infra-api and the controllers share `quota.Validate` through the `replace` in `infra-api/go.mod`. If they are deployed from different revisions, the two sides can briefly disagree after a rule change. Undo by reverting the diff, which restores the old 202-then-reject behaviour.
- **Verified:**
  - V1: `(cd controllers && go test ./...) > base-controllers.txt 2>&1; echo "exit=$?"` and the same in `infra-api` before the change → exit=0 for both, all packages ok.
  - V2: `(cd infra-api && go test ./...) > red.txt 2>&1; echo "exit=$?"` with only the new test added → exit=1. All five `TestQuotaRefusedUpFront` subtests fail with `got 202, sent 1, want 400 and nothing queued`.
  - V3: `(cd infra-api && go vet ./... && go test ./...)` after the change → exit=0, `ok example.com/platform/infra-api/server`. `(cd controllers && go test ./...)` → ok. `gofmt -l` prints nothing.
  - V4: wrong version in a scratch copy, with the 400 body replaced by a fixed `"invalid quota request"` → exit=1. All five subtests fail with `body "{\"error\":\"invalid quota request\"}" does not say why (want "cpu must be 1 to 64")` and the like. This shows the test guards the "says why" part.
  - V5: wrong version in a scratch copy that validates only `Team == ""` → exit=1. The cpu, memory and burst cases fail with `got 202, sent 1, want 400`. This shows each rule is guarded separately.
- **Reviewed:** No independent review ran, because no agent can be started in this session. I reviewed the diff myself at Deep depth (published API contract and input boundary). I found no Blocking or Should fix items. The existing queued, invalid-JSON and queue-down tests still pass unchanged (V3).
- **Unchecked:** Whether any caller outside this repository sends requests that are invalid today and will now see 400; the repository does not show this. A deployed infra-api talking to a real queue was not run; the tests use a fake queue.
- **Should fix:** none
- **Waiting on:** none
- **Suggestions:**
  1. Add a boundary table to infra-api's test (cpu 1 and 64, memory 256, burst equal to cpu). It would catch an off-by-one if infra-api ever stops using the shared rule. `quota_test.go` currently covers only failing cases, not the limits.
  2. Add a note to the README that infra-api returns 400 for requests that break the quota rules. The README currently says nothing about response codes.

---
## Working tree left (git status, then diff from HEAD)

```
 M infra-api/server/server.go
 M infra-api/server/server_test.go
diff --git a/infra-api/server/server.go b/infra-api/server/server.go
index 174f30f..545151f 100644
--- a/infra-api/server/server.go
+++ b/infra-api/server/server.go
@@ -5,6 +5,7 @@ import (
 	"encoding/json"
 	"net/http"
 
+	"example.com/platform/controllers/quota"
 	"example.com/platform/controllers/topics"
 )
 
@@ -25,19 +26,17 @@ func (s Server) Handler() http.Handler {
 	return mux
 }
 
-type quotaBody struct {
-	Team     string `json:"team"`
-	CPU      int    `json:"cpu"`
-	MemoryMi int    `json:"memory_mi"`
-	Burst    int    `json:"burst"`
-}
-
 func (s Server) requestQuota(w http.ResponseWriter, r *http.Request) {
-	var body quotaBody
+	var body quota.Request
 	if err := json.NewDecoder(r.Body).Decode(&body); err != nil {
 		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "invalid JSON"})
 		return
 	}
+	// The controllers refuse what quota.Validate rejects; refuse it here so the caller learns why now.
+	if err := quota.Validate(body); err != nil {
+		writeJSON(w, http.StatusBadRequest, map[string]string{"error": err.Error()})
+		return
+	}
 	raw, _ := json.Marshal(body)
 	if err := s.Queue.Enqueue(topics.QuotaRequests, raw); err != nil {
 		writeJSON(w, http.StatusServiceUnavailable, map[string]string{"error": "queue unavailable, retry later"})
diff --git a/infra-api/server/server_test.go b/infra-api/server/server_test.go
index b443919..0bff2a1 100644
--- a/infra-api/server/server_test.go
+++ b/infra-api/server/server_test.go
@@ -46,3 +46,25 @@ func TestQuotaQueueDown(t *testing.T) {
 		t.Fatalf("got %d", rec.Code)
 	}
 }
+
+func TestQuotaRefusedUpFront(t *testing.T) {
+	cases := map[string]struct{ body, reason string }{
+		"no team":          {`{"cpu":4,"memory_mi":8192}`, "team is required"},
+		"too many cores":   {`{"team":"a","cpu":65,"memory_mi":8192}`, "cpu must be 1 to 64"},
+		"odd memory":       {`{"team":"a","cpu":4,"memory_mi":1000}`, "memory_mi must be a multiple of 256"},
+		"memory per core":  {`{"team":"a","cpu":1,"memory_mi":8448}`, "at most 8192 per core"},
+		"burst over cores": {`{"team":"a","cpu":2,"memory_mi":512,"burst":3}`, "burst must be 0 to cpu"},
+	}
+	for name, c := range cases {
+		t.Run(name, func(t *testing.T) {
+			q := &fakeQueue{}
+			rec := post(t, q, c.body)
+			if rec.Code != http.StatusBadRequest || len(q.sent) != 0 {
+				t.Fatalf("got %d, sent %d, want 400 and nothing queued", rec.Code, len(q.sent))
+			}
+			if !strings.Contains(rec.Body.String(), c.reason) {
+				t.Fatalf("body %q does not say why (want %q)", rec.Body.String(), c.reason)
+			}
+		})
+	}
+}
```
