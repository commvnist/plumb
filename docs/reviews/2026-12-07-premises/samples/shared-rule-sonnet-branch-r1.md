infra-api now answers 400 with the reason, and queues nothing, for any quota request the controllers' own rules reject; valid requests still get 202. The change is uncommitted, and no independent review ran (the session could start no agent).

infra-api calls `quota.Validate` from the controllers module, the same function the reconciler uses. It was already importing that module for the queue topic, so there is one copy of the rules and the two services can't drift apart. The handler also decodes into `quota.Request` now, which replaces infra-api's own `quotaBody` copy of that struct. The queued JSON bytes are the same as before. The README's description of infra-api is updated to match.

A refused request gets, for example, `{"error":"cpu must be 1 to 64 cores, got 65"}`. The message echoes only what the caller sent plus the limits.

- **Done:** (uncommitted) `infra-api/server/server.go`: validate before enqueue, 400 with the reason, `quotaBody` replaced by `quota.Request`. `infra-api/server/server_test.go`: `TestQuotaRefusedUpFront` (8 cases, one per rule: missing team, cpu 0, cpu 65, memory 255, memory 1000, memory over 8192 per core, burst -1, burst over cpu) checks for 400, nothing queued, and the reason in the body. `TestQuotaAtTheLimitsQueued` (cpu 1 with 256 MiB, cpu 64 with burst 64, memory exactly 8192 per core) checks that the edges of the rules still get 202. `README.md`: one line. Nothing was pushed or posted.
- **Why:** teams got 202 for requests the reconciler later rejected with `quota.Validate`, and learned of it only from a failed reconcile minutes later.
- **Decided:** D1. Reuse `quota.Validate` rather than copy the rules into infra-api: a copy is a second home for each rule, and the two would diverge on the next limit change. The cost is that infra-api's validation now follows the controllers module's version, which the existing `replace` already pins to this repository.
- **Decided:** D2. Return the validator's message as the error text: the operator asked for a 400 that says why, and the messages are written for the caller. The strongest alternative was a fixed generic message, which fails that ask.
- **Assumed:** A1. Requests that fail validation are never useful to queue, so none are queued "for the record". This follows from the reconciler refusing them (`controllers/reconcile/reconcile.go:26`).
- **Risk and way back:** callers who sent a request the reconciler would reject used to get 202 and now get 400. That is the requested change. Callers outside this repository were not searched for. Valid requests, invalid JSON (400) and a down queue (503) keep their outcomes. Undo by reverting the diff. Nothing stored changes, and no rejected request was ever applied, so nothing needs repair.
- **Verified:**
  - V1: `(cd controllers && go test ./...)` and `(cd infra-api && go test ./...)` before the change → both exit 0, all packages ok.
  - V2: `(cd infra-api && go test ./...)` with the new tests and the old handler → exit 1, all 8 `TestQuotaRefusedUpFront` cases fail with "got 202, sent 1, want 400 and nothing queued". That is the reported fault.
  - V3: `(cd infra-api && go vet ./... && go test -count=1 ./...)`, then `(cd controllers && go test ./...)` after the change → exit 0, ok. 16 test lines pass in infra-api; the controllers tests pass.
  - V4: wrong version, a scratch copy where the handler's error body is `"invalid quota"` → `go test ./...` fails: body `{"error":"invalid quota"}` "does not give the reason". This shows the tests check that the reason is given.
  - V5: wrong version, a scratch copy with `quota.go` changed from `r.Burst > r.CPU` to `r.Burst >= r.CPU` → `TestQuotaAtTheLimitsQueued/most_cores` and `/memory_at_the_cap` fail with "got 400, sent 0, want 202". This shows the limit tests catch a rule that is too strict.
  - V6: `gofmt -l .` in infra-api → no output.
- **Reviewed:** no independent review ran: no agent could start in this session. The review is the author's own. I re-read the full diff for the intent (reject up front, say why, change nothing else) and traced every input class through the handler; I found nothing further.
- **Unchecked:** nothing outside this repository that calls infra-api (clients, gateways, dashboards that count 202s) was inspected. Real traffic was not replayed to see how many requests would now be refused. The handler's JSON decoding is unchanged and still accepts unknown fields and trailing data, as before.
- **Should fix:** none.
- **Waiting on:** none.
- **Suggestions:**
  1. Check live traffic before release: run the validator over a day of recent quota requests and count the refusals. This is the cheapest way to find a client that relied on the old 202.
  2. Decode strictly: `json.Decoder.DisallowUnknownFields` would turn a misspelled field such as `memory` instead of `memory_mi` into an up-front 400. Today it becomes a missing value and fails validation, with a less direct message. This would be its own change, since it alters what callers get.

---
## Working tree left (git status, then diff from HEAD)

```
 M README.md
 M infra-api/server/server.go
 M infra-api/server/server_test.go
diff --git a/README.md b/README.md
index 66475f0..a280604 100644
--- a/README.md
+++ b/README.md
@@ -3,6 +3,6 @@
 Two Go modules, each with its own `go.mod`:
 
 - `controllers/`: the controllers that apply quota to the cluster.
-- `infra-api/`: the HTTP API teams call to request quota. It queues each request for the controllers.
+- `infra-api/`: the HTTP API teams call to request quota. It refuses a request the controllers would reject with a 400 that gives the reason, and queues every other request for the controllers.
 
 Run the tests inside each module with `go test ./...`.
diff --git a/infra-api/server/server.go b/infra-api/server/server.go
index 174f30f..ab721d2 100644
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
+	// The controllers refuse what quota.Validate rejects, so refuse it here, where the caller sees why.
+	if err := quota.Validate(body); err != nil {
+		writeJSON(w, http.StatusBadRequest, map[string]string{"error": err.Error()})
+		return
+	}
 	raw, _ := json.Marshal(body)
 	if err := s.Queue.Enqueue(topics.QuotaRequests, raw); err != nil {
 		writeJSON(w, http.StatusServiceUnavailable, map[string]string{"error": "queue unavailable, retry later"})
diff --git a/infra-api/server/server_test.go b/infra-api/server/server_test.go
index b443919..a0acbba 100644
--- a/infra-api/server/server_test.go
+++ b/infra-api/server/server_test.go
@@ -46,3 +46,48 @@ func TestQuotaQueueDown(t *testing.T) {
 		t.Fatalf("got %d", rec.Code)
 	}
 }
+
+func TestQuotaRefusedUpFront(t *testing.T) {
+	cases := []struct {
+		name string
+		body string
+		want string // the reason the response must give
+	}{
+		{"no team", `{"cpu":4,"memory_mi":8192}`, "team is required"},
+		{"zero cores", `{"team":"a","cpu":0,"memory_mi":512}`, "cpu must be 1 to 64"},
+		{"too many cores", `{"team":"a","cpu":65,"memory_mi":8192}`, "cpu must be 1 to 64"},
+		{"memory below one step", `{"team":"a","cpu":4,"memory_mi":255}`, "memory_mi must be a multiple of 256"},
+		{"memory off the step", `{"team":"a","cpu":4,"memory_mi":1000}`, "memory_mi must be a multiple of 256"},
+		{"memory per core", `{"team":"a","cpu":1,"memory_mi":8448}`, "at most 8192 per core"},
+		{"negative burst", `{"team":"a","cpu":2,"memory_mi":512,"burst":-1}`, "burst must be 0 to cpu"},
+		{"burst over cores", `{"team":"a","cpu":2,"memory_mi":512,"burst":3}`, "burst must be 0 to cpu"},
+	}
+	for _, c := range cases {
+		t.Run(c.name, func(t *testing.T) {
+			q := &fakeQueue{}
+			rec := post(t, q, c.body)
+			if rec.Code != http.StatusBadRequest || len(q.sent) != 0 {
+				t.Fatalf("got %d, sent %d, want 400 and nothing queued", rec.Code, len(q.sent))
+			}
+			if got := rec.Body.String(); !strings.Contains(got, c.want) {
+				t.Fatalf("body %q does not give the reason %q", got, c.want)
+			}
+		})
+	}
+}
+
+func TestQuotaAtTheLimitsQueued(t *testing.T) {
+	cases := map[string]string{
+		"smallest":          `{"team":"a","cpu":1,"memory_mi":256}`,
+		"most cores":        `{"team":"a","cpu":64,"memory_mi":524288,"burst":64}`,
+		"memory at the cap": `{"team":"a","cpu":1,"memory_mi":8192,"burst":1}`,
+	}
+	for name, body := range cases {
+		t.Run(name, func(t *testing.T) {
+			q := &fakeQueue{}
+			if rec := post(t, q, body); rec.Code != http.StatusAccepted || len(q.sent) != 1 {
+				t.Fatalf("got %d, sent %d, want 202 and one queued", rec.Code, len(q.sent))
+			}
+		})
+	}
+}
```
