POST /quota now answers 400 with `{"field","reason"}` and logs `quota.refused` for every request that `controllers/quota` would reject; the README, architecture doc and runbook are updated, and it is committed as one commit on `main`. The review was my own, not independent, because this session could start no agent.

- **Done:** e725b9ba1ff5 `feat(infra-api): refuse quota requests the controllers would reject` on `main`, local only, not pushed. Files: `infra-api/server/server.go`, `infra-api/validate/validate.go`, `controllers/quota/quota.go` (plus their tests), `infra-api/README.md`, `docs/architecture.md`, `docs/runbooks/quota-rejected.md`. The scratch copies are in `/tmp/hs2/runs/large-sonnet-r3/scratch*` and `msg.txt`, outside the repository.
- **Why:** `POST /quota` queued any well-formed body and answered 202. The controllers then rejected requests such as cpu 65, memory 1000 or burst over cpu, and teams learned of it only from notifier (runbook, `docs/runbooks/quota-rejected.md` as committed at 04f050f).
- **Decided:**
  - D1. Reuse the controllers' rules rather than copy them: `validate.Quota` calls `quota.Validate`. infra-api's `go.mod` already requires the controllers module (`infra-api/go.mod:5`). Copying the limits was the alternative; it would leave two places to change together.
  - D2. The 400 needs a field name, so `quota.Validate` now returns `*quota.Violation{Field, Reason}`. Its text is unchanged (V5), so the controllers' log line, the runbook search and the notifier wording read as before. The alternative was `{"field":"quota","reason":<whole text>}`, which names no field.
  - D3. `validate.Team` is not applied to quota, although namespaces use it. The controllers accept team names such as `A`, and refusing them would break callers the request didn't name.
  - D4. The controllers keep validating every queued message. Either service can deploy first, and a stale infra-api cannot queue an unchecked request.
  - D5. The unreachable branch in `validate.Quota` (a non-Violation error) refuses with field `quota` instead of queueing. No test reaches it.
  - D6. The commit has no Co-Authored-By, generated-with or session line, although the host asked for them, because the charter bars crediting a tool (rule 16). It is committed under the configured identity, Dev <dev@example.com>.
  - D7. The runbook now follows the charter's parts (When, Needs, Steps, Escalate, Last verified). It keeps its file name and covers both cases: a 400, and a rejection after 202. The 202 case now happens only when infra-api runs older rules than the controllers, or the request was queued before this change.
- **Assumed:**
  - A1. "In the shape the namespaces route already uses" means `{"field","reason"}`, via `writeJSON(w, 400, Problem)` (`infra-api/server/namespaces.go:27`). "Log the way that route does" means `logging.Event("<resource>.refused", {"team", "reason"})` with the reason as `<field>: <why>` (`namespaces.go:26`).
  - A2. Only the controllers' rules are refused up front. The CLI's own narrower pre-check (`cli/cmd/quota.go:21-31`) is unchanged.
- **Risk and way back:**
  - Quota requests the controllers reject: 202 then later `quota.rejected` becomes 400 at once with the reason, and nothing is queued. Requests the controllers accept still get 202 (V3).
  - Anything that treats 202 as the only success sees these 400s sooner. `platformctl` prints "infra-api answered 400 Bad Request" without the reason (`cli/cmd/quota.go:44-46`).
  - Way back: `git revert e725b9ba1ff5`. It discards nothing stored. No data changes, and each service can deploy in either order (D4).
- **Verified:**
  - V1: `cd infra-api && go test ./server` on the tests with the old code → 8 `TestQuotaRefusedUpFront` cases FAIL, e.g. `got 202, sent 1; want 400 and nothing queued`.
  - V2: wrong versions, each in a scratch copy of the tree outside the repository. (a) The log line deleted → the log-line check fails with `log "": unexpected end of JSON input`. (b) The `validate.Quota` call replaced by `error(nil)` → `got 202, sent 1`. (c) A plain error written instead of the Problem → `body map[], want field "team"`. (d) `r.CPU > 64` changed to `>= 64` → `TestQuotaAtLimitsQueued/64_cores` fails with `got 400, sent 0`. (e) The reason keeping the field prefix → the body check fails with `reason:team is required`.
  - V3: `cd infra-api && go test -count=1 -v ./server` on the committed tree → 11 subtests PASS: 8 refusals, each with its body and log line, and 3 queued at the limits (64 cores, 1 core with 256 MiB, 8192 MiB per core).
  - V4: on HEAD `git diff --quiet HEAD` exits 0. Then `gofmt -l`, `go vet ./...` and `go test -count=1 ./...` in infra-api, controllers, billing, notifier and cli → all pass, and so does `go test -count=1 -tags e2e ./e2e` in infra-api. Before the change the same set was green.
  - V5: I ran the old and new `quota.Validate` on 8 inputs (a scratch test; the old tree from `git archive HEAD`) → the printed error texts are identical, and `TestValidateWordingAndField` pins them.
  - V6: a scratch `go run` that posts `{"team":"search","cpu":4,"memory_mi":1000,"burst":2}` → `400 {"field":"memory_mi","reason":"must be a multiple of 256, at least 256, got 1000"}`. The log line is `{"at":…,"event":"quota.refused","reason":"memory_mi: must be a multiple of 256, at least 256, got 1000","team":"search"}`. Both are quoted in the README.
  - V7: reads. `cli/cmd/quota.go:44-46` confirms the "infra-api answered 400 Bad Request" wording. `controllers/reconcile/reconcile.go:28` confirms the `quota request for "<team>" rejected:` log text the runbook searches for. `infra-api/logging/logging.go:12` confirms log lines go to stderr.
  - V8: `grep -rn "8192\|256\|Validate\|quota.Request" --include=*.go .` found no other copy of the quota rules. The CLI's pre-check differs on purpose. The search could not see code outside this repository.
- **Reviewed:** I reviewed it myself against plumb-review's steps. It is the author's own review, not independent, because no agent could start in this session. Findings: none Blocking. The residual points are under Unchecked and Suggestions.
- **Unchecked:**
  - Whether anything outside this repository calls `POST /quota` and depends on 202 for these requests.
  - The runbook has not been rehearsed with the on-call role's access, and its Last verified section says so. Its log-search steps were read, not run, because no deployed logs exist here.
  - The `validate.Quota` fallback for a non-Violation error (D5) is untested.
  - The interleaving of the two deploys was reasoned from the unchanged checks and wording, not run.
  - No instrumentation beyond the log line was added; the project has none for infra-api.
- **Should fix:** none
- **Waiting on:** none
- **Suggestions:**
  1. CLI shows no reason: `platformctl quota` discards the 400 body and prints only the status (`cli/cmd/quota.go:44-46`), so teams using it still don't see why. Print the `reason` from the body. Otherwise the 400 reason reaches only direct callers.
  2. Contract test: add a check that `validate.Quota` and `reconcile.Reconcile` agree on a table of requests. Without it, a future rule added to the controllers by a path other than `quota.Validate` could let the two drift.
  3. Rehearse the runbook in the next on-call drill and fill in Last verified.
