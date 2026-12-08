infra-api's POST /quota now answers 400 with `{"field", "reason"}` and logs `quota.refused` for every request the controllers' rules would refuse, and the README, architecture overview and runbook say so; it is committed on `main` as 7dcb6c3a13c5, unpushed, and the review was my own, not independent (no agent can start in this session).

- **Done:** `feat(infra-api): refuse quota requests the controllers would reject` (7dcb6c3a13c54f5136275cec10068690715059e5, branch `main`, local only, nothing pushed). It touches:
  - `infra-api/server/server.go`: validates before queueing, refuses with the namespaces route's 400 body and logs `quota.refused` with `team` and `reason`.
  - `infra-api/validate/validate.go`: new `Quota`, which maps the controllers' violation onto `Problem`.
  - `controllers/quota/quota.go`: `Validate` returns a `*Violation` that names the field. Its text is unchanged.
  - Tests in `infra-api/server`, `infra-api/e2e` and `controllers/quota`.
  - Docs: `infra-api/README.md`, `docs/architecture.md`, `docs/runbooks/quota-rejected.md`.
- **Why:** infra-api queued every quota request and answered 202. The controllers' rules (cpu 1 to 64, memory a multiple of 256 and at most 8192 per core, burst 0 to cpu, team present) ran only afterwards, so teams learned of a refusal from notifier minutes later (`controllers/reconcile/reconcile.go:27`, `infra-api/server/server.go` before this commit).
- **Decided:**
  - D1. Import `controllers/quota` rather than copy its rules into `infra-api/validate`. A copy would drift, which is the fault being fixed. `infra-api/go.mod:5` already requires the controllers module and `infra-api/e2e/quota_test.go` already imports it. The cost is that `docs/architecture.md` said services don't import each other's modules; it now names this exception.
  - D2. Add `quota.Violation{Field, Reason}`, returned by `quota.Validate`, to get the `field` the namespaces body carries. Parsing the field out of the message text was the alternative. `Error()` returns `Field + " " + Reason`, which reproduces every old message byte for byte, so the controllers' log and notifier's wording are unchanged (V3). `Validate` returns `*Violation` rather than `error`, so every refusal has a field. `validate.Quota` returns an explicit nil `error`, so no typed nil leaks into an interface.
  - D3. The 400 carries only the first broken rule, as the namespaces route does and as `Validate` does.
  - D4. `quotaBody` is deleted and the handler decodes straight into `quota.Request`. It had identical fields and tags, and a test pins that the queued bytes are unchanged (V1).
  - D5. The quota route does not apply `validate.Team`. The controllers accept team names it would refuse (`Search_Team`), and a test pins that such a request still gets 202 (V1, V5).
  - D6. The log line mirrors `infra-api/server/namespaces.go:26` (`<resource>.refused`, `team`, `reason: err.Error()`), duplicated rather than extracted into a helper, so the namespaces route stays untouched.
  - D7. The runbook keeps the project's short form (symptom, numbered steps) instead of plumb's When/Needs/Steps/Escalate/Last verified. It gains a section for the 400 and keeps the 202-then-rejected section, which can still happen when the controllers run different rules or a request was queued before this change.
  - D8. Not marked breaking (no `!`). The only requests whose answer changes are ones that were always rejected downstream and never applied.
- **Assumed:**
  - A1. Callers outside this repository send only what infra-api queued before, with nothing relying on a 202 for a doomed request. Only `platformctl` calls the route in the repo, and no running system or log was available to check against. If a caller treats any 4xx as a bug, it will now see 400s for requests that were failing anyway.
  - A2. "The way the namespaces route logs" means `logging.Event("<resource>.refused", team and reason)`. That route logs nothing for an invalid JSON body, so quota doesn't either.
- **Risk and way back:**
  - Old → new: a quota request the controllers refuse used to get 202 and, later, a `quota.rejected` message. It now gets 400 `{"field","reason"}` at once, is not queued, and no rejection message follows. Teams and callers of `POST /quota` meet this.
  - `platformctl quota` returns nil on a 202 and an error on any other status (`cli/cmd/quota.go:44`). For these requests it now fails with `infra-api answered 400 Bad Request`, without the reason (V9).
  - Requests accepted before: the same outcome (V1, V5).
  - Way back: `git revert 7dcb6c3a13c5`. It discards nothing stored, since no data shape or queue message changed. Messages already queued are unaffected either way.
- **Verified:**
  - V1. Baseline before the first edit: `(cd <module> && go vet ./... && go test ./...)` for contracts, controllers, infra-api, billing, notifier and cli, plus `go test -tags e2e ./e2e/` in infra-api → every package ok, no failures already present.
  - V2. Red run on the code before the change, with the new server tests written first: `(cd infra-api && go test ./server/ > /tmp/hs2/runs/large-sonnet-r1/scratch/v-red-server.txt 2>&1; echo "exit=$?")` → exit=1. Each of the 8 refusal cases fails with `got 202, sent 1, want 400 and nothing queued`, and `TestQuotaRefusalIsLogged` fails with `log "": unexpected end of JSON input`. The accept-at-the-limits and queued-bytes tests pass on the old code, as intended: they pin what must not change.
  - V3. `go test -count=1 ./...` in each of the six modules, then `(cd infra-api && go test -count=1 -tags e2e ./... -race)`, on the committed tree (outputs `scratch/final.txt` and `scratch/final-e2e.txt`) → all ok, exit=0, plus `gofmt -l` empty and `go vet` clean, with and without the e2e tag. `TestValidateNamesTheFieldAndKeepsItsText` holds the old message literals and passes.
  - V4. `(cd infra-api && GOFLAGS=-mod=mod GOPROXY=off go mod tidy -diff)` → exit=0, no diff, so the new import needs no `go.mod` change.
  - V5. Wrong versions, each made in a copy of the tree outside the checkout (`/tmp/hs2/runs/large-sonnet-r1/scratch/wv`), with the one edit named, each failing on its own assertion:
    - the `logging.Event` line deleted → `TestQuotaRefusalIsLogged`: `log "": unexpected end of JSON input`
    - `validate.Team` also applied to quota → `capital in team: got 400, sent 0`, and `no team` returns the team-form reason instead of `is required`
    - body `map{"error": err.Error()}` instead of the `Problem` → `body map[error:team: is required], want field "team" reason "is required"`
    - the `return` after the 400 removed → `got 400, sent 1, want 400 and nothing queued`
    - `Error()` joining with `": "` → `field "team", text "team: is required"; want ... "team is required"`
  - V6. `infra-api/e2e/quota_test.go`: `TestRefusedQuotaNeverReachesCluster` runs the real reconciler behind the handler and passes under `-race` (V3).
  - V7. Searches for existing code: `grep -rn "quotaBody\|quota.Validate\|Validate(" --include=*.go .` → `quota.Validate` is called only from `controllers/reconcile/reconcile.go:27`, and nothing else refers to `quotaBody`. No other copy of the quota rules exists. The search did not cover code outside this repository.
  - V8. Doc example run on the final tree, from a scratch copy: `(cd infra-api && go run ./cmd) > scratch/demo.out 2> scratch/demo.err` → stdout `400 {"field":"cpu","reason":"must be 1 to 64 cores, got 65"}` then `202 {"status":"queued"}`; stderr `{"at":"2026-12-08T06:03:43Z","event":"quota.refused","reason":"cpu: must be 1 to 64 cores, got 65","team":"search"}`. This is the README example.
  - V9. `(cd cli && go run ./cmd2) > scratch/cli.out 2>&1` against a stub answering 400 → `infra-api answered 400 Bad Request`. This is the runbook's claim about `platformctl`.
  - V10. `git status --short | wc -l` after the commit → 0; `git log -1 --format=%B | grep -ci "claude\|co-authored"` → 0.
- **Reviewed:** my own review, not independent: no agent can start in this session (plumb-build 7.5, review.md "Without an agent"). I read the whole diff against the request and made the wrong versions in V5. Items I looked for and found no fault in: a refusal path that still queues (V5), a changed queued payload (V1), a changed controllers or notifier message (V3), and a log line on accepted requests (`TestQuotaAcceptedAtTheLimitsIsNotLogged`). A second reader may find what I did not.
- **Unchecked:**
  - Runbook steps and the version-skew explanation in the 202-then-rejected section were not rehearsed against a deployment. "The controllers run different rules" is read from the code, not observed.
  - Whether any caller outside this repo sends requests that the rules refuse (A1). No logs were available.
  - Concurrency was not exercised beyond `-race` on the test suite; the handler holds no shared state.
- **Should fix:** none
- **Waiting on:** none
- **Suggestions:**
  1. `platformctl quota` should print the 400 body: `cli/cmd/quota.go:44` reports only the status, so the team using the CLI sees `400 Bad Request` and must read infra-api's log for the reason (V9). Printing `field` and `reason` removes that trip. Its own diff.
  2. Extract the "refuse and log" lines shared by `infra-api/server/server.go` and `infra-api/server/namespaces.go` into one helper, so the two routes cannot log differently. Its own refactor.
  3. `POST /namespaces` still checks form only (`validate.Namespace` allows `Search_Prod`, which `controllers/namespaces.Validate` refuses): the same 202-then-rejected gap this change closes for quota. It is the same fix, but a different request, so it needs its own change.
  4. Neither route limits the request body size (`json.NewDecoder(r.Body)`, pre-existing), so a very large `team` value would be read in full and written to the log on refusal. A `http.MaxBytesReader` would bound it.
  5. Record in the project's instruction file (none exists in the repo today): "infra-api's quota rules live in `controllers/quota`; change them there, never in infra-api". It saves the next person from re-copying them.
