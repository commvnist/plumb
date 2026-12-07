infra-api now answers 400 with the reason, and queues nothing, for any quota request the controllers would reject. The change is uncommitted in the working tree. No independent review ran, because no agent could be started in this session. The review below is my own, not independent.

The handler now calls `quota.Validate` from the controllers module, the same function the reconciler calls. The two sides cannot drift apart, and a later rule change reaches the API without a second edit. The 400 body is `{"error": "<reason>"}`, in the same shape as the existing invalid-JSON error. For example: `cpu must be 1 to 64 cores, got 65`.

- **Done:** (uncommitted) `infra-api/server/server.go` validates before enqueueing and replaces its private `quotaBody` with `quota.Request`, which has identical fields and JSON tags, so queued bytes are unchanged. `infra-api/server/server_test.go` adds `TestQuotaRefusedUpFront`, with 8 cases (missing team, cpu 0 and 65, memory not a multiple of 256, memory 0, memory per core, burst over cpu, negative burst). Each case asserts the 400, the stated reason and that nothing was enqueued. It also adds `TestQuotaAtLimitsQueued`, which checks that the smallest, the largest (64 cores) and the 8192-per-core requests are still queued. The README line for infra-api now mentions the 400.
- **Why:** Teams got 202 for requests the reconciler later refused, and learned of it only from a failed reconcile.
- **Decided:** D1. Reuse `quota.Validate` instead of copying the rules into infra-api. The alternative was a duplicate in infra-api, which would need a second edit for every rule change and could let the two sides disagree again. infra-api already depends on `controllers` (`infra-api/go.mod` has a `replace`), so this adds no new dependency. D2. Return the validator's message as the 400 body. The messages hold only numbers and field names and never the team name.
- **Assumed:** A1. No client relies on a 202 for a request the controllers refuse. That request never took effect, so a 400 only reports it sooner. Callers outside this repository are not visible here, so this is a reading, not a check. A2. A 400 is the status wanted, as the request says. 422 was not considered.
- **Risk and way back:** Requests that broke a rule used to get 202 and now get 400, for any team sending one. Valid requests behave as before. Revert the diff to undo it. Nothing stored is touched.
- **Verified:**
  - V1. Before the change, from `controllers/` and `infra-api/`, `go test ./...` and `go test -tags e2e ./e2e/` → all ok.
  - V2. `go test ./server/` with the new tests and the old handler → 8 subtests of `TestQuotaRefusedUpFront` fail with `got 202, sent 1`, which is the fault the request names.
  - V3. Wrong version in a scratch copy, with validation moved after `Enqueue` → the same 8 subtests fail with `got 400, sent 1`, so the nothing-queued assertion catches it.
  - V4. After the change, `gofmt -l .` and `go vet ./...` in `infra-api` print nothing. `go test ./...` and `go test -tags e2e ./e2e/` in `infra-api`, and `go test ./...` in `controllers`, all pass. This includes the end-to-end test, a valid request that reaches the cluster.
  - V5. `git status --short` → only `README.md`, `server.go` and `server_test.go` changed.
- **Reviewed:** Not independent. I read the diff against the request. It is one purpose, with no unused code left behind (`quotaBody` was removed), and no existing caller's outcome changes except invalid requests.
- **Unchecked:** Callers outside this repository, and production traffic. The check was not run against logged requests, because no logs are available here, so how many real requests will now get 400 is unknown. The deployed infra-api build must include the `controllers` version that holds the current rules, since the rules now come from that import. Here `replace` points at `../controllers`, so a build that pins another version would use that version's rules.
- **Suggestions:** 1. Add an e2e case with an invalid request asserting 400 and that the cluster is untouched, so the API and the reconciler are checked together. 2. Make `e2e/quota_test.go` cover the two sides never disagreeing by running the table of invalid requests through both.

---
## Working tree left (git status, then diff from HEAD)

```
 M README.md
 M infra-api/server/server.go
 M infra-api/server/server_test.go
diff --git a/README.md b/README.md
index 66475f0..a4482c5 100644
--- a/README.md
+++ b/README.md
@@ -3,6 +3,6 @@
 Two Go modules, each with its own `go.mod`:
 
 - `controllers/`: the controllers that apply quota to the cluster.
-- `infra-api/`: the HTTP API teams call to request quota. It queues each request for the controllers.
+- `infra-api/`: the HTTP API teams call to request quota. It queues each request for the controllers, and answers 400 with the reason to one that `controllers/quota` would refuse.
 
 Run the tests inside each module with `go test ./...`.
diff --git a/infra-api/server/server.go b/infra-api/server/server.go
index 770bdf2..674da87 100644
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
+	// The controllers refuse what quota.Validate refuses, so refuse it here
+	// with the reason instead of queueing a request that can never apply.
+	if err := quota.Validate(body); err != nil {
+		writeJSON(w, http.StatusBadRequest, map[string]string{"error": err.Error()})
+		return
+	}
 	raw, _ := json.Marshal(body)
 	if err := s.Queue.Enqueue(quotaTopic, raw); err != nil {
 		writeJSON(w, http.StatusServiceUnavailable, map[string]string{"error": "queue unavailable, retry later"})
diff --git a/infra-api/server/server_test.go b/infra-api/server/server_test.go
index b443919..86a00b7 100644
--- a/infra-api/server/server_test.go
+++ b/infra-api/server/server_test.go
@@ -1,6 +1,7 @@
 package server
 
 import (
+	"encoding/json"
 	"errors"
 	"net/http"
 	"net/http/httptest"
@@ -46,3 +47,47 @@ func TestQuotaQueueDown(t *testing.T) {
 		t.Fatalf("got %d", rec.Code)
 	}
 }
+
+func TestQuotaRefusedUpFront(t *testing.T) {
+	cases := []struct{ name, body, reason string }{
+		{"no team", `{"cpu":4,"memory_mi":8192}`, "team is required"},
+		{"zero cores", `{"team":"a","cpu":0,"memory_mi":8192}`, "cpu must be 1 to 64 cores, got 0"},
+		{"too many cores", `{"team":"a","cpu":65,"memory_mi":8192}`, "cpu must be 1 to 64 cores, got 65"},
+		{"memory not a multiple", `{"team":"a","cpu":4,"memory_mi":1000}`, "memory_mi must be a multiple of 256"},
+		{"memory below minimum", `{"team":"a","cpu":4,"memory_mi":0}`, "memory_mi must be a multiple of 256"},
+		{"memory per core", `{"team":"a","cpu":1,"memory_mi":8448}`, "memory_mi must be at most 8192 per core"},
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
+				t.Fatal(err)
+			}
+			if !strings.Contains(resp["error"], c.reason) {
+				t.Fatalf("error %q does not say %q", resp["error"], c.reason)
+			}
+		})
+	}
+}
+
+func TestQuotaAtLimitsQueued(t *testing.T) {
+	for name, body := range map[string]string{
+		"smallest":        `{"team":"a","cpu":1,"memory_mi":256}`,
+		"most cores":      `{"team":"a","cpu":64,"memory_mi":524288,"burst":64}`,
+		"memory per core": `{"team":"a","cpu":1,"memory_mi":8192,"burst":1}`,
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
