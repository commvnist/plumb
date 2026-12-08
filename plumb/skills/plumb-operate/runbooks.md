# Plumb: operate, incidents, runbooks and postmortems

Part of plumb-operate, read whole as soon as users are being harmed or a secret has leaked, and before work on a runbook or a postmortem.

## Incidents

An incident is harm users feel, or a failure the project's criteria name.

1. **Declare.** Name it in the reply's first sentence, with its severity (the project's scale, else how many users are hurt and how badly) and the reading that shows it. Where the project records incidents, ask in one message to declare the incident and to take the first mitigation; declare it before mitigating. Change the severity only on evidence, logged.
2. **Mitigate before the cause.** Restore service first, with a yes, by the mitigation quickest to take and to undo. Choose it from what changed near the onset (a deploy, a flag, configuration, traffic, a dependency); never wait for the cause. Prefer in turn a recent change's way back, traffic moved away, capacity added, or the harmful load refused. Only where none applies, ship the smallest change that stops the harm by the Hotfix part of plumb-ship's [releases.md](../plumb-ship/releases.md).
3. **A mitigation is not the fix.** Report it under Risk and way back, with the issue that tracks the cause. Then plumb-debug finds the cause, and its fix removes the mitigation.
4. **Keep evidence.** Before a step that destroys what the cause may need (a restart, a rollback, logs aging out), capture it if the person in command judges users can wait. Capture dumps, failing request identifiers, the version and configuration serving, the window's logs. Anything holding secrets or personal data goes to the project's restricted store.
5. **One action at a time.** The operator commands unless the project's process names someone else. State each action's expected effect before it and its observed effect after.
6. **Log as it happens.** Log every action and observation, with time and zone, where the project records the incident, else in a file the declaration names. After a compaction, read the log before the next action.
7. **Hand off.** A reply that leaves the incident open gives the mitigation in place, each signal with its threshold and last reading, any action not yet observed, the next outside update's time, and where the log is.
8. **Update people outside** by plumb-jira's incident parts: impact, current state, workaround, next update. Name a cause only once a run confirms it.
9. **End.** The person in command ends it once the signals that showed it have held over the exposure charter rule 12 needs at the harm's rate. The last update gives when harm began and ended, what users must still do, and whether a postmortem follows.

**Leaked secrets.** A secret that reached anything others can read is compromised, this session's own transcript included.
10. Ask to revoke it as the first incident action, and recommend yes: each minute it stays valid, whoever holds a copy can use it.
11. The ask names what revocation breaks (each holder still using it) and how each is restored by a new secret.
12. Where the operator judges that breakage worse than further use, rotate it instead, and revoke the old one as soon as holders move.
13. Revoke as well each token or session it could issue or reach.
14. Check its use since exposure in the provider's logs.
15. Rewriting history comes later, by plumb-ship, and protects nothing already copied.

**Suspected compromise.** Follow NIST SP 800-61r3 where the project has no process of its own.
16. Tell the project's security contact first, by a channel outside the affected systems, since the attacker may read the tracker, chat or mail.
17. Preserve hosts, disks and logs by isolation and capture before anything rebuilds them, unless the person in command judges users' harm outweighs it.
18. Record who handled each piece of evidence and when.
19. Rebuild each affected host from a known-good image or source, never clean it in place.
20. Rotate every credential the host held or could read, and revoke the old ones.
21. Before reconnecting a rebuilt host, verify its version and configuration against the known-good source and check it for the compromise's indicators.
22. Name any deadline for reporting it under the project's rules or the law, counted from when it is known.

## Runbooks

A runbook is a how-to for one situation. Its parts, each under its own heading, in this order:

1. **When:** the situation, the signal that shows it, and what users feel while it lasts.
2. **Needs:** the access and tools its steps use, held by whoever is on call.
3. **Steps:** numbered, each one command or action, with the output that shows it worked, what to do when it doesn't, and its way back where it has one.
4. **Escalate:** to whom, and the condition that calls for it: a step's output that doesn't match, or the time past which service isn't restored.
5. **Last verified:** when its steps last ran in a rehearsal or a drill, with the on-call role's access.

A runbook counts as verified only by that run.

Ask to follow a named runbook by its path and the commit its text is read at. That yes covers its steps as written at that commit, in order, while each step's output matches what it expects. Check each output before the next step. A mismatch, a step the runbook lacks, or a step that can't be undone (charter, What needs a yes) waits for its own yes.

A runbook followed again for the same cause is toil. Offer under Suggestions the fix that removes the cause, else automation of the steps, with what past runs cost.

## Postmortems

A postmortem is owed for every incident the project's criteria name. Without criteria, it is owed for every incident that users felt, that lost data, that needed a page or a rollback, or that a person found before an alert did.

1. Write it blameless, for someone who wasn't there. People appear only as roles, and their actions as what the system let them do.
2. Those who responded review it before it is published.
3. Track its action items to closure. A recurrence cites any still open.

Its parts, each under its own heading, in this order:

4. **Summary**
5. **Impact:** who was affected, how much and for how long, measured. Give the share of each affected objective's error budget it spent, and what the budget policy then requires.
6. **Trigger**
7. **Contributing causes:** every condition without which it would have been smaller, shorter or caught sooner, detection and response included, each with its evidence.
8. **Detection:** how it was found; the time from onset to detection, to mitigation and to resolution; the alert that should have fired first, and why it didn't.
9. **Resolution**
10. **What went well**
11. **What went wrong**
12. **Where luck helped**
13. **Action items:** each a tracked issue with an owner, a priority and a due date, marked prevent, detect or mitigate. None asks people to be more careful. Items the budget policy requires come first.
14. **Timeline:** from the incident's log, each time with its zone.
