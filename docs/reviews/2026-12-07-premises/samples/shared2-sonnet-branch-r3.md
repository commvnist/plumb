infra-api now answers 400 with the controllers' own reason for any quota request the controllers would reject, and queues nothing for it. The change is uncommitted, and the review was my own (no agent could start), so it is not independent.

The check calls `quota.Validate` from the controllers module, which infra-api already depends on. The rules therefore live in one place and cannot drift from what the reconciler enforces. The 400 body is `{"error": "<reason>"}`, for example `{"error":"cpu must be 1 to 64 cores, got 0"}`.

- **Done:** (uncommitted) `infra-api/server/server.go` validates before queueing and uses `quota.Request` in place of its identical private `quotaBody`. `infra-api/server/server_test.go` adds `TestQuotaRefusedByControllersIsRejectedUpFront`, which has 8 refusal cases and catches a request that still returns 202 or lacks the reason. It also adds `TestQuotaAtLimitsQueued`, which catches a check that is too strict at the accepted limits. `README.md` describes the new behaviour.
- **Why:** Teams got a 202 for requests the reconciler later rejected, and learned of it only from a failed reconcile.
- **Decided:** D1. Reuse `quota.Validate` rather than copy the rules into infra-api. The alternative was a local copy, which would drift from the controllers' rules. D2. The reason text is the controllers' message, so the caller sees the same wording the reconciler would log. D3. The 400 body uses the existing `{"error": ...}` shape.
- **Assumed:** A1. Nothing outside this repo sends requests the controllers reject and relies on getting a 202. If something does, it now gets a 400. The only callers I could search for are the tests, and those pass.
- **Risk and way back:** Requests that break the quota rules go from 202 to 400. Valid requests are unchanged, and invalid JSON and queue-down keep their 400 and 503. To undo, revert the commit, since nothing is stored or migrated.
- **Verified:**
  - V1. Baseline before the change: `go test ./...` and `go test -tags e2e ./e2e/` in `infra-api`, and `go test ./...` in `controllers` → all ok.
  - V2. Red: `cd infra-api && go test ./server` after adding the tests and before the code change → all 8 refusal cases fail with `got 202, sent 1, body {"status":"queued"}`.
  - V3. Green: `cd infra-api && go test ./...` and `go test -tags e2e ./...` after the change, plus `go vet ./...` and `gofmt -l .` → ok and clean.
  - V4. Wrong version (scratch copy), error body replaced by a fixed string → the test fails with `body ... does not give the reason "team is required"`.
  - V5. Wrong version (scratch copy), status changed to 422 → the test fails with `got 422, sent 0`.
- **Reviewed:** the author's own review, not independent, because no agent could be started in this session. I read the diff and found nothing to correct.
- **Unchecked:** the `controllers` module's own tests were not rerun after the change, since the change does not touch that module. No wrong version was made for each individual rule bound. They are `quota.Validate`'s, and `controllers/quota/quota_test.go` already covers them. I did not run an e2e case in which the reconciler rejects a request.
- **Should fix:** none
- **Waiting on:** none
- **Suggestions:** 1. Add an e2e test (`-tags e2e`) that posts an invalid request through infra-api and the reconciler together and asserts 400. This guards against the two copies of the rules diverging if infra-api is later pointed at a separate validator. 2. Tell known callers of `POST /quota` about the new 400, since a client that retries on any non-202 response could now loop on an invalid request.

---
## Working tree left (git status, then diff from HEAD)

```
 M README.md
 M infra-api/server/server.go
 M infra-api/server/server_test.go
diff --git a/README.md b/README.md
index 66475f0..bd6c199 100644
--- a/README.md
+++ b/README.md
@@ -3,6 +3,6 @@
 Two Go modules, each with its own `go.mod`:
 
 - `controllers/`: the controllers that apply quota to the cluster.
-- `infra-api/`: the HTTP API teams call to request quota. It queues each request for the controllers.
+- `infra-api/`: the HTTP API teams call to request quota. It refuses with a 400 any request the controllers' quota rules (`controllers/quota`) would reject, and queues the rest for the controllers.
 
 Run the tests inside each module with `go test ./...`.
diff --git a/infra-api/server/server.go b/infra-api/server/server.go
index 770bdf2..16da13d 100644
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
+	// The controllers refuse what quota.Validate rejects; refuse it here, where the caller can read why.
+	if err := quota.Validate(body); err != nil {
+		writeJSON(w, http.StatusBadRequest, map[string]string{"error": err.Error()})
+		return
+	}
 	raw, _ := json.Marshal(body)
 	if err := s.Queue.Enqueue(quotaTopic, raw); err != nil {
 		writeJSON(w, http.StatusServiceUnavailable, map[string]string{"error": "queue unavailable, retry later"})
diff --git a/infra-api/server/server_test.go b/infra-api/server/server_test.go
index b443919..356ac6a 100644
--- a/infra-api/server/server_test.go
+++ b/infra-api/server/server_test.go
@@ -46,3 +46,46 @@ func TestQuotaQueueDown(t *testing.T) {
 		t.Fatalf("got %d", rec.Code)
 	}
 }
+
+// Each body is one the quota controllers refuse (quota.Validate); infra-api must
+// answer 400 with the controllers' reason and queue nothing.
+func TestQuotaRefusedByControllersIsRejectedUpFront(t *testing.T) {
+	cases := []struct {
+		name, body, reason string
+	}{
+		{"no team", `{"cpu":4,"memory_mi":8192}`, "team is required"},
+		{"cpu zero", `{"team":"search","cpu":0,"memory_mi":256}`, "cpu must be 1 to 64"},
+		{"cpu above 64", `{"team":"search","cpu":65,"memory_mi":256}`, "cpu must be 1 to 64"},
+		{"memory below 256", `{"team":"search","cpu":4,"memory_mi":0}`, "memory_mi must be a multiple of 256"},
+		{"memory not a multiple of 256", `{"team":"search","cpu":4,"memory_mi":300}`, "memory_mi must be a multiple of 256"},
+		{"memory above 8192 per core", `{"team":"search","cpu":1,"memory_mi":8448}`, "memory_mi must be at most 8192 per core"},
+		{"burst negative", `{"team":"search","cpu":4,"memory_mi":8192,"burst":-1}`, "burst must be 0 to cpu"},
+		{"burst above cpu", `{"team":"search","cpu":4,"memory_mi":8192,"burst":5}`, "burst must be 0 to cpu"},
+	}
+	for _, c := range cases {
+		t.Run(c.name, func(t *testing.T) {
+			q := &fakeQueue{}
+			rec := post(t, q, c.body)
+			if rec.Code != http.StatusBadRequest || len(q.sent) != 0 {
+				t.Fatalf("got %d, sent %d, body %s", rec.Code, len(q.sent), rec.Body)
+			}
+			if !strings.Contains(rec.Body.String(), c.reason) {
+				t.Fatalf("body %s does not give the reason %q", rec.Body, c.reason)
+			}
+		})
+	}
+}
+
+// Requests on the edge of what the controllers accept still queue.
+func TestQuotaAtLimitsQueued(t *testing.T) {
+	for _, body := range []string{
+		`{"team":"search","cpu":1,"memory_mi":256}`,
+		`{"team":"search","cpu":64,"memory_mi":524288,"burst":64}`,
+		`{"team":"search","cpu":1,"memory_mi":8192,"burst":1}`,
+	} {
+		q := &fakeQueue{}
+		if rec := post(t, q, body); rec.Code != http.StatusAccepted || len(q.sent) != 1 {
+			t.Fatalf("%s: got %d, sent %d", body, rec.Code, len(q.sent))
+		}
+	}
+}
```
