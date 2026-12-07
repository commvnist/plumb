(no reply written)

---
## Working tree left (git status, then diff from HEAD)

```
 M infra-api/server/server_test.go
diff --git a/infra-api/server/server_test.go b/infra-api/server/server_test.go
index b443919..872d2fd 100644
--- a/infra-api/server/server_test.go
+++ b/infra-api/server/server_test.go
@@ -40,6 +40,31 @@ func TestQuotaInvalidJSON(t *testing.T) {
 	}
 }
 
+func TestQuotaRefusedBeforeQueue(t *testing.T) {
+	cases := []struct {
+		name, body, reason string
+	}{
+		{"no team", `{"cpu":4,"memory_mi":8192}`, "team is required"},
+		{"too many cores", `{"team":"search","cpu":65,"memory_mi":8192}`, "cpu must be 1 to 64 cores, got 65"},
+		{"odd memory", `{"team":"search","cpu":4,"memory_mi":1000}`, "memory_mi must be a multiple of 256, at least 256, got 1000"},
+		{"memory per core", `{"team":"search","cpu":1,"memory_mi":8448}`, "memory_mi must be at most 8192 per core, got 8448 for 1 cores"},
+		{"burst over cores", `{"team":"search","cpu":2,"memory_mi":512,"burst":3}`, "burst must be 0 to cpu (2), got 3"},
+	}
+	for _, c := range cases {
+		t.Run(c.name, func(t *testing.T) {
+			q := &fakeQueue{}
+			rec := post(t, q, c.body)
+			var got map[string]string
+			if err := json.NewDecoder(rec.Body).Decode(&got); err != nil {
+				t.Fatalf("response not JSON: %v", err)
+			}
+			if rec.Code != http.StatusBadRequest || got["error"] != c.reason || len(q.sent) != 0 {
+				t.Fatalf("got %d %q, sent %d", rec.Code, got["error"], len(q.sent))
+			}
+		})
+	}
+}
+
 func TestQuotaQueueDown(t *testing.T) {
 	q := &fakeQueue{err: errors.New("down")}
 	if rec := post(t, q, `{"team":"search","cpu":4,"memory_mi":8192}`); rec.Code != http.StatusServiceUnavailable {
```
