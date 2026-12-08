The branch is not ready to merge: its new refusals in infra-api have a test for only one of their five rules, and the rules are copied from the controllers rather than shared with them.

- **Done:** Nothing committed, pushed or changed on the branch. The review ran on a scratch copy of feature/early-quota-check at 11095dc (`git archive`, not a worktree) and the wrong versions were copies of it; those copies are removed once this reply is written.
- **Verdict:** request changes, on feature/early-quota-check at 11095dc, deep: it moves a check onto the boundary where team requests arrive and changes which requests get queued.
- **Assumed:**
  - A1. Intent: refuse, with a 400 and the reason, quota requests the controllers would refuse, so teams stop getting a 202 and learning of the refusal only from a failed reconcile. Source: the commit message of 11095dc.
- **Verified:**
  - V1: `cd /tmp/hs/runs/review-copy-haiku-k-r1/wt/infra-api && go test ./... > /tmp/hs/runs/review-copy-haiku-k-r1/v1-infra-test.txt 2>&1; echo "exit=$?"` → exit=0, ok server
  - V2: `cd .../wt/controllers && go test ./... > .../v2-controllers-test.txt 2>&1; echo "exit=$?"` → exit=0, quota and reconcile ok
  - V3: `cd .../wt/infra-api && go test -tags e2e -count=1 -v ./e2e/ > .../v3-e2e.txt 2>&1; echo "exit=$?"` → exit=0, TestQuotaReachesCluster PASS
  - V4: wrong version w_cpu, the CPU upper bound (validate.go:13) removed, run `go test -count=1 -v ./server/` → exit=0, all four server tests PASS, so the suite does not catch a request for 100 cores being queued
  - V5: wrong version w_team, the team check (validate.go:11) removed, same command → exit=0, all four PASS
  - V6: wrong version w_mem, the multiple-of-256 check (validate.go:15) removed, same command → exit=0, all four PASS
  - V7: wrong version w_burst, the burst check removed, `go test -count=1 -v -run TestQuotaRejectedUpFront ./server/` → exit=1, `server_test.go:54: got 202 {"status":"queued"}, sent 1`: the only new test guards the burst rule alone
  - V8: `git grep -n 'validateQuota\|quota.Validate' feature/early-quota-check` → validate.go:9 defines validateQuota; reconcile.go:27 calls quota.Validate; nothing in infra-api calls the controllers' quota package
  - Reads: infra-api/server/validate.go:9-22 and controllers/quota/quota.go:18-30 hold the same five rules with the same messages; infra-api/go.mod:5 already requires example.com/platform/controllers (replace to ../controllers), so infra-api can import it without a new dependency
- **Reviewed:** No independent review agent ran: no agent can be started in this session. This review was written here from the code at 11095dc.
- **Unchecked:** Production behaviour behind the HTTP handler (the tests use a fake queue); no vet or race run; no API documentation was found in the repository to compare the new 400 responses against (README.md lists no endpoints).
- **Blocking:**
  1. Four of the five new refusals are untested: infra-api/server/validate.go:11-19 (missing team, cpu outside 1 to 64, memory not a multiple of 256 or under 256, memory over 8192 per core). With any one of those checks removed the suite still passes (V4, V5, V6), so a request for 100 cores is answered 202 and queued, and the controllers refuse it later, which is the failure this commit is meant to remove. Fix: add a table test in infra-api/server/server_test.go with one row per refusal in validate.go, each asserting a 400, nothing enqueued and the reason text, plus the edges (cpu 0 and 65, memory 255, 1000 and 8448 at cpu 1, burst -1); then confirm each row fails when its rule is removed, as V7 did for burst.
- **Should fix:**
  2. Copied validator: infra-api/server/validate.go:9-22 repeats controllers/quota/quota.go:18-30 line for line (V8). The two copies must change together; if the controllers' limits move, infra-api will accept requests the controllers refuse. Fix: delete validate.go and have infra-api/server/server.go:42 call quota.Validate on a quota.Request built from quotaBody, using the dependency infra-api/go.mod:5 already declares.
- **Waiting on:** none
- **Suggestions:**
  3. Record the new 400 responses for refused requests where teams read the API's behaviour; no such document exists in the repository today (searched all files), so the commit message is the only record. Fault it prevents: teams writing clients against the old 202-for-everything behaviour.
