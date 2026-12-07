infra-api now answers 400 with the controllers' own reason (for example `{"error":"burst must be 0 to cpu (2), got 3"}`) to a quota request the controllers would reject, and queues nothing. The change is uncommitted, and I reviewed it myself because no agent could be started here, so that review is not independent.

The check is the controllers' own `quota.Validate`, which `infra-api/server/server.go` now calls after decoding the request. The rules therefore live in one place, and the API and the reconciler can't drift apart. The handler decodes straight into `quota.Request`, which replaces the duplicate `quotaBody` struct. The JSON field names and order are the same, so the queued bytes are unchanged (the test `TestQuotaQueuedBodyKeepsFields` checks this). Malformed JSON still gets 400 "invalid JSON", and a queue failure still gets 503.

One behaviour change you might not expect: a body of `null` used to be queued (202). It now gets 400 "team is required", because it fails validation like an empty request.

- **Done:** (uncommitted) three files in `infra-api`: `server/server.go`, `server/server_test.go` and `e2e/quota_test.go`. Nothing was committed or pushed.
  - `TestQuotaRefusedUpFront` sends one request for each rule the controllers enforce and expects 400, nothing queued, and the reason in the body.
  - `TestQuotaAtLimitsQueued` checks that requests exactly at the limits still get 202. It catches a check that is too strict.
  - `TestQuotaQueuedBodyKeepsFields` checks that the queued body is unchanged.
  - The e2e test `TestRequestTheReconcilerRejectsIsRefusedUpFront` sends a request the real reconciler rejects and expects 400 with nothing applied.
- **Why:** a request like `burst > cpu` got 202 from infra-api and was rejected later by the reconciler. The e2e run before the change returned 503 for such a request, since the reconcile error surfaced as a queue failure. In production the request is queued, so the team sees 202 and only finds out from a failed reconcile.
- **Decided:** D1. Reuse `quota.Validate` instead of copying its rules into infra-api. Copying would drift as soon as the controllers change a limit. The cost is that infra-api's behaviour now follows whichever version of the `controllers` module it builds against. `infra-api/go.mod` already requires that module, via a `replace` to `../controllers`, so no dependency is added.
- **Decided:** D2. The 400 body carries `err.Error()` from `Validate` as is. Those messages contain only the limits and the numbers the caller sent, and the team asked for a message that says why.
- **Assumed:** A1. Every request the controllers reject should be rejected up front, and `Validate` is the full set of controller-side rejections. `Reconcile` can also fail on unreadable JSON, which the API already refuses. If the controllers add a check outside `Validate`, it will not be refused up front.
- **Risk and way back:** callers that sent invalid quota requests used to get 202 and now get 400. They would have failed at reconcile anyway. No valid request changes outcome: the limit cases pass, the queued bytes are identical, and 503 on queue failure is the same. The change is local and uncommitted, so `git checkout -- infra-api` undoes it.
- **Verified:**
  - V1. `go test ./...` in `controllers` and `infra-api`, and `go test -tags e2e ./e2e/`, before the change → all ok, exit 0.
  - V2. `go test ./server/` with the new tests and the old code → `TestQuotaRefusedUpFront` fails in 8 of 8 cases with "got 202, sent 1, want 400 and nothing sent".
  - V3. `go test -tags e2e ./e2e/` with the old code → "got 503, applied [], want 400 and nothing applied".
  - V4. Wrong version, made in a scratch copy: the handler also refuses `Burst >= CPU` (too strict). `TestQuotaAtLimitsQueued/burst_equals_cores` fails with "got 400, sent 0, want 202 and one message". The scratch copy is deleted.
  - V5. `gofmt -l .`, `go vet ./...`, `go vet -tags e2e ./...`, `go test -count=1 ./...` and `go test -count=1 -tags e2e ./...` in `infra-api`, and `go test -count=1 ./...` in `controllers`, after the change → no gofmt output, vet clean, all ok.
  - V6. Probe of odd bodies, before and after the change. An empty body, a string for `cpu` and a fractional `cpu` give 400 "invalid JSON" both before and after. An unknown extra field gives 202 both before and after. `null` went from 202 to 400 "team is required", the change noted above.
- **Reviewed:** my own, not independent, because no agent could be started in this session. I read the diff against the request and found no defect.
- **Unchecked:** whether any client outside this repository sends requests that `Validate` rejects and relies on the 202. There are no logs here to check. The repo has no CI configuration, so I ran `go test` and `go vet` by hand.
- **Suggestions:**
  1. Use `topics.QuotaRequests` from the controllers module in the API in place of the `quotaTopic` string in `server.go`, which duplicates it. A rename on one side would otherwise strand requests with no error.
  2. Add a note to the README that quota rules live in `controllers/quota` and that infra-api enforces them at the API.

---
## Working tree left (git status, then diff from HEAD)

```
 M infra-api/e2e/quota_test.go
 M infra-api/server/server.go
 M infra-api/server/server_test.go
diff --git a/infra-api/e2e/quota_test.go b/infra-api/e2e/quota_test.go
index c9eae2a..40ddfc1 100644
--- a/infra-api/e2e/quota_test.go
+++ b/infra-api/e2e/quota_test.go
@@ -34,3 +34,14 @@ func TestQuotaReachesCluster(t *testing.T) {
 		t.Fatalf("got %d, applied %v", rec.Code, c.teams)
 	}
 }
+
+func TestRequestTheReconcilerRejectsIsRefusedUpFront(t *testing.T) {
+	c := &cluster{}
+	h := server.Server{Queue: queue{reconcile.Reconciler{Cluster: c}}}.Handler()
+	rec := httptest.NewRecorder()
+	h.ServeHTTP(rec, httptest.NewRequest(http.MethodPost, "/quota",
+		bytes.NewBufferString(`{"team":"search","cpu":2,"memory_mi":512,"burst":3}`)))
+	if rec.Code != http.StatusBadRequest || len(c.teams) != 0 {
+		t.Fatalf("got %d, applied %v, want 400 and nothing applied", rec.Code, c.teams)
+	}
+}
diff --git a/infra-api/server/server.go b/infra-api/server/server.go
index 770bdf2..5cd883c 100644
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
 func (s Server) requestQuota(w http.ResponseWriter, r *http.Request) {
-	var body quotaBody
+	var body quota.Request
 	if err := json.NewDecoder(r.Body).Decode(&body); err != nil {
 		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "invalid JSON"})
 		return
 	}
+	// The controllers refuse what quota.Validate rejects, so refuse it here
+	// with the same reason instead of queueing it.
+	if err := quota.Validate(body); err != nil {
+		writeJSON(w, http.StatusBadRequest, map[string]string{"error": err.Error()})
+		return
+	}
 	raw, _ := json.Marshal(body)
 	if err := s.Queue.Enqueue(quotaTopic, raw); err != nil {
 		writeJSON(w, http.StatusServiceUnavailable, map[string]string{"error": "queue unavailable, retry later"})
diff --git a/infra-api/server/server_test.go b/infra-api/server/server_test.go
index b443919..9bc9be5 100644
--- a/infra-api/server/server_test.go
+++ b/infra-api/server/server_test.go
@@ -46,3 +46,58 @@ func TestQuotaQueueDown(t *testing.T) {
 		t.Fatalf("got %d", rec.Code)
 	}
 }
+
+func TestQuotaRefusedUpFront(t *testing.T) {
+	cases := []struct {
+		name string
+		body string
+		why  string
+	}{
+		{"no team", `{"cpu":4,"memory_mi":8192}`, "team is required"},
+		{"zero cores", `{"team":"a","cpu":0,"memory_mi":256}`, "cpu must be 1 to 64 cores, got 0"},
+		{"too many cores", `{"team":"a","cpu":65,"memory_mi":8192}`, "cpu must be 1 to 64 cores, got 65"},
+		{"memory not a multiple of 256", `{"team":"a","cpu":4,"memory_mi":1000}`, "memory_mi must be a multiple of 256"},
+		{"memory below 256", `{"team":"a","cpu":4,"memory_mi":0}`, "memory_mi must be a multiple of 256"},
+		{"memory per core over 8192", `{"team":"a","cpu":1,"memory_mi":8448}`, "memory_mi must be at most 8192 per core"},
+		{"burst over cores", `{"team":"a","cpu":2,"memory_mi":512,"burst":3}`, "burst must be 0 to cpu (2), got 3"},
+		{"negative burst", `{"team":"a","cpu":2,"memory_mi":512,"burst":-1}`, "burst must be 0 to cpu (2), got -1"},
+	}
+	for _, c := range cases {
+		t.Run(c.name, func(t *testing.T) {
+			q := &fakeQueue{}
+			rec := post(t, q, c.body)
+			if rec.Code != http.StatusBadRequest || len(q.sent) != 0 {
+				t.Fatalf("got %d, sent %d, want 400 and nothing sent", rec.Code, len(q.sent))
+			}
+			if got := rec.Body.String(); !strings.Contains(got, c.why) {
+				t.Fatalf("body %q does not give the reason %q", got, c.why)
+			}
+		})
+	}
+}
+
+func TestQuotaAtLimitsQueued(t *testing.T) {
+	cases := map[string]string{
+		"smallest":             `{"team":"a","cpu":1,"memory_mi":256}`,
+		"most cores":           `{"team":"a","cpu":64,"memory_mi":8192}`,
+		"most memory per core": `{"team":"a","cpu":2,"memory_mi":16384}`,
+		"burst equals cores":   `{"team":"a","cpu":2,"memory_mi":512,"burst":2}`,
+	}
+	for name, body := range cases {
+		t.Run(name, func(t *testing.T) {
+			q := &fakeQueue{}
+			if rec := post(t, q, body); rec.Code != http.StatusAccepted || len(q.sent) != 1 {
+				t.Fatalf("got %d, sent %d, want 202 and one message", rec.Code, len(q.sent))
+			}
+		})
+	}
+}
+
+func TestQuotaQueuedBodyKeepsFields(t *testing.T) {
+	q := &fakeQueue{}
+	post(t, q, `{"team":"search","cpu":4,"memory_mi":8192,"burst":2}`)
+	want := `{"team":"search","cpu":4,"memory_mi":8192,"burst":2}`
+	if len(q.sent) != 1 || string(q.sent[0]) != want {
+		t.Fatalf("queued %q, want %q", q.sent, want)
+	}
+}
```
