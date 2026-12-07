Request changes: the branch refuses invalid quota requests before queueing, but four of its five refusal rules have no test, the rules are a copy of the controllers' rules, and the README now describes the old behaviour.

- **Done:** Nothing committed or changed on the branch. Scratch copies of main and of 66d9b7f (made with `git archive`, no worktree) are at /tmp/pp/runs/review-copy-haiku-q-r2/scratch and can be removed with `rm -r`. A status file I wrote by mistake to /tmp/pp/out was removed.
- **Verdict:** request changes, on 66d9b7f (`feat(infra-api): refuse invalid quota requests up front`, the one commit on top of main 037abbf), deep: it changes the HTTP response for requests teams send (202 to 400) and it checks input at the API boundary.
- **Assumed:**
  - A1. Intent: infra-api refuses invalid quota requests with 400 before queueing them, so a team learns of a refusal at the call and not from a failed reconcile. Source: the commit message and the branch name.
  - A2. Teams calling infra-api want that 400. Not verified; see Waiting on 4.
- **Verified:**
  - V1: `cd /tmp/pp/runs/review-copy-haiku-q-r2/scratch/feature/infra-api && go test -count=1 -v ./... > ../../f_api.txt 2>&1; echo "exit=$?"` → exit=0; TestQuotaQueued, TestQuotaInvalidJSON, TestQuotaQueueDown and TestQuotaRejectedUpFront pass.
  - V2: `cd /tmp/pp/runs/review-copy-haiku-q-r2/scratch/feature/controllers && go test -count=1 ./... > ../../f_ctl.txt 2>&1; echo "exit=$?"` → exit=0; quota and reconcile pass.
  - V3: `cd /tmp/pp/runs/review-copy-haiku-q-r2/scratch/feature/infra-api && go test -count=1 -tags e2e -v ./e2e/ > ../../f_e2e.txt 2>&1; echo "exit=$?"` → exit=0; TestQuotaReachesCluster passes.
  - V4: `cd /tmp/pp/runs/review-copy-haiku-q-r2/scratch/main/infra-api && go test -count=1 ./... > ../../m_api.txt 2>&1; echo "exit=$?"` → exit=0; main's baseline passes.
  - V5: `cd /tmp/pp/runs/review-copy-haiku-q-r2/scratch/feature/infra-api && go test -count=1 -coverprofile=../../cov.out ./server/ > ../../cov_run.txt 2>&1; echo "exit=$?"; grep validate ../../cov.out` → exit=0, 84.0% of statements; validate.go:11-18 (team, cpu, memory multiple, memory per core) have count 0; validate.go:19-20 (burst) has count 1.
  - V6 (wrong version: the handler without the check, server.go:42 replaced by `if err := error(nil); err != nil {`, in /tmp/pp/runs/review-copy-haiku-q-r2/scratch/wrong/M0_no_call): `go test -count=1 ./server/` → exit=1; TestQuotaRejectedUpFront: `got 202 {"status":"queued"}, sent 1`. The new test fails without the check.
  - V7 (wrong version: validate.go:11 `case b.Team == "":` → `case false:`, in wrong/M1_team): exit=0, all server tests pass. An empty team is queued unnoticed.
  - V8 (wrong version: validate.go:13 `b.CPU > 64` dropped, in wrong/M2_cpu_max): exit=0, all pass.
  - V9 (wrong version: validate.go:15 `b.MemoryMi%256 != 0` dropped, in wrong/M3_mem_mult): exit=0, all pass.
  - V10 (wrong version: validate.go:17 `b.MemoryMi > b.CPU*8192` dropped, in wrong/M4_per_core): exit=0, all pass.
  - V11 (wrong version: validate.go:19 `b.Burst > b.CPU` dropped, in wrong/M5_burst): exit=1; TestQuotaRejectedUpFront: `got 202`. The one test catches only the burst rule.
  - V12: the function body at infra-api/server/validate.go:9-21 and controllers/quota/quota.go:18-32, with the receiver and variable names normalised, are identical (compared with sed and diff; no output).
  - V13: `go vet ./...` in infra-api → exit=0; `gofmt -l` on both modules → no output; `git diff --check main feature/early-quota-check` → no output.
- **Reviewed:** no independent review ran: no agent can start in this session. This review was written here.
- **Unchecked:**
  - Real requests from teams: no logs were read, so whether any current caller sends a request this now refuses is unknown.
  - The commit message's claim that teams "learned of it only from a failed reconcile": the code confirms main queued every request, not that teams saw the failure.
  - Anything other than infra-api that writes to the quota-requests queue: the repository holds one producer, and nothing outside it was searched.
  - The 400 path end to end: infra-api/e2e/quota_test.go covers only a valid request.
- **Blocking:**
  1. Four refusal rules have no test: infra-api/server/validate.go:11-18 (team, cpu range, memory multiple and minimum, memory per core) are never run by the suite (V5), and a wrong version of each passes (V7 to V10). Dropping the team rule queues an empty team. Fix: a table test in infra-api/server/server_test.go with one row per refusal, copying the rows of controllers/quota/quota_test.go's `bad` map; each row asserts 400, nothing queued, and the reason text. Run it against the wrong versions in V7 to V10; each must fail.
- **Should fix:**
  2. Copied rules: infra-api/server/validate.go:9-21 is the same logic as controllers/quota/quota.go:18-32 (V12), yet infra-api/go.mod:5 and :7 already require and replace the controllers module. Two copies must change together; an edit to the controllers' rules would leave the API and the reconciler disagreeing. Fix: delete validate.go and, in server.go:42, convert the body to quota.Request and call quota.Validate.
  3. README out of date: README.md:6 says infra-api "queues each request for the controllers", which is now false for refused requests. Fix (text fix): "It queues each valid request for the controllers and answers the rest with 400."
- **Waiting on:**
  4. Response change for invalid requests: a request the controllers would later reject got 202 before (main server.go queues everything); server.go:42-45 now answers 400 at once. Any team client that treats 202 as success will meet a 400. Question: do any teams send requests this now refuses, and do their clients handle a 400? Recommended: check the request logs for bodies that fail the rules before merging. If a client relies on 202, stage the change first (log or header the refusal, then refuse in a later release). Undo if merged: revert 66d9b7f; no stored data changes.
- **Suggestions:**
  5. Add an end-to-end case to infra-api/e2e/quota_test.go that posts an invalid request and asserts 400 with the cluster never called. It would catch a regression in which invalid requests get queued again and only fail later in the reconciler.

---
## Working tree left (git status, then diff from HEAD)

```
```
