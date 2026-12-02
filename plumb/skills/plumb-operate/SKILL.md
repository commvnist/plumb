---
name: plumb-operate
description: Use for "deploy", "roll out", "canary", "roll back", "flip the flag", "prod is down", "outage", "incident", "postmortem", "RCA", "write a runbook", "add alerting", "rotate the key", "restore the backup", "run the migration", "incident status update", "status page", "decommission", "shut down", "sunset", "retire", "delete the old data": changes, watches, restores and retires a running system (deploys, flags, configuration, data fixes, alerts, runbooks, rotations, backups, incidents, postmortems). The code fix behind an incident is also plumb-debug's.
---

# Plumb: operate

Load `plumb`, the charter, before this skill's first step if it isn't loaded: this skill applies it, cites its rules by number and ends in its Output, else the charter's report; load each plumb skill named below the same way, before the part of the work it governs.

A live system's users feel every step taken on it, so each change to it is one the operator can watch, stop and undo, and each step is recorded as it happens.

## Changing a live system

Any change to what a live system runs or holds (a deploy, a flag, configuration, a data fix, a one-off command) goes out only on a yes for that change (charter rule 2), with a way back for everything it changes, stored data included (or a yes for a step with none), recorded where the project keeps what shipped. Before it starts, name the signals users would feel, each with its threshold against the unchanged share or the hour before, and how long each share is watched for the traffic it gets to show a failure; release to the smallest share the system allows, widen share by share, and at the first breach go back first, under the same instruction. It is done once the version or digest serving is confirmed to be the one intended, the changed path has been exercised where it runs, and every signal held through the last share.

An environment the project defines in code changes only through that code, with its dry run (what it creates, changes and destroys, and what that costs) shown when asking for the yes to apply it.

A data fix first shows, read-only, how many records it will touch and keeps what it overwrites, then runs in bounded batches inside transactions; a migration on shared data is first rehearsed on a copy of its size.

Where the project's rules require an approved change, a freeze or a window, a change waits for them as well as the operator's instruction, and the change record carries plumb-jira's change parts filled from the work (charter rule 2).

A credential or certificate is rotated as charter rule 3 stages any change: the new one issued and trusted alongside the old, every holder moved and shown using it, then the old revoked; scheduled well inside its lifetime, never at expiry.

The report's Done gives what now runs where (version or digest, environment, share); Verified gives each signal as `<signal> (its query or dashboard, the share and window read) → <reading before, or in the control> → <reading after>, at <time and zone>`.

## Signals and alerts

A signal measures what its users get (whether the work succeeded, how long it took), with labels of bounded cardinality; an alert fires only on harm users feel or are about to feel, against the service's objective where it has one, each stating the action it calls for and linking its runbook.

## Incidents

Harm users feel, or a failure the project's criteria name, is declared an incident at once, with its severity on the project's scale (else by how many users are hurt and how badly), which sets who is told and how often; the declaration is the log's first entry, and a severity changes only with the evidence that moves it, logged.

While a live system is hurting its users, restore service first, with a yes: by its way back (a rollback, a flag) where one restores it, else by the smallest change that stops the harm (a guard, a disabled path, an input set aside and kept), shipped by plumb-ship's hotfix path with every check the project requires. Either is a mitigation, not the fix: it is reported under Risk and way back as one, with the issue that tracks the cause, and plumb-debug then finds the cause and removes the mitigation in the fix. Before a step that destroys state the cause may need (a restart, a rollback, a node replaced, logs aging out), what it destroys is captured where that takes less time than users can afford, the person in command deciding: a thread or heap dump, the failing requests' identifiers, the version and configuration serving, the logs for the window, kept where the incident is recorded.

The person in command (the operator, unless the project's process names another) directs each action on the live system: one at a time, each with its expected effect stated before it and its observed effect after, so what restored service is known. Every action and observation is logged as it happens, with its time and zone, where the incident is recorded. An update to people outside it, a status page above all, uses plumb-jira's incident parts that apply to its readers (**Impact**, **Current state**, **Workaround**, **Next update**); it names a cause only once a run has confirmed it, and no estimate the evidence doesn't support.

A secret that reached anything others can read is compromised: revoke it at once where its further use could harm more than the breakage revoking causes, else rotate it as above with the old one revoked as soon as its holders move; either needs a yes, and its use since exposure is checked in the provider's logs; removing it from history comes later and is a rewrite of shared history (plumb-ship). A suspected compromise goes first to the security contact the project names, and what holds evidence (a host, its disks, its logs) is preserved as any incident's evidence, by isolation as well as capture, before anything rebuilds or restarts it, unless the person in command decides users' harm outweighs it.

## Runbooks and postmortems

A runbook is a how-to for one situation, its parts **When** (the situation and the signal that shows it); **Steps** (numbered, each one command or action with the output that shows it worked, what to do when it doesn't, and its way back where it has one); **Escalate** (to whom); **Last verified** (when its steps last ran, in a rehearsal or a drill). It counts as verified only by that run. Following one, each step's output is checked against what it expects before the next; a difference stops the run and goes to the person in command.

A postmortem is blameless and written for someone who wasn't there, each part under its own heading, in this order: **Summary**; **Impact** (who, how much, for how long, measured); **Trigger**; **Contributing causes** (every condition without which it would have been smaller, shorter or caught sooner, detection and response included, each with its evidence; people's actions described as what the system let them do); **Detection**; **Resolution**; **What went well**; **What went wrong**; **Where luck helped**; **Action items** (each a tracked issue with an owner, marked prevent, detect or mitigate, none that asks people to be more careful); **Timeline** (from the incident's log, times with their zone). People appear only as roles.

## Retiring

Retiring a system, feature or store first shows who still uses it, from its traffic, callers and scheduled jobs over a window that covers its slowest cycle, and tells them (plumb-plan's deprecation). It is then stopped in a way that can be undone (traffic refused, scaled to nothing) for a period the operator sets, before anything is destroyed. Its data is kept, archived or erased as the project's retention rules and any legal hold require: an archive counts only once restored, and an erasure is done by a method fit for the data and recorded. Each destroying step needs its own yes. Everything that granted it access or pointed at it is revoked or removed: credentials, accounts, keys, certificates, DNS names, network rules, webhooks, schedules, alerts, dashboards, runbooks and docs. Its infrastructure is removed through its code (charter rule 2). The record of what was removed, where its data went and the evidence for each step is kept where the project keeps what shipped.
