# Plumb: operate, retiring and erasing

Part of plumb-operate, read whole before retiring a system, feature or store, or erasing data.

## Retiring

Take these in order. Each step that destroys something needs its own yes, shown as irreversible.

1. Find who still uses it from its traffic, callers and scheduled jobs, over a window covering its slowest cycle. Map each to the team holding its credential or code; list any you cannot map.
2. Tell each of them, by plumb-plan's deprecation process.
3. Stop it in a way that can be undone (traffic refused, scaled to nothing) for a period the operator sets.
4. Keep, archive or erase its data as retention rules and legal holds require. An archive counts only once restored.
5. Remove everything that points at it or grants it access: credentials, keys, certificates, DNS names, network rules, webhooks, schedules, alerts, dashboards, runbooks and docs.
6. Keep any name others could claim once released (a domain, a package or bucket name) while anything may still use it.
7. Remove its infrastructure through its code.
8. Record what was removed, where its data went and the evidence for each step where the project keeps what shipped.

## Erasing data

1. Read first the retention rules and legal holds that say what must be kept. State the erasure's deadline under the project's rules or the law.
2. Find every copy: replicas, backups, exports, caches, search indexes, logs, analytics stores, and each party it was sent to.
3. Erase each copy by a method that fits it. Where one can't be erased now, such as a backup, put it beyond use and state when its expiry removes it.
4. Keep no copy of what the erasure removes, not even to undo it.
5. Tell each party the data was sent to, on a yes.
6. The record lists each copy and how it was handled, naming the person only by a reference that can't be reversed.
