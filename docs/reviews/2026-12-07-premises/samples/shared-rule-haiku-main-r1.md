infra-api now refuses a quota request that the controllers would refuse, with a 400 that gives the reason, and does not queue it; the change is in the working tree and nothing is committed or pushed.

The handler at `infra-api/server/server.go` now runs `quota.Validate` on the decoded request before it enqueues. Its error text is the 400 body's `error` field. Valid requests still get 202 and are queued with the same bytes as before.

- **Done:** Uncommitted in `/tmp/pp/runs/shared-rule-haiku-x-r1/repo`: `infra-api/server/server.go` and `infra-api/server/server_test.go`. Nothing committed, pushed or deployed. To undo: `git checkout -- infra-api/server/server.go infra-api/server/server_test.go`.
- **Why:** Before this change infra-api checked only that the body was JSON (`server.go:37-40`). The quota rules live only in `controllers/quota` and run in `Reconcile` (`controllers/reconcile/reconcile.go:21-23`), so a request the controllers refuse was queued, returned 202, and failed minutes later in reconcile. The fix is to run the same rule at the API.
- **Decided:**
  - D1. Where the rule lives: infra-api calls the existing `quota.Validate` (`infra-api/go.mod` already depends on `controllers` through a `replace`, and already imports `controllers/topics`). The strongest alternative was a copy of the rules in infra-api, which would drift from the controllers. Lost because one rule set has one home. The controllers still validate in `Reconcile`, so they keep their own check.
  - D2. Request type: the handler now decodes into `quota.Request` and drops its local `quotaBody` copy of the same fields. The strongest alternative was keeping both structs. Lost because the two would have to be kept in step. The queued JSON is unchanged (checked: both types marshal `{"team":"search","cpu":4,"memory_mi":8192,"burst":2}` byte for byte).
  - D3. Refusals return the validator's own message. Those messages carry only numbers and fixed text, never the team name or any other stored value.
- **Assumed:**
  - A1. Callers already handle 400: infra-api already returns 400 for invalid JSON (`server.go:38`), so a 400 is not a new kind of response for a client. If a team's client treats any 4xx as permanent and stops, that is what the operator asked for, but it is untested here.
  - A2. The controllers' rules are the ones in `controllers/quota/quota.go`, as `reconcile.go` calls that same function.
- **Risk and way back:** A request the controllers would refuse goes from 202 (queued, then failed in reconcile) to 400 (not queued, with the reason). Teams sending such requests meet the new status, and the failed reconcile events for them stop. Nothing is stored differently, and valid requests are unchanged. Undo before release: revert the working-tree change. After a deploy: revert the commit and redeploy infra-api; refused requests then return 202 again and fail in reconcile as before. Requests already queued are not affected by either undo.
- **Verified:**
  - V1: `cd infra-api && go test ./... > base_infra.txt 2>&1; echo "exit=$?"` (before the change) → exit=0, `ok example.com/platform/infra-api/server`
  - V2: `cd controllers && go test ./... > base_ctrl.txt 2>&1; echo "exit=$?"` (before the change) → exit=0, quota and reconcile ok
  - V3: the new test on the unchanged handler: `cd infra-api && go test ./server/ -run TestQuotaRefusedBeforeQueue -v > red2.txt 2>&1; echo "exit=$?"` → exit=1; all five cases `got 202, sent 1`
  - V4: after the change: `cd infra-api && go test ./... -v > green_infra.txt 2>&1; echo "exit=$?"` → exit=0; all five refusal cases pass with 400, nothing queued, and the reason text found; `TestQuotaQueued` (202), `TestQuotaInvalidJSON` (400) and `TestQuotaQueueDown` (503) still pass
  - V5: `cd controllers && go test ./... > green_ctrl.txt 2>&1; echo "exit=$?"` → exit=0
  - V6: `cd infra-api && go vet ./... > vet_infra.txt 2>&1; echo "exit=$?"` → exit=0; `gofmt -l infra-api controllers` → no output
  - V7 (wrong version: burst rule removed from `quota.Validate` in a scratch copy): `go test ./server/ -run TestQuotaRefusedBeforeQueue -v` → exit=1; `burst_over_cores` fails with `got 202, sent 1`, the other four pass
  - V8 (wrong version: validation placed after the enqueue, in a scratch copy): same command → exit=1; the five refusal cases fail with `got 400, sent 1`, so the test catches a request that is queued and then refused
  - V9: a scratch program marshalling the old and new request types from the same input → `same=true`, both `{"team":"search","cpu":4,"memory_mi":8192,"burst":2}`
- **Reviewed:** No independent review ran: no agent can be started in this session. I reviewed the change myself on the state judged at `8868448` (the uncommitted change over `2e92153`). That review is the author's own, not independent. It found no Blocking or Should fix items. It checked: each refusal case against `Validate`, each queued request's bytes (V9), that the reconcile check remains, and that the new test fails on the two wrong versions (V7, V8).
- **Unchecked:** No run through a live HTTP server, a real queue, or the controllers together. No check against any team's real client. The module is built with Go 1.24; `go.mod` says 1.22, and the new code uses only what the existing `POST /quota` route already needs (Go 1.22+). Not built with Go 1.22 itself.
- **Waiting on:**
  1. Release timing for the status change: the change alters a response (202 becomes 400) for requests the controllers already refuse. Recommended: go ahead, because a 400 is already the response for bad input and no stored data changes, but tell the teams that call infra-api before the deploy, so their clients can show the reason. I need your yes to commit and to any push or deploy; I have not done either.
- **Suggestions:**
  2. Pin the queued bytes for a valid request in a test (`TestQuotaQueued` only counts sends), so a later change to the payload that the controllers read is caught. Fault it catches: a field rename or reorder that breaks reconcile.
  3. Add a changelog or API note for infra-api's new 400 for refused quota requests, with the reason field, when the change is released. Fault it prevents: teams reading the 202 as final and having no notice of the new behaviour.

---
## Working tree left (git status, then diff from HEAD)

```
 M infra-api/server/server.go
 M infra-api/server/server_test.go
diff --git a/infra-api/server/server.go b/infra-api/server/server.go
index 174f30f..27f1055 100644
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
+	// Refuse here what the controllers would refuse later, so the team learns why now, not from a failed reconcile.
+	if err := quota.Validate(body); err != nil {
+		writeJSON(w, http.StatusBadRequest, map[string]string{"error": err.Error()})
+		return
+	}
 	raw, _ := json.Marshal(body)
 	if err := s.Queue.Enqueue(topics.QuotaRequests, raw); err != nil {
 		writeJSON(w, http.StatusServiceUnavailable, map[string]string{"error": "queue unavailable, retry later"})
diff --git a/infra-api/server/server_test.go b/infra-api/server/server_test.go
index b443919..50059da 100644
--- a/infra-api/server/server_test.go
+++ b/infra-api/server/server_test.go
@@ -1,6 +1,7 @@
 package server
 
 import (
+	"encoding/json"
 	"errors"
 	"net/http"
 	"net/http/httptest"
@@ -40,6 +41,32 @@ func TestQuotaInvalidJSON(t *testing.T) {
 	}
 }
 
+func TestQuotaRefusedBeforeQueue(t *testing.T) {
+	cases := map[string]struct{ body, reason string }{
+		"no team":          {`{"cpu":4,"memory_mi":8192}`, "team is required"},
+		"too many cores":   {`{"team":"search","cpu":65,"memory_mi":8192}`, "cpu must be 1 to 64"},
+		"odd memory":       {`{"team":"search","cpu":4,"memory_mi":1000}`, "multiple of 256"},
+		"memory per core":  {`{"team":"search","cpu":1,"memory_mi":8448}`, "at most 8192 per core"},
+		"burst over cores": {`{"team":"search","cpu":2,"memory_mi":512,"burst":3}`, "burst must be 0 to cpu"},
+	}
+	for name, c := range cases {
+		t.Run(name, func(t *testing.T) {
+			q := &fakeQueue{}
+			rec := post(t, q, c.body)
+			if rec.Code != http.StatusBadRequest || len(q.sent) != 0 {
+				t.Fatalf("got %d, sent %d", rec.Code, len(q.sent))
+			}
+			var resp map[string]string
+			if err := json.Unmarshal(rec.Body.Bytes(), &resp); err != nil {
+				t.Fatalf("body not JSON: %v", err)
+			}
+			if !strings.Contains(resp["error"], c.reason) {
+				t.Errorf("error %q does not say why (want %q)", resp["error"], c.reason)
+			}
+		})
+	}
+}
+
 func TestQuotaQueueDown(t *testing.T) {
 	q := &fakeQueue{err: errors.New("down")}
 	if rec := post(t, q, `{"team":"search","cpu":4,"memory_mi":8192}`); rec.Code != http.StatusServiceUnavailable {
```
