# Rounds 25 to 27: triage

Rounds: 25 small-model reading (8 Haiku 5.5 sessions at bcc5687), 26 instruction design, 27 output token efficiency (14 sessions at bcc5687, Haiku 5.5 and Sonnet 5.5 apart). Each finding is accepted, adapted (with what changed and why) or declined (with why), judged against the north star alone. Findings that several rounds raised are triaged once, at the first.

## Round 25

1. The reviewer is skipped in fix sessions: accepted, with round 27 finding 1. plumb-debug step 8 and plumb-refactor step 4 open with "Send the change to the plumb-reviewer agent before reporting, whatever its size"; plumb-build step 7 is titled "whatever its size", opens with the send as one imperative, and nests the rest as one-instruction bullets; Reviewed reads "or why none ran"; an agent a skill names starts whether or not a `plumb agents:` line exists; plumb/README's Reviewed key says why no one did.
2. The template hides the format: accepted, with round 26 finding 2. The template is introduced as the lines every reply without its own template ends with, "in this order, those it has", the no-change exception before it; Waiting on ends "(or none)"; Form says a line is left out "unless its template gives it a none". Adapted with round 27 finding 6: the new-test clause leaves the Verified template, which now reads "<each run lettered V1, V2, … in Evidence's form, new tests' wrong versions among them>", and plumb-test says a new test is reported as a lettered run `<the wrong version> → <the failing line>`.
3. Explanations set labels as bold paragraphs: accepted, merged with round 26 findings 3 and 4 and round 27 finding 9 into one plumb-explain Output: the reply has the opening sentence, a body whose parts open with plain sentences and the labelled lines, and no other parts; every other step result lives only on its line; the finding form is inline. Step 5 names its line. plumb-docs' authoring rule now has each step name the line its result goes under.
4. A Stop-hook check for bold-paragraph labels: accepted. check-reply.sh sends a reply back once when its prose (outside fences) opens a line with a bold report label or a heading of one; three tests are held on the new script and fail on the old (V3).
5. A line's only item and run letters: accepted ("a line's only item too"; "each run lettered"). The stale "one sequence" column is in the 2026-12-02 record's measure.py, which stays as recorded; this cycle's sample measure checks numbering per line.
6. Long sentences: adapted. `scripts/lint_skills.py` fails a sentence over 70 words that a change writes or rewrites, splitting at sentences, paragraphs and list items; the lock holds the 69 older ones and only shrinks (`--update` never adds one). The proposal measured against main, which would have forced splitting 59 sentences this branch rewrote in one late pass; the ratchet makes every later touch split them instead. plumb-build step 7 and plumb-review step 4 are split now; CONTRIBUTING says so.
7. The yes-lapse clause: accepted ("a yes lapses if, before its step is taken, what it approves changes or the yes leaves the context").

## Round 26

1. The temporary-index review commit holds staged work and deleted files: accepted. The command starts from `git read-tree HEAD` and adds only the change's paths with `-A`, set in its own code block (V2).
2. Merged into round 25 finding 2; session-start.md says the report ends every reply.
3. and 4. Merged into round 25 finding 3. check_refs.py now resolves "the charter's X" and "plumb-x's X" to a heading or bold lead of that text; it fails on bcc5687's plumb-explain ("Findings form") and passes now, with a unit test.
5. Split the charter's opening into labelled bullets under an Authority heading and move Questions, Challenges and Agents above Rules: declined. session-start.sh prints everything above Rules into every session, so the move adds about 1,100 characters to every session's context; labelled bullets in the opening are the shape the report uses, and this cycle is fighting labels set where they don't belong; and each citation of "the charter's gate for code the operator hasn't vouched for" is found by its own words. Its paid cut, the Record's "never a summary" (already said for skills in the loading paragraph and implied by "read first"), is taken.
6. Commit-body parts named by label words: accepted. plumb-ship names the parts in plain words and shows the opening sentence's form; check-commit.sh flags a body paragraph that opens with a label, a test failing on the old script (V4).

## Round 27

1. Merged into round 25 finding 1.
2. Text written up to four times: adapted. plumb-ship: the description's parts are the reply's own lines, the yes names them, every text is sent from a file holding it, and a merge commit's body is read from the description as it stands; plumb-jira points at that. The charter is unchanged (its bound is spent) and plumb-review keeps its own sentence, which the charter doesn't hold.
3. The Record kept by no session: accepted ("work that may outlast its context"); the claims file is written to `plumb/<branch>/` in git's shared directory; owed.md's Record row names the scope.
4. Decided padded: accepted ("one followed is no choice", replacing the precedence lead-in) and rule 3's "other observable changes go under Risk and way back" cut, since Risk and way back's template already takes them.
5. Facts restated: accepted ("never restated").
6. Merged into round 25 finding 2.
7. Rule 19 regression: accepted ("unless the operator's own words or the project's rules"), the hooks' notes say the same, and check-commit.sh's label-paragraph note (round 26 finding 6). The Haiku re-sample of bf-small-build-ship is part of this cycle's after-samples.
8. Fixup bodies: accepted in plumb-ship.
9. Merged into round 25 finding 3.

## Runs

- V1: `python3 plumb/evals/_fast/run.py --static-only` → exit 0, 19 of 19 checks ok. The charter measures 17,983 characters.
- V2: in a scratch repository (`git init` with files a and b committed; then a edited, b removed with `git rm`, an unrelated file o staged), the new command with paths `a b` → the commit's tree lists only `a`, holding the edit; `git status --short` afterwards still shows ` M a`, `D  b`, `A  o`, so the real index is untouched and o stays out.
- V3: scripts/test_check_reply.py against check-reply.sh at bcc5687 → 3 errors, the three held replies.
- V4: scripts/test_check_commit.py against check-commit.sh at bcc5687 → 1 failure, `test_flags_a_body_paragraph_that_opens_with_a_label`.
- V5: scripts/check_refs.py with plumb-explain at bcc5687 → `the charter has no part named by "Findings form"`.
