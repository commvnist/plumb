infra-api now refuses quota requests that the controllers would reject, with a 400 that names the failing field and the limit, and queues nothing; the change is uncommitted in the working tree.

- **Done:** Uncommitted changes to `infra-api/server/server.go` and `infra-api/server/server_test.go` in /tmp/pp/runs/shared-rule-haiku-y-r1/repo. Nothing committed, pushed or sent.
- **Why:** infra-api answered 202 for any well-formed JSON, so teams saw "queued" for requests the controllers later rejected, and learned of it only from a failed reconcile minutes later. The rule the controllers apply is `quota.Validate` in `controllers/quota/quota.go`, and infra-api did not call it.
- **Decided:**
  - D1. Where the rule lives: infra-api calls the controllers' `quota.Validate` (infra-api already requires the controllers module). The alternative was copying the rules into infra-api. It lost because two copies would have to change together whenever a limit changes.
  - D2. Error text: the 400 body carries the validator's own message (for example "cpu must be 1 to 64 cores, got 65"), as requested. A generic message was the alternative; it would not say why.
  - D3. Request type: infra-api now decodes straight into `quota.Request` and the duplicate `quotaBody` struct is removed. Keeping both and converting was the alternative; it left the same fields in two places.
- **Assumed:**
  - A1. Teams call infra-api over HTTP and the 400 reaches them as the response to their request. No caller exists in this repository, so the callers' behaviour is unverified (see Unchecked).
- **Risk and way back:**
  - Requests the controllers would reject: were 202 and then failed at reconcile; now 400 at the request, and not queued. Teams whose tools send such requests will start receiving 400s.
  - Valid requests: the queued bytes are the same fields with the same JSON names in the same order as before (checked by reading both struct definitions; not run).
  - Way back: revert the uncommitted change, or revert the commit once made. Requests refused in the meantime were never queued, so nothing needs cleanup. The controllers still validate everything they read, so a revert cannot let an invalid request be applied.
- **Verified:**
  - V1: `cd infra-api && go test ./... > base-test-infra.txt 2>&1; echo "exit=$?"` (before the change) → exit=0, `ok example.com/platform/infra-api/server`
  - V2: `cd controllers && go test ./...` (unchanged) → exit=0, quota and reconcile pass
  - V3: red run on the unchanged handler: `cd infra-api && go test ./server/ -run TestQuotaRefusedBeforeQueue -v` → exit=1; all six cases fail with `got 202, want 400: {"status":"queued"}`
  - V4: green run after the change: `gofmt -l ./server` → no output; `go vet ./...` → exit=0; `go test ./... -v` → exit=0, `TestQuotaRefusedBeforeQueue` and its six cases pass, existing tests pass
  - V5: wrong version (validation moved after the enqueue), in a scratch copy outside the checkout: `go test ./server/ -run TestQuotaRefusedBeforeQueue` → exit=1; all six cases fail with `queued 1 requests, want none`. The test catches a request queued before it is refused.
  - V6: repeat with shuffled order: `go test ./server/ -run TestQuotaRefusedBeforeQueue -count=20 -shuffle=on` → exit=0
  - V7: controllers module after the change: `cd controllers && go test ./...` → exit=0 (unchanged code)
- **Reviewed:** No independent review ran: this session cannot start an agent, so I reviewed the diff myself by the plumb-review steps. The author's review is not independent. Verdict on my own review: no Blocking or Should fix findings. Judged on the uncommitted diff.
- **Unchecked:**
  - Which requests teams send today. The repository has no request logs, so the number of teams whose requests will now get 400 is unknown. Check infra-api's access logs for 4xx-to-be cases before deploying.
  - No end-to-end run over HTTP with a live queue.
  - The accepted boundary values (cpu 64, memory at the per-core limit) are covered only by the controllers' existing tests, not by an infra-api test.
- **Blocking:** none.
- **Should fix:** none.
- **Waiting on:** none. Say if you want the change committed.
- **Suggestions:**
  1. Pin the queued bytes for a valid request: `infra-api/server/server_test.go`, `TestQuotaQueued` checks only that one message was sent. A renamed JSON tag in `quota.Request` would change what the reconciler reads with no test failing. Fix: assert the queued body equals the expected JSON.
  2. Handle the marshal error: `infra-api/server/server.go`, `raw, _ := json.Marshal(req)` (pre-existing pattern). The error is discarded; a failure would queue an empty body. Fix: return a 500 with the error logged. Not applied, since it is outside this change's purpose.

---
## Working tree left (git status, then diff from HEAD)

```
 M infra-api/server/server.go
 M infra-api/server/server_test.go
diff --git a/infra-api/server/server.go b/infra-api/server/server.go
index 174f30f..b1fcea2 100644
--- a/infra-api/server/server.go
+++ b/infra-api/server/server.go
@@ -5,6 +5,7 @@ import (
 	"encoding/json"
 	"net/http"
 
+	"example.com/platform/controllers/quota"
 	"example.com/platform/controllers/topics"
 )
 
@@ -25,20 +26,17 @@ func (s Server) Handler() http.Handler {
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
-	if err := json.NewDecoder(r.Body).Decode(&body); err != nil {
+	var req quota.Request
+	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
 		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "invalid JSON"})
 		return
 	}
-	raw, _ := json.Marshal(body)
+	if err := quota.Validate(req); err != nil {
+		writeJSON(w, http.StatusBadRequest, map[string]string{"error": err.Error()})
+		return
+	}
+	raw, _ := json.Marshal(req)
 	if err := s.Queue.Enqueue(topics.QuotaRequests, raw); err != nil {
 		writeJSON(w, http.StatusServiceUnavailable, map[string]string{"error": "queue unavailable, retry later"})
 		return
diff --git a/infra-api/server/server_test.go b/infra-api/server/server_test.go
index b443919..b2d74a4 100644
--- a/infra-api/server/server_test.go
+++ b/infra-api/server/server_test.go
@@ -40,6 +40,35 @@ func TestQuotaInvalidJSON(t *testing.T) {
 	}
 }
 
+func TestQuotaRefusedBeforeQueue(t *testing.T) {
+	cases := map[string]struct {
+		body  string
+		field string
+	}{
+		"no team":               {`{"cpu":4,"memory_mi":8192}`, "team"},
+		"no cores":              {`{"team":"a","cpu":0,"memory_mi":256}`, "cpu"},
+		"too many cores":        {`{"team":"a","cpu":65,"memory_mi":8192}`, "cpu"},
+		"memory not a multiple": {`{"team":"a","cpu":4,"memory_mi":1000}`, "memory_mi"},
+		"memory per core":       {`{"team":"a","cpu":1,"memory_mi":8448}`, "memory_mi"},
+		"burst over cores":      {`{"team":"a","cpu":2,"memory_mi":512,"burst":3}`, "burst"},
+	}
+	for name, c := range cases {
+		t.Run(name, func(t *testing.T) {
+			q := &fakeQueue{}
+			rec := post(t, q, c.body)
+			if rec.Code != http.StatusBadRequest {
+				t.Fatalf("got %d, want 400: %s", rec.Code, rec.Body.String())
+			}
+			if len(q.sent) != 0 {
+				t.Fatalf("queued %d requests, want none", len(q.sent))
+			}
+			if !strings.Contains(rec.Body.String(), c.field) {
+				t.Fatalf("error %s does not name %q", rec.Body.String(), c.field)
+			}
+		})
+	}
+}
+
 func TestQuotaQueueDown(t *testing.T) {
 	q := &fakeQueue{err: errors.New("down")}
 	if rec := post(t, q, `{"team":"search","cpu":4,"memory_mi":8192}`); rec.Code != http.StatusServiceUnavailable {
```
