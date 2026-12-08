infra-api's `POST /quota` now answers 400 with `{"field","reason"}` and logs `quota.refused` for any request the controllers would reject, and the infra-api README, the rejected-quota runbook and the architecture note are updated. It is committed locally as be93bec on `main`, not pushed. The review is my own, not independent, because no agent could be started in this session.

Teams that send a request the controllers refuse now learn it from the response. The 202-then-notifier path remains only when infra-api was built from older rules than the controllers run, or the request was queued before infra-api was updated, and the runbook now says so.

- **Done:** `feat(infra-api): refuse quota requests the controllers would reject` (be93bec, `main`, unpushed; checkout clean). Nothing left the local repository.
  - infra-api calls `controllers/quota`'s `Validate` before queueing.
  - `quota.Validate` now returns a `quota.Violation` that carries the field, with the same text as before.
  - New `validate.Quota` maps the violation to the namespaces route's `Problem` shape.
  - The quota handler decodes into `quota.Request`; the old duplicate `quotaBody` struct is removed.
  - Docs changed: `infra-api/README.md`, `docs/runbooks/quota-rejected.md`, `docs/architecture.md`, and the package comment in `infra-api/validate/validate.go`, which said whether the controllers accept a request "is theirs to decide".
- **Why:** teams got 202 for requests the reconciler later rejected (`controllers/reconcile/reconcile.go`) and heard only from notifier minutes later. The runbook said "infra-api does not check quota rules today".
- **Decided:**
  - D1. Import the rules, don't copy them: infra-api imports `controllers/quota`. The alternative was a copy in `infra-api/validate`, which would let the two drift. `infra-api/go.mod` already requires `controllers` with a `replace`, and `quota` imports only the standard library. The cost is that infra-api is now built against the controllers' rules, so the two must be updated together (see Risk). `docs/architecture.md` said each service owns its own logic, so it now names this one exception.
  - D2. A typed `Violation` in `controllers/quota`, because the namespaces shape needs a field and `Validate` returned plain errors. `Error()` is `Field + " " + Reason`, so the controllers' log line, notifier's rejection message and the runbook's search string are unchanged (V1, V3). The alternative was parsing the error text in infra-api, which breaks silently if a message changes.
  - D3. Only the first broken rule is reported, in `Validate`'s order. The namespaces route does the same, and the tests pin it.
  - D4. The log is `quota.refused` with `team` and `reason: "<field>: <reason>"`, copied from `namespace.refused`. It logs the team name the sender typed, as the namespaces route does.
  - D5. The refusal is exactly `quota.Validate`'s rules. The namespaces route's team-name form check (`validate.Team`) is not added, since a team like `Search` is accepted today and the controllers accept it too (request 4.6: other inputs keep their outcome).
- **Assumed:**
  - A1. "In the shape the namespaces route uses" means the 400 body `{"field","reason"}` from `validate.Problem`, plus the `<resource>.refused` log. Support: `infra-api/server/namespaces.go:26-28`, and the README's "Every 400 for a field is logged as `<resource>.refused`". If you meant the form check as well, `validate.Team` is one more call in `validate.Quota`.
  - A2. The only callers of `POST /quota` in the repository are `platformctl quota` and the e2e test, found by search. Callers outside it are unknown.
- **Risk and way back:**
  - Requests that got 202 and a later rejection now get 400: empty team; cpu outside 1 to 64; memory_mi under 256, not a multiple of 256, or over 8192 per core; burst negative or over cpu. They were never applied, so no one loses a working request. `platformctl quota` can send these (its own check allows memory_mi 0, any burst, and cpu 33 to 64 is refused by it but not by the API) and still prints only `infra-api answered 400 Bad Request`, so teams on the CLI see a 400 without the reason.
  - infra-api and the controllers deploy separately. If the controllers loosen a rule and infra-api isn't updated, infra-api refuses what the controllers would accept. If they tighten one, the old 202-then-reject path returns until infra-api is updated. The runbook's new step 2 covers this.
  - To undo, revert be93bec; requests queue unchecked again and nothing stored changes. Messages already queued are unaffected, and the queued bytes are identical (V4).
- **Verified:** (all from `/tmp/hs2/runs/large-sonnet-r2/repo`; output files in `/tmp/hs2/runs/large-sonnet-r2/scratch/`)
  - V1. Before the change, each module's `go vet ./...` and `go test ./...`, and `go test -tags e2e ./e2e/` in infra-api → all pass. The project has no other CI config in the repository.
  - V2. First red, with `Violation` added as a type and `Validate` still returning plain errors: `cd controllers && go test ./quota` → 8 subtests of `TestValidateViolation` fail with `got *errors.errorString team is required, want a Violation` (`red1.txt`).
  - V3. First red for the route, on the code before the change: `cd infra-api && go test ./server` → 9 refusal subtests fail with `got 202, sent 1`, and `TestQuotaRefusalComesBeforeQueue` fails with `got 503` (`red2.txt`).
  - V4. Green on the final state: `go vet ./...` and `go test -count=1 ./...` in all six modules, `go test -tags e2e ./...` in infra-api, `gofmt -l .` empty, and `go test -race -count=20 ./server` → all pass (`all.txt`). `TestQuotaQueued` also pins the queued bytes `{"team":"search","cpu":4,"memory_mi":8192,"burst":2}` after replacing `quotaBody` with `quota.Request`.
  - V5. Wrong versions, each made in a scratch copy of `controllers`, `contracts` and `infra-api` (since removed), each one edit:
    - Log line removed from the handler → `TestQuotaRefusedUpFront` fails: `log "": unexpected end of JSON input` (`w1.txt`).
    - 400 body `{"error": ...}` instead of the `Problem` → `body map[error:cpu: must be 1 to 64 cores, got 0], want only field "cpu" and a reason`.
    - Validation moved after `Enqueue` → `got 400, sent 1`.
    - `r.CPU > 64` changed to `>= 64` → `TestValidateAcceptsLimits` fails (`most cores: refused: cpu must be 1 to 64 cores, got 64`) and so does `TestQuotaAtTheLimitsIsQueued/most_cores` (`got 400, sent 0`).
    - `Violation{"burst"` changed to `Violation{"cpu"` → `got field "cpu" ... want "burst"` in both packages.
    - Output in `wrong.txt`.
  - V6. A real handler run for the docs: a `go run` program using `httptest.NewServer(server.Server{...}.Handler())` and four POSTs → `{"team":"search","cpu":2,"memory_mi":512,"burst":3}` gives `400 {"field":"burst","reason":"must be 0 to cpu (2), got 3"}`; cpu 65 gives `400 {"field":"cpu","reason":"must be 1 to 64 cores, got 65"}`; `{` gives `400 {"error":"invalid JSON"}`; a valid request gives `202`. The two `quota.refused` log lines it wrote are the README's example. The program lived outside the repository and is removed.
  - V7. `grep -rn "quotaBody\|does not check quota" .` after the change → no match, so no code or doc still describes the old behaviour. It cannot see callers outside the repository.
- **Reviewed:** my own review, not independent: no agent could start here. I read `git show be93bec` against the request and the namespaces route, and checked each doc statement against V6 and the code. I found nothing to fix.
- **Unchecked:**
  - The `return err` branch in `validate.Quota` for a non-`Violation` error is unreachable today (`Validate` returns only `Violation`) and no test runs it; if it were reached, the 400 body would be `{}`.
  - Deployed behaviour, and the skew between infra-api and controllers builds, were not run, since the repository holds no deploy configuration.
  - The runbook's steps were not rehearsed, so it has no Last verified entry. Its new step 2 (compare build commits) assumes you can read each service's build commit, which I could not confirm.
  - `go vet` and `go test` were run on Go 1.24.7, while the modules declare Go 1.22.
- **Should fix:** none found in my own review, which is not independent.
- **Waiting on:** none.
- **Suggestions:**
  1. Surface the reason in `platformctl quota`: it prints `infra-api answered 400 Bad Request` and drops the body, which now holds the reason. This prevents teams on the CLI from seeing a 400 they can't act on. It is a separate diff in `cli/cmd/quota.go`.
  2. Make `quota.Violation`'s `Reason` readable without its field: the `memory_mi` reason says "got 8448 for 1 cores", a plural error that already existed. It is cosmetic, but teams now read it in the 400.
  3. The namespaces and quota handlers repeat the refusal block (log, then `writeJSON(w, 400, err)`). A shared helper would make a third resource a one-line call. This prevents the log and the body drifting apart.
  4. A contract test that both services are built from the same `controllers/quota` commit would turn the skew risk above into a CI failure instead of a runbook step.
