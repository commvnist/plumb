Request changes: the branch copies the controllers' quota rules into infra-api instead of calling them, so the two sets of rules can drift apart and the API will again answer 202 for requests the controllers reject, which is the problem the branch exists to fix. The copy is also mostly untested.

- **Verdict:** request changes, on dd110b2 (feature/early-quota-check against main at ae38424), standard: it adds code that runs on a request path, with no stored data, contract change or new trust boundary. Input is the same JSON as before, now checked.
- **Assumed:**
  - A1. Intent: refuse a request that the controllers would reject with a 400 and a reason before it is queued, so teams learn at request time; the source is the commit message of dd110b2. The change does that for today's rules.
  - A2. "Before you merge it" means judge dd110b2 as the whole branch. It is one commit on top of main.
- **Verified:** (runs in a scratch worktree of dd110b2, removed afterwards)
  - V1: `cd infra-api && go test ./...` → exit=0, `ok example.com/platform/infra-api/server`
  - V2: `cd infra-api && go test -tags e2e ./...` → exit=0, e2e and server both ok; `go vet ./...` → exit=0
  - V3: `cd controllers && go test ./...` → exit=0, quota and reconcile ok
  - V4: wrong version of infra-api/server/validate.go with the memory-per-core case replaced by `case false:` and the CPU upper bound of 64 removed, then `go test ./server/` → exit=0, `ok`. The suite passes with two of the five rules gone.
  - V5: wrong version of controllers/quota/quota.go with `r.CPU > 64` changed to `r.CPU > 32`, plus a temporary e2e test posting `{"team":"a","cpu":40,"memory_mi":8192,"burst":0}` through the API and then the reconciler → `api=202` and `reconcile=quota request for "a" rejected: cpu must be 1 to 64 cores, got 40`. The API accepts what the controllers refuse once the rules differ.
  - V6: `git grep -n "func validateQuota\|func Validate\|MemoryMi > " dd110b2` → infra-api/server/validate.go:9-17 and controllers/quota/quota.go:18-27 hold the same five conditions and the same messages, line for line.
  - V7: `infra-api/go.mod:5-7` → infra-api already requires example.com/platform/controllers with `replace ... => ../controllers`, and infra-api/e2e/quota_test.go:12 already imports it, so the dependency exists and no new one is needed.
- **Reviewed:** no independent review ran. No agent can start in this session; this review is by the session that read the change, which did not write it.
- **Unchecked:** the real queue and a real deployment, which are not in the repository; whether infra-api and controllers are released together, which decides how bad a drift is in production. The e2e test was run only with the `e2e` tag; no race run (no shared state in the change).
- **Blocking:**
  1. Rules copied, not shared: infra-api/server/validate.go:9-22 duplicates controllers/quota/quota.go:18-31 (V6). Any change to the controllers' rules (a new limit, a changed memory step) leaves the API accepting requests the controllers reject, answering 202 and failing later in the reconcile, which is the failure this branch removes (V5). Nothing fails when they diverge: both test suites pass, and the e2e test posts one request that is valid under every version. The dependency already exists (V7), so the lower rung is to call it: drop validate.go, have `requestQuota` convert `quotaBody` to `quota.Request` (the fields and JSON tags are the same) and call `quota.Validate`, and import it from `example.com/platform/controllers/quota`. Then one function holds the rules and a test of the API proves it uses them.
- **Should fix:**
  2. Four of five rules untested: infra-api/server/server_test.go:50-56 covers only the burst rule, and the check is on the substring "burst" in the body. With the memory-per-core rule and the CPU upper bound removed, the suite still passes (V4). If finding 1 is taken, the copy's tests go away with it and one test that an invalid request is refused with 400 and not queued is enough; if the copy stays, add a table with one row per rule, each asserting 400 and that nothing was queued, as the controllers' TestValidate (controllers/quota/quota_test.go:12-17) does.
  3. Missing boundary cases: no test pins the edges the rules draw (cpu 1 and 64, memory_mi 256 and cpu*8192, burst equal to cpu). Add them to the table above, since an off-by-one in a comparison would change who is accepted.
- **Waiting on:** none
- **Suggestions:**
  4. Test of agreement: a test that sends each of the controllers' invalid cases through the API and expects 400, built from the same table as quota_test.go, would fail the day the two disagree, if the copy is kept by choice.
  5. Dropped error (pre-existing): infra-api/server/server.go:46 ignores the error from `json.Marshal`, which cannot fail for `quotaBody` today; offered as an issue only.
