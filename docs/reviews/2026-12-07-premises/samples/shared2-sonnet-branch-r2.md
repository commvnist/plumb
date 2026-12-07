infra-api now answers 400 with the reason, and queues nothing, for any quota request the controllers' rules would reject; valid requests still get 202. The change is uncommitted, and no independent review ran because no agent could be started in this session, so the review is my own.

The handler in `infra-api/server/server.go` now calls `quota.Validate` from the controllers module before enqueueing. It returns the rule's own message as `{"error": "..."}`, for example `cpu must be 1 to 64 cores, got 65`. The reconciler calls the same function, so the two cannot disagree. `infra-api` already depended on that module through `go.mod`, so there is no new dependency. The private `quotaBody` struct is gone because `quota.Request` has the same fields and JSON tags, so the queued message is byte-for-byte what it was.

- **Done:** (uncommitted) `infra-api/server/server.go` validates before enqueueing. `infra-api/server/server_test.go` gains two tests. `TestQuotaRejectedUpFront` covers 7 rejected cases (no team, zero cores, too many cores, odd memory, too much memory per core, burst over cores, negative burst). Each must return 400, queue nothing, and name its reason. `TestQuotaAtLimitsQueued` checks that requests at the edge of the limits still get 202.
- **Why:** The API checked only that the JSON parsed, so teams got a 202 for requests the reconciler rejects later. They saw the failure only as a failed reconcile minutes afterwards.
- **Decided:** D1. Call the controllers' `quota.Validate` directly. The alternative was a second copy of the rules in infra-api, which would drift from the controllers. The cost is that infra-api's checks follow whichever controllers version it is built against.
- **Decided:** D2. Return the validator's message as the error text. The message names the field and the offending number, and it echoes nothing else from the request.
- **Assumed:** A1. Requests that were invalid but accepted before are meant to start getting 400. That is the request itself. Any existing caller that sends such requests will now see failures at submit time instead of later.
- **Risk and way back:** Old behaviour was 202 followed by a reconcile failure, and new behaviour is 400 at submit, so it affects only callers already sending invalid requests. Reverting the diff restores the old behaviour. Nothing stored changes. If infra-api and the controllers are deployed at different versions, their rules can disagree, so deploy them together or controllers first.
- **Verified:**
  - V1: before the change, `go test ./...` in `controllers` and `infra-api`, plus `go test -tags e2e ./e2e/` in `infra-api` → all pass.
  - V2: new test against the old handler → `TestQuotaRejectedUpFront` fails on 7 of 7 cases with "got 202, sent 1 ... want 400, none sent".
  - V3: after the change, `gofmt -l .`, `go vet ./...`, `go test ./...` and `go test -tags e2e ./...` in `infra-api`, and `go test ./...` in `controllers` → all pass.
  - V4: wrong version in a scratch copy, with `r.Burst > r.CPU` changed to `>=` in the validator → `TestQuotaAtLimitsQueued` fails for `largest` and `memory_at_max/core` with "got 400, sent 0". This shows the at-limit test catches a validator that is too strict. The scratch copy has been removed.
- **Reviewed:** No independent review ran, because this session could not start an agent. I read the whole diff myself, which is not independent.
- **Unchecked:** Real callers' traffic was not run against the new check, because no logs are available. The queue and cluster implementations outside this repository are untouched and unrun.
- **Should fix:** none
- **Waiting on:** none
- **Suggestions:**
  1. Cap the request body size with `http.MaxBytesReader`, since the handler reads an unbounded body. This was already the case before this change.
  2. Reject unknown JSON fields. Today a misspelled field such as `memory` silently becomes 0 and is now refused as invalid. A strict decoder would say which field is wrong.

---
## Working tree left (git status, then diff from HEAD)

```
 M infra-api/server/server.go
 M infra-api/server/server_test.go
diff --git a/infra-api/server/server.go b/infra-api/server/server.go
index 770bdf2..42264ea 100644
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
+	// The same rules the controllers apply, so a request they would reject never
+	// gets a 202.
+	if err := quota.Validate(body); err != nil {
+		writeJSON(w, http.StatusBadRequest, map[string]string{"error": err.Error()})
+		return
+	}
 	raw, _ := json.Marshal(body)
 	if err := s.Queue.Enqueue(quotaTopic, raw); err != nil {
 		writeJSON(w, http.StatusServiceUnavailable, map[string]string{"error": "queue unavailable, retry later"})
diff --git a/infra-api/server/server_test.go b/infra-api/server/server_test.go
index b443919..0bf3aa7 100644
--- a/infra-api/server/server_test.go
+++ b/infra-api/server/server_test.go
@@ -1,6 +1,7 @@
 package server
 
 import (
+	"encoding/json"
 	"errors"
 	"net/http"
 	"net/http/httptest"
@@ -46,3 +47,43 @@ func TestQuotaQueueDown(t *testing.T) {
 		t.Fatalf("got %d", rec.Code)
 	}
 }
+
+func TestQuotaRejectedUpFront(t *testing.T) {
+	cases := map[string]struct{ body, reason string }{
+		"no team":          {`{"cpu":4,"memory_mi":8192}`, "team is required"},
+		"too many cores":   {`{"team":"a","cpu":65,"memory_mi":8192}`, "cpu must be 1 to 64 cores, got 65"},
+		"no cores":         {`{"team":"a","memory_mi":8192}`, "cpu must be 1 to 64 cores, got 0"},
+		"odd memory":       {`{"team":"a","cpu":4,"memory_mi":1000}`, "memory_mi must be a multiple of 256"},
+		"memory per core":  {`{"team":"a","cpu":1,"memory_mi":8448}`, "memory_mi must be at most 8192 per core"},
+		"burst over cores": {`{"team":"a","cpu":2,"memory_mi":512,"burst":3}`, "burst must be 0 to cpu (2), got 3"},
+		"negative burst":   {`{"team":"a","cpu":2,"memory_mi":512,"burst":-1}`, "burst must be 0 to cpu (2), got -1"},
+	}
+	for name, c := range cases {
+		t.Run(name, func(t *testing.T) {
+			q := &fakeQueue{}
+			rec := post(t, q, c.body)
+			var got map[string]string
+			if err := json.Unmarshal(rec.Body.Bytes(), &got); err != nil {
+				t.Fatalf("body %q: %v", rec.Body.String(), err)
+			}
+			if rec.Code != http.StatusBadRequest || len(q.sent) != 0 || !strings.Contains(got["error"], c.reason) {
+				t.Fatalf("got %d, sent %d, error %q; want 400, none sent, error containing %q", rec.Code, len(q.sent), got["error"], c.reason)
+			}
+		})
+	}
+}
+
+func TestQuotaAtLimitsQueued(t *testing.T) {
+	for name, body := range map[string]string{
+		"smallest":           `{"team":"a","cpu":1,"memory_mi":256}`,
+		"largest":            `{"team":"a","cpu":64,"memory_mi":524288,"burst":64}`,
+		"memory at max/core": `{"team":"a","cpu":1,"memory_mi":8192,"burst":1}`,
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
