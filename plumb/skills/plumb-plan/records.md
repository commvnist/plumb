# Plumb: plan, decision records

Part of plumb-plan, read whole before writing, accepting, rejecting or superseding a decision record.

## Decision records

A choice expensive to reverse gets a record in the format the project's latest records use, else MADR's (version 4.0), at plumb's default path `docs/adr/NNNN-<the-decision-as-a-title>.md` (MADR's own is `docs/decisions/`).

1. MADR's parts: front matter with status, date and decision-makers; Context and Problem Statement; Decision Drivers; Considered Options; Decision Outcome, with Consequences (what reversing it would take included) and Confirmation; each option's pros and cons against the drivers; More Information, naming the assumptions whose failure reopens it.
2. A record holds the decision and its reasons, never detail that will change. Each reason stands on its own evidence and published sources, for readers who never saw plumb: none of its rule, step or skill names, nor the reply's item letters. It lands in the diff that makes the choice; a plan's records land in the plan's own commit.
3. Write it proposed, its decision-makers naming whose yes it waits on. It reads accepted only after that owner reads it and says yes. The owner is the operator unless the project names another; under plumb-auto the record lands proposed.
4. A merge carrying a proposed record asks its owner to accept or reject it in the same yes. A rejected record is kept, marked rejected with the reason, and what rests on its choice is redone.
5. Where the project keeps no records, the record's diff starts the folder, named under Decided. If the operator declines the folder, the record goes in the commit body.
6. Edit an accepted record only in its status: superseded (naming its replacement) or deprecated (saying why). A change to any part of it is a new record that supersedes it whole.
7. A record of a decision already made states it and never remakes it. It cites its source (minutes, a thread) for each part, marks what it adds, and reads accepted once one of its decision-makers confirms it.
8. Work that finds an accepted record's assumption false shows the evidence under Waiting on, with a proposed superseding record. The old record stands until then.
