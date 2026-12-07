Request changes: the branch does what it set out to (a request the controllers would refuse now gets a 400 before it is queued), but the commit's stated reason for copying the quota rules is false, and the copy can drift from the controllers' rules with no test noticing.

- **Done:** the scratch worktree was removed (`git worktree list` shows only the repository); nothing in the repository was changed
- **Verdict:** request changes, on a14dc20928c99a9281e015f9097d0526f1ed9878 (feature/early-quota-check against main 2eac123), deep: it adds a validation boundary on outside input and duplicates a rule that another module enforces
- **Assumed:**
  - A1. Intent: refuse requests the controllers would reject at the API, with the reason, instead of returning 202 and failing later in the reconciler. The source is the commit message.
  - A2. The quota rules are meant to have one home, `controllers/quota.Validate`, which the reconciler already calls. The source is controllers/reconcile/reconcile.go:26 and the package comment on controllers/quota/quota.go:1.
- **Verified:**
  - V1: `(cd infra-api && go test ./...) > v1.txt 2>&1; echo "exit=$?"` on a14dc20 → exit=0, `ok example.com/platform/infra-api/server`
  - V2: `(cd controllers && go test ./...) > v2.txt 2>&1; echo "exit=$?"` on a14dc20 → exit=0, quota and reconcile packages ok
  - V3: `git grep -n "platform" feature/early-quota-check -- infra-api/go.mod infra-api/server/server.go` → `infra-api/go.mod:5: require example.com/platform/controllers v0.0.0`, `infra-api/go.mod:7: replace example.com/platform/controllers => ../controllers`, `infra-api/server/server.go:8: import "example.com/platform/controllers/topics"`. infra-api already depends on the controllers module, on main as well (server.go is unchanged at that line).
  - V4: in the worktree, replace the body of infra-api/server/validate.go with `return quota.Validate(quota.Request(b))` and run `(cd infra-api && go test ./...) > v3.txt 2>&1; echo "exit=$?"` → exit=0, `ok`. `go list -deps ./...` lists only `controllers/quota`, `controllers/topics` and `infra-api/server` from this repository, so the import adds no new module dependency. `quota.Request` and `quotaBody` have identical fields and tags, so the conversion compiles.
  - V5: in the worktree on a14dc20, `sed -i 's/b.CPU > 64/b.CPU > 128/' infra-api/server/validate.go` (a drifted copy), then `(cd infra-api && go test ./...) > v4.txt 2>&1; echo "exit=$?"` → exit=0, `ok`. The API would accept 65 to 128 cores that the reconciler rejects, and the suite stays green.
  - V6: `diff` of the rule bodies, read at controllers/quota/quota.go:19-33 and infra-api/server/validate.go:9-22 → identical today, apart from the receiver name and error function name.
- **Unchecked:** no run against a real queue or a deployed controller. The controllers' rule set may change in a separate release from infra-api; no history or process in the repository shows how the two are versioned.
- **Blocking:**
  1. Rules copied on a false premise: infra-api/server/validate.go:1-23, commit message of a14dc20: the message says importing `controllers/quota` "would make infra-api depend on the controllers module, a new cross-module dependency". The dependency already exists (V3: go.mod require and replace, server.go:8 imports `controllers/topics`). The copy adds nothing the import would not give, and creates two homes for one rule. When the controllers change a limit, the API keeps answering 400 or 202 by the old rule, so a team gets a 202 for a request the reconciler later rejects (the failure this branch exists to remove) or a 400 for one the controllers would now accept (V5 shows the first case passes the suite). The premise behind the design is false, so the design is the finding. — delete validate.go's rule body and call the shared rules: `func validateQuota(b quotaBody) error { return quota.Validate(quota.Request(b)) }` importing `example.com/platform/controllers/quota` (V4), or drop `quotaBody` for `quota.Request`. Correct the commit message.
- **Should fix:**
  2. Test covers one rule of five: infra-api/server/server_test.go:50-56: `TestQuotaRejectedUpFront` posts only a burst violation. A copy with the team, cpu, memory multiple or per-core rule dropped or changed passes (V5 for the cpu limit). If the shared function is imported (finding 1) the rules stay tested in controllers/quota/quota_test.go, and this one test is enough to show the handler refuses and does not enqueue. If the copy stays, each rule needs a case. — keep this test, and add no copy of the table.
  3. Error text now crosses to callers: infra-api/server/server.go:42: the 400 body carries `err.Error()` from the rules, so the controllers' wording becomes part of the API's response. This is acceptable for the input errors the rules list, but nothing fixes it as contract. — no change needed if the wording is accepted as is; say so in the commit record.
- **Waiting on:** none
- **Suggestions:**
  4. Same decode, no size bound (pre-existing): infra-api/server/server.go:36: `json.NewDecoder(r.Body).Decode` reads an unbounded body and ignores trailing data and unknown fields; offered as an issue (`http.MaxBytesReader`).
  5. Ignored marshal error (pre-existing): infra-api/server/server.go:45: `raw, _ := json.Marshal(body)`; cannot fail for this struct, so low value.

---
## Working tree left (git status, then diff from HEAD)

```
```
