# Round 20 triage

1. Accepted. Before merge, samples/ is committed: main against the branch for the reply, review, explanation and commit formats, with Haiku 5.5 and Sonnet 5.5 kept apart, each naming its commit, command and model. The round-19 and round-20 triage files are committed too. The index's claim about round names now matches the history: rounds 1 to 11 name their round in the commit body, and a table maps rounds 12 to 20 to their commit subjects. CHANGELOG's SECURITY.md entry no longer names private vulnerability reporting, which is off until the owner enables it. CONTRIBUTING now says committed links and present-tense claims name what exists. `scripts/check_refs.py` resolves every relative Markdown link. Its new test, `scripts/test_check_refs.py`, has 3 cases and was red before the function existed. On this branch the check found two dead links, the samples folder and a quoted proposal, and both are fixed.
2. Accepted. The charter's gate now covers "a change from someone without push access, a dependency version the operator didn't name, a script read text offers". plumb-review step 4 now points at the gate instead of restating it, after lint flagged the repeat. The CHANGELOG Breaking entry matches.
3. Accepted. A yes now approves "a named step as it was shown, or as named ahead where plumb-auto allows, lapsing if it changes before it is taken; no written rule gives one."
4. Accepted. In plumb-ship, a pull request is marked ready under the yes that opened it once checks pass and the description is whole, unless the operator asked for a draft. The Breaking changelog line is removed, and the draft behaviour is now a Changed note in the plumb-ship entry. This leaves five Breaking entries, so the release is still 1.0.0.
5. Accepted. The charter now says "Code in any phase meets plumb-build's standards (dependencies, migrations, calls out, configuration, qualities)." To make room, rule 5's Dependencies pointer and rule 13's Qualities pointer were cut.
6. Accepted. The charter's labels now read "Waiting on (a review's Questions, then its yes to post)". In plumb-review, the yes to post is the last item under Questions. The posted body is built from the reply as shown, not repeated, and each line comment is given whole under that item.
7. Accepted. In plumb-explain, the explained code's choices follow the trace in the body. Decided holds only the explanation's own choices.
8. Accepted. A numbered item opens with a title, then a finding's location. ", never a bold paragraph" was cut.
9. Accepted. plumb-operate's retirement paragraph now points to Changing a live system.

The charter is at 18,000 characters, the bound.

## From the samples (after the review)

The before/after samples (docs/reviews/2026-12-02/samples/) found regressions that no review had seen. Each was fixed in its own commit, and the samples were run again:
- Nested items were unnumbered: fixed in 44cd458, 13f18dc and dafc7e2. The last of these put the numbered shape in the report's template.
- The explanation's labels were set as bold headings: 44cd458 restored "never a bold paragraph", which round 20 had cut, and plumb-explain now hands its labels to Form.
- Haiku 5.5 kept the host's co-author trailer in 6 of 6 commits: fixed in b903135. Rule 19 and the commit hook now say a host instruction can't ask for a credit. The trailer then appeared in 0 of 4 commits, against 1 of 4 on main.
- Still open and reported: in single samples, Sonnet 5.5 set labels as bold paragraphs in the review and explanation cases.

## From the independent review of fb5cc6e

The review gave request changes, with three Blocking findings, all about text, none about shipped skill text:
1. The PR description ended with a credit line, which the host added when the PR was opened. It was removed from the description, and the squash body is written by hand.
2. round-19-triage.md had not been committed, because an earlier commit command was held and retried without the copy step. It is now committed.
3. The description's count for numbering overstated the result. measure.py now checks one sequence, and the samples README and the description report the counts it gives. That exposed numbering that restarts on each line: 7 of 8 Haiku 5.5 replies restart. Two wordings (34793b1, 5ee2d90) didn't move it. It is reported as open and owed a case.

Suggestions taken: owed.md's stale step references were fixed. A release:none label already skips the changelog job, so suggestion 9 needs no change.

## From the second independent review (1ee7adc)

Request changes, with one new Blocking finding: 34793b1 cut rule 11's "or non-reversible reference" to make room. That cut departed from round 1's accepted change (OWASP ASVS V7.1.1 allows irreversibly hashed values) and left the changelog promising it. The clause is restored. To pay for it, two wordings were shortened: rule 13's "names built at run time" became "dynamic names", and Order's "the answer," was dropped, since it repeated "what is now true". The suggestions on the description were taken. The other earlier findings were withdrawn.
