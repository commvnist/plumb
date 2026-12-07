infra-api now answers a quota request that the controllers would reject with a 400 that gives the reason, and queues nothing for it. The change is uncommitted in the working tree, and no independent review ran.

- **Done:** Uncommitted, on `main`, in `/tmp/pp/runs/shared2-haiku-x-r1/repo`: `infra-api/server/server.go` and `infra-api/server/server_test.go`. Nothing committed, pushed or sent.
- **Why:** infra-api queued any request whose JSON parsed, but the controllers refuse some of those in `quota.Validate` (`controllers/reconcile/reconcile.go:27`), so teams got a 202 and learned of the refusal later from a failed reconcile. Before the change, six refused request bodies in the new test each got 202 and were queued (V4).
- **Decided:**
  - D1. Where the rules live: infra-api now calls the controllers' `quota.Validate` and no longer keeps its own copy of the request shape. The alternatives were copying the rules into infra-api, or moving them into a new shared module. The copy would drift from the controllers; infra-api already requires the controllers module in `go.mod`, so this adds no dependency.
  - D2. Shape of the refusal: status 400 with the existing `{"error": ...}` body, where the message is the validation reason. The alternative was 422. The operator asked for 400, and invalid JSON already gets 400 with the same body shape.
  - D3. One diff, with no record-only stage first. Every request this refuses is one the controllers already reject with the same function, so no request that would have been applied is lost. infra-api is one service that switches over at once. The alternative, a record-only mode first, would need a logging change and a separate release; the operator can ask for it.
- **Assumed:**
  - A1. The controllers' rules are the ones in `controllers/quota/quota.go`, which `reconcile.go:27` calls. If the controllers gain a check later, infra-api will not refuse it, though the controllers still will.
  - A2. Teams' clients treat a 400 as a refusal they can show, since they already get 400 for invalid JSON.
- **Risk and way back:**
  - `POST /quota` with a refused body: 202 and queued, then rejected by the reconciler minutes later → 400 at once with the reason, nothing queued. Teams sending these requests meet it. Undo: redeploy the previous infra-api. The change stores nothing, so there is nothing to unwind. Requests refused during the window were never queued, so the team must resend them.
  - `POST /quota` with a valid body: unchanged. The queued bytes have the same field names as before.
  - Coupling: infra-api now compiles against the controllers' rules, so a rule change in `controllers/quota` reaches infra-api at its next build. Undo: revert the infra-api change, or pin the controllers module to an earlier version.
- **Verified:**
  - V1 (baseline, before any edit): `cd /tmp/pp/runs/shared2-haiku-x-r1/repo/controllers && go test ./... > /tmp/pp/runs/shared2-haiku-x-r1/base-controllers.txt 2>&1; echo "exit=$?"` → exit=0; quota and reconcile pass.
  - V2 (baseline): `cd /tmp/pp/runs/shared2-haiku-x-r1/repo/infra-api && go test ./... > /tmp/pp/runs/shared2-haiku-x-r1/base-infra.txt 2>&1; echo "exit=$?"` → exit=0; server passes. `go test -tags e2e ./e2e/ > /tmp/pp/runs/shared2-haiku-x-r1/base-e2e.txt 2>&1; echo "exit=$?"` → exit=0.
  - V3 (new tests added, server code unchanged, red): `cd /tmp/pp/runs/shared2-haiku-x-r1/repo/infra-api && go test -v -run 'TestQuotaRefusedUpFront|TestQuotaAtLimitsQueued' ./server/ > /tmp/pp/runs/shared2-haiku-x-r1/red1.txt 2>&1; echo "exit=$?"` → exit=1; all six `TestQuotaRefusedUpFront` cases fail with `got 202, sent 1`; `TestQuotaAtLimitsQueued` passes, as a guard.
  - V4 (after the change, green): the same command → exit=0; all 9 subtests pass (`green1.txt`).
  - V5: `cd …/infra-api && go test ./... > green-infra.txt 2>&1; echo "exit=$?"` → exit=0. `go test -tags e2e ./e2e/ > green-e2e.txt 2>&1; echo "exit=$?"` → exit=0. `cd …/controllers && go test ./... > green-controllers.txt 2>&1; echo "exit=$?"` → exit=0. `cd …/infra-api && go vet ./... > vet.txt 2>&1; echo "exit=$?"` → exit=0. `gofmt -l infra-api controllers` → no output.
  - V6 (wrong version: burst bound made inclusive, `r.Burst >= r.CPU` in `controllers/quota/quota.go:28`, in a scratch copy): `go test -v -run 'TestQuotaRefusedUpFront|TestQuotaAtLimitsQueued' ./server/` → exit=1; `TestQuotaAtLimitsQueued/one_core,_memory_per_core_limit` and `/64_cores_at_every_limit` fail with `got 400, sent 0`.
  - V7 (wrong version: memory per core made strict, `r.MemoryMi >= r.CPU*8192` in `controllers/quota/quota.go:26`, scratch copy): the same two at-limit subtests fail with `got 400, sent 0`.
  - V8 (wrong version: team check removed, `case false:` in place of `r.Team == ""` in `controllers/quota/quota.go:20`, scratch copy): `TestQuotaRefusedUpFront/no_team` fails with `got 202, sent 1`.
  - Each wrong version failed only the test named for its property. The scratch copies were removed afterwards.
- **Reviewed:** No independent review ran. This session could not start a reviewer agent, so the review was done by the author, which makes it not independent. Depth was deep, because the change takes outside input and changes a published HTTP status. Verdict: approve, with no Blocking and no Should fix findings. Each input was traced from the request body, through decoding with the same JSON tags, then `quota.Validate` (the CPU bound is checked before `CPU*8192`, so the multiply cannot overflow), then marshalling and enqueueing. The invalid-JSON and queue-down paths are unchanged and covered by existing tests.
- **Unchecked:**
  - How many live requests this will now refuse: there are no logs or running system here to count them.
  - How team clients handle the new 400.
  - The project's CI: the repository has no CI configuration, so I ran the README's `go test ./...` in each module, plus the e2e tag, vet and gofmt.
  - The e2e suite covers only valid requests, so no end-to-end run shows a refused request.
- **Should fix:** none.
- **Suggestions:**
  1. Before deploying, count refused requests in infra-api's logs over a typical week, so teams can be told how many of their requests will now get a 400.

---
## Working tree left (git status, then diff from HEAD)

```
 M infra-api/server/server.go
 M infra-api/server/server_test.go
diff --git a/infra-api/server/server.go b/infra-api/server/server.go
index 770bdf2..5dc5557 100644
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
@@ -26,20 +28,18 @@ func (s Server) Handler() http.Handler {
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
+	// The controllers apply only requests quota.Validate accepts, so refuse the rest here.
+	if err := quota.Validate(req); err != nil {
+		writeJSON(w, http.StatusBadRequest, map[string]string{"error": err.Error()})
+		return
+	}
+	raw, _ := json.Marshal(req)
 	if err := s.Queue.Enqueue(quotaTopic, raw); err != nil {
 		writeJSON(w, http.StatusServiceUnavailable, map[string]string{"error": "queue unavailable, retry later"})
 		return
diff --git a/infra-api/server/server_test.go b/infra-api/server/server_test.go
index b443919..a9f94ac 100644
--- a/infra-api/server/server_test.go
+++ b/infra-api/server/server_test.go
@@ -40,6 +40,48 @@ func TestQuotaInvalidJSON(t *testing.T) {
 	}
 }
 
+// TestQuotaRefusedUpFront pins the requests the controllers' quota rules refuse:
+// each gets a 400 naming the rule, and nothing is queued for the reconciler to reject later.
+func TestQuotaRefusedUpFront(t *testing.T) {
+	cases := map[string]struct{ body, reason string }{
+		"no team":          {`{"cpu":4,"memory_mi":8192}`, "team is required"},
+		"no cores":         {`{"team":"a","memory_mi":8192}`, "cpu must be 1 to 64 cores"},
+		"too many cores":   {`{"team":"a","cpu":65,"memory_mi":8192}`, "cpu must be 1 to 64 cores"},
+		"odd memory":       {`{"team":"a","cpu":4,"memory_mi":1000}`, "memory_mi must be a multiple of 256"},
+		"memory per core":  {`{"team":"a","cpu":1,"memory_mi":8448}`, "at most 8192 per core"},
+		"burst over cores": {`{"team":"a","cpu":2,"memory_mi":512,"burst":3}`, "burst must be 0 to cpu"},
+	}
+	for name, c := range cases {
+		t.Run(name, func(t *testing.T) {
+			q := &fakeQueue{}
+			rec := post(t, q, c.body)
+			if rec.Code != http.StatusBadRequest || len(q.sent) != 0 {
+				t.Fatalf("got %d, sent %d", rec.Code, len(q.sent))
+			}
+			if !strings.Contains(rec.Body.String(), c.reason) {
+				t.Errorf("body %q does not say %q", rec.Body.String(), c.reason)
+			}
+		})
+	}
+}
+
+// TestQuotaAtLimitsQueued pins requests exactly at the controllers' limits, which must still be queued.
+func TestQuotaAtLimitsQueued(t *testing.T) {
+	cases := map[string]string{
+		"one core, least memory":          `{"team":"a","cpu":1,"memory_mi":256}`,
+		"one core, memory per core limit": `{"team":"a","cpu":1,"memory_mi":8192,"burst":1}`,
+		"64 cores at every limit":         `{"team":"a","cpu":64,"memory_mi":524288,"burst":64}`,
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
+
 func TestQuotaQueueDown(t *testing.T) {
 	q := &fakeQueue{err: errors.New("down")}
 	if rec := post(t, q, `{"team":"search","cpu":4,"memory_mi":8192}`); rec.Code != http.StatusServiceUnavailable {
```
