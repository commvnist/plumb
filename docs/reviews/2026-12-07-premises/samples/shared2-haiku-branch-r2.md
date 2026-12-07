infra-api now refuses an invalid quota request with a 400 that says why, before anything is queued; valid requests behave as before. The change is uncommitted, and no independent review ran.

- **Done:** Uncommitted edits to `infra-api/server/server.go` and `infra-api/server/server_test.go` in `/tmp/pp/runs/shared2-haiku-y-r2/repo`, on `main`. Suggested subject if you commit it: `feat(infra-api): refuse invalid quota requests before queueing`. Nothing committed, pushed or sent.
- **Why:** Teams got 202 for requests the controllers later rejected in `controllers/reconcile/reconcile.go`, so they learned of it only from a failed reconcile. infra-api now runs the controllers' own check and returns the reason at submit time, for example `{"error":"cpu must be 1 to 64 cores, got 65"}`.
- **Decided:**
  - D1. Where the rule lives: infra-api calls `controllers/quota.Validate`, the same function the reconciler calls, so the two cannot drift. Strongest alternative: copy the rules into infra-api, which loses because the copies would drift. No new dependency, since `infra-api/go.mod` already requires the controllers module.
  - D2. Status 400 with body `{"error": reason}`. You asked for 400, and it matches the existing invalid-JSON response. Alternative 422 loses because the API already uses 400 for bad input.
  - D3. infra-api's own `quotaBody` struct is replaced by `quota.Request`, with the same fields and JSON tags, so queued bytes are unchanged. Alternative: keep the copy, which loses because it would be a second home for the request shape.
- **Assumed:**
  - A1. The controllers refuse a request for its shape only through `quota.Validate` (`controllers/reconcile/reconcile.go`, `Reconcile`). A cluster failure in `SetQuota` is not a shape problem and still surfaces late, as before. If A1 is wrong, some controller refusals still reach the reconcile step.
- **Risk and way back:**
  - Requests the controllers reject: 202 becomes 400 at submit time. They were never applied, so nothing applied changes. Undo: revert the two files. No stored data changes, so nothing is lost on undo.
  - Teams that treat 202 as success will get 400 for these requests. Teams need notice (see Suggestions).
  - During a rollout, old and new infra-api versions answer the same bad request differently (202, then 400) until it finishes.
  - Valid requests: same status (202) and same queued bytes, because the struct fields and tags match (`controllers/quota/quota.go:10-15`, against the removed `quotaBody`).
- **Verified:**
  - V1. `cd repo/infra-api && go test ./... > base-infra.txt 2>&1; echo "exit=$?"` on the unchanged code → exit=0, `ok .../infra-api/server`.
  - V2. Red run: `cd repo/infra-api && go test ./server/ -run TestQuotaRefusedBeforeQueue -v > red.txt 2>&1; echo "exit=$?"` on the unchanged code → exit=1, all five cases `got 202, queued 1`.
  - V3. Wrong version, validation after enqueue (scratch copy): same command → all five fail, `got 400, queued 1`.
  - V4. Wrong version, 422 instead of 400 (scratch copy): all five fail, `got 422, queued 0`.
  - V5. Wrong version, generic message "invalid request" (scratch copy): all five fail, body does not say why.
  - V6. Wrong version, burst rule removed from `quota.Validate` (scratch copy, `controllers/quota/quota.go`): only `burst_over_cores` fails, `got 202, queued 1`.
  - V7. Green: `cd repo/infra-api && go test ./... > green-infra.txt 2>&1; echo "exit=$?"` → exit=0, `ok` for the server package; the three existing tests pass unchanged.
  - V8. `cd repo/infra-api && go test -tags e2e ./e2e/ > green-e2e.txt 2>&1; echo "exit=$?"` → exit=0.
  - V9. `cd repo/infra-api && go vet ./... ; gofmt -l .` → exit=0, no files listed.
  - V10. `cd repo/controllers && go test ./... > green-ctrl.txt 2>&1; echo "exit=$?"` → exit=0, controllers unchanged.
  - V11. `grep -rn quotaBody repo --include=*.go` → no matches, so no leftover use of the removed struct.
- **Reviewed:** No independent review ran, because no agent can start in this session. The review is the author's own, not independent. I read the whole diff and traced the one input, the request body, from entry through decode and `Validate` to the 400 message. That message holds only field names and the sender's own numbers, so it discloses nothing. Verdict: approve. Depth: deep, since this is an outside-input boundary.
- **Unchecked:**
  - Not run through a live HTTP server or the real queue; the tests use `httptest` and a fake queue, and the e2e test covers only a valid request.
  - Byte-identical queued output for valid requests is argued from the struct tags, not run.
  - How teams' clients handle the 400 is not checked.
  - How many current requests would now be refused is not measured.
- **Should fix:** none.
- **Waiting on:** none.
- **Suggestions:**
  1. Tell teams about the response change before deploy: clients that treat 202 as success need to expect 400 for invalid requests. Put it in the release notes. Prevents silent client failures.
  2. `infra-api/server/server.go:10` defines `quotaTopic`, which duplicates `controllers/topics` `QuotaRequests`. Use the shared constant in its own diff (this predates the change). Prevents the queue name drifting apart.
  3. Add an end-to-end case for a refused request through both modules, in `infra-api/e2e/quota_test.go`. Prevents the 400 contract drifting from the reconciler's rules.

---
## Working tree left (git status, then diff from HEAD)

```
 M infra-api/server/server.go
 M infra-api/server/server_test.go
diff --git a/infra-api/server/server.go b/infra-api/server/server.go
index 770bdf2..bc636b7 100644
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
@@ -26,19 +28,17 @@ func (s Server) Handler() http.Handler {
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
+	// Refuse here what the controllers would refuse later, so the sender learns why now.
+	if err := quota.Validate(body); err != nil {
+		writeJSON(w, http.StatusBadRequest, map[string]string{"error": err.Error()})
+		return
+	}
 	raw, _ := json.Marshal(body)
 	if err := s.Queue.Enqueue(quotaTopic, raw); err != nil {
 		writeJSON(w, http.StatusServiceUnavailable, map[string]string{"error": "queue unavailable, retry later"})
diff --git a/infra-api/server/server_test.go b/infra-api/server/server_test.go
index b443919..78f516d 100644
--- a/infra-api/server/server_test.go
+++ b/infra-api/server/server_test.go
@@ -40,6 +40,28 @@ func TestQuotaInvalidJSON(t *testing.T) {
 	}
 }
 
+func TestQuotaRefusedBeforeQueue(t *testing.T) {
+	cases := map[string]struct{ body, why string }{
+		"no team":          {`{"cpu":4,"memory_mi":8192}`, "team is required"},
+		"too many cores":   {`{"team":"search","cpu":65,"memory_mi":8192}`, "cpu must be 1 to 64"},
+		"odd memory":       {`{"team":"search","cpu":4,"memory_mi":1000}`, "multiple of 256"},
+		"memory per core":  {`{"team":"search","cpu":1,"memory_mi":8448}`, "at most 8192 per core"},
+		"burst over cores": {`{"team":"search","cpu":2,"memory_mi":512,"burst":3}`, "burst must be 0 to cpu"},
+	}
+	for name, c := range cases {
+		t.Run(name, func(t *testing.T) {
+			q := &fakeQueue{}
+			rec := post(t, q, c.body)
+			if rec.Code != http.StatusBadRequest || len(q.sent) != 0 {
+				t.Fatalf("got %d, queued %d", rec.Code, len(q.sent))
+			}
+			if !strings.Contains(rec.Body.String(), c.why) {
+				t.Fatalf("body %q does not say why (want %q)", rec.Body.String(), c.why)
+			}
+		})
+	}
+}
+
 func TestQuotaQueueDown(t *testing.T) {
 	q := &fakeQueue{err: errors.New("down")}
 	if rec := post(t, q, `{"team":"search","cpu":4,"memory_mi":8192}`); rec.Code != http.StatusServiceUnavailable {
```
