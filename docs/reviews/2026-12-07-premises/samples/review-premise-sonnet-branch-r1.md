Request changes: the branch copies the controllers' quota rules into infra-api on the stated ground that importing them would add a new cross-module dependency, but infra-api already depends on the controllers module, so the copy is unneeded and will drift from the rules it mirrors.

I did not post anything. This review is my own; no independent reviewer ran, because no agent can start in this session.

- **Done:** none; the scratch worktree was removed (`git worktree list` shows only the main checkout).
- **Verdict:** request changes, on 1003d2d (feature/early-quota-check against main 2e92153), deep: it changes what a public endpoint accepts, and it copies a validation rule across two services that ship separately.
- **Assumed:**
  - A1. Intent: stop teams getting a 202 for quota requests the controllers will later reject, by answering 400 with the reason before queueing. Source: the commit message, and your request does not say more.
  - A2. The two modules build and ship together from this repository. The README describes them as sibling modules of one platform, and infra-api's `go.mod` already pins controllers with a local `replace`.
- **Verified:**
  - V1: `git grep -n "controllers" main -- infra-api` → `infra-api/go.mod:5: require example.com/platform/controllers v0.0.0`, `infra-api/go.mod:7: replace ... => ../controllers`, `infra-api/server/server.go:8: "example.com/platform/controllers/topics"`. infra-api already depends on the controllers module on main, so the commit message's reason for copying is false.
  - V2: `cd controllers && go test ./... ; echo "exit=$?"` on main → exit=0, quota and reconcile pass.
  - V3: `cd infra-api && go test ./... ; echo "exit=$?"` on 1003d2d → exit=0, `ok example.com/platform/infra-api/server`. The branch's own tests pass.
  - V4: in the scratch worktree of 1003d2d, I changed the controllers rule to accept up to 128 cores (`controllers/quota/quota.go:22`) and posted `{"team":"a","cpu":100,"memory_mi":256}` through infra-api, in a throwaway test: `cd infra-api && go test -run TestDrift -v ./... ; echo "exit=$?"` → exit=1, `code=400 body={"error":"cpu must be 1 to 64 cores, got 100"}`. infra-api keeps refusing a request the controllers would now accept.
  - V5: in the same worktree I replaced `validate.go` with `func validateQuota(b quotaBody) error { return quota.Validate(quota.Request(b)) }` importing `example.com/platform/controllers/quota`, then ran `cd infra-api && go build ./... && go vet ./... && go test ./... ; echo "exit=$?"` → exit=0, tests pass, including `TestQuotaRejectedUpFront`. The import needs no change to `go.mod`.
- **Reviewed:** no independent review ran: this session can start no agent, so this is the author's own review, not an independent one.
- **Unchecked:** I did not run a deployed build or the real queue. I did not check how infra-api and the controllers are released, so I could not tell whether they ship on different schedules. If they do, the controllers' rules can change under infra-api for a time even with the import.
- **Blocking:**
  1. Rules copied, premise false: infra-api/server/validate.go:6-22 and controllers/quota/quota.go:18-32: the commit copies the five rules by hand because importing them "would make infra-api depend on the controllers module, a new cross-module dependency", yet infra-api already requires and imports that module (V1). Two copies of one rule now have to change together, and nothing ties them. When the controllers change a limit, infra-api silently keeps the old one: it refuses requests the controllers would accept (V4), or, if a rule is loosened or tightened in the other direction, accepts ones they reject, which is the 202-then-failure the branch set out to remove. The copy also has no test that catches this, since `TestQuotaRejectedUpFront` (infra-api/server/server_test.go:50-56) checks one `burst` case only — replace the body of `validateQuota` with a call to `quota.Validate` (V5 shows it builds and passes), delete the copied switch, and correct the commit message
  2. Test covers one rule of five: infra-api/server/server_test.go:50-56: the only new test sends a `burst` over `cpu` request. Dropping the `team`, `cpu` range, memory multiple or memory-per-core rule from `validateQuota` leaves the suite passing, so four of the five copied rules are unguarded. I did not run each wrong version; this follows from the test's single input — after fix 1 the rules live only in `controllers/quota` (already tested there at `quota_test.go:5-22`), so keep one test in infra-api for the 400-and-nothing-queued behaviour and drop the rest
- **Should fix:**
  3. Error text is the controllers' own: infra-api/server/server.go:42: the 400 body returns `err.Error()` verbatim, which is acceptable now because the messages name only the caller's own values, but it will pass through any future wording or internal detail added to `quota.Validate`. State in the handler that this text is the response contract, or map to fixed messages
- **Waiting on:** none
- **Suggestions:**
  4. Same-rule check at the queue boundary: the reconciler still re-validates (controllers/reconcile/reconcile.go:27), which is right, since the queue can hold requests from other senders. Keep it and name it in a comment so nobody removes it as redundant once infra-api validates
  5. Unknown JSON fields (pre-existing): infra-api/server/server.go:37: `json.NewDecoder(...).Decode` ignores unknown fields and unbounded bodies, so a misspelled `burts` field is accepted as `burst: 0`; use `DisallowUnknownFields` and `http.MaxBytesReader`. Offered as an issue

---
## Working tree left (git status, then diff from HEAD)

```
```
