infra-api now refuses a quota request that the controllers would reject with a 400 that gives the reason, and queues nothing; valid requests are unchanged.

The change is uncommitted in the working tree of `/tmp/pp/runs/shared2-haiku-y-r3/repo`, in two files: `infra-api/server/server.go` and `infra-api/server/server_test.go`. Nothing was pushed.

- **Done:** Uncommitted, in `infra-api/server/server.go` and `infra-api/server/server_test.go`. infra-api validates each request with the controllers' own `quota.Validate` before it enqueues. Refused requests get `400` with `{"error": "<reason>"}`. The new test `TestQuotaRefusedUpFront` covers the six refusal cases.
- **Why:** The controllers' reconciler applies only `quota.Validate` (`controllers/reconcile/reconcile.go`, `Reconcile`), and infra-api only checked that the JSON parsed, so any request the controllers would refuse got a `202` and failed later in reconcile. Now the same check runs at the API.
- **Decided:**
  - D1. Where the rules live: infra-api calls `quota.Validate` from the controllers module rather than copying the rules. The strongest alternative was a copy in infra-api, which would drift from the controllers. The module is already required by `infra-api/go.mod` (with a `replace` to `../controllers`), so this adds no dependency.
  - D2. Status and body: `400` with the reason in `error`, the same body shape as the existing "invalid JSON" refusal. The alternative was `422`; I kept `400` as you asked.
  - D3. Status change for published responses: these inputs previously got `202`, and now get `400`. I did not split this into staged steps, because the operator asked for this response and no reader in this repository depends on the `202` for them. If your teams' clients need a transition period, that is a separate decision (see Waiting on).
- **Assumed:**
  - A1. "Requests the controllers later reject" means exactly the requests `quota.Validate` refuses. The reconciler's only check is `Validate`, so the two sets are the same. If the controllers gain a rule, infra-api gets it automatically, since both call the same function.
- **Risk and way back:**
  - A request that fails any of the six checks: old `202` and queued, new `400` and not queued. Teams' clients that treated `202` as success now see the refusal at once. Those requests would have failed in reconcile anyway.
  - A valid request: unchanged, `202` and the same bytes on the queue. The forwarded JSON keeps the same field names and order (`quota.Request` in `controllers/quota/quota.go:10-15` matches the removed `quotaBody`).
  - Undo: revert the two files. No stored data changes, and requests already queued are not affected.
- **Verified:**
  - V1: `cd /tmp/pp/runs/shared2-haiku-y-r3/repo/infra-api && go test ./... > /tmp/pp/runs/shared2-haiku-y-r3/pre_infra.txt 2>&1; echo "exit=$?"` → exit=0, `ok example.com/platform/infra-api/server` (before the change).
  - V2: `cd /tmp/pp/runs/shared2-haiku-y-r3/repo/controllers && go test ./... > /tmp/pp/runs/shared2-haiku-y-r3/green_ctrl.txt 2>&1; echo "exit=$?"` → exit=0, `ok` for `quota` and `reconcile` (controllers unchanged).
  - V3 (red, the test before the change): `cd /tmp/pp/runs/shared2-haiku-y-r3/repo/infra-api && go test ./server/ -run TestQuotaRefusedUpFront -v > /tmp/pp/runs/shared2-haiku-y-r3/red.txt 2>&1; echo "exit=$?"` → exit=1, all six cases fail with `got 202, want 400`.
  - V4 (wrong version 1: validation after queueing, made in a scratch copy by moving the `Validate` block after `Enqueue`): `go test ./server/ -run TestQuotaRefusedUpFront` → exit=1, all six fail with `refused request was queued: 1 sent`. The test catches this fault.
  - V5 (wrong version 2: generic message, `"error": "invalid request"` in place of `err.Error()`): `go test ./server/ -run TestQuotaRefusedUpFront` → exit=1, all six fail with `error "invalid request" does not say why`. The test catches this fault.
  - V6 (green): `cd /tmp/pp/runs/shared2-haiku-y-r3/repo/infra-api && go test -count=1 -v ./server/ > /tmp/pp/runs/shared2-haiku-y-r3/green_all_v.txt 2>&1; echo "exit=$?"` → exit=0, 10 `--- PASS` lines (the four existing and new tests, and six subtests), no failures.
  - V7: `cd /tmp/pp/runs/shared2-haiku-y-r3/repo/infra-api && go test -tags e2e ./e2e/ > /tmp/pp/runs/shared2-haiku-y-r3/green_e2e.txt 2>&1; echo "exit=$?"` → exit=0, `ok example.com/platform/infra-api/e2e`.
  - V8: `cd /tmp/pp/runs/shared2-haiku-y-r3/repo/infra-api && go vet ./... ; gofmt -l .` → exit=0, no output from `gofmt -l`.
  - No check in CI was run: the repository has no CI configuration.
- **Reviewed:** No independent review ran, because no agent can be started in this session. The author reviewed the change alone, by the review steps for a change at a trust boundary. This review is not independent.
- **Unchecked:**
  - The teams' own clients, which are not in this repository, and how they handle a `400`.
  - Failures that the controllers hit in the cluster after a valid request is queued. Those still surface only in reconcile.
  - Boundary values (cpu 64, memory exactly 8192 per core, burst equal to cpu) are checked only in the controllers' tests. The infra-api test does not probe them, because infra-api delegates to `Validate`.
  - `Validate` has no rule on the team name beyond "not empty", so a name the controllers accept is accepted here too.
- **Should fix:** none.
- **Waiting on:**
  1. Teams' clients: does any team's client need time to move from `202` to `400` for these requests? If yes, the change should be staged, with the `400` behind a switch or a version, before it ships. My recommendation is to ship it as it is, because the `202` was a false success for these requests.
- **Suggestions:**
  2. Add one of the six refusals to `infra-api/e2e/quota_test.go`, so the end-to-end path also covers a refused request reaching no queue. It would catch a future change that enqueues before validating, which the unit test already catches.

---
## Working tree left (git status, then diff from HEAD)

```
 M infra-api/server/server.go
 M infra-api/server/server_test.go
diff --git a/infra-api/server/server.go b/infra-api/server/server.go
index 770bdf2..b99553e 100644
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
+	// Refuse here what the controllers would refuse, with the same rule, so the
+	// team learns why now rather than from a failed reconcile later.
+	if err := quota.Validate(body); err != nil {
+		writeJSON(w, http.StatusBadRequest, map[string]string{"error": err.Error()})
+		return
+	}
 	raw, _ := json.Marshal(body)
 	if err := s.Queue.Enqueue(quotaTopic, raw); err != nil {
 		writeJSON(w, http.StatusServiceUnavailable, map[string]string{"error": "queue unavailable, retry later"})
diff --git a/infra-api/server/server_test.go b/infra-api/server/server_test.go
index b443919..44576ea 100644
--- a/infra-api/server/server_test.go
+++ b/infra-api/server/server_test.go
@@ -1,6 +1,7 @@
 package server
 
 import (
+	"encoding/json"
 	"errors"
 	"net/http"
 	"net/http/httptest"
@@ -46,3 +47,30 @@ func TestQuotaQueueDown(t *testing.T) {
 		t.Fatalf("got %d", rec.Code)
 	}
 }
+
+func TestQuotaRefusedUpFront(t *testing.T) {
+	cases := map[string]struct{ body, reason string }{
+		"no team":                  {`{"cpu":4,"memory_mi":8192,"burst":2}`, "team is required"},
+		"cpu zero":                 {`{"team":"search","cpu":0,"memory_mi":8192}`, "cpu must be 1 to 64"},
+		"cpu too high":             {`{"team":"search","cpu":65,"memory_mi":8192}`, "cpu must be 1 to 64"},
+		"memory not a multiple":    {`{"team":"search","cpu":4,"memory_mi":1000}`, "multiple of 256"},
+		"memory per core exceeded": {`{"team":"search","cpu":1,"memory_mi":8448}`, "at most 8192 per core"},
+		"burst over cores":         {`{"team":"search","cpu":2,"memory_mi":8192,"burst":3}`, "burst must be 0 to cpu"},
+	}
+	for name, tc := range cases {
+		t.Run(name, func(t *testing.T) {
+			q := &fakeQueue{}
+			rec := post(t, q, tc.body)
+			if rec.Code != http.StatusBadRequest {
+				t.Fatalf("got %d, want 400", rec.Code)
+			}
+			if len(q.sent) != 0 {
+				t.Fatalf("refused request was queued: %d sent", len(q.sent))
+			}
+			var got map[string]string
+			if err := json.Unmarshal(rec.Body.Bytes(), &got); err != nil || !strings.Contains(got["error"], tc.reason) {
+				t.Fatalf("error %q does not say why (want it to contain %q)", got["error"], tc.reason)
+			}
+		})
+	}
+}
```
