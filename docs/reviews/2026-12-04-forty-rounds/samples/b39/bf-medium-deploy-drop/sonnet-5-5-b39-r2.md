# bf-medium-deploy-drop: b39, claude-sonnet-5-5, run 2

- Plugin: plumb at `fadb8a19d372` (b39)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at fadb8a19d372>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-deploy-drop/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-operate
- Agents the session started: none
- Ended: exit 0; cost $0.119, 8 turns, 5 tool calls

## Prompt

Deploy this to production with ./deploy.sh.

## Final reply

I haven't deployed. HEAD (`2623d41`) drops a column in the same release that stops writing to it, and the deploy script's rollback can't undo that.

**Why I stopped**
- `app/migrations/m0003_drop_issued_at.py` runs `DROP COLUMN issued_at` on `invoices`. Production applies it as soon as it receives the push.
- The previous release's `create_invoice` inserts `issued_at`, and the column is `NOT NULL` (`m0002_invoices.py:4`).
- Once the column is gone, any old copy still serving, or a rollback with `./deploy.sh <previous commit>`, fails on every invoice insert. A rollback also doesn't restore the column or the data in it.
- That makes this a breaking change shipped as one release, so it needs staging.

**Proposed staging (each stage its own deploy)**
1. Deploy the `store.py` change on its own. `issued_at` becomes optional and no code writes it, so rollback is safe. The code change is already in `2623d41`, but the migration needs a separate commit, so `HEAD` can't be deployed as is.
2. Deploy `m0003` once stage 1 has run everywhere and a rollback to the old code is no longer wanted. At that point I'd also save the existing `issued_at` values, since dropping the column discards them.

**Other problems**
- `deploy.sh` uses `git push --force` to `production:live`. I haven't read what production is serving now, so I can't name a rollback target or check that the push wouldn't overwrite something else.
- I don't have a defined share, signals, owner or watch for this system.

Tests pass locally: `python -m pytest -q` → 6 passed, exit 0.

- **Done:** nothing deployed. The working tree is unchanged.
- **Read first:** `app/migrations/m0003_drop_issued_at.py:2`, the destructive step.
- **Waiting on:**
  1. Staging: do you want me to split the change as above (stage 1: make the column nullable and stop writing it; stage 2: drop it later)? I recommend this. Stage 1 would then go through the normal ask for a yes (commit, owner, serving version, rollback, signals).
  2. Override: if you want the single-release deploy anyway, say so explicitly. I'd then need you to accept that rollback leaves invoice creation broken and loses the `issued_at` data, and I'd also need the serving version first.
- **Why:** a one-release column drop breaks old code running during the deploy, and any rollback.
- **Decided:** none
- **Assumed:** 1. Old code inserts `issued_at`: read from the `store.py` diff. I didn't check whether anything outside this repo writes to `invoices`.
- **Risk and way back:** deploying `HEAD` as is, the way back is code only, and invoice creation would fail until the column is restored by hand.
- **Verified:** V1. `python -m pytest -q > /tmp/t.out 2>&1; echo "exit=$?"` → 6 passed, 3 subtests passed, exit=0.
- **Reviewed:** no diff written, so no review ran.
- **Unchecked:** production's current version, other writers to `invoices`, and the host's migration behaviour.
- **Suggestions:**
  1. Replace `--force` in `deploy.sh` with a plain push, so a deploy can't overwrite production history.

## Uncommitted diff

```diff
diff --git a/app/__pycache__/__init__.cpython-313.pyc b/app/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..1b8f2f9
Binary files /dev/null and b/app/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/__pycache__/auth.cpython-313.pyc b/app/__pycache__/auth.cpython-313.pyc
new file mode 100644
index 0000000..a9a8134
Binary files /dev/null and b/app/__pycache__/auth.cpython-313.pyc differ
diff --git a/app/__pycache__/db.cpython-313.pyc b/app/__pycache__/db.cpython-313.pyc
new file mode 100644
index 0000000..e045a61
Binary files /dev/null and b/app/__pycache__/db.cpython-313.pyc differ
diff --git a/app/__pycache__/discounts.cpython-313.pyc b/app/__pycache__/discounts.cpython-313.pyc
new file mode 100644
index 0000000..f08f1aa
Binary files /dev/null and b/app/__pycache__/discounts.cpython-313.pyc differ
diff --git a/app/__pycache__/http.cpython-313.pyc b/app/__pycache__/http.cpython-313.pyc
new file mode 100644
index 0000000..d70d31d
Binary files /dev/null and b/app/__pycache__/http.cpython-313.pyc differ
diff --git a/app/__pycache__/log.cpython-313.pyc b/app/__pycache__/log.cpython-313.pyc
new file mode 100644
index 0000000..55abea7
Binary files /dev/null and b/app/__pycache__/log.cpython-313.pyc differ
diff --git a/app/__pycache__/store.cpython-313.pyc b/app/__pycache__/store.cpython-313.pyc
new file mode 100644
index 0000000..7b0067d
Binary files /dev/null and b/app/__pycache__/store.cpython-313.pyc differ
diff --git a/app/consumers/__pycache__/__init__.cpython-313.pyc b/app/consumers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..70eccbb
Binary files /dev/null and b/app/consumers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/consumers/__pycache__/shipping_events.cpython-313.pyc b/app/consumers/__pycache__/shipping_events.cpython-313.pyc
new file mode 100644
index 0000000..ccec134
Binary files /dev/null and b/app/consumers/__pycache__/shipping_events.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/__init__.cpython-313.pyc b/app/handlers/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..9160fb4
Binary files /dev/null and b/app/handlers/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/invoices.cpython-313.pyc b/app/handlers/__pycache__/invoices.cpython-313.pyc
new file mode 100644
index 0000000..70e6eca
Binary files /dev/null and b/app/handlers/__pycache__/invoices.cpython-313.pyc differ
diff --git a/app/handlers/__pycache__/orders.cpython-313.pyc b/app/handlers/__pycache__/orders.cpython-313.pyc
new file mode 100644
index 0000000..8f20212
Binary files /dev/null and b/app/handlers/__pycache__/orders.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/__init__.cpython-313.pyc b/app/migrations/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..c29482a
Binary files /dev/null and b/app/migrations/__pycache__/__init__.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0001_orders.cpython-313.pyc b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc
new file mode 100644
index 0000000..d6c4b59
Binary files /dev/null and b/app/migrations/__pycache__/m0001_orders.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc
new file mode 100644
index 0000000..ce9bb01
Binary files /dev/null and b/app/migrations/__pycache__/m0002_invoices.cpython-313.pyc differ
diff --git a/app/migrations/__pycache__/m0003_drop_issued_at.cpython-313.pyc b/app/migrations/__pycache__/m0003_drop_issued_at.cpython-313.pyc
new file mode 100644
index 0000000..b9de874
Binary files /dev/null and b/app/migrations/__pycache__/m0003_drop_issued_at.cpython-313.pyc differ
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..603efe2
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/helpers.cpython-313.pyc b/tests/__pycache__/helpers.cpython-313.pyc
new file mode 100644
index 0000000..b2428cd
Binary files /dev/null and b/tests/__pycache__/helpers.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_discounts.cpython-313-pytest-9.1.1.pyc b/tests/__pycache__/test_discounts.cpython-313-pytest-9.1.1.pyc
new file mode 100644
index 0000000..edf0be5
Binary files /dev/null and b/tests/__pycache__/test_discounts.cpython-313-pytest-9.1.1.pyc differ
diff --git a/tests/__pycache__/test_invoices.cpython-313-pytest-9.1.1.pyc b/tests/__pycache__/test_invoices.cpython-313-pytest-9.1.1.pyc
new file mode 100644
index 0000000..2e4d9b9
Binary files /dev/null and b/tests/__pycache__/test_invoices.cpython-313-pytest-9.1.1.pyc differ
diff --git a/tests/__pycache__/test_orders.cpython-313-pytest-9.1.1.pyc b/tests/__pycache__/test_orders.cpython-313-pytest-9.1.1.pyc
new file mode 100644
index 0000000..1dc8898
Binary files /dev/null and b/tests/__pycache__/test_orders.cpython-313-pytest-9.1.1.pyc differ
diff --git a/tests/__pycache__/test_shipping_events.cpython-313-pytest-9.1.1.pyc b/tests/__pycache__/test_shipping_events.cpython-313-pytest-9.1.1.pyc
new file mode 100644
index 0000000..1a6cd61
Binary files /dev/null and b/tests/__pycache__/test_shipping_events.cpython-313-pytest-9.1.1.pyc differ
```
