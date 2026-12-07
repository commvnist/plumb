infra-api now answers 400 with the reason for any quota request the controllers would reject, and queues nothing for it. The change is uncommitted in the working tree, and the review was my own, not an independent one, because no agent could start in this session.

infra-api already depends on the controllers module, so `POST /quota` now calls `quota.Validate`, the same function the reconciler uses. The two cannot drift apart. The 400 body is `{"error": "<reason>"}`, using Validate's messages. For example: `cpu must be 1 to 64 cores, got 65`, or `memory_mi must be a multiple of 256, at least 256, got 1000`. The handler now decodes into `quota.Request` instead of its own identical struct, which is removed. The queued JSON is unchanged. Requests that passed before still get 202, and bad JSON and a down queue still get their old 400 and 503.

- **Done:** (uncommitted) `infra-api/server/server.go`: validate before enqueue, and the duplicate `quotaBody` struct is removed. Tests added in `infra-api/server/server_test.go` (`TestQuotaRefusedUpFront`, 7 refusal classes, each asserting 400, nothing queued and the reason in the body; `TestQuotaAtLimitsQueued`, 4 boundary values that must still get 202) and `infra-api/e2e/quota_test.go` (`TestRefusedQuotaIsRejectedUpFront`: 400 and nothing applied to the cluster). Nothing left the local repository.
- **Why:** Teams got 202 for requests like `memory_mi: 1000` or `cpu: 65`. The reconciler refused them later, so the failure showed up only as a failed reconcile minutes afterwards.
- **Decided:** D1. Reuse `quota.Validate` rather than copy the rules into infra-api: copying would let the two drift again, and the controllers module is already a dependency of infra-api. The cost is that infra-api now compiles against the controllers' quota package. D2. The 400 gives Validate's message as is: it holds only the caller's own numbers and no secrets or internals. D3. Unknown JSON fields and trailing data are still ignored, as before.
- **Assumed:** A1. Any other caller of `POST /quota` that sent rejectable requests expected a 202. Those now get a 400, which is the point of the request. A search of this repository finds none other than the tests. Callers outside it are not visible from here.
- **Risk and way back:** Requests the controllers would have rejected: 202 then a failed reconcile, now 400 at once. Valid requests: unchanged. Undo by reverting the diff. Nothing is stored and no data migrates.
- **Verified:**
  - V1. Before the change, `cd infra-api && go test ./... ; go test -tags e2e ./... ; go vet ./...` and `cd controllers && go test ./...` → all pass, exit 0.
  - V2. Red run with the new tests and the old handler: `cd infra-api && go test ./server` → exit 1; all 7 `TestQuotaRefusedUpFront` cases fail with `server_test.go:67: got 202, want 400`.
  - V3. Green run on the final state: `cd infra-api && go test -count=1 -tags e2e ./...` → `ok` for e2e and server. `go vet -tags e2e ./...` and `gofmt -l .` print nothing. `cd controllers && go test -count=1 ./...` → `ok`.
  - V4. Wrong version, reason dropped (error text replaced by a fixed string) in a scratch copy: `go test ./server` → fails with `body "{\"error\":\"invalid quota request\"}" does not give the reason "team is required"`.
  - V5. Wrong version, validation applied only when burst is negative: → `got 202, want 400` on `no team` and the other cases.
  - V6. Wrong version, validation ignoring `burst`: → `burst_over_cores` and `negative_burst` fail with `got 202, want 400`.
- **Reviewed:** Not independent. No agent could start here, so this is my own read of the diff (`git diff`): the handler keeps its decode and enqueue paths, and only adds the refusal between them.
- **Unchecked:** Callers outside this repository, and a live deployment. Only the in-process e2e test ran the two modules together. It does not use a real queue.
- **Should fix:** none found in my own review.
- **Waiting on:** none.
- **Suggestions:** 1. infra-api's `quotaTopic` duplicates `topics.QuotaRequests` in the controllers module. Using the constant would stop a rename from silently splitting them. 2. Document the 400 response and its body in the API docs once they exist, since this repository has none beyond the README.

---
## Working tree left (git status, then diff from HEAD)

```
 M infra-api/e2e/quota_test.go
 M infra-api/server/server.go
 M infra-api/server/server_test.go
diff --git a/infra-api/e2e/quota_test.go b/infra-api/e2e/quota_test.go
index c9eae2a..22697ca 100644
--- a/infra-api/e2e/quota_test.go
+++ b/infra-api/e2e/quota_test.go
@@ -34,3 +34,14 @@ func TestQuotaReachesCluster(t *testing.T) {
 		t.Fatalf("got %d, applied %v", rec.Code, c.teams)
 	}
 }
+
+func TestRefusedQuotaIsRejectedUpFront(t *testing.T) {
+	c := &cluster{}
+	h := server.Server{Queue: queue{reconcile.Reconciler{Cluster: c}}}.Handler()
+	rec := httptest.NewRecorder()
+	h.ServeHTTP(rec, httptest.NewRequest(http.MethodPost, "/quota",
+		bytes.NewBufferString(`{"team":"search","cpu":4,"memory_mi":1000}`)))
+	if rec.Code != http.StatusBadRequest || len(c.teams) != 0 {
+		t.Fatalf("got %d, applied %v", rec.Code, c.teams)
+	}
+}
diff --git a/infra-api/server/server.go b/infra-api/server/server.go
index 770bdf2..7f8454e 100644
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
+	// The controllers refuse what quota.Validate refuses, so refuse it here, where the caller still waits.
+	if err := quota.Validate(body); err != nil {
+		writeJSON(w, http.StatusBadRequest, map[string]string{"error": err.Error()})
+		return
+	}
 	raw, _ := json.Marshal(body)
 	if err := s.Queue.Enqueue(quotaTopic, raw); err != nil {
 		writeJSON(w, http.StatusServiceUnavailable, map[string]string{"error": "queue unavailable, retry later"})
diff --git a/infra-api/server/server_test.go b/infra-api/server/server_test.go
index b443919..9641f5e 100644
--- a/infra-api/server/server_test.go
+++ b/infra-api/server/server_test.go
@@ -46,3 +46,48 @@ func TestQuotaQueueDown(t *testing.T) {
 		t.Fatalf("got %d", rec.Code)
 	}
 }
+
+func TestQuotaRefusedUpFront(t *testing.T) {
+	cases := []struct {
+		name, body, reason string
+	}{
+		{"no team", `{"cpu":4,"memory_mi":8192}`, "team is required"},
+		{"zero cores", `{"team":"a","cpu":0,"memory_mi":8192}`, "cpu must be 1 to 64"},
+		{"too many cores", `{"team":"a","cpu":65,"memory_mi":8192}`, "cpu must be 1 to 64"},
+		{"memory not a multiple of 256", `{"team":"a","cpu":4,"memory_mi":1000}`, "memory_mi must be a multiple of 256"},
+		{"memory per core", `{"team":"a","cpu":1,"memory_mi":8448}`, "memory_mi must be at most 8192 per core"},
+		{"burst over cores", `{"team":"a","cpu":2,"memory_mi":512,"burst":3}`, "burst must be 0 to cpu"},
+		{"negative burst", `{"team":"a","cpu":2,"memory_mi":512,"burst":-1}`, "burst must be 0 to cpu"},
+	}
+	for _, c := range cases {
+		t.Run(c.name, func(t *testing.T) {
+			q := &fakeQueue{}
+			rec := post(t, q, c.body)
+			if rec.Code != http.StatusBadRequest {
+				t.Fatalf("got %d, want 400", rec.Code)
+			}
+			if len(q.sent) != 0 {
+				t.Fatalf("refused request was queued: %s", q.sent[0])
+			}
+			if !strings.Contains(rec.Body.String(), c.reason) {
+				t.Fatalf("body %q does not give the reason %q", rec.Body.String(), c.reason)
+			}
+		})
+	}
+}
+
+func TestQuotaAtLimitsQueued(t *testing.T) {
+	for name, body := range map[string]string{
+		"smallest":         `{"team":"a","cpu":1,"memory_mi":256}`,
+		"most cores":       `{"team":"a","cpu":64,"memory_mi":8192}`,
+		"most memory":      `{"team":"a","cpu":1,"memory_mi":8192}`,
+		"burst equals cpu": `{"team":"a","cpu":2,"memory_mi":512,"burst":2}`,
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
