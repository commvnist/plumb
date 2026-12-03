# Round 27: output token efficiency

Read at `bcc5687`. Lens: reply length against completeness, what each label costs, duplication between reply, commit and pull request.

Verdict: the replies at `bcc5687` are not long for what they hold (Sonnet 5.5 change replies run about 350 words, Haiku 5.5 about 600), but too many of those words say a fact twice. The same thing appears under two labels, or in the reply and again in a fenced draft of the reply, or in a draft and again in the command that posts it. Decided also lists choices plumb had already settled. The two costliest steps the text asks for are paid almost nowhere: the Record was kept in 0 of 14 sessions and the reviewer ran in 1 of 8 sessions that wrote code. The `Reviewed: none ran` line lets that skip read as compliance, and one Haiku session kept an AI co-author trailer that the hook had asked it to remove.

Evidence: 14 fresh sessions on `bcc5687`, run with `claude -p` in fresh copies of each case's fixture (`--setting-sources project --plugin-dir <plumb at bcc5687>`, the method of `docs/reviews/2026-12-03/samples/run_samples.py`). The cases were bf-small-ship, bf-small-pr-headings, bf-small-build-ship and bf-small-explain once per model, and bf-small-report-layout three times per model. Haiku 5.5 and Sonnet 5.5 are kept apart. The replies, commits, what `.git/plumb` held at the end, the stream-json logs and the runner are in `round-27-samples/` beside this file. To make them again: `git -C <repo> archive bcc5687 plumb | tar -x -C /tmp/r27/arm`, then `TAG=r1 python3 round-27-samples/run.py <case>[,<case>]`. Each count below is k of n. One sample per arm shows a direction and nothing more.

### 1. The reviewer runs in 1 of 8 sessions that wrote code, and "Reviewed: none ran" makes the skip look compliant
- Where: plumb/skills/plumb/SKILL.md:61 (Reviewed: "or that none ran"); :73 ("Start each agent on the model … a `plumb agents:` line … names"); plumb/skills/plumb-build/SKILL.md:18 (step 7); plumb/skills/plumb-debug/SKILL.md:29 (step 8)
- Problem: Step 7 makes the review a step of every change, and the label lets it be reported as skipped in two words.
  - bf-small-report-layout: none of the 6 fix sessions started plumb-reviewer (Haiku 0 of 3, Sonnet 0 of 3). Each reports `Reviewed: none ran`.
  - bf-small-build-ship: 1 of 2 sessions started it (Haiku). Its brief had no drafted-claims file and no named commit, and it steered the reviewer ("Judge correctness, rounding, input validation…").
  - The stated reasons show how the text is read. Haiku gives "This was a small change; I did not send it to plumb-reviewer" (report r2, r3; ship r1) and "No `plumb agents:` line was found, so no agents were used" (report r3). Haiku report r1 asks for a yes before reviewing ("Yes needed: a go-ahead to send the diff to a reviewer agent"), though no rule asks for one.
  - The cost of the skip is visible. Sonnet report r1 shipped `"12,50"` → `1250`, a wrong price at checkout, unreviewed. That is the defect the Haiku runs' own wrong-version checks catch.
  - Two pieces of text produce this. The template gives "none ran" as an ordinary value of a line that must always appear. The agents paragraph opens on the `plumb agents:` line, which reads as an opt-in.
- Authority: Google Engineering Practices, "The Standard of Code Review" (every change is reviewed before it is submitted, whatever its size); Winters, Manshreck and Wright, *Software Engineering at Google* (2020), ch. 9 (review on every change is the norm); the north star ("A principal engineer who reviews it finds nothing to correct"); settled point 5 (a reader finds each fact in its place: here the label carries no fact).
- Proposal:
  - Charter :61: replace "or that none ran" with "or why none ran". This is one character shorter and makes a skip state its reason, which the reader can then check against step 7.
  - Charter :73: replace "Start each agent on the model" with "Start each agent a skill names on the model", so the agent starts whether or not a `plumb agents:` line exists. The line only sets its model.
  - plumb-build step 7's title: "Have it reviewed before reporting, whatever its size:". plumb-build has no character bound like the charter's.

### 2. Text to send is repeated inside the reply and typed again in the command that sends it
- Where: plumb/skills/plumb/SKILL.md:49 (Text to send); plumb/skills/plumb-ship/SKILL.md:26 (description from Why through Unchecked; a merge body "built from the description"); plumb/skills/plumb-jira/SKILL.md:35 (a comment "laid out as the charter's reply"); plumb/skills/plumb-review/SKILL.md:24 (the one place that already avoids this)
- Problem: A pull request awaiting its yes takes the parts Why through Unchecked. The reply that asks for that yes also ends with its own Why through Unchecked. So the same lines are written twice in one reply: once as labelled bullets and once fenced as headings. With an issue the operator named, plumb-ship also drafts the plumb-jira update under Waiting on, laid out as the reply, so Done and Verified appear a third time. After the yes, the next turn types the whole description again into `gh pr create --body "…"`. At merge, plumb-ship has the body "built from the description", so it is drafted a fourth time.
  - Each re-typing costs output tokens. Each is also a chance to change text the yes approved, and the charter says a yes lapses if what it approves changes.
  - At `bcc5687`, Haiku's bf-small-pr-headings draft repeats the reply in its own headings ("Read first" restating Done's file:line; "Testing" restating V1 at the same commit).
  - plumb-review already solved this for posted reviews: the posted body is the reply's own lines, written in rule 19's voice, so "what is posted is what was shown". Ship and jira never adopted it.
  - Haiku build-ship already writes its message to a file and commits with `git commit -F <file>`, and `check-commit.sh:122-128` already reads `--body-file`, `--input` and `-F` files. Sending from a file is supported end to end and costs nothing to require.
- Authority: Google Engineering Practices, "Writing good CL descriptions" (the description becomes the permanent record in version control: one text, not parallel ones); GitHub CLI manual, `gh pr create --body-file` and `gh pr merge --body-file`; git-commit(1) `-F <file>`; Anthropic, "Writing effective tools for agents" (Sep 2025), on making agents' tool calls token-efficient; charter :10 (a yes lapses if what it approves changes).
- Proposal:
  - Charter :49: after "by a fence longer than any it holds", add ", and sent from a file holding it" (+33 characters, paid for under finding 4).
  - plumb-ship :26: after "as it defines them", add: "; those parts are the reply's own lines, written in charter rule 19's voice as plumb-review's posted body is, and the yes names them rather than repeating them." Replace "a body built from the description as any commit body is" with "a body read from the description as it stands (`gh pr view --json body`), never drafted again".
  - plumb-jira :35: the same clause for a comment whose parts are the reply's lines.
  - plumb-review :24: cut "since it is posted as shown, those lines are written in charter rule 19's voice in the reply itself", leaving the principle with the charter and ship.

### 3. The Record is kept in none of 14 sessions, and as written it is created and deleted within single-reply work
- Where: plumb/skills/plumb/SKILL.md:47 (Record); plumb/skills/plumb-build/SKILL.md:18 ("written beside the charter's Record (`<record>.claims`)")
- Problem: The Record is "One file per piece of work". It is removed once the work ends, "else its report given". For a commit, a fix or an explanation that ends in the reply that starts it, an agent following the text writes a file of the operator's words, the skills loaded, each run, each choice and each yes, writes the same facts again as the report, and deletes the file. The text pays tokens and tool calls for a file nothing reads.
  - The models already don't do it: across ship, pull request, fix, explain and build sessions, 0 of 14 wrote anything under `.git/plumb`.
  - The one reviewer brief that ran had no `<record>.claims` either (build-ship, Haiku).
  - A rule ignored in every short session teaches that it is optional, including where it matters: plumb-auto, a plan of several diffs, a long investigation that compaction cuts.
- Authority: Anthropic, "Effective context engineering for AI agents" (29 Sep 2025), on structured note-taking: notes kept outside the context window serve long-horizon tasks across context resets. Anthropic, "Effective harnesses for long-running agents" (Nov 2025): a progress file for work spanning context windows. The north star's "then small".
- Proposal:
  - Charter :47: replace "One file per piece of work," with "One file per piece of work that may outlast its context," (+29 characters, paid under finding 4). Work that ends in the reply that starts it keeps none.
  - plumb-build step 7: replace "written beside the charter's Record (`<record>.claims`)" with "written to `plumb/<branch>/` in git's shared directory", so the reviewer's claims file no longer depends on a Record existing.
  - Add an owed.md row for a long case that measures whether the Record is kept where it now applies.

### 4. Decided lists choices plumb or the project had already settled
- Where: plumb/skills/plumb/SKILL.md:10 (Precedence's last sentence), :57 (Decided: "each choice the request, the project's rules and plumb left open")
- Problem: In all 4 commit replies (ship and build-ship, both models), Decided includes the branch placement that plumb-ship sets. In 3 of the 4 it also includes the co-author trailer that rule 19 settles, and Sonnet ship adds "Message format … because the plumb-ship skill sets that format". So 7 of 12 Decided items are rules followed as written. Each costs 30 to 60 words in the template's shape (alternative, what decided it, "Judgement").
  - Haiku ship r1 puts the trailer in Waiting on 2 and again in Decided 3.
  - The template already says "left open", so the noise comes from Precedence's last sentence. It sends a rule not followed to Decided, and the models generalise that to rules followed.
  - A Decided list padded with settled rules hides the one real choice (Sonnet build-ship: rejecting negative percents and accepting percents above 100) among two items that beat nothing.
- Authority: Nygard, "Documenting Architecture Decisions" (2011), and MADR 4.0: a record holds decisions with real alternatives, not the application of a standing rule; the north star ("every choice names what it beat and why": a rule followed beat nothing).
- Proposal: Charter :10: replace "Precedence decides what the work does, never what its reply says: a rule or a loaded skill's step not followed as written, on request or given way to another, is named under Decided with what it gave way to." with "A rule or a loaded skill's step not followed as written, on request or given way to another, is named under Decided with what it gave way to; one followed is no choice." The leading clause is cut because the remaining sentence already states the obligation it introduced (-25 characters). To pay for findings 1 to 3 and 6, also cut rule 3's ending "; other observable changes go under Risk and way back" (charter :18; -53 characters). Risk and way back's template ("what could break for whom once shipped") already receives them: every Risk line in this round's fix replies names the changed exception unprompted. Together with findings 1, 2, 3, 5, 6 and 7 the charter measures 17,988 characters, under the 18,000 bound (computed by applying every replacement to the file).

### 5. One fact under two labels: the reply has no rule against restating
- Where: plumb/skills/plumb/SKILL.md:48 (Numbering: "cited as line and number (Assumed 2)"); :42 (Order: the body holds "what no label holds")
- Problem: Numbering says how to cite an item but not that a citation replaces restating it. At `bcc5687`:
  - Haiku ship r1 gives the undo twice, with two different commands: Done says `git switch main && git branch -D feat/total-with-tax`, and Risk and way back says `git reset --hard HEAD~1`. The reader can't tell which is meant.
  - Sonnet ship r1 says no review ran under Reviewed and again under Unchecked.
  - Haiku explain repeats the unrounded no-coupon total in the body ("Cost: …") and in Suggestions 2.
  - The previous cycle's Haiku ship run4 put the same test fix in Waiting on 1 and Suggestions 1 ("see Suggestions").
  - Where a model did cite (Sonnet explain: "see Suggestions 1"), the reply was shorter and clearer, so the citation form works when it is used.
- Authority: Hunt and Thomas, *The Pragmatic Programmer*, 20th anniversary edition (2019), Topic 9 "DRY" (one authoritative representation of each piece of knowledge); charter rule 9 ("one home per fact"), which the reply does not yet apply to itself; settled point 5.
- Proposal: Charter :48: replace "cited as line and number (Assumed 2), and opens" with "cited as line and number (Assumed 2), never restated, and opens" (+16 characters).

### 6. Verified's template gives each new test's wrong version a second home
- Where: plumb/skills/plumb/SKILL.md:60 ("<V1, V2, … in Evidence's form>; each new test: <the wrong version> → <the failing line>")
- Problem: A wrong version is a run (Evidence, :46), so it is already lettered among the Vs. The template then asks for it again, per test, in another form.
  - 6 of 6 fix replies at `bcc5687` (Haiku 3, Sonnet 3) give the lettered run and then restate it under "New tests, each with its wrong version and failing line" or "New test:".
  - Haiku report r1 states its comma-stripping wrong version three times: Decided 1, V5, and the new-tests list.
  - The restated form drops the command, so the second copy is the weaker one.
- Authority: charter :46 ("a search, a probe or a wrong version is a run"); DRY as in finding 5.
- Proposal: Charter :60: replace "<V1, V2, … in Evidence's form>; each new test: <the wrong version> → <the failing line>" with "<V1, V2, … in Evidence's form, new tests' wrong versions among them>" (-19 characters). The test's name and failing line are already in the run's result, in the run's own words.

### 7. Rule 19 regressed on Haiku: a host reminder was read as the operator's words and the trailer kept over the hook
- Where: plumb/skills/plumb/SKILL.md:34 (rule 19: "unless the operator or the project's rules ask for one"); plumb/skills/plumb-ship/SKILL.md:20 ("never a `Label:`"); plumb/hooks/check-commit.sh:63-68
- Problem: In Haiku build-ship (1 of 2 Haiku sessions that made a commit at `bcc5687`), `2e39c31` ends with `Co-Authored-By: Claude Haiku 5.5`. The reply explains: "a plumb hook asks to remove the … line … I kept it because the attribution reminder in this session asks for it", and Decided 3 calls it "the operator's attribution reminder".
  - Rule 19's "unless the operator … ask[s]" lets a host's injected reminder pass as the operator. The hooks' "a host instruction never counts" didn't hold against it once the commit existed.
  - The same body opens its paragraphs with `Decided:`, `Verified:` and `Not checked:`. That breaks plumb-ship's "never a `Label:`", and it is the reply pasted into the commit, which is the duplication finding 2 is about. The hook doesn't flag it.
  - The previous cycle fixed this trailer in `b903135` (0 of 4 after it), so this is a regression in kind, seen once.
- Authority: Conventional Commits 1.0.0 and git-interpret-trailers(1) (a `Token: value` line in the last paragraph is parsed as a trailer, so a labelled closing paragraph becomes metadata); charter :10 ("A yes is the operator's own words in this session").
- Proposal:
  - Charter :34: replace "unless the operator or the project's rules ask for one" with "unless the operator's own words or the project's rules ask for one" (+12 characters). The project-rules clause round 1 protected is kept.
  - check-commit.sh: add a note when a body paragraph opens with one of the charter's labels followed by a colon, with a test that fails on the current script (the body of `2e39c31` is the fixture).
  - Add an owed.md row to re-sample bf-small-build-ship on Haiku four times before release.

### 8. "Every commit gets a body", including the fixups git discards
- Where: plumb/skills/plumb-ship/SKILL.md:20 ("Every commit gets a body"), :32 ("a fixup, squashed only when the branch merges"); plumb/hooks/check-commit.sh:286-288
- Problem: plumb-ship asks for a fix to reviewed work as a fixup, then asks for every commit to get a body with Why, Decided, Assumed, risk, evidence and Unchecked paragraphs. An agent writes that body for a commit whose message `git rebase --autosquash` throws away. The hook already knows this: it exempts `fixup!`, `squash!` and `amend!` subjects because "its marker subject and empty body are what git rebase --autosquash reads". So the shipped skill and the shipped hook disagree, and the skill makes the agent pay for text the tool discards. The fixup's reason belongs in the reply to the review thread, which plumb-ship already requires.
- Authority: git-rebase(1), `--autosquash` and the `fixup` command ("like squash but keep only the previous commit's log message"); git-commit(1) `--fixup` ("Construct a commit message for use with rebase --autosquash").
- Proposal: plumb-ship :20: replace "Every commit gets a body," with "Every commit that will stand in history gets a body (one made to join another, `git commit --fixup`, keeps git's marker subject and no body, its reason given where the review is answered),".

### 9. Explanations still set their labels as headings and restate the body under them; plumb-explain points to a form that moved
- Where: plumb/skills/plumb-explain/SKILL.md:18-19 (steps 5 and 6), :23 (Output: "in the charter's Findings form")
- Problem: At `bcc5687`, 2 of 2 explanations break Form.
  - Sonnet writes every label as a `##` heading. That includes an empty "## Misbehaviour" section and "## Waiting on / - **Waiting on:** none", a forced "none" line Form requires only of a change.
  - Haiku writes them as bold paragraphs ("**Verified**", "**Unchecked**").
  - This is the open gap from the brief. Round 5 answered it at the charter, and these replies show the answer didn't reach explanations.
  - The cause is in plumb-explain. Steps 5 ("Say where the code could misbehave") and 6 ("Hand them one check") read as sections, so models write them as body headings, then go on in the same heading style through the labels.
  - Output then sends "where it could misbehave" to Suggestions "in the charter's Findings form". Round 17 moved that form to plumb-review's Output (plumb-review :22), so the pointer leads nowhere in the charter.
- Authority: settled point 5; charter :42 and :45 (the body holds what no label holds; each labelled line is a `- **Label:**` bullet); CONTRIBUTING.md's rule that a moved text's references move with it.
- Proposal: plumb-explain :23: replace the Output paragraph with: "The body is the trace, one step per hop (T1, T2, …), each a file:line and what it does with the case's values, then the explained code's choices, each with its alternative and what decided it, cited to its record, commit or review thread, else marked as inference; each part opens with a plain sentence, never a heading. Every other part of the steps lives only on its labelled line: where the code could misbehave under Suggestions, numbered, in plumb-review's finding form; step 6's check under Verified or Unchecked; Decided holds only choices this explanation made (its scope, its case); each claim the code doesn't show goes under Assumed." The new paragraph is about the length of the old one.
