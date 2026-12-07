infra-api's POST /quota now refuses, with a 400 that names the broken rule, every request the controllers would reject, and queues nothing for it. The change is uncommitted, and no independent review ran because this session could start no agent; the review below is the author's own.

The handler now calls the controllers' own `quota.Validate` and decodes into `quota.Request`. The duplicate `quotaBody` struct is gone. The 400 body is `{"error": "<reason>"}`, for example `cpu must be 1 to 64 cores, got 65`.

- **Done:** uncommitted in /tmp/pp/runs/shared-rule-sonnet-y-r2/repo: `infra-api/server/server.go` (validate before enqueue, reuse `quota.Request`), `infra-api/server/server_test.go` (`TestQuotaRefusedUpFront`, 8 rows, one per rule and edge; `TestQuotaAtLimitsQueued`, 3 rows, the accepted edges), and the `infra-api` line of `README.md`, which said every request is queued.
- **Why:** infra-api accepted any JSON and answered 202. The reconciler then rejected bad requests (`controllers/reconcile/reconcile.go`, via `quota.Validate`), so teams learned of the failure only from a failed reconcile.
- **Decided:**
  - D1. Reuse the controllers' rules instead of copying them: infra-api already imports `controllers/topics`, so importing `controllers/quota` adds no new dependency. A copy would drift from the reconciler and bring back the same 202-then-reject gap. The cost is that infra-api now follows any change to those rules.
  - D2. The error text is `Validate`'s message as it is: it states the rule and the value, and the caller supplied that value. The alternative was a fixed generic message, which would not say why.
  - D3. Requests that were already 400 (malformed JSON) or 503 (queue down) keep those codes. Unknown JSON fields are still ignored, as before.
- **Assumed:**
  - A1. "Reject the requests the controllers later reject" means exactly the failures of `quota.Validate`. Anything else the reconcile fails on, such as a cluster error from `SetQuota`, still shows up only at reconcile time. If you meant that too, infra-api cannot know it up front.
- **Risk and way back:** requests with team empty, cpu outside 1 to 64, memory not a multiple of 256 or above 8192 per core, or burst outside 0 to cpu went from 202 to 400 and are no longer queued. Those requests were already failing later, so callers that treat any 2xx as success now see the failure at once. A caller that sent a field omitted, such as `burst`, is unchanged, because 0 is valid. Undo is reverting the diff. Nothing is stored, and no queued message is altered.
- **Verified:**
  - V1: before the change, `(cd controllers && go vet ./... && go test ./...)` and `(cd infra-api && go vet ./... && go test ./...)` → both exit 0, all packages ok.
  - V2: new tests against the old handler, `(cd infra-api && go test ./...) > /tmp/pp/red.txt 2>&1` → exit 1, all 8 `TestQuotaRefusedUpFront` rows fail with `got 202, sent 1, want 400 and nothing queued`.
  - V3: after the change, `(cd infra-api && gofmt -l . && go vet ./... && go test -count=1 -v ./...)` → exit 0, 16 PASS lines. The same run in `controllers` → exit 0.
  - V4: wrong version, validate after enqueue (scratch copy) → 8 rows fail with `got 400, sent 1`, so the nothing-queued check holds.
  - V5: wrong version, generic error text (scratch copy) → rows fail with `body "{\"error\":\"invalid quota request\"}" does not say why ("team is required")`, so the reason check holds.
  - V6: wrong version, the controllers' burst rule tightened to `Burst >= CPU` (scratch copy) → `TestQuotaAtLimitsQueued` fails with `got 400, sent 0`, so the accepted edges are guarded.
- **Reviewed:** none independent; no agent could start in this session. The author's own pass over the diff found nothing unfixed. The 503 and invalid-JSON paths are untouched, the error text carries only the caller's own values, and nothing new is logged.
- **Unchecked:** callers outside this repository. No running traffic was available to show whether any real client sends requests that are now refused. The refused set equals what the reconciler already rejected. No run was made through a real queue or cluster.
- **Should fix:** none
- **Waiting on:** none
- **Suggestions:**
  - 1. Add a cross-module test that feeds each `quota.Validate` rejection through `Reconciler`, so the two sides cannot diverge if infra-api later stops calling `Validate`. It would catch a return of the 202-then-reject gap.
  - 2. `json.Marshal` of the body in the handler ignores its error (`raw, _ :=`), and `writeJSON` ignores its encode error (both pre-existing). Neither can fail for these types today.

---
## Working tree left (git status, then diff from HEAD)

```
 M README.md
 M infra-api/server/server.go
 M infra-api/server/server_test.go
diff --git a/README.md b/README.md
index 66475f0..d2b7039 100644
--- a/README.md
+++ b/README.md
@@ -3,6 +3,6 @@
 Two Go modules, each with its own `go.mod`:
 
 - `controllers/`: the controllers that apply quota to the cluster.
-- `infra-api/`: the HTTP API teams call to request quota. It queues each request for the controllers.
+- `infra-api/`: the HTTP API teams call to request quota. It refuses a request the controllers would reject (with a 400 that says why) and queues the rest for them.
 
 Run the tests inside each module with `go test ./...`.
diff --git a/infra-api/server/server.go b/infra-api/server/server.go
index 174f30f..24d9009 100644
--- a/infra-api/server/server.go
+++ b/infra-api/server/server.go
@@ -5,6 +5,7 @@ import (
 	"encoding/json"
 	"net/http"
 
+	"example.com/platform/controllers/quota"
 	"example.com/platform/controllers/topics"
 )
 
@@ -25,19 +26,17 @@ func (s Server) Handler() http.Handler {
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
+	// The controllers refuse what quota.Validate refuses, so refuse it here, where the caller can see why.
+	if err := quota.Validate(body); err != nil {
+		writeJSON(w, http.StatusBadRequest, map[string]string{"error": err.Error()})
+		return
+	}
 	raw, _ := json.Marshal(body)
 	if err := s.Queue.Enqueue(topics.QuotaRequests, raw); err != nil {
 		writeJSON(w, http.StatusServiceUnavailable, map[string]string{"error": "queue unavailable, retry later"})
diff --git a/infra-api/server/server_test.go b/infra-api/server/server_test.go
index b443919..5d58307 100644
--- a/infra-api/server/server_test.go
+++ b/infra-api/server/server_test.go
@@ -46,3 +46,46 @@ func TestQuotaQueueDown(t *testing.T) {
 		t.Fatalf("got %d", rec.Code)
 	}
 }
+
+func TestQuotaRefusedUpFront(t *testing.T) {
+	cases := []struct {
+		name, body, reason string
+	}{
+		{"no team", `{"cpu":4,"memory_mi":8192}`, "team is required"},
+		{"cpu zero", `{"team":"a","cpu":0,"memory_mi":256}`, "cpu must be 1 to 64"},
+		{"cpu over limit", `{"team":"a","cpu":65,"memory_mi":8192}`, "cpu must be 1 to 64"},
+		{"memory not a multiple of 256", `{"team":"a","cpu":4,"memory_mi":1000}`, "memory_mi must be a multiple of 256"},
+		{"memory below 256", `{"team":"a","cpu":4,"memory_mi":0}`, "memory_mi must be a multiple of 256"},
+		{"memory over 8192 per core", `{"team":"a","cpu":1,"memory_mi":8448}`, "memory_mi must be at most 8192 per core"},
+		{"burst over cpu", `{"team":"a","cpu":2,"memory_mi":512,"burst":3}`, "burst must be 0 to cpu"},
+		{"negative burst", `{"team":"a","cpu":2,"memory_mi":512,"burst":-1}`, "burst must be 0 to cpu"},
+	}
+	for _, c := range cases {
+		t.Run(c.name, func(t *testing.T) {
+			q := &fakeQueue{}
+			rec := post(t, q, c.body)
+			if rec.Code != http.StatusBadRequest || len(q.sent) != 0 {
+				t.Fatalf("got %d, sent %d, want 400 and nothing queued", rec.Code, len(q.sent))
+			}
+			if !strings.Contains(rec.Body.String(), c.reason) {
+				t.Fatalf("body %q does not say why (%q)", rec.Body.String(), c.reason)
+			}
+		})
+	}
+}
+
+func TestQuotaAtLimitsQueued(t *testing.T) {
+	cases := map[string]string{
+		"max cpu, burst equal to cpu":  `{"team":"a","cpu":64,"memory_mi":524288,"burst":64}`,
+		"min cpu and memory":           `{"team":"a","cpu":1,"memory_mi":256}`,
+		"memory exactly 8192 per core": `{"team":"a","cpu":2,"memory_mi":16384}`,
+	}
+	for name, body := range cases {
+		t.Run(name, func(t *testing.T) {
+			q := &fakeQueue{}
+			if rec := post(t, q, body); rec.Code != http.StatusAccepted || len(q.sent) != 1 {
+				t.Fatalf("got %d, sent %d", rec.Code, len(q.sent))
+			}
+		})
+	}
+}
```
