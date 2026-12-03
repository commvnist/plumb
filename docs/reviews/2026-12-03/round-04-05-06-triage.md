# Rounds 4 to 6 triage (batch 2)

## Round 4 (standards cited)

1. Accepted. plumb-ship decides the bump by the scheme's own test against the project's declared public API, never by charter rule 3 (which decides staging); the below-1.0 rule is named as the project's or the ecosystem's, not SemVer's; a deprecation is minor; with no declared API, what it holds is asked before the first release resting on it. The commit header's `!` follows the same test.
2. Accepted. CONTRIBUTING declares plumb's public API (names and triggers, labels and order, formats, hook outputs, every cited step number or section name). This branch carries Breaking entries for the step renumbering (plumb-build, plumb-plan) and for per-line numbering, and its pull request title gets `!`, so it releases as 2.0.0. The alternative, declaring step numbers not API, was rejected: users' instruction files do cite them, and 1.0.0 set the precedent.
3. Accepted. A certifying trailer (DCO sign-off, Reviewed-by, Tested-by, Acked-by) is its owner's statement, added only on their yes after seeing what it certifies.
4. Accepted. plumb-operate names the change process's emergency path for a restoring change in an incident.
5. Accepted. plumb-audit's security check covers the project's standard, else OWASP ASVS 5.0 by level, chapter by chapter, tracing inputs as one method within it.
6. Accepted. plumb-ship puts any legally required vulnerability report (CRA's 24-hour early warning) to the operator with recipient and deadline, and says it is not the public disclosure rule 21 holds back.
7. Accepted. Dependency intake checks provenance or signature where the registry publishes them; releases carry an SPDX or CycloneDX bill of materials where users, rules or law ask.
8. Accepted, merged with round 6 finding 7 (see below).
9. Accepted. CVSS carries its version prefix and CVSS-B marking; audit ranks by version; DORA metrics name the year of the definitions.
10. Accepted. A yanked version's changelog heading is marked `[YANKED]` with why and its replacement.

## Round 5 (reply and report format)

1. Accepted. This answers the open gap "numbering restarts per label": the samples show the template's fixed digits were copied and that one sequence across separate Markdown lists held in 3 of 24 Haiku replies. Items are now numbered from 1 under their line and cited as line and number (Assumed 2); the template shows `1.` on every numbered line, Waiting on included. README example, owed.md row updated; a per-line measure goes with this cycle's samples.
2. Accepted, merged with round 6 finding 4: Order's "a review opens with its Verdict line instead" is replaced by "a review's verdict and why" in the opening sentence; plumb-review's Verdict line keeps its value and the commit judged.
3. Accepted. The body holds what no label holds, each part opened by a plain sentence; the labelled lines end the reply; "bold marks nothing else" replaces "never a bold paragraph". This answers the bold-paragraph gap at its cause (body headings modelled the habit). The measure counts only real labels from now on.
4. Accepted. A change's Done, Waiting on and Reviewed and a review's Blocking always appear, saying none where so.
5. Accepted. Findings open with a title, then the location.
6. Accepted, merged with round 6 finding 5 (wording from round 6).
7. Accepted. README's Done, numbering and ids match the charter; its example's Reviewed reflects that build now runs the reviewer.

## Round 6 (artifact formats)

1. Accepted. Text to send is fenced by a fence longer than any it holds. Both hooks' credit pattern allows leading whitespace; scripts/test_check_reply.py gained two cases (an indented trailer under a list item, a four-backtick fence), both red on the old pattern (2 errors) and green on the new.
2. Accepted. A pull request description uses Why through Unchecked except Reviewed (rule 19, rule 2).
3. Accepted. A posted review's body is the reply's lines from Verdict to Suggestions less Reviewed and the yes to post, written in rule 19's voice in the reply itself, so what is posted is what was shown.
4. Merged into round 5 finding 2.
5. Accepted. Other artifacts: each part under a heading in its destination's markup (next heading level in a document or description; labelled bullets in a comment). plumb-jira's parts are headings; plumb-ship's release note parts drop bold.
6. Accepted. A plan's first pull request carries its Goal and Steps first; a landed step is marked by its merge commit's full hash.
7. Accepted with round 4 finding 8: MADR's status, date and decision-makers first; Consequences (reversal), Confirmation, More Information (what reopens it); a record can be deprecated. Declined: adding the two parts to ADRs 17 to 21, since accepted records are never edited except in status.
8. Accepted. Commit and merge bodies carry what could break with its way back, and what nothing run exercised.

The charter ends at 17,928 characters.
