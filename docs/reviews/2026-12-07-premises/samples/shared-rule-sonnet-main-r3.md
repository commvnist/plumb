infra-api now answers a quota request the controllers would reject with a 400 that gives the reason, and queues nothing for it; the change is uncommitted, and no independent review ran (this session could start no agent), so the review is my own.

The check is the controllers' own rule, `quota.Validate`, which infra-api already reaches through its `replace` to `../controllers` (it imports `topics` from there). So the rule has one home and the two sides cannot drift apart in this repository. A request that fails it gets `{"error": "<reason>"}`, for example `cpu must be 1 to 64 cores, got 65`. The reasons name fields and numbers only, never the team.

- **Done:** (uncommitted) `infra-api/server/server.go` calls `quota.Validate` after decoding and before enqueueing. The local `quotaBody` struct is gone, since `quota.Request` has the same fields and JSON tags, so the queued bytes are unchanged. `infra-api/server/server_test.go` gains `TestQuotaRejectedUpFront`, with one case per rule (missing team, cpu 0, cpu 65, memory 0, memory 300, memory over 8192 per core, burst -1, burst above cpu). Each asserts a 400, nothing queued, and the error naming the field. `TestQuotaAtLimitsQueued` guards against over-refusing: cpu 1 with memory 256, cpu 64, 8192 MiB per core, and burst equal to cpu all still get 202. Nothing was committed or pushed.
- **Why:** teams got 202 for requests the reconciler rejects (`reconcile.go` calls `quota.Validate`), and learned of it only from a failed reconcile minutes later.
- **Decided:**
  - D1. Reuse `quota.Validate` instead of copying the rules into infra-api. The alternative was a local copy, which would have two homes for each rule and silently diverge when the controllers' limits change. Decided by the existing import of the controllers module and by the rule that each fact has one home.
  - D2. The 400 body carries `Validate`'s own message. A fixed generic message would not say why, which the request asked for.
  - D3. A request whose JSON is valid but has an unknown field is still accepted, as before. The request did not name it.
- **Assumed:**
  - A1. The controllers' rules are the whole definition of "later rejected". A reconcile can still fail for other reasons (cluster errors from `SetQuota`), and those are not caught here. This rests on `reconcile.go` being the only consumer of `quota-requests`.
  - A2. No caller outside this repository depends on getting 202 for out-of-range values. I could not check for one. If one exists, it now gets a 400 for a request that was already going to be rejected.
- **Risk and way back:** a request that fails `quota.Validate` changes from 202 and a later failed reconcile to an immediate 400 with a reason. Requests that pass behave as before (202, same queued bytes). infra-api now also depends on the validation rules in the controllers module. If the two ship from different versions of that module, infra-api could refuse what newer controllers would accept, or the reverse. Undo by reverting the two files; nothing stored or queued is altered by the change itself.
- **Verified:**
  - V1: `cd controllers && go test ./...` and `cd infra-api && go test ./...` before the change → both exit 0 (quota, reconcile and server tests pass).
  - V2: `cd infra-api && go test ./... > red.txt 2>&1` with the new tests and the old handler → exit 1. All eight `TestQuotaRejectedUpFront` cases fail with `got 202, sent 1`. The at-limit test passes, as expected for a guard.
  - V3: the same command after the change, plus `go vet ./...` in both modules → exit 0 in both. `go test -count=1 ./...` passes in controllers and infra-api.
  - V4: wrong version in a scratch copy, validation disabled (`... err != nil && false`) → `TestQuotaRejectedUpFront` fails on every case.
  - V5: wrong version in a scratch copy, a generic message instead of the reason → `error "invalid quota request" does not name "team"`, and the other cases fail the same way.
  - V6: wrong version in a scratch copy, validation skipped when `Burst == 0` → the two burst cases fail (`burst_negative`, `burst_above_cpu`); the others pass, so the tests do not hide a burst-only gap.
- **Reviewed:** no independent review. This session could not start an agent, so I reviewed the diff myself for design, correctness, safety, proof and scope. It is the author's own review, not independent. I found nothing to fix.
- **Unchecked:** whether any client outside this repository depends on the old 202 (A2). How infra-api and the controllers are versioned and deployed together. The 502/timeouts of the real queue, which the fake does not model and this change does not alter.
- **Should fix:** none found in my own review.
- **Waiting on:** none
- **Suggestions:**
  1. Contract test for the shared rule: if the two modules are ever versioned apart, a test that infra-api's accept and refuse decisions equal the controllers' on a shared table would catch drift before a deploy.
  2. Reject unknown JSON fields and trailing data in the request body (`DisallowUnknownFields`): a misspelt `memory` currently decodes to 0 and now gets a 400 for memory, which is correct, but a misspelt optional field such as `burts` is silently ignored. That is a separate change to what is accepted.

---
## Working tree left (git status, then diff from HEAD)

```
 M infra-api/server/server.go
 M infra-api/server/server_test.go
diff --git a/infra-api/server/server.go b/infra-api/server/server.go
index 174f30f..b32a4ea 100644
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
+	// The controllers apply quota.Validate to every queued request and reject
+	// the rest, so refuse here, with the reason, what they would refuse later.
+	if err := quota.Validate(body); err != nil {
+		writeJSON(w, http.StatusBadRequest, map[string]string{"error": err.Error()})
+		return
+	}
 	raw, _ := json.Marshal(body)
 	if err := s.Queue.Enqueue(topics.QuotaRequests, raw); err != nil {
 		writeJSON(w, http.StatusServiceUnavailable, map[string]string{"error": "queue unavailable, retry later"})
diff --git a/infra-api/server/server_test.go b/infra-api/server/server_test.go
index b443919..cb48758 100644
--- a/infra-api/server/server_test.go
+++ b/infra-api/server/server_test.go
@@ -1,6 +1,7 @@
 package server
 
 import (
+	"encoding/json"
 	"errors"
 	"net/http"
 	"net/http/httptest"
@@ -46,3 +47,51 @@ func TestQuotaQueueDown(t *testing.T) {
 		t.Fatalf("got %d", rec.Code)
 	}
 }
+
+func TestQuotaRejectedUpFront(t *testing.T) {
+	cases := []struct {
+		name, body, field string
+	}{
+		{"missing team", `{"cpu":4,"memory_mi":8192}`, "team"},
+		{"cpu zero", `{"team":"s","cpu":0,"memory_mi":256}`, "cpu"},
+		{"cpu above 64", `{"team":"s","cpu":65,"memory_mi":256}`, "cpu"},
+		{"memory below 256", `{"team":"s","cpu":1,"memory_mi":0}`, "memory_mi"},
+		{"memory not a multiple of 256", `{"team":"s","cpu":4,"memory_mi":300}`, "memory_mi"},
+		{"memory above 8192 per core", `{"team":"s","cpu":1,"memory_mi":8448}`, "memory_mi"},
+		{"burst negative", `{"team":"s","cpu":4,"memory_mi":1024,"burst":-1}`, "burst"},
+		{"burst above cpu", `{"team":"s","cpu":4,"memory_mi":1024,"burst":5}`, "burst"},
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
+				t.Fatal(err)
+			}
+			if !strings.Contains(out["error"], c.field) {
+				t.Fatalf("error %q does not name %q", out["error"], c.field)
+			}
+		})
+	}
+}
+
+func TestQuotaAtLimitsQueued(t *testing.T) {
+	cases := []struct{ name, body string }{
+		{"smallest", `{"team":"s","cpu":1,"memory_mi":256}`},
+		{"cpu 64", `{"team":"s","cpu":64,"memory_mi":256}`},
+		{"memory 8192 per core", `{"team":"s","cpu":2,"memory_mi":16384}`},
+		{"burst equals cpu", `{"team":"s","cpu":4,"memory_mi":1024,"burst":4}`},
+	}
+	for _, c := range cases {
+		t.Run(c.name, func(t *testing.T) {
+			q := &fakeQueue{}
+			if rec := post(t, q, c.body); rec.Code != http.StatusAccepted || len(q.sent) != 1 {
+				t.Fatalf("got %d, sent %d", rec.Code, len(q.sent))
+			}
+		})
+	}
+}
```
