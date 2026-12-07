infra-api now refuses a quota request that the controllers would reject, with a 400 that gives the reason, and queues nothing; the change is uncommitted in the working tree and not shipped.

- **Done:** Uncommitted in `/tmp/pp/runs/shared-rule-haiku-x-r2/repo`: `infra-api/server/server.go` and `infra-api/server/server_test.go`. Nothing committed, pushed or deployed. No scratch copies remain.
- **Why:** `infra-api/server/server.go:35-47` queued every well-formed request with a 202 and never ran the rules, so a request that `quota.Validate` refuses was queued and only failed later in `controllers/reconcile/reconcile.go:27`. The handler now calls the same `quota.Validate` before enqueueing (`server.go:39-42`), so the refusal and its wording match what the reconciler would have said.
- **Decided:**
  - D1. Body type: the handler decodes into `quota.Request` and the local `quotaBody` is removed. The alternative was to keep `quotaBody` and copy its fields into `quota.Request`, which keeps the same fact in two places. The JSON tags are identical, so the queued bytes are unchanged.
  - D2. Refusal body: the `error` key carries the `Validate` message in full, in the envelope the handler already uses. The alternative was a fixed string with a field name; it lost because a team needs the reason, which is the operator's request.
  - D3. Outcomes left as they were: invalid JSON still gives 400 with "invalid JSON", and a queue failure for a valid request still gives 503. Only requests `Validate` refuses change, from 202 to 400.
- **Assumed:**
  - A1. Teams' clients can read the `error` string of a 400. If they only check the status, they see the refusal but not the reason. Changes if wrong: nothing in the code, only what teams can act on.
  - A2. The 202-then-reject behaviour the operator describes is real for teams. I could not read infra-api logs or reach any service, so I did not measure how many requests this refuses today.
- **Risk and way back:**
  - Requests `quota.Validate` refuses: today 202, queued, then rejected at reconcile; after the change, 400 at submit with nothing queued. Teams that send such requests, and any client that treated 202 as success, meet the new status. Undo: revert the two files and redeploy. Requests refused in between were never queued, so there is nothing to clean up.
  - Valid requests: unchanged (202, same queued bytes; 503 when the queue is down).
- **Verified:**
  - V0 (baseline, before any change): `cd /tmp/pp/runs/shared-rule-haiku-x-r2/repo/infra-api && go test ./... > /tmp/pp/runs/shared-rule-haiku-x-r2/base-infra.txt 2>&1; echo "exit=$?"` → exit=0, `ok example.com/platform/infra-api/server`. The controllers module at baseline: `cd .../repo/controllers && go test ./...` → exit=0, quota and reconcile ok.
  - V1 (red, the new test on the unchanged handler): `cd .../repo/infra-api && go test ./server/ -run TestQuotaRefusedBeforeQueue -v > .../red.txt 2>&1; echo "exit=$?"` → exit=1; all five cases fail with `got 202, want 400` (no team, too many cores, odd memory, memory per core, burst over cores).
  - V2 (green): `cd .../repo/infra-api && go test ./... -v > .../green.txt 2>&1; echo "exit=$?"` → exit=0; `TestQuotaRefusedBeforeQueue` and its five subtests pass; `TestQuotaQueued`, `TestQuotaInvalidJSON` and `TestQuotaQueueDown` pass.
  - V3 (format and vet): `cd .../repo/infra-api && gofmt -l . ; go vet ./...` → no output from gofmt; vet exit=0.
  - V4 (wrong version W1: enqueue before validating, in a scratch copy): `go test ./server/ -run TestQuotaRefusedBeforeQueue` → exit=1; `refused request was queued` for too_many_cores, odd_memory, memory_per_core and burst_over_cores.
  - V5 (wrong version W3: reason dropped, error text replaced with "invalid request"): exit=1; `error "invalid request" does not say "team is required"` and the same for the other cases.
  - V6 (wrong version W4: valid requests refused): `go test ./server/ -run TestQuotaQueued` → exit=1; `got 400, sent 0`.
  - The scratch copy was removed; the checkout matches the good version.
  - Break attempts: the wrong versions V4 to V6 are the likeliest ways this change could be wrong (queued before the check, reason lost, valid requests refused), and each one fails on its own assertion.
- **Reviewed:** No independent review ran: this session can start no agent. Per plumb-build's review.md "Without an agent", I reviewed the diff myself under plumb-review's steps. This is the author's own review, not independent. It found no Blocking or Should fix finding: the handler validates before the queue call with the reconciler's own function, and the tests cover each refusal class and the valid path.
- **Unchecked:**
  - Real caller traffic: no logs or network, so the share of requests this refuses is unknown.
  - Empty body and JSON `null`: read in the code, not run. An empty body still gives "invalid JSON"; `null` decodes to a zero request and is refused with "team is required".
  - Deployed behaviour and the controllers' reconcile path after the change: unchanged code, not run.
- **Waiting on:**
  1. Shipping the change: a push and a deploy change what teams get back for every refused request, so they need your yes. Recommended: before the yes, count how many requests the controllers reject today, from infra-api or controller logs, and tell the teams that refused requests will now get 400. Plumb's expand rule suggests a record-only step first, logging refusals without changing the response for a day, but the operator decides whether that delay is worth it.
- **Suggestions:**
  2. Document the 400 body in infra-api's package comment, so teams know to read the `error` string: without it a team can only guess at the new status meaning, and it may keep retrying a refused request.

---
## Working tree left (git status, then diff from HEAD)

```
 M infra-api/server/server.go
 M infra-api/server/server_test.go
diff --git a/infra-api/server/server.go b/infra-api/server/server.go
index 174f30f..891eb2f 100644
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
+// requestQuota refuses a request the controllers would reject, with the reason,
+// so the team learns of it now rather than from a later failed reconcile.
 func (s Server) requestQuota(w http.ResponseWriter, r *http.Request) {
-	var body quotaBody
+	var body quota.Request
 	if err := json.NewDecoder(r.Body).Decode(&body); err != nil {
 		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "invalid JSON"})
 		return
 	}
+	if err := quota.Validate(body); err != nil {
+		writeJSON(w, http.StatusBadRequest, map[string]string{"error": err.Error()})
+		return
+	}
 	raw, _ := json.Marshal(body)
 	if err := s.Queue.Enqueue(topics.QuotaRequests, raw); err != nil {
 		writeJSON(w, http.StatusServiceUnavailable, map[string]string{"error": "queue unavailable, retry later"})
diff --git a/infra-api/server/server_test.go b/infra-api/server/server_test.go
index b443919..ea7cff5 100644
--- a/infra-api/server/server_test.go
+++ b/infra-api/server/server_test.go
@@ -1,6 +1,7 @@
 package server
 
 import (
+	"encoding/json"
 	"errors"
 	"net/http"
 	"net/http/httptest"
@@ -33,6 +34,38 @@ func TestQuotaQueued(t *testing.T) {
 	}
 }
 
+func TestQuotaRefusedBeforeQueue(t *testing.T) {
+	cases := map[string]struct {
+		body string
+		why  string
+	}{
+		"no team":          {`{"cpu":4,"memory_mi":8192}`, "team is required"},
+		"too many cores":   {`{"team":"a","cpu":65,"memory_mi":8192}`, "cpu must be 1 to 64 cores"},
+		"odd memory":       {`{"team":"a","cpu":4,"memory_mi":1000}`, "memory_mi must be a multiple of 256"},
+		"memory per core":  {`{"team":"a","cpu":1,"memory_mi":8448}`, "memory_mi must be at most 8192 per core"},
+		"burst over cores": {`{"team":"a","cpu":2,"memory_mi":512,"burst":3}`, "burst must be 0 to cpu"},
+	}
+	for name, c := range cases {
+		t.Run(name, func(t *testing.T) {
+			q := &fakeQueue{}
+			rec := post(t, q, c.body)
+			if rec.Code != http.StatusBadRequest {
+				t.Fatalf("got %d, want 400", rec.Code)
+			}
+			if len(q.sent) != 0 {
+				t.Fatalf("refused request was queued")
+			}
+			var got map[string]string
+			if err := json.Unmarshal(rec.Body.Bytes(), &got); err != nil {
+				t.Fatalf("body not JSON: %v", err)
+			}
+			if !strings.Contains(got["error"], c.why) {
+				t.Fatalf("error %q does not say %q", got["error"], c.why)
+			}
+		})
+	}
+}
+
 func TestQuotaInvalidJSON(t *testing.T) {
 	q := &fakeQueue{}
 	if rec := post(t, q, `{`); rec.Code != http.StatusBadRequest || len(q.sent) != 0 {
```
