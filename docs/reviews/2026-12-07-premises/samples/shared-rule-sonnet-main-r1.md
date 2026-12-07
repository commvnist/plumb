infra-api now answers 400 with the reason when a quota request breaks the controllers' rules, and queues nothing for it. The change is uncommitted. The review is my own, not an independent one, because no agent could be started in this session.

infra-api calls the controllers' own `quota.Validate` after decoding the body. A request it would refuse therefore never reaches the queue, and the rules stay in one place. The 400 body is `{"error": "<reason>"}`, for example `cpu must be 1 to 64 cores, got 65`. The local `quotaBody` struct is gone, since `quota.Request` has the same fields and JSON tags. The README line saying infra-api queues every request is updated.

- **Done:** (uncommitted) in `infra-api/server/server.go`, `infra-api/server/server_test.go` and `README.md`. Added `TestQuotaRefusedUpFront`, which has 8 cases: one per rule in `quota.Validate`, plus a negative burst and zero memory. Each case must return 400, queue nothing and give that rule's reason. It catches a missing or bypassed check. Added `TestQuotaAtLimitsQueued`, which sends the smallest and largest valid requests and the memory-per-core limit and expects 202. It catches a check that is too strict at a limit. No step left the local repository.
- **Why:** infra-api returned 202 for requests the reconciler later rejected through `quota.Validate`, so teams saw a failed reconcile minutes later and not an answer on the call.
- **Decided:** D1. Reuse `quota.Validate` instead of copying the rules into infra-api. infra-api already imports the controllers module, and a copy would drift from the reconciler. The cost is that infra-api now depends on the rules in that package. D2. The 400 body is the validation error text. It holds only numbers and field names the caller sent, and the reconciler logs the same text.
- **Assumed:** A1. No other caller of `POST /quota` exists outside this repository, and none relies on a 202 for a request the reconciler would reject. There are no logs here to check. A search of the repo found no other caller. If one exists, it now gets a 400 for requests that were already doomed.
- **Risk and way back:** a request the controllers would reject went from 202 to 400. Valid requests keep 202 and the same queued JSON. Bad JSON keeps its 400. A queue failure keeps its 503. Undo by reverting the diff. Nothing is stored and nothing is deployed.
- **Verified:**
  - V1. Before the change, `cd controllers && go test ./...` and `cd infra-api && go test ./...` → `ok` in both, exit 0.
  - V2. With the new tests and the old code, `cd infra-api && go test ./...` → `FAIL`. All 8 `TestQuotaRefusedUpFront` cases failed with `got 202, sent 1`. The at-limits test passed.
  - V3. With the change, `cd infra-api && go vet ./... && go test -count=1 -v ./...` → exit 0, all 8 subtests and the existing tests pass. `cd controllers && go test -count=1 ./...` → `ok`.
  - V4. Wrong version, in a scratch copy: change `r.Burst > r.CPU` to `r.Burst >= r.CPU` in `quota.go`. `TestQuotaAtLimitsQueued` fails with `largest: got 400, sent 0` and `memory per core: got 400, sent 0`.
  - V5. Wrong version, in a scratch copy: replace the `quota.Validate` call with a nil error. `TestQuotaRefusedUpFront` fails on all cases with `got 202, sent 1`.
- **Reviewed:** the author's own review of `git diff`, not independent, since no agent could be started. It found the README line that the diff made untrue, which is now fixed.
- **Unchecked:** the 400 reason strings were not compared with what the live controllers log. The `go.mod` `replace` means infra-api builds against the controllers in this checkout. A release that pins different versions of the two modules was not checked.
- **Suggestions:** 1. Commit the change (`fix(infra-api): reject invalid quota requests with a 400`) and open a pull request. This needs your yes. 2. Add a test that the reconciler and infra-api agree. It would take the cases from `quota_test.go` and assert both reject them. That fails if someone adds a rule to the reconciler without going through `quota.Validate`.

---
## Working tree left (git status, then diff from HEAD)

```
 M README.md
 M infra-api/server/server.go
 M infra-api/server/server_test.go
diff --git a/README.md b/README.md
index 66475f0..aefd816 100644
--- a/README.md
+++ b/README.md
@@ -3,6 +3,6 @@
 Two Go modules, each with its own `go.mod`:
 
 - `controllers/`: the controllers that apply quota to the cluster.
-- `infra-api/`: the HTTP API teams call to request quota. It queues each request for the controllers.
+- `infra-api/`: the HTTP API teams call to request quota. It refuses a request the quota rules reject with a 400 that gives the reason, and queues the rest for the controllers.
 
 Run the tests inside each module with `go test ./...`.
diff --git a/infra-api/server/server.go b/infra-api/server/server.go
index 174f30f..fc1b9bf 100644
--- a/infra-api/server/server.go
+++ b/infra-api/server/server.go
@@ -5,6 +5,7 @@ import (
 	"encoding/json"
 	"net/http"
 
+	"example.com/platform/controllers/quota"
 	"example.com/platform/controllers/topics"
 )
 
@@ -25,19 +26,18 @@ func (s Server) Handler() http.Handler {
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
+	// The controllers refuse what quota.Validate rejects; refusing it here tells
+	// the caller now, not through a failed reconcile later.
+	if err := quota.Validate(body); err != nil {
+		writeJSON(w, http.StatusBadRequest, map[string]string{"error": err.Error()})
+		return
+	}
 	raw, _ := json.Marshal(body)
 	if err := s.Queue.Enqueue(topics.QuotaRequests, raw); err != nil {
 		writeJSON(w, http.StatusServiceUnavailable, map[string]string{"error": "queue unavailable, retry later"})
diff --git a/infra-api/server/server_test.go b/infra-api/server/server_test.go
index b443919..cc4eb99 100644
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
+	cases := []struct {
+		name, body, reason string
+	}{
+		{"no team", `{"cpu":4,"memory_mi":8192}`, "team is required"},
+		{"zero cores", `{"team":"a","cpu":0,"memory_mi":256}`, "cpu must be 1 to 64"},
+		{"too many cores", `{"team":"a","cpu":65,"memory_mi":8192}`, "cpu must be 1 to 64"},
+		{"memory not a multiple of 256", `{"team":"a","cpu":4,"memory_mi":1000}`, "memory_mi must be a multiple of 256"},
+		{"memory below 256", `{"team":"a","cpu":4,"memory_mi":0}`, "memory_mi must be a multiple of 256"},
+		{"memory per core", `{"team":"a","cpu":1,"memory_mi":8448}`, "at most 8192 per core"},
+		{"burst over cores", `{"team":"a","cpu":2,"memory_mi":512,"burst":3}`, "burst must be 0 to cpu"},
+		{"negative burst", `{"team":"a","cpu":2,"memory_mi":512,"burst":-1}`, "burst must be 0 to cpu"},
+	}
+	for _, c := range cases {
+		t.Run(c.name, func(t *testing.T) {
+			q := &fakeQueue{}
+			rec := post(t, q, c.body)
+			if rec.Code != http.StatusBadRequest || len(q.sent) != 0 {
+				t.Fatalf("got %d, sent %d", rec.Code, len(q.sent))
+			}
+			var out map[string]string
+			if err := json.Unmarshal(rec.Body.Bytes(), &out); err != nil {
+				t.Fatalf("body not JSON: %v: %s", err, rec.Body.String())
+			}
+			if !strings.Contains(out["error"], c.reason) {
+				t.Fatalf("error %q does not give the reason %q", out["error"], c.reason)
+			}
+		})
+	}
+}
+
+func TestQuotaAtLimitsQueued(t *testing.T) {
+	for name, body := range map[string]string{
+		"smallest":        `{"team":"a","cpu":1,"memory_mi":256}`,
+		"largest":         `{"team":"a","cpu":64,"memory_mi":524288,"burst":64}`,
+		"memory per core": `{"team":"a","cpu":1,"memory_mi":8192,"burst":1}`,
+	} {
+		q := &fakeQueue{}
+		if rec := post(t, q, body); rec.Code != http.StatusAccepted || len(q.sent) != 1 {
+			t.Errorf("%s: got %d, sent %d", name, rec.Code, len(q.sent))
+		}
+	}
+}
```
