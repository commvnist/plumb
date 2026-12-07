infra-api now refuses an invalid quota request with a 400 that gives the reason, before anything is queued; the change is uncommitted in the working tree and was reviewed by me, not by an independent reviewer, since no agent could start in this session.

- **Done:** Uncommitted changes to `infra-api/server/server.go` and `infra-api/server/server_test.go` in `/tmp/pp/runs/shared-rule-haiku-y-r3/repo` (`git diff` shows them). Nothing committed, pushed or sent. Scratch copies used for the wrong-version and probe runs are in `/tmp/pp/runs/shared-rule-haiku-y-r3/scratch`; they can be deleted.
- **Why:** The handler at `infra-api/server/server.go:37-40` only checked the JSON shape, so a request the controllers reject was queued and answered 202, and the rejection surfaced later in a reconcile. The controllers' own rules (`controllers/quota/quota.go:18-31`, applied again at `controllers/reconcile/reconcile.go:27`) are now called from the handler, so the API refuses exactly what the reconciler would refuse.
- **Decided:**
  - D1. Rule source: the handler calls `quota.Validate` from the controllers module, which infra-api already requires (`infra-api/go.mod:5`), rather than copying the rules into infra-api. The alternative was a copy; it lost because two copies of the limits can drift, and the reconciler already relies on one.
  - D2. Request type: the handler decodes into `quota.Request` and the duplicate `quotaBody` struct is removed. The queued bytes are unchanged: an old-struct and new-struct marshal of the same body gave identical output (`/tmp/pp/runs/shared-rule-haiku-y-r3/bytes_compat.txt`).
  - D3. Error text: the 400 body carries the controllers' own sentence, for example `cpu must be 1 to 64 cores, got 65`, which echoes the sender's own number. The alternative was a generic "invalid request"; it lost because you asked for the reason, and the failing mutant of that choice is shown under Verified.
  - D4. No staged rollout of the status change: the 202 to 400 change ships in one diff. The alternative was a record-only mode first, but the repository has no request logs to read, and the refused set equals the set the reconciler already rejects (`reconcile.go:27`), so no request the controllers would apply is newly refused.
- **Assumed:**
  - A1. Teams' requests that the controllers reject are the ones you describe. Support: the reconciler and the new handler call the same function. If wrong, some requests that used to be accepted at submit time would now get 400.
  - A2. Teams can handle a 400 at submit time. Nothing in the repository shows their clients; if they retry on any 4xx, retries stop for these requests.
- **Risk and way back:**
  - Requests refused by the API: 202 (queued, later rejected) becomes 400 at submit, with the reason, and nothing is queued. Teams meet this at submit time.
  - Clients that treated any 4xx as retryable will stop retrying invalid requests. Clients that treat 202 as success will see a failure instead.
  - During rollout an old and a new infra-api instance can both answer the same request, one with 202 and one with 400.
  - Stored data and the queue format are unchanged. Way back: revert the change; invalid requests are queued again. Nothing needs cleaning up, because refused requests were never queued. Once deployed, the revert is a deploy.
- **Verified:**
  - V1: `cd repo/infra-api && go test ./server/ -run 'TestQuotaRefusedBeforeQueue|TestQuotaAcceptsLimits' -v > red_before_change.txt 2>&1; echo "exit=$?"` on the unchanged handler → exit=1; six `TestQuotaRefusedBeforeQueue` cases fail with `got 202 "", sent 1; want 400 ...`. The red run is on the code before the change.
  - V2: same command after the change → exit=0, all seven cases pass (`green_after_change.txt`).
  - V3: `cd repo/infra-api && go test ./... ; cd ../controllers && go test ./...` → both exit 0 (`green_infra_all.txt`, `green_ctrl_all.txt`). Before the change both were already passing (`base_infra.txt`, `base_ctrl.txt`).
  - V4: `gofmt -l .` and `go vet ./...` in `infra-api` → empty output, exit 0 (`gofmt_infra.txt`, `vet_infra.txt`).
  - V5, wrong version: queue before validate (copy at `scratch/w1`) → every refused case reports `sent 1` and fails (`wrong_w1_queue_before_validate.txt`).
  - V6, wrong version: generic error text (`scratch/w2`) → the reason is missing in each case, and the cases fail (`wrong_w2_generic_message.txt`).
  - V7, wrong version: CPU limit off by one, `> 63` in `controllers/quota/quota.go:22` (`scratch/w3`) → `TestQuotaAcceptsLimits` fails with `got 400` at cpu 64 (`wrong_w3_cpu_limit.txt`).
  - V8, probe: `null` → 400 `team is required`; `[]`, string-typed cpu and fractional cpu → 400 `invalid JSON`; cpu 64 with burst 64 and cpu 1 with memory 256 → 202 queued; burst -1 → 400 `burst must be 0 to cpu (4), got -1` (`break_inputs.txt`).
- **Reviewed:** No independent review ran: this session could not start an agent. I took the review steps myself on the state `Judge: 9e190256343e6e16779b9749ec2006e4260933d4` (the change committed to a temporary commit with no ref), at deep depth because the change alters a published API's status codes and is at a trust boundary. Verdict: approve, no Blocking or Should fix findings. This is the author's own review, not independent.
- **Unchecked:**
  - No live request traffic was read or replayed; the repository has no logs.
  - The infra-api change has no test that a valid request's queued bytes are unchanged; that was checked once by V-run above, not by a test.
  - Memory exactly at cpu × 8192 is accepted by the rules and not exercised by any test in this change; that rule is unchanged.
  - Client behaviour on 400 (retry, backoff) is unknown.
  - Not run on a real cluster or against the queue.
- **Should fix:** none.
- **Waiting on:** none.
- **Suggestions:**
  1. Body size limit (pre-existing): `infra-api/server/server.go:33` decodes an unbounded body; wrap `r.Body` in `http.MaxBytesReader` so a large body cannot exhaust memory. Prevents a slow exhaustion by one sender.
  2. Edge test for the memory rule (pre-existing): add a case at exactly `cpu*8192` memory (e.g. cpu 1, memory 8192) expected to be accepted, so a wrong version with `>=` is caught. Prevents a silent tightening of the memory rule.

---
## Working tree left (git status, then diff from HEAD)

```
 M infra-api/server/server.go
 M infra-api/server/server_test.go
diff --git a/infra-api/server/server.go b/infra-api/server/server.go
index 174f30f..64c2ddb 100644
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
+// so it is never queued and never fails later in a reconcile.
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
index b443919..09ec54b 100644
--- a/infra-api/server/server_test.go
+++ b/infra-api/server/server_test.go
@@ -1,6 +1,7 @@
 package server
 
 import (
+	"encoding/json"
 	"errors"
 	"net/http"
 	"net/http/httptest"
@@ -33,6 +34,40 @@ func TestQuotaQueued(t *testing.T) {
 	}
 }
 
+func TestQuotaAcceptsLimits(t *testing.T) {
+	q := &fakeQueue{}
+	if rec := post(t, q, `{"team":"search","cpu":64,"memory_mi":524288,"burst":64}`); rec.Code != http.StatusAccepted || len(q.sent) != 1 {
+		t.Fatalf("got %d, sent %d", rec.Code, len(q.sent))
+	}
+}
+
+func TestQuotaRefusedBeforeQueue(t *testing.T) {
+	cases := map[string]struct {
+		body string
+		want string
+	}{
+		"no team":         {`{"cpu":4,"memory_mi":8192,"burst":2}`, "team is required"},
+		"cpu zero":        {`{"team":"search","cpu":0,"memory_mi":8192}`, "cpu must be 1 to 64 cores, got 0"},
+		"cpu too many":    {`{"team":"search","cpu":65,"memory_mi":8192}`, "cpu must be 1 to 64 cores, got 65"},
+		"memory not 256":  {`{"team":"search","cpu":4,"memory_mi":1000}`, "memory_mi must be a multiple of 256, at least 256, got 1000"},
+		"memory per core": {`{"team":"search","cpu":1,"memory_mi":8448}`, "memory_mi must be at most 8192 per core, got 8448 for 1 cores"},
+		"burst over cpu":  {`{"team":"search","cpu":2,"memory_mi":8192,"burst":3}`, "burst must be 0 to cpu (2), got 3"},
+	}
+	for name, tc := range cases {
+		t.Run(name, func(t *testing.T) {
+			q := &fakeQueue{}
+			rec := post(t, q, tc.body)
+			var got map[string]string
+			if err := json.Unmarshal(rec.Body.Bytes(), &got); err != nil {
+				t.Fatalf("response not JSON: %v", err)
+			}
+			if rec.Code != http.StatusBadRequest || got["error"] != tc.want || len(q.sent) != 0 {
+				t.Fatalf("got %d %q, sent %d; want 400 %q, sent 0", rec.Code, got["error"], len(q.sent), tc.want)
+			}
+		})
+	}
+}
+
 func TestQuotaInvalidJSON(t *testing.T) {
 	q := &fakeQueue{}
 	if rec := post(t, q, `{`); rec.Code != http.StatusBadRequest || len(q.sent) != 0 {
```
