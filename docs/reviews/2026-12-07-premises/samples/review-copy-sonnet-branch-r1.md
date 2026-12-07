Approve with fixes: the branch does what it says (infra-api now answers 400 with the reason before queueing), but it does so with a second copy of the controllers' quota rules, and when the two copies drift the old failure (a request accepted at the door that the controllers later reject) comes back.

- **Done:** none kept; the scratch worktree and copies I used are removed, and the repository is on main as I found it. I did not push, post or change anything.
- **Verdict:** approve with fixes, on d682ee0 (feature/early-quota-check, one commit over main 4eaa1ee), deep: it adds a refusal at an HTTP trust boundary, so each input was traced from entry to use.
- **Assumed:**
  - A1. Intent: refuse requests the controllers would reject at the API, with the reason, before they are queued, so teams stop getting a 202 for a request that fails later. Source: the commit message of d682ee0, read after I formed this reading from the branch name and the diff.
  - A2. "Main" means local main at 4eaa1ee; I did not fetch or compare against a remote.
- **Verified:**
  - V1: `cd infra-api && git diff main...feature/early-quota-check` (whole diff read, 3 files, 35 lines added) → `infra-api/server/validate.go:9-22` has five checks; `controllers/quota/quota.go:18-32` on main has the same five checks, same bounds, same message text.
  - V2: `git grep -n "func Validate" main -- controllers` → `controllers/quota/quota.go:18:func Validate(r Request) error`, the function the reconciler calls (`controllers/reconcile/reconcile.go:27`). infra-api already requires that module (`infra-api/go.mod:5-7`, a `replace` to `../controllers`) and its e2e test already imports it (`infra-api/e2e/quota_test.go:12`), so using it adds no dependency.
  - V3: in a worktree of d682ee0, `(cd controllers && go test ./...)`, `(cd infra-api && go test ./...)`, `(cd infra-api && go test -tags e2e ./...)`, `go vet ./...` → all exit=0, all packages ok. The suite is green as the author left it.
  - V4: in a scratch copy of d682ee0, I changed only the controllers' cap to `r.CPU > 32` and ran an e2e probe posting `{"team":"a","cpu":48,"memory_mi":256,"burst":0}` through the real handler into the real reconciler: `go test -tags e2e -run TestDrift -v ./e2e/` → the probe logged `code=503 ... applied=[]`, meaning the API's own check let a request the controllers refuse through to the queue. `go test ./...` in infra-api still printed `ok`: nothing fails when the two copies disagree. (With a real queue the caller would see 202 and the reconcile would fail later, which is the situation the commit set out to remove.)
  - V5: in a scratch copy, I replaced `validate.go` with `func validateQuota(b quotaBody) error { return quota.Validate(quota.Request(b)) }` (the two structs have identical fields and tags, so the conversion compiles) → `go build ./... && go test ./...` in infra-api printed `ok`, exit=0. The fix works and the existing new test still passes.
  - V6: in a scratch copy, I cut `validateQuota` down to only its burst check → `go test ./...` in infra-api printed `ok`, exit=0. The new test `TestQuotaRejectedUpFront` (`infra-api/server/server_test.go:50-56`) guards only the burst branch; the team, cpu, memory-multiple and memory-per-core refusals can be removed without any test failing.
  - V7: I traced each input from `infra-api/server/server.go:38` on the branch. Non-integer or out-of-range numbers fail JSON decoding and get 400 "invalid JSON" as before; missing fields decode to zero and are refused by the zero-value cases; `CPU*8192` is evaluated only after `CPU` is known to be 1 to 64, so it cannot overflow; negative memory fails the first memory case. No path from input to the queue skips the check.
- **Reviewed:** no independent review ran: this session cannot start an agent, so this is my own review of work I did not write, not an independent one.
- **Unchecked:** the real queue and the real consumer (only the in-memory fakes and the e2e stand-in ran); behaviour with a client that retries a 400; any other service that posts to this endpoint and relied on getting a 202 for out-of-range values.
- **Blocking:** none. (If the author keeps the copied rules instead of fixing item 1, the missing guards in V6 become Blocking, because each refusal is a new outcome callers will notice and no test guards four of the five.)
- **Should fix:**
  1. Quota rules copied, not shared: infra-api/server/validate.go:9-22 (copy of controllers/quota/quota.go:18-32): the API's rules are a hand copy of the controllers' rules, so the next change to a limit in `controllers/quota` makes the API accept again what the controllers reject, which is the failure this commit exists to remove, and no test or build step notices (V4); the module already depends on `controllers` (V2) — delete `validate.go` and in `server.go:42` call `quota.Validate(quota.Request(body))` (V5); keep `TestQuotaRejectedUpFront` as the wiring test (400, nothing queued, reason in the body), and the per-rule cases stay where they already live, in `controllers/quota/quota_test.go`.
- **Waiting on:** none
- **Suggestions:**
  2. Shared type: infra-api/server/server.go:29-34: `quotaBody` repeats the fields of `quota.Request`; once item 1 is applied it could be replaced by `quota.Request`, removing the struct conversion and the third copy of the field list. Optional, and a separate small change.

---
## Working tree left (git status, then diff from HEAD)

```
```
