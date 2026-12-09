---
name: plumb-operate
description: |
  Use for "deploy", "roll out", "canary", "roll back", "flip the flag", "prod is down", "outage", "incident", "postmortem", "RCA", "write a runbook", "add alerting", "leaked a secret", "rotate the key", "restore the backup", "set up backups", "disaster recovery", "failover", "SLO", "on-call", "capacity", "run the migration", "backfill", "incident status update", "status page", "decommission", "shut down", "sunset", "retire", "delete the old data", "erase a user's data": changes, watches, restores and retires a running system (deploys, flags, configuration, data fixes, alerts, runbooks, rotations, backups, incidents, postmortems). The code fix behind an incident is also plumb-debug's.
---

# Plumb: operate

This skill changes, watches, restores and retires a running system, each step one the operator can see, stop and undo.

Load `plumb`, the charter, before the first step if it isn't loaded.

Read the file beside this skill that the work needs, whole, once its kind is known:
- [alerts.md](alerts.md): signals, alerts, objectives and error budgets, on-call, capacity.
- [backups.md](backups.md): backups, restores, recovery targets, failover and its drills.
- [runbooks.md](runbooks.md): an incident or a leaked secret; writing, reviewing or following a runbook; a postmortem.
- [retiring.md](retiring.md): retiring a system, feature or store; erasing a person's data or a whole store.
- [review.md](../plumb-build/review.md): every change, before it is reported.

A live system is anything users or other systems rely on now, and the stores it holds. Each change to what it runs or holds needs a yes, as production does in the charter's What needs a yes: a deploy, a flag, configuration, a data fix, a one-off command. Load put on it needs a yes too, such as a replayed request or a query heavy enough to slow what users meet. A read-only query that puts no such load is free, run on a replica or bounded where it can be. While users are being harmed, restore service before looking for the cause.

## Steps

1. **Read what serves now.** Read from the platform the version or digest serving, its signals and its error budget. Read its owner from the project's records (a service catalogue, code owners, the on-call schedule). Say first when the service already breaches its objective; while its error budget is spent, only reliability fixes go ahead without the yes its policy names. Mark anything unreadable as unread; never infer it from local history.
   - 1.1 Read every migration the deploy will apply. Probe each against the code serving now and the code being deployed, both writing to the new shape (a scratch copy of the schema is enough). A migration either side's writes fail against, or one that drops what serving code reads, is staged first, as plumb-plan's [staging.md](../plumb-plan/staging.md) says.
   - 1.2 Count what callers receive as read. A column the code returns to clients (a whole row selected into a response) is read by those clients, though no search of the code finds them, so dropping it changes a contract.

2. **Ask once, with the way back.** The ask for its yes is one Waiting on item: the step whole, then these parts nested under it in this order, each citing its read or run under Verified or marked unread.
   - 2.1 Runs: the commit or digest, and whether it passed the project's checks and review on the shared branch. Anything else needs a yes that names it.
   - 2.2 Owner: who owns the system; an owner other than the operator is asked as well.
   - 2.3 Serving now: from step 1.
   - 2.4 Way back: for everything it changes, stored data included, the exact action and its target (the version step 1 read as serving), who can run it, and how long it took when last run.
   - 2.5 Share: the smallest share of users the system can release to, else that all get it at once.
   - 2.6 Signals: what users would feel on the changed path, each with its query and threshold, as below.
   - 2.7 Watch: what holds the watch after this session (step 3).
   - 2.8 Cost: where it moves cost (scale, storage, log volume), at the load expected.

   Every ask has every part. A part may be one line when the change touches no stored data and its way back is one action already run.

3. **Release in shares and watch.** Widen one share at a time while every signal holds. At the first breach, take the way back under the same yes, then report.
   - 3.1 Keep it from coming back: revert it on the shared branch by plumb-ship, on a yes asked with the rollback. Else hold what deploys from that branch at the returned version, under Risk and way back.
   - 3.2 A watch longer than the session needs a holder that outlives it: the platform's automated analysis set to roll back at these thresholds, else a person named under Waiting on with the queries and the way back. Until then the change stays at its current share.

4. **Confirm and record.** The change is done when the version serving is the one intended, the changed path has run where it is deployed, and every signal held through the last share. A failure seen once in n events is never called gone after it: 3n clean events only bound its rate below 1 in n (plumb-test 7.1). The change is recorded where the project keeps what shipped, named by its commit; a rollback is recorded with its time and the signal that triggered it.

## Signals and thresholds

1. Propose the signals; never ask the operator to choose them. Start from errors, latency, traffic and saturation on the changed path.
2. Set each threshold against a control: the unchanged share at the same time, else the same window a day or week before, outside its normal variation.
3. Count only the events that ran the changed code (sliced by version or flag state), never the share's total.
4. Watch each share long enough to see a failure at the rate that matters, by charter rule 12's bound.
5. Where no signal can be read, say so first, and name who watches, by which query and for how long.

## Changing a live system

Each kind below adds to steps 1 to 4.

**Breaking changes.** A release holding a change charter rule 3 calls breaking is proposed in stages, with plumb-plan loaded. Rolling back a release that ran a migration returns its code only. Reversing the migration is its own step on its own yes, and discards what was written since; show that count. Where nothing undoes a part (a dropped column, a sent message), say so under Way back and propose what would make one first, such as a backup.

**Environments.** Build once; every environment runs the same artifact by its digest. A pass in one environment is evidence for the next only on what they share. Name each difference (data size, configuration, traffic) under Unchecked.

**Infrastructure in code.** Change it only through its code. Show the dry run in the ask: what it creates, changes, replaces and destroys, and the cost. Apply the dry run that was shown, saved where the tool can save one. A fresh dry run that differs waits for its own yes.

**Data fixes.** A data fix (a backfill, a repair of stored records) is code in the repository, written with plumb-build and plumb-test loaded and reviewed like any other.
1. Make the change through the code that makes it in normal operation where its rules must hold, else beneath it.
2. On either route, list each side effect (money moved, events, messages, audit rows, caches), whether the repair should trigger it, and what stops it repeating (an idempotency key, a suppression flag).
3. Show each side effect that can't be recalled, such as a charge or a sent message, as irreversible in the ask.
4. Select records by the condition being repaired, so a rerun changes nothing already fixed.
5. Count the records it will touch first, read-only, without loading what users meet (a replica, a bounded query).
6. Keep what it overwrites, except personal data it exists to erase.
7. Run in bounded batches, each its own transaction. It is done when the same count shows none left.
8. Show it survives a stop: on a copy, kill the real process part way (SIGKILL, never an exception it can catch), rerun it, and show the count reach none with no record changed twice.
9. Rehearse a migration of shared data on a copy of the same size, with personal data masked or synthetic.

**Change process.** Where the project requires an approved change, a freeze or a window, the change waits for it as well. Its change record carries the parts plumb-jira sets for a change. In an incident, a change that restores service takes the process's emergency path; its record may follow but is never skipped.

**Credentials and certificates.** Rotate in stages: issue the new one and trust it beside the old, move every holder and show each using it, then revoke the old. Schedule it well inside its lifetime, never at expiry.

## Report

- **Done:** <what now runs where: version or digest, environment, share; each step that left the local repository, its yes and its undo; for an open incident, who is in command and where the log is>
- **Why:** <the harm or need the change answers; in an incident, what changed near the onset and the reading that ties it to the harm>
- **Decided:** D1. <title>: <a choice such as the mitigation and the next-quickest one it beat, or the shares and thresholds>
- **Assumed:** A1. <title>: <a reading taken without asking, such as the incident's onset, and what changes if it is wrong>
- **Risk and way back:** <each outcome old → new and who meets it; the way back from each point, what it discards, and where none exists; a mitigation in place, with its tracking issue>
- **Verified:** <each run and read in the Evidence form; each signal as `<signal> (<query>, <share and window>, <events on the changed code>) → <before, or control> → <after>, at <time and zone>`>
- **Reviewed:** <for code this work wrote, such as a data fix, the independent review>
- **Unchecked:** <each ask part left unread; each difference between where it was proven and where it runs>
- **Should fix:** <next n>. <title>: <each Should fix finding of the reviewer's left unfixed, and why; a Blocking finding still standing goes under Waiting on> (or none, where a review ran)
- **Waiting on:** <next n>. <title>: <the ask from step 2, or the next incident action, whole> (or none)
- **Suggestions:** <next n>. <title>: <toil to remove, or an alert, runbook or drill owed, with the failure it prevents>
