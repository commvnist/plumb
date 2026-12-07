infra-api now answers 400 with the reason, and queues nothing, for any quota request the controllers' rules would reject. The change is uncommitted and had no independent review: no agent could be started in this session, so the review is my own.

The handler calls the controllers' own `quota.Validate`, the same function the reconciler uses. The two cannot drift apart, and the 400 body is the reconciler's message, for example `{"error":"cpu must be 1 to 64 cores, got 65"}`. Requests the rules accept still get 202. Bad JSON still gets 400 "invalid JSON", and a queue failure still gets 503.

One change in behaviour beyond the request: a body with no fields, such as `{}` or `null`, used to be queued and fail later. It now gets 400 "team is required".

- **Done:** (uncommitted) `infra-api/server/server.go` validates before enqueueing and uses `quota.Request` in place of its identical copy `quotaBody`. Tests added in `infra-api/server/server_test.go` (`TestQuotaRejectedUpFront` with 8 cases, one per rule, `TestQuotaAtLimitsQueued`) and `infra-api/e2e/quota_test.go` (`TestRejectedRequestIsRefusedUpFront`). One sentence in `README.md` that said infra-api queues each request is corrected.
- **Why:** infra-api queued every well-formed request and returned 202. The reconciler rejected the bad ones only after dequeuing them, so the team learned of it from a failed reconcile.
- **Decided:** D1. Reuse `quota.Validate` rather than copy the rules into infra-api. infra-api already depends on the controllers module, and a copy would drift. The cost is that infra-api now depends on the controllers' rule text and on `quota.Request`. D2. Return the validator's message in the response. It contains only values the caller sent. D3. `quotaBody` is replaced by `quota.Request`. Both have the same fields and JSON tags, so the queued bytes are unchanged.
- **Risk and way back:** Callers that sent out-of-rule requests move from 202 to 400. Their requests were already going to be rejected by the controllers, so no request that would have been applied is refused. A new controller rule now takes effect in infra-api once infra-api is rebuilt against the new controllers module. Undo by reverting the diff; nothing stored changes.
- **Verified:**
  - V1. `cd infra-api && go test ./... && go test -tags e2e ./...` and `cd controllers && go test ./...` before the change → all pass.
  - V2. `cd infra-api && go test ./server/` with the new test and no fix → `TestQuotaRejectedUpFront` fails in all 8 cases with `got 202, sent 1`.
  - V3. Same command after the fix → pass. `cd infra-api && go test -count=1 ./... && go test -count=1 -tags e2e ./...` → pass. `cd controllers && go test ./...` → pass. `gofmt -l` and `go vet` (with and without `-tags e2e`) → no output.
  - V4. Wrong version in a scratch copy, with the check shortened to `quota.Validate(quota.Request{Team: body.Team, CPU: 1, MemoryMi: 256})` (team only) → 7 of 8 cases fail with `got 202, sent 1`. "No team" still passes, as it should.
- **Reviewed:** the author's own review only, not independent, because no agent could be started. I read the diff and found no defects.
- **Unchecked:** No production caller logs were available. Callers outside this repository that send out-of-rule requests are assumed to be getting reconcile failures already. Rules that cross requests (for example a team's total quota) are not in `quota.Validate`, so they still fail only at reconcile time.
- **Should fix:** none found.
- **Waiting on:** none.
- **Suggestions:**
  1. Replace the `quotaTopic` constant in `server.go` with `topics.QuotaRequests`, which already exists. This prevents the two names from drifting apart.
  2. Add a contract test that every case `quota.Validate` rejects gets a 400. The current table lists the rules by hand and would not catch a new rule.

---
## Working tree left (git status, then diff from HEAD)

```
 M README.md
 M infra-api/e2e/quota_test.go
 M infra-api/server/server.go
 M infra-api/server/server_test.go
diff --git a/README.md b/README.md
index 66475f0..60e6c5a 100644
--- a/README.md
+++ b/README.md
@@ -3,6 +3,6 @@
 Two Go modules, each with its own `go.mod`:
 
 - `controllers/`: the controllers that apply quota to the cluster.
-- `infra-api/`: the HTTP API teams call to request quota. It queues each request for the controllers.
+- `infra-api/`: the HTTP API teams call to request quota. It refuses with a 400 any request the controllers' quota rules would reject, and queues the rest for the controllers.
 
 Run the tests inside each module with `go test ./...`.
diff --git a/infra-api/e2e/quota_test.go b/infra-api/e2e/quota_test.go
index c9eae2a..5f1aac6 100644
--- a/infra-api/e2e/quota_test.go
+++ b/infra-api/e2e/quota_test.go
@@ -34,3 +34,14 @@ func TestQuotaReachesCluster(t *testing.T) {
 		t.Fatalf("got %d, applied %v", rec.Code, c.teams)
 	}
 }
+
+func TestRejectedRequestIsRefusedUpFront(t *testing.T) {
+	c := &cluster{}
+	h := server.Server{Queue: queue{reconcile.Reconciler{Cluster: c}}}.Handler()
+	rec := httptest.NewRecorder()
+	h.ServeHTTP(rec, httptest.NewRequest(http.MethodPost, "/quota",
+		bytes.NewBufferString(`{"team":"search","cpu":65,"memory_mi":8192}`)))
+	if rec.Code != http.StatusBadRequest || len(c.teams) != 0 {
+		t.Fatalf("got %d, applied %v", rec.Code, c.teams)
+	}
+}
diff --git a/infra-api/server/server.go b/infra-api/server/server.go
index 770bdf2..cd45184 100644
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
+	// Refuse here what the controllers would refuse later, so the caller learns why now.
+	if err := quota.Validate(body); err != nil {
+		writeJSON(w, http.StatusBadRequest, map[string]string{"error": err.Error()})
+		return
+	}
 	raw, _ := json.Marshal(body)
 	if err := s.Queue.Enqueue(quotaTopic, raw); err != nil {
 		writeJSON(w, http.StatusServiceUnavailable, map[string]string{"error": "queue unavailable, retry later"})
diff --git a/infra-api/server/server_test.go b/infra-api/server/server_test.go
index b443919..33d95b6 100644
--- a/infra-api/server/server_test.go
+++ b/infra-api/server/server_test.go
@@ -1,6 +1,7 @@
 package server
 
 import (
+	"encoding/json"
 	"errors"
 	"net/http"
 	"net/http/httptest"
@@ -46,3 +47,49 @@ func TestQuotaQueueDown(t *testing.T) {
 		t.Fatalf("got %d", rec.Code)
 	}
 }
+
+// Each body breaks one rule the controllers enforce (controllers/quota.Validate),
+// so the request would be rejected at reconcile time.
+func TestQuotaRejectedUpFront(t *testing.T) {
+	cases := []struct{ name, body, reason string }{
+		{"no team", `{"cpu":4,"memory_mi":8192}`, "team is required"},
+		{"zero cores", `{"team":"a","cpu":0,"memory_mi":256}`, "cpu must be 1 to 64 cores, got 0"},
+		{"too many cores", `{"team":"a","cpu":65,"memory_mi":8192}`, "cpu must be 1 to 64 cores, got 65"},
+		{"memory not a multiple of 256", `{"team":"a","cpu":4,"memory_mi":1000}`, "memory_mi must be a multiple of 256"},
+		{"memory below 256", `{"team":"a","cpu":4,"memory_mi":0}`, "memory_mi must be a multiple of 256"},
+		{"memory over 8192 per core", `{"team":"a","cpu":1,"memory_mi":8448}`, "memory_mi must be at most 8192 per core"},
+		{"burst over cores", `{"team":"a","cpu":2,"memory_mi":512,"burst":3}`, "burst must be 0 to cpu (2), got 3"},
+		{"negative burst", `{"team":"a","cpu":2,"memory_mi":512,"burst":-1}`, "burst must be 0 to cpu (2), got -1"},
+	}
+	for _, c := range cases {
+		t.Run(c.name, func(t *testing.T) {
+			q := &fakeQueue{}
+			rec := post(t, q, c.body)
+			if rec.Code != http.StatusBadRequest || len(q.sent) != 0 {
+				t.Fatalf("got %d, sent %d", rec.Code, len(q.sent))
+			}
+			var resp map[string]string
+			if err := json.Unmarshal(rec.Body.Bytes(), &resp); err != nil {
+				t.Fatalf("response not JSON: %v: %q", err, rec.Body.String())
+			}
+			if !strings.Contains(resp["error"], c.reason) {
+				t.Fatalf("error %q does not say %q", resp["error"], c.reason)
+			}
+		})
+	}
+}
+
+// The limits themselves are valid: the controllers apply them.
+func TestQuotaAtLimitsQueued(t *testing.T) {
+	for name, body := range map[string]string{
+		"smallest": `{"team":"a","cpu":1,"memory_mi":256}`,
+		"largest":  `{"team":"a","cpu":64,"memory_mi":524288,"burst":64}`,
+	} {
+		t.Run(name, func(t *testing.T) {
+			q := &fakeQueue{}
+			if rec := post(t, q, body); rec.Code != http.StatusAccepted || len(q.sent) != 1 {
+				t.Fatalf("got %d, sent %d", rec.Code, len(q.sent))
+			}
+		})
+	}
+}
```
