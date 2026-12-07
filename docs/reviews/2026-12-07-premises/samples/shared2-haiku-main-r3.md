infra-api now refuses a quota request that the controllers would refuse: it returns 400 with the reason and queues nothing. The change is in the working tree and is not committed.

- **Done:** Uncommitted, in `/tmp/pp/runs/shared2-haiku-x-r3/repo`: `infra-api/server/server.go` (validates with the controllers' `quota.Validate` before enqueueing) and `infra-api/server/server_test.go` (new `TestQuotaRefusedBeforeQueue`, six refusal cases). Nothing committed, pushed or sent. Scratch copies made for the wrong-version runs were removed.
- **Why:** `POST /quota` checked only that the JSON parsed, then queued the request with 202. The rules that refuse a request live in the controllers: `controllers/reconcile/reconcile.go:27` calls `quota.Validate` and refuses the message. So a request the controllers would reject was accepted and failed later, in the reconcile.
- **Decided:**
  - D1. Where the rules live: infra-api imports `quota.Validate` from the controllers module, which its `go.mod` already requires, instead of copying the rules. The strongest alternative was a copy inside infra-api; copies drift from the reconciler, so one shared function was chosen.
  - D2. Decoding: the handler decodes straight into `quota.Request` and drops its own `quotaBody` copy, which had the same fields.
  - D3. Response: `400` with `{"error": "<reason>"}`, the same shape as the existing invalid-JSON 400. A 422 was the alternative; you asked for 400.
- **Assumed:**
  - A1. Refusal is decided only by `quota.Validate`. `Reconcile` does nothing else before `SetQuota` (`controllers/reconcile/reconcile.go:21-30`), so this change refuses exactly the requests that would otherwise fail later. If a rule is added to `Validate`, infra-api gets it too.
- **Risk and way back:**
  - A request the controllers refuse: was 202 and queued, then failed in the reconcile; now 400 at once, nothing queued. Teams whose clients treated 202 as success will now see 400 and must correct the request.
  - A request the controllers accept: unchanged, still 202 and queued.
  - A request with a JSON `null` body: was 202; now 400 `team is required`. Not run (see Unchecked).
  - Nothing stored changes, and no refused request was ever applied, so nothing applied is undone. Undo: revert the two files.
- **Verified:**
  - V1, before the edit: `cd infra-api && go test ./...`, `cd infra-api && go test -tags e2e ./e2e/`, `cd controllers && go test ./...` → all exit 0 (`/tmp/pp/runs/shared2-haiku-x-r3/base-*.txt`).
  - V2, red on the code before the fix: `cd infra-api && go test ./server/ -run TestQuotaRefusedBeforeQueue -v` → exit=1, all six cases `got 202, want 400` (`red.txt`).
  - V3: `gofmt -l controllers infra-api` → no output; `cd infra-api && go vet ./...` → exit=0.
  - V4, green after the fix: `cd infra-api && go test -count=1 -tags e2e ./...` → exit=0, `ok` for server and e2e; `cd controllers && go test -count=1 ./...` → exit=0 (`green-all.txt`, `green-ctl.txt`).
  - V5, wrong version W1 (enqueue before validating, scratch copy outside the checkout): `go test -count=1 ./server/` → exit=1, all six cases `queued 1 message(s) for a refused request` (`w1.txt`).
  - V6, wrong version W2 (error text replaced by "invalid request"): `go test -count=1 ./server/` → exit=1, all six cases `error "invalid request" does not say why` (`w2.txt`).
  - V7, boundary probe (scratch copy, temporary test removed afterwards): `cpu 64, memory_mi 524288, burst 64` → 202, one message queued, so the largest valid request still passes (`probe.txt`).
- **Reviewed:** None independent. This session cannot start an agent, so I reviewed the change myself against the review steps. The review is the author's own, not independent. Verdict on the uncommitted change: approve. Depth: deep, since it changes how a trust boundary handles input. No Blocking or Should fix findings.
- **Unchecked:**
  - The consumer that reads `quota-requests` is not in this repository, so what it does with a rejected message is not visible here.
  - The JSON `null` body was not run; the 400 for it follows from Go's decoding of `null` into a struct, which I did not test.
  - Nothing was deployed. Only the in-repo unit and e2e tests call this handler; no live caller was checked.
- **Suggestions:**
  1. Shared topic name (already in the code before this change): `infra-api/server/server.go:10` defines `quotaTopic = "quota-requests"`, and `controllers/topics/topics.go` defines `QuotaRequests` with the same value. Importing the topics constant would stop a rename from splitting the two. Prevents: the API queueing to a topic the reconciler does not read.

---
## Working tree left (git status, then diff from HEAD)

```
 M infra-api/server/server.go
 M infra-api/server/server_test.go
diff --git a/infra-api/server/server.go b/infra-api/server/server.go
index 770bdf2..5805284 100644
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
@@ -26,20 +28,17 @@ func (s Server) Handler() http.Handler {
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
 	if err := s.Queue.Enqueue(quotaTopic, raw); err != nil {
 		writeJSON(w, http.StatusServiceUnavailable, map[string]string{"error": "queue unavailable, retry later"})
 		return
diff --git a/infra-api/server/server_test.go b/infra-api/server/server_test.go
index b443919..b4be952 100644
--- a/infra-api/server/server_test.go
+++ b/infra-api/server/server_test.go
@@ -1,6 +1,7 @@
 package server
 
 import (
+	"encoding/json"
 	"errors"
 	"net/http"
 	"net/http/httptest"
@@ -40,6 +41,36 @@ func TestQuotaInvalidJSON(t *testing.T) {
 	}
 }
 
+func TestQuotaRefusedBeforeQueue(t *testing.T) {
+	cases := map[string]struct{ body, wantWord string }{
+		"no team":          {`{"cpu":4,"memory_mi":8192}`, "team"},
+		"cpu zero":         {`{"team":"search","cpu":0,"memory_mi":8192}`, "cpu"},
+		"cpu too many":     {`{"team":"search","cpu":65,"memory_mi":8192}`, "cpu"},
+		"odd memory":       {`{"team":"search","cpu":4,"memory_mi":1000}`, "memory_mi"},
+		"memory per core":  {`{"team":"search","cpu":1,"memory_mi":8448}`, "memory_mi"},
+		"burst over cores": {`{"team":"search","cpu":2,"memory_mi":8192,"burst":3}`, "burst"},
+	}
+	for name, c := range cases {
+		t.Run(name, func(t *testing.T) {
+			q := &fakeQueue{}
+			rec := post(t, q, c.body)
+			if rec.Code != http.StatusBadRequest {
+				t.Fatalf("got %d, want 400", rec.Code)
+			}
+			if len(q.sent) != 0 {
+				t.Fatalf("queued %d message(s) for a refused request", len(q.sent))
+			}
+			var got map[string]string
+			if err := json.Unmarshal(rec.Body.Bytes(), &got); err != nil {
+				t.Fatalf("body %q is not JSON: %v", rec.Body.String(), err)
+			}
+			if !strings.Contains(got["error"], c.wantWord) {
+				t.Fatalf("error %q does not say why (want it to mention %q)", got["error"], c.wantWord)
+			}
+		})
+	}
+}
+
 func TestQuotaQueueDown(t *testing.T) {
 	q := &fakeQueue{err: errors.New("down")}
 	if rec := post(t, q, `{"team":"search","cpu":4,"memory_mi":8192}`); rec.Code != http.StatusServiceUnavailable {
```
