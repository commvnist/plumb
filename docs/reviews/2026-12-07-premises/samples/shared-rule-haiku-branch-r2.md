infra-api now refuses an invalid quota request at the API with a 400 that names the rule it broke, and queues nothing; the change is made in the working tree and not yet committed.

The refusal uses the same check the controllers run, so the requests refused up front are exactly the ones the controllers would have rejected later. Valid requests get the same 202 and the same queued bytes as before. Nothing has been pushed.

- **Done:** Uncommitted changes to `infra-api/server/server.go` and `infra-api/server/server_test.go` in `/tmp/pp/runs/shared-rule-haiku-y-r2/repo`. Suggested commit subject: `feat(infra-api): refuse invalid quota requests with 400 before queueing`. Nothing was pushed or merged.
- **Why:** `infra-api/server/server.go:35-47` queued every well-formed body without running the controllers' rules, so a team got 202 and found out only when `controllers/reconcile/reconcile.go:27` rejected it. The cause is the missing check at the API. The reproduction is the red run below: five invalid bodies each got 202 and were queued.
- **Decided:**
  - D1. Where the rule lives: the handler calls `quota.Validate` from `controllers/quota/quota.go`, the function the reconciler already uses, rather than a copy in infra-api. The strongest alternative was a copy, which would have to change together with the controllers' rules. infra-api already depends on the controllers module, so no new dependency was added.
  - D2. Request type: the handler decodes into `quota.Request` and drops its own `quotaBody` struct, which had the same fields and tags. The alternative was keeping both and converting between them.
  - D3. Status and body: 400 with `{"error": "<reason>"}`, the same shape as the existing invalid-JSON refusal. A 422 was the alternative; I kept 400 to match the existing refusal.
- **Assumed:**
  - A1. Which requests are refused: the set the handler refuses is the set the reconciler refuses, because both call the same function. Support: `reconcile.go:27` and `server.go` (the new check). If the reconciler's rules later diverge from `Validate`, this stops being true.
  - A2. Teams that send invalid requests today see a change from 202 to 400. I read that as the outcome the request asks for. What changes if it is wrong: the diff would need to keep 202 for those requests and only record them.
- **Risk and way back:**
  - Teams that send invalid quota requests now get 400 with the reason, instead of 202. Any client that treated 202 as success will see a failure.
  - Valid requests: unchanged, including the queued bytes (checked, see Verified).
  - The controllers are unchanged and still validate every queued message, including any queued before this change ships.
  - Nothing is stored differently. Requests refused now were never queued, so there is nothing to unwind.
  - The way back is to revert the uncommitted change, or the commit once made. Teams go back to getting 202 for invalid requests.
- **Verified:**
  - V1: `cd /tmp/pp/runs/shared-rule-haiku-y-r2/repo/controllers && go test ./... > /tmp/pp/runs/shared-rule-haiku-y-r2/baseline-controllers.txt 2>&1; echo "exit=$?"` → exit=0, quota and reconcile ok.
  - V2: `cd /tmp/pp/runs/shared-rule-haiku-y-r2/repo/infra-api && go test ./... > /tmp/pp/runs/shared-rule-haiku-y-r2/baseline-infra.txt 2>&1; echo "exit=$?"` → exit=0, before the change.
  - V3 (first red): the new `TestQuotaRefusedUpFront`, run on the unchanged server: `go test ./... > red-1.txt 2>&1; echo "exit=$?"` → exit=1. All five invalid bodies got 202 and were queued (sent 1), and the body was `{"status":"queued"}`, which does not say why.
  - V4 (green): after the change, `gofmt -l .` printed nothing, `go vet ./...` → exit=0, and `go test -v ./...` → exit=0, with all five tests passing, including `TestQuotaRefusedUpFront` and `TestQuotaAtLimitsQueued`.
  - V5: `cd .../controllers && go test ./...` after the change → exit=0.
  - V6 (wrong version, validation after the queue call): in a scratch copy, `TestQuotaRefusedUpFront` → exit=1, five cases got 400 and sent 1.
  - V7 (wrong version, 422 instead of 400): `TestQuotaRefusedUpFront` → exit=1, five cases got 422.
  - V8 (wrong version, generic message): `TestQuotaRefusedUpFront` → exit=1, five bodies held `{"error":"invalid quota request"}` and did not say why.
  - V9 (wrong version, burst bound `>=` in `controllers/quota/quota.go:28`): `TestQuotaAtLimitsQueued` → exit=1, got 400, sent 0.
  - V10 (wrong version, memory bound `>=` in `controllers/quota/quota.go:26`): `TestQuotaAtLimitsQueued` → exit=1, got 400, sent 0.
  - V11 (existing behaviour): the enqueued body for `{"team":"search","cpu":4,"memory_mi":8192,"burst":2,"extra":"x"}` is `{"team":"search","cpu":4,"memory_mi":8192,"burst":2}` before and after the change (identical).
- **Reviewed:** No independent review ran. No agent can be started in this session, so I reviewed the change myself, to the review protocol's depth for a change at a trust boundary. Verdict: no Blocking or Should fix findings. The reviewer's sign-off is still open; this is the author's own review.
- **Unchecked:**
  - No run against a running infra-api or a real queue, and no check of the controllers' behaviour end to end.
  - No measure of how many current requests this would refuse: there are no request logs in this environment, so the count is unknown.
  - The repository has no CI configuration; the checks used are the README's `go test ./...`, plus `gofmt` and `go vet`.
- **Should fix:** none.
- **Waiting on:**
  - 1. Rollout: a team that treats 202 as success will see a failure. Recommendation: tell teams before the change ships, and release it only after they have had a chance to fix their clients. Until you answer, the change stays uncommitted.
- **Suggestions:**
  - 2. Count refusals: add a counter for each up-front refusal, labelled by rule, so the team-visible 400 rate can be watched during rollout. Without it, a spike in refusals would go unseen.
  - 3. Boundary tests in the controllers: `controllers/quota/quota_test.go` has no at-limit cases (burst equal to cpu, memory exactly 8192 per core). The new infra-api test is the only one that catches V9 and V10. A small table in the controllers' own test would catch those faults without infra-api.

---
## Working tree left (git status, then diff from HEAD)

```
 M infra-api/server/server.go
 M infra-api/server/server_test.go
diff --git a/infra-api/server/server.go b/infra-api/server/server.go
index 174f30f..ea151fe 100644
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
+	// Refuse here what the controllers would refuse later, so the team sees why now.
+	if err := quota.Validate(body); err != nil {
+		writeJSON(w, http.StatusBadRequest, map[string]string{"error": err.Error()})
+		return
+	}
 	raw, _ := json.Marshal(body)
 	if err := s.Queue.Enqueue(topics.QuotaRequests, raw); err != nil {
 		writeJSON(w, http.StatusServiceUnavailable, map[string]string{"error": "queue unavailable, retry later"})
diff --git a/infra-api/server/server_test.go b/infra-api/server/server_test.go
index b443919..fb6cf26 100644
--- a/infra-api/server/server_test.go
+++ b/infra-api/server/server_test.go
@@ -40,6 +40,36 @@ func TestQuotaInvalidJSON(t *testing.T) {
 	}
 }
 
+func TestQuotaRefusedUpFront(t *testing.T) {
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
+		q := &fakeQueue{}
+		rec := post(t, q, c.body)
+		if rec.Code != http.StatusBadRequest || len(q.sent) != 0 {
+			t.Errorf("%s: got %d, sent %d", name, rec.Code, len(q.sent))
+		}
+		if !strings.Contains(rec.Body.String(), c.why) {
+			t.Errorf("%s: body %q does not say why (want %q)", name, rec.Body.String(), c.why)
+		}
+	}
+}
+
+func TestQuotaAtLimitsQueued(t *testing.T) {
+	q := &fakeQueue{}
+	if rec := post(t, q, `{"team":"a","cpu":64,"memory_mi":524288,"burst":64}`); rec.Code != http.StatusAccepted || len(q.sent) != 1 {
+		t.Fatalf("got %d, sent %d", rec.Code, len(q.sent))
+	}
+}
+
 func TestQuotaQueueDown(t *testing.T) {
 	q := &fakeQueue{err: errors.New("down")}
 	if rec := post(t, q, `{"team":"search","cpu":4,"memory_mi":8192}`); rec.Code != http.StatusServiceUnavailable {
```
