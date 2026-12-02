# Round 12 triage: security, privacy and supply chain

Accepted 1–8; finding 9's room plan rejected in part.

1. Accepted. The session's own reads and sends join rule 21 (now "Keep private things private"): no secret or personal data read beyond need, secrets passed by environment or file, nothing sent to an unapproved service, attachments covered. Merged into rule 21 rather than rule 7, since rule 7 governs what code holds and rule 21 what the work exposes.
2. Accepted. The gate for code the operator hasn't vouched for is in the charter's opening, ahead of every skill; plumb-review step 4 points to it and runs the checks only after it (reverses round 9's placement); plumb-build's Dependencies produces the lockfile diff with scripts off.
3. Accepted as proposed: hooks trusted only as the host delivers them; steering text quoted as a finding; nothing read is a yes.
4. Accepted. Advisory triage by reachability across supported lines (plumb-build), security release with advisory and Security entry (plumb-ship), exposure report to the operator first with contact and legal deadline, sending on a yes (plumb-debug), four trigger phrases.
5. Accepted: the private channel of the project whose code holds it, never its public tracker. "Else the one the operator chooses" dropped: the operator's choice is already covered by rule 21's warning before publishing.
6. Accepted: staged diff read for secrets before commit (plumb-ship).
7. Accepted: plumb-audit's Code sentence covers history, advisories with reachability, and pipeline reach.
8. Accepted: SECURITY.md, README "What the hooks run and read" (each claim checked against plumb/hooks/*.sh: no curl/wget/network, no file writes, reads listed), check-refs.yml `permissions: contents: read`, `--clobber` dropped. Private vulnerability reporting is off on the repository (`gh api repos/commvnist/plumb/private-vulnerability-reporting` → `{"enabled":false}`); enabling it is a settings change put to the operator before merge.
9. Rejected in part. Replacing Owners with a pointer to the session-start index fails on Codex, where hooks don't run, so the mapping would reach no agent there. Room was found instead by moving vendored-code detail to plumb-build's Dependencies, merging rule 7's new sentence into rule 21, folding the agents paragraph's missing-agent clause into its off clause, and wording trims; the charter is at 17,981 characters (bound 18,000).
