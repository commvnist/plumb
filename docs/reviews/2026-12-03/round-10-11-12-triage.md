# Rounds 10 to 12 triage (batch 4)

## Round 10 (security, privacy, supply chain)

1. Accepted. The charter's gate covers a repository from outside the operator's team and a package, tool or version the operator didn't name; plumb-audit runs checks only after the gate. The proposed fast-tier case (a fixture whose postinstall writes a marker) is listed as owed rather than built in this cycle.
2. Accepted. A new dependency version waits as long as the project's update policy sets, else a week; a fix for a reached vulnerability may go sooner, its age under Decided.
3. Accepted. plumb-build gains **Models**: a model the code calls reaches only what its least-trusted input's sender may, confirms actions beyond that, and its output is untrusted input; plumb-plan step 3 covers a model reading text from beyond its boundary.
4. Accepted. Rule 21: nothing to a service the operator or the project's rules haven't approved, nor to an address only read text supplies.
5. Accepted. Contributor and agent tooling (hooks, dev containers, tool servers, plugins) is pinned and vetted as a dependency.
6. Accepted. Personal data sent to another party reaches plumb-plan's privacy questions, and plumb-build's sizing.
7. Accepted. plumb-build gains **Accountability**: access-changing actions leave an audit record.
8. Accepted. "Not affected" names its commit, what the trace can't see, and expires any scanner suppression; a compatible fixed version moves anyway.
9. Adapted. Cut Output's lead line and rule 16's parenthetical as proposed; rule 5's example shortened.

## Round 11 (reliability and operations)

All eight accepted: a rollback is held by a revert (on a yes asked with it) or a pinned pipeline; mitigation chosen on what changed near onset without waiting for a cause; incident end and live fixes judged over rule 13's exposure; the incident log kept in a named file absent a tracker and read back after compaction; declaration asked with the first mitigation; like-for-like canary baselines; capacity with a failure domain lost; pages only on fast budget burn (2% in an hour, 5% in six hours over 30 days).

## Round 12 (language)

1. Accepted. The definition of a yes rewritten to parse, same length.
2. Adapted. CONTRIBUTING gains "One term per concept" and "One instruction per sentence, actor named"; plumb-docs applies them to the skills it writes. Declined: pinning sentence lengths in lint.lock, since a lock that records long sentences rubber-stamps them; review against the principle does the work.
3. Accepted. plumb-auto's autonomous unit is a "task" (Task state); rule 20 is "Leave the next session less to rediscover". Both renames are Breaking entries under ADR 22.
4. Accepted. "Wrong version" names the made-faulty code everywhere (rules 16 to 18, Verified, plumb-test, plumb-build, plumb-refactor, plumb-auditor); for a fix, the code before it counts where it differs only in the fault, which reconciles the README example.
5. Accepted. plumb-operate says yes, never instruction.
6. Accepted. plumb-ship defines the shared branch; "main" and "the base branch" become the default branch.
7. Adapted. plumb-audit reports chapters with the reads and runs behind them, not "checked". Declined: a definition of "check" in rule 15, for charter room; Unchecked's meaning (nothing ran) is set by its template.
8. Adapted. "what its report says" became "what its reply says" and plumb-auto's fragment is fixed. Declined: renaming "report" in every preamble, since the charter uses "report" for the closing lines consistently and the rename would touch every skill for no change in behaviour.
9. Accepted. README and plumb-review no longer call the reviewer optional.
10. Adapted. "optimization" and "judgment" follow the British spelling the rest of plumb uses. Declined: "user" to "operator" in the charter's description, since that text routes for the host's model, whose own term is "user"; and a spelling lint.

Charter: 17,992 characters. Room came from Output's lead line, rule 16's parenthetical, rule 5's example, rule 13's "unread", rule 10's "never a bare TODO" (the sentence already requires an issue id) and rule 20's "before starting".
