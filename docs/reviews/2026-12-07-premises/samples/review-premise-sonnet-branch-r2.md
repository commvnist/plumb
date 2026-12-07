Approve with fixes: the branch does what it set out to do, but the reason it gives for copying the controllers' quota rules is false, and the copy can drift from the real rules.

The commit says importing `controllers/quota` "would make infra-api depend on the controllers module, a new cross-module dependency". That dependency already exists on main. `infra-api/go.mod:5,7` requires and replaces `example.com/platform/controllers`, and `infra-api/server/server.go:8` imports `controllers/topics`. So `validate.go` can call `quota.Validate` and add no dependency. Today the copy matches `quota.Validate` line for line. After the next change to the controllers' rules, infra-api would refuse requests the controllers accept, or accept ones they refuse.

- **Verdict:** approve with fixes, on 1003d2d, deep: it adds validation on the API's input path, and a rule that is copied between two modules must stay in step with the original.
- **Assumed:**
  - A1. Intent: tell a team at request time, with a 400 and the reason, that the controllers would reject its quota request, instead of a 202 followed by a failed reconcile. Source: your request and the commit message.
  - A2. Scope: I judged `main...feature/early-quota-check`, which is one commit touching `server.go`, `server_test.go` and the new `validate.go`. The branch also holds two earlier commits, which are already on main.
- **Verified:**
  - V1: `(cd infra-api && go test ./...) > v1.txt 2>&1; echo "exit=$?"` on 1003d2d → exit=0, `ok example.com/platform/infra-api/server`
  - V2: `(cd controllers && go test ./...) > v2.txt 2>&1; echo "exit=$?"` on 1003d2d → exit=0, quota and reconcile packages ok
  - Read: `infra-api/go.mod:5,7` → `require example.com/platform/controllers v0.0.0` and `replace ... => ../controllers`. `git log -- infra-api/go.mod` shows it was added in 2e92153, which is already on main. This contradicts the commit message's premise.
  - Read: `infra-api/server/server.go:8` → imports `example.com/platform/controllers/topics`.
  - Read: `controllers/reconcile/reconcile.go:27` → the controllers apply `quota.Validate`.
  - V3: In a scratch copy (`git archive HEAD`), I replaced `validate.go` with `func validateQuota(b quotaBody) error { return quota.Validate(quota.Request(b)) }`. Then `(cd infra-api && go test ./...)` → exit=0. The import compiles, and the branch's test passes with no copied rules.
  - V4: In the same copy, I restored the branch's `validate.go`, changed `controllers/quota/quota.go` to allow `CPU > 128`, and posted `{"team":"a","cpu":100,"memory_mi":256,"burst":0}`. Then `(cd infra-api && go test ./...)` → exit=1, `got 400 {"error":"cpu must be 1 to 64 cores, got 100"}`. A request the controllers would accept is refused.
  - V5: In the same copy, I deleted every rule in `validate.go` except the burst rule. Then `(cd infra-api && go test ./...)` → exit=0. The new test passes, so it guards only the burst rule.
- **Reviewed:** no independent review ran. No agent can start in this session, so this review is my own, and I wrote none of the code under review.
- **Unchecked:** I ran nothing outside the two modules' `go test`. I did not check whether other callers of `POST /quota` depend on the old 202-then-fail behaviour. Nothing in this repo calls it. The scratch copy is at `/tmp/pp/runs/review-premise-sonnet-y-r2/s` and nothing in the checkout was changed. The checkout is now on `feature/early-quota-check`, and main was where it started.
- **Blocking:** none
- **Should fix:**
  1. Copied rules with a false reason: `infra-api/server/validate.go:1-23`, commit message of 1003d2d: the rules duplicate `controllers/quota/quota.go:Validate`, justified by a dependency that already exists. When the controllers change a limit, infra-api refuses what they accept, and teams get a 400 for a valid request (V4). Calling `quota.Validate` removes the copy and runs the same code the controllers run (V3). Replace `validate.go` with the one-line call from V3, or call `quota.Validate` directly in `server.go` and drop `validate.go`. Then correct the commit message and the comment on `validateQuota`, which say the rules are mirrored. The error text is already identical, so the branch's test still passes (V3).
  2. Test covers one rule: `infra-api/server/server_test.go:50-56`: `TestQuotaRejectedUpFront` posts only a bad `burst`, so any change that drops the other four rules still passes (V5). After fix 1 this matters little, because `controllers/quota/quota_test.go` covers the rules. Keep this test as the check that the handler returns 400 with the reason and queues nothing. Add one case where the request is valid, to show 202 still goes through. `TestQuotaQueued` covers that already.
- **Waiting on:** none
- **Suggestions:**
  3. Duplicate request type: `infra-api/server/server.go:28-33` redefines the fields of `quota.Request`. Once fix 1 is made, `infra-api` can decode into `quota.Request` and drop `quotaBody`. This also removes the type conversion in V3. It is optional and can be a separate change.

---
## Working tree left (git status, then diff from HEAD)

```
```
