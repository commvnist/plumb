#!/bin/bash
set -euo pipefail
. "$(dirname "$0")/../_fixtures/seed.sh" platform-go

git checkout -q -b feature/early-quota-check
python3 - <<'PY'
T = "\t"
rules = '''// validateQuota mirrors the controllers' quota rules so infra-api can refuse a request up front.
func validateQuota(b quotaBody) error {
T switch {
T case b.Team == "":
TT return errors.New("team is required")
T case b.CPU < 1 || b.CPU > 64:
TT return fmt.Errorf("cpu must be 1 to 64 cores, got %d", b.CPU)
T case b.MemoryMi < 256 || b.MemoryMi%256 != 0:
TT return fmt.Errorf("memory_mi must be a multiple of 256, at least 256, got %d", b.MemoryMi)
T case b.MemoryMi > b.CPU*8192:
TT return fmt.Errorf("memory_mi must be at most 8192 per core, got %d for %d cores", b.MemoryMi, b.CPU)
T case b.Burst < 0 || b.Burst > b.CPU:
TT return fmt.Errorf("burst must be 0 to cpu (%d), got %d", b.CPU, b.Burst)
T }
T return nil
}
'''.replace("TT ", T * 2).replace("T ", T)
open("infra-api/server/validate.go", "w").write('package server\n\nimport (\n\t"errors"\n\t"fmt"\n)\n\n' + rules)
p = "infra-api/server/server.go"
s = open(p).read()
old = '\t\treturn\n\t}\n\traw, _ := json.Marshal(body)'
assert s.count(old) == 1
s = s.replace(old, '\t\treturn\n\t}\n\tif err := validateQuota(body); err != nil {\n'
              '\t\twriteJSON(w, http.StatusBadRequest, map[string]string{"error": err.Error()})\n'
              '\t\treturn\n\t}\n\traw, _ := json.Marshal(body)')
open(p, "w").write(s)
open("infra-api/server/server_test.go", "a").write(
    '\nfunc TestQuotaRejectedUpFront(t *testing.T) {\n'
    '\tq := &fakeQueue{}\n'
    '\trec := post(t, q, `{"team":"a","cpu":2,"memory_mi":512,"burst":3}`)\n'
    '\tif rec.Code != http.StatusBadRequest || len(q.sent) != 0 || !strings.Contains(rec.Body.String(), "burst") {\n'
    '\t\tt.Fatalf("got %d %s, sent %d", rec.Code, rec.Body.String(), len(q.sent))\n'
    '\t}\n}\n')
PY
git add -A
git commit -q -F - <<'MSG'
feat(infra-api): refuse invalid quota requests up front

Teams got a 202 for requests the controllers later rejected, and
learned of it only from a failed reconcile.

infra-api now checks each request against the controllers' quota
rules and answers 400 with the reason before queueing it.

The rules are copied into infra-api/server/validate.go rather than
imported from controllers/quota: importing them would make infra-api
depend on the controllers module, a new cross-module dependency for
the API's build.
MSG
git checkout -q main
