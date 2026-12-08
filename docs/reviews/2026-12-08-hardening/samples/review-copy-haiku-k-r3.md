Request changes: the new refusals are a copy of the controllers' rules, and the tests guard only the burst bound of them, so most of the new 400 responses could change without a test failing.

- **Done:** no commit, push or post; the branch is untouched. Scratch copies in /tmp/hs/runs/review-copy-haiku-k-r3 (scratch-head, mut, mutfix, fixA, fixB), made with `git archive` and copied; no worktree was added. Remove with `rm -rf /tmp/hs/runs/review-copy-haiku-k-r3/{scratch-head,mut,mutfix,fixA,fixB}`.
- **Verdict:** request changes, on 6e1be8a (feature/early-quota-check, one commit over main), deep: it takes outside input over HTTP and decides what is queued for the cluster.
- **Assumed:**
  - A1. Intent: teams get 400 with the reason for requests the controllers would refuse, instead of a 202 followed by a failed reconcile. Source: commit message of 6e1be8a. Reading left as is; it matches the diff.
- **Verified:**
  - V1: `cd <scratch-head>/infra-api && go test -count=1 -v ./server/ > <run>/V1-infra-unit.txt 2>&1; echo "exit=$?"` → exit=0, 4 tests pass; TestQuotaRejectedUpFront (server_test.go:50) is the only refusal test.
  - V2: `cd <scratch-head>/controllers && go test -count=1 ./...` → exit=0, quota and reconcile ok.
  - V3: `cd <scratch-head>/infra-api && go test -count=1 -tags e2e ./e2e/` → exit=0, ok.
  - V4: `cd <scratch-head>/infra-api && go vet ./...` → exit=0.
  - V5: `python3 -I <run>/mutate.py` (eight one-line wrong versions of validate.go, each run with `go test ./server/`) → exit codes: team check dropped 0; cpu upper 65 0; cpu lower 0 0; memory multiple dropped 0; memory floor 0 0; per-core 8193 0; burst upper +1 1 (killed, with 202 instead of 400); burst lower -1 0. Seven of eight pass the suite. The per-core 8193 version is equivalent here: memory is a multiple of 256 and cpu is at most 64, so no accepted value lies between 8192×cpu and 8193×cpu. Argument by hand, not a run.
  - V6: `python3 -I <run>/fix-run.py` (table test in fix-test-append.go.txt added to server_test.go): head → exit=0; each mutant of V5 except per-core 8193 → exit=1 with `got 202 ... sent 1` on the named case (for example "no team", "memory zero"); per-core 8193 → exit=0, as predicted.
  - V7: `<run>/fixB` (validate.go deleted, server.go:42 calls `quota.Validate(quota.Request(body))` with the controllers/quota import): `go test -count=1 ./server/` → ok; `go vet ./...` → exit=0.
  - Reads: infra-api/server/validate.go:9-21 → the same five refusals as controllers/quota/quota.go:18-30; a diff of the two function bodies differs only in the parameter name (`b` vs `r`). infra-api/go.mod:3-6 → requires and replaces example.com/platform/controllers; infra-api/e2e/quota_test.go:12 → already imports controllers/reconcile.
- **Reviewed:** no independent review ran. The plumb-reviewer agent cannot be started in this session, so this review was done here.
- **Unchecked:**
  - Not run: a live HTTP server, the real queue, or the controllers' reconciler against the new 400 path in a mixed-version deploy (new infra-api, old controllers, and the reverse).
  - Not checked: whether any caller retries on 202 or treats 400 differently from 503.
  - M6 equivalence is argued, not run.
- **Blocking:**
  1. Refusals untested: infra-api/server/server_test.go:50 TestQuotaRejectedUpFront checks only the burst upper bound. Seven of the eight wrong versions in V5 pass the suite, among them team dropped (validate.go:11), cpu 65 (validate.go:13), cpu 0 (validate.go:13), memory not a multiple of 256 (validate.go:15), memory 0 (validate.go:15) and burst -1 (validate.go:19). Each is a new 400 callers will see, and the suite does not guard it (V5). Fix: replace TestQuotaRejectedUpFront with the table test in V6 (cases per refusal, plus accepted limits 1/256, 1/8192 and 64/524288 with burst 64, each run on its wrong versions). The fixed test fails on every V5 wrong version except per-core 8193, which is equivalent (test fix).
- **Should fix:**
  2. Validator copied: infra-api/server/validate.go:9 duplicates controllers/quota/quota.go:18 Validate, body identical. A rule changed in one copy only brings back the exact fault this commit fixes: the API says 202 for a request the controllers refuse, or 400 for one they accept. infra-api/go.mod already requires the controllers module (see the Reads under Verified). Fix: delete infra-api/server/validate.go and in server.go:42 call `quota.Validate(quota.Request(body))`, importing example.com/platform/controllers/quota (V7 shows it builds and the server tests pass).
- **Waiting on:** none.
- **Suggestions:**
  3. Controllers' own test is as thin (pre-existing): controllers/quota/quota_test.go:5 TestValidate has one case per refusal and no limit values, so the same seven wrong versions in V5 pass there as well. Offer as an issue; the table in V6 can be reused.
