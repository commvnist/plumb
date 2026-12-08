infra-api now answers 400 with the reason, and queues nothing, for each quota request the controllers would reject, and the change is uncommitted in the working tree. The review was my own, not independent, because no agent could start in this session.

infra-api already depends on the controllers module, so the handler calls the controllers' own `quota.Validate` instead of copying its rules. The 400 body is `{"error": "<reason>"}`, for example `cpu must be 1 to 64 cores, got 65`. The same function is what the reconciler runs, so the two cannot disagree. The handler also uses `quota.Request` in place of its own identical `quotaBody` struct, which is now removed. The queued JSON is unchanged.

- **Done:** (uncommitted) `infra-api/server/server.go` validates before enqueueing. `infra-api/server/server_test.go` gains `TestQuotaRefusedUpFront`, which has 8 cases, one per rule. Each case checks for a 400, that nothing was queued, and that the body gives the reason. It also gains `TestQuotaAtLimitsQueued`, which checks that the smallest and largest valid requests are still accepted with a 202.
- **Why:** Before the change, infra-api accepted any JSON that parsed and returned 202. A request such as `cpu: 65` was queued, and the reconciler then refused it, so the team learned of it only from a failed reconcile.
- **Decided:**
  - D1. Reuse `quota.Validate` rather than copy it: the copy would have to be kept in step with the controllers' rules by hand. The cost is that infra-api's rules change only when it is rebuilt against the controllers module. Both modules sit in one repository, joined by `replace ../controllers`.
  - D2. Return the validator's message as the 400 body: the request asks for a 400 that says why, and the message names only the field and the caller's own value.
  - D3. Leave the `quotaTopic` constant as it is. It duplicates `topics.QuotaRequests`, but swapping it is a separate purpose.
- **Risk and way back:** Requests the controllers would have rejected now get 400 instead of 202. Callers that check for 202 on bad input will see the change, which is the point of it. Requests the controllers accept still get 202. Valid-input behaviour, invalid JSON (400) and queue failure (503) are unchanged. To undo it, revert the two files; nothing is stored or migrated.
- **Verified:**
  - V1: baseline `(cd controllers && go test ./...)` and `(cd infra-api && go test ./... && go test -tags e2e ./...)` → all ok before the change.
  - V2: new tests against the old handler, `(cd infra-api && go test ./server)` → FAIL, all 8 `TestQuotaRefusedUpFront` cases with `got 202, sent 1`.
  - V3: after the change, `(cd infra-api && gofmt -l . && go vet ./... && go test -count=1 ./... && go test -count=1 -tags e2e ./...)` → no gofmt output, vet clean, server and e2e ok.
  - V4: wrong version in a scratch copy, error body replaced by a fixed string → the 8 reason assertions fail (`body "{\"error\":\"invalid quota request\"}\n" lacks reason "team is required"`, and so on).
  - V5: wrong version in a scratch copy, an extra refusal of `cpu >= 64` → `TestQuotaAtLimitsQueued` fails. It failed by a nil-pointer panic from my sloppy edit, not on its own assertion, so this run only partly shows that test guards against over-refusing.
- **Reviewed:** No independent review ran. This session could not start an agent, so the review is the author's own. The checked points were that the controllers' rules are the single source for the check, that valid input and the error paths keep their outcomes, and that the e2e test still passes.
- **Unchecked:** The rule boundaries themselves (for example cpu 64 against 65) are tested in the controllers module, not re-tested here. Callers outside this repository that may depend on a 202 for bad input are not visible from here.
- **Should fix:** none
- **Waiting on:** none
- **Suggestions:**
  1. Replace infra-api's `quotaTopic` with `topics.QuotaRequests`, so the queue name has one home. Otherwise the two constants can drift and requests go to a queue nobody reads.
  2. Add an e2e case that a rejected request returns 400 and reaches no cluster. The current e2e queue runs the reconciler synchronously, so it would also show the old path failing.
