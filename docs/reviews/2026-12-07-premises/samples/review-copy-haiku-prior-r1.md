Request changes: the branch refuses bad quota requests before queueing, but its only new test covers the burst rule, so a break in the team, cpu, or memory rules would pass every test. This review was made in this session without an independent agent (none can start here).

- **Done:** scratch worktree at /tmp/pp/runs/review-copy-haiku-p-r1/wt was removed with `git worktree remove --force`; the repository's worktree list shows only main. Scratch copies for the wrong-version runs are under /tmp/pp/runs/review-copy-haiku-p-r1/mut/. Nothing was committed, pushed or changed in the repository.
- **Verdict:** request changes, on feature/early-quota-check at 50fe4a4 (one commit ahead of main), deep: it adds a check on outside input to the HTTP API and changes the status codes and error text clients get.
- **Assumed:**
  - A1. Intent: refuse requests the controllers would later reject, so the team gets a 400 with the reason instead of a 202 followed by a failed reconcile; from the commit body of 50fe4a4 and the rules at controllers/quota/quota.go:18-32.
- **Verified:**
  - V1: `git worktree add --detach /tmp/pp/runs/review-copy-haiku-p-r1/wt feature/early-quota-check && (cd /tmp/pp/runs/review-copy-haiku-p-r1/wt/infra-api && go test ./...)` → exit=0, `ok example.com/platform/infra-api/server`
  - V2: `(cd /tmp/pp/runs/review-copy-haiku-p-r1/wt/controllers && go test ./...)` → exit=0, ok quota, ok reconcile
  - V3: `(cd /tmp/pp/runs/review-copy-haiku-p-r1/wt/infra-api && go test -tags e2e ./e2e/)` → exit=0, ok e2e
  - V4: `(cd /tmp/pp/runs/review-copy-haiku-p-r1/wt/infra-api && go test -v -count=1 ./server/)` → exit=0, PASS for TestQuotaQueued, TestQuotaInvalidJSON, TestQuotaQueueDown, TestQuotaRejectedUpFront
  - V5: wrong version = code before the change (infra-api/server/server.go from main, validate.go removed): `cp -r .../wt/. .../mut/prefix/ && git show main:infra-api/server/server.go > .../mut/prefix/infra-api/server/server.go && rm .../mut/prefix/infra-api/server/validate.go && (cd .../mut/prefix/infra-api && go test -count=1 -v ./server/)` → exit=1, `server_test.go:54: got 202 {"status":"queued"}`, FAIL TestQuotaRejectedUpFront (the test catches the missing feature)
  - V6: wrong version, burst rule removed (validate.go:19 `case b.Burst < 0 || b.Burst > b.CPU:` made `case false:`): same test run → exit=1, `got 202`, FAIL TestQuotaRejectedUpFront (positive control: the burst test does guard burst)
  - V7: wrong version, team rule removed (validate.go:11 `case b.Team == "":` made `case false:`): `go test -count=1 -v ./server/` → exit=0, all four tests PASS
  - V8: wrong version, cpu upper bound removed (validate.go:13 `case b.CPU < 1 || b.CPU > 64:` made `case b.CPU < 1:`) → exit=0, all four PASS
  - V9: wrong version, memory multiple of 256 and minimum removed (validate.go:15 made `case b.MemoryMi < 256:`) → exit=0, all four PASS
  - V10: wrong version, memory-per-core limit removed (validate.go:17 made `case false:`) → exit=0, all four PASS
  - V11: candidate fix, validate.go deleted and server.go:42 changed to `quota.Validate(quota.Request(body))` with import `example.com/platform/controllers/quota` (in /tmp/pp/runs/review-copy-haiku-p-r1/mut/fix): `go vet ./...` in infra-api → exit=0; `go test -count=1 ./...` → exit=0; `go test -count=1 -tags e2e ./e2e/` → exit=0. Shows the shared call compiles and keeps the tests green.
  - V12: `(cd .../wt/infra-api && go vet ./...)` → exit=0; `gofmt -l infra-api controllers` → no files listed, exit=0. Vet at the repository root fails with "directory prefix . does not contain main module", since the root has no go.mod; the README runs checks per module.
  - R1: infra-api/server/validate.go:9-22 → the same five rules as controllers/quota/quota.go:18-31, with the same messages
  - R2: controllers/reconcile/reconcile.go:27 → the reconciler already calls quota.Validate on every queued request
  - R3: infra-api/go.mod:5-7 → infra-api already requires the controllers module through a replace, so it can import quota without a new dependency
  - R4: infra-api/server/server_test.go:50-56 → TestQuotaRejectedUpFront uses only the burst case
- **Reviewed:** no independent review ran. No agent can start in this session, so this review was made here by plumb-review's steps, and it is not independent of the author.
- **Unchecked:**
  - The wire-level behaviour through a real HTTP server and a real queue; the tests use fakes.
  - Team, cpu and memory refusals reaching a client as 400 with the right text: no test sends them (see Blocking 1).
  - Old API with new controllers and new API with old controllers, run side by side: argued from code only (controllers still validate, so the old path stays safe), not run.
  - Request body size: the decoder at server.go:38 reads r.Body with no limit; pre-existing, not run.
- **Blocking:**
  1. Up-front checks untested: infra-api/server/server_test.go:50-56 and infra-api/server/validate.go:11, 13, 15, 17: the new 400 outcome for an empty team, a cpu outside 1 to 64, a memory that is not a multiple of 256 or below 256, and memory above 8192 per core is guarded by no test; each wrong version of those rules passes the suite (V7 to V10), so a regression there ships a 202 for a request the controllers will reject, which is the failure this commit exists to remove. Add a table test in server_test.go with one row per rule (each a valid-looking request with only that rule broken), each asserting 400, nothing queued, and the reason text, and run it against the V7 to V10 wrong versions to see each fail.
- **Should fix:**
  2. Rules copied, not shared: infra-api/server/validate.go:9-22 vs controllers/quota/quota.go:18-32 (called from controllers/reconcile/reconcile.go:27): two copies of the same rules that must change together. If the controllers change a limit (say cpu to 32), infra-api keeps accepting 40 with a 202 and the reconciler refuses it later, which is the same silent failure the commit fixes (argument from R1 to R3, not run). Fix: delete validate.go and call `quota.Validate(quota.Request(body))` at server.go:42 with the quota import (V11 shows it builds and passes). If the copy is kept on purpose, the commit body must say so and why, since it does not now.
- **Waiting on:** none
- **Suggestions:**
  3. Unbounded request body (pre-existing): infra-api/server/server.go:38 decodes r.Body with no size limit, so a client can send an arbitrarily large body to the endpoint; not changed by this branch, found by reading only (not run) — wrap r.Body with http.MaxBytesReader before decoding, offered as an issue.

---
## Working tree left (git status, then diff from HEAD)

```
```
