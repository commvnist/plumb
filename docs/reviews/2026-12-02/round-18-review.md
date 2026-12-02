# Round 18 review: operator comprehension

Verdict: the label list is sound, and an operator who learns it can find most facts in the same place every time. But nothing teaches it to them, and several shapes break their own promise. The charter never says a line holding several items splits them, so the shipped sample's Verified line is 778 characters of three runs joined by semicolons. Text waiting for a yes has no fixed place or form, and the review the operator approves is not the text that gets posted. The yes requests the operator must answer carry no number, and Reviewed can be missing without the operator being able to tell "none ran" from "forgotten". Two earlier changes made this worse. Round 2 (#8) pointed the README at the charter instead of explaining the layout, which left a first-time operator with no key to it. Round 13 (#5) rebuilt the sample with real runs but put them all on one line, against the README's own "one item per line". Every charter change below fits the bound: applied together in a scratch copy, they bring the charter from 17,985 to 17,986 characters, `python3 scripts/lint_skills.py --update` then `python3 scripts/lint_skills.py` gives `skills ok`, and `python3 scripts/check_refs.py` gives `references ok`.

### 1. Lines holding several items run them together, so the report can't be skimmed
- Where: plumb/skills/plumb/SKILL.md:47 (Form); plumb/README.md:47 ("one item per line") against plumb/README.md:59; plumb/skills/plumb-auto/SKILL.md:32; plumb/skills/plumb-plan/SKILL.md:34.
- Problem: Form nests only "anything else" under a line. It never says that a line with several items gives each item its own line. The Verified template (`<V1, V2, … in Evidence's form>; each new test: …`) and the shipped sample both run every item inline. README line 59 is one bullet of 778 characters: three runs, two `sed` round trips and two new-test notes. An operator hunting for V3, which Decided cites, has to read the whole line. The other multi-item lines get worse with real work. plumb-auto's Done lists the branch, the base, the worktree, every commit and every removal command. The plan's Goal holds the problem, the signal, O1…On, the quality targets and the non-goals. Decided holds every choice. The README promises "one item per line" and nothing in the charter delivers it.
- Authority: Nielsen, "How Users Read on the Web" (NN/g, 1997): 79% of users scan and only 16% read word by word, and bulleted lists are the first device that measurably raises usability. Google developer documentation style guide, "Lists": use a list for parallel items rather than running them in a sentence.
- Proposal: in Form, replace "never a bold paragraph, anything else nested under the line it belongs to." with "never a bold paragraph; a line holding more than one item gives each as a bullet nested under it." Make the same change to the README sample: V1, V2 and V3 become nested bullets under Verified, and the two new-test notes become nested bullets after them. (Room: see the cuts listed in finding 4.)

### 2. Text waiting for a yes has no fixed place or form, and a posted review is approved unseen
- Where: plumb/skills/plumb/SKILL.md:47 ("code blocks only for code and output") and :50 (Unsendable text); plumb/skills/plumb-review/SKILL.md:22; plumb/skills/plumb-ship/SKILL.md:32; plumb/skills/plumb-jira/SKILL.md:12.
- Problem: three skills each put a draft somewhere different. Ship puts review replies "under Waiting on with the reply ready to post". Jira asks the yes "with the text whole, in its markup" and says nothing about where it goes. Review says "the reply gives the review complete", and then posts a different text: unnumbered, Reviewed dropped, labels rewritten into Conventional Comments, findings split between line comments and the body. The charter covers only text that "can't" be sent. Meanwhile Form bans code blocks for anything but code and output, so a pull request description or issue body shown for a yes renders in the terminal. Its `##` and `**` disappear when copied, and the operator can't see the markup the yes covers. The review case breaks charter line 10: a yes approves "a named step as it was shown", but the posted review was never shown.
- Authority: CommonMark spec 0.31.2, §4.5 Fenced code blocks: the content is literal text, not parsed as Markdown. Charter line 10, the definition of a yes.
- Proposal: replace the Unsendable text bullet with "- **Text to send:** Text awaiting a yes, or that you were told to send but can't, is given whole under Waiting on, nested under the item that asks for it, fenced in its destination's markup." In Form, change "code blocks only for code and output" to "code blocks only for code, output and text to send". In plumb-review's Output, add that the text to be posted (its body and each line comment with its location) is that Text to send. The reply stays the review the operator reads.

### 3. The yes requests the operator must answer aren't numbered
- Where: plumb/skills/plumb/SKILL.md:49 (Numbering); plumb/README.md:54 (the sample's "Waiting on: a yes to commit").
- Problem: Numbering lists "a choice, an assumption, a question, a finding, a suggestion". It leaves out the item an operator answers most often: a yes for a named step. A plumb-auto run that stops with a push, a proposed record's acceptance and an unaccepted risk under Waiting on gives three unnumbered requests. "Yes to all but the push" then has to be typed in prose, and an approval that doesn't name the step as shown isn't a yes under charter line 10. The README tells the operator they answer "by number", which isn't possible for the line that blocks the work.
- Authority: Nielsen's usability heuristic 6, "Recognition rather than recall" (NN/g, 1994). Charter line 10, under which a yes names the step it approves.
- Proposal: in Numbering, replace "(a choice, an assumption," with "(a yes asked, a choice, an assumption,". In the README sample, number the Waiting on item.

### 4. Numbered items have no title, so a skimmer reads every item whole and plumb-auto's records point at nothing
- Where: plumb/skills/plumb/SKILL.md:49; plumb/skills/plumb-auto/SKILL.md:19 ("under the same short title the report uses").
- Problem: plumb-auto records each assumption in commit bodies "under the same short title the report uses, so `git log --grep` finds every one". But no format defines a title for a report item. An agent invents one in the commit and none in the report, or a different one in each. Once the reply's numbers are gone, the operator can't find the commit that rested on Assumed 4. A skimmer also has to read every Decided and Assumed item whole to find the one to overturn, since none opens with what it is about.
- Authority: Nielsen, "F-Shaped Pattern for Reading Web Content" (NN/g, 2006, updated 2017): readers take the first words of each line, so lines are front-loaded with the information-carrying words. Conventional Comments: each comment opens with a label and a subject a reader can scan.
- Proposal: in Numbering, replace "is numbered in one sequence through the reply, never restarting per line;" with "is numbered in one sequence through the reply and opens with a short title any record of it repeats;". Room for findings 1 to 5 together, each cut either a rationale or a repeat of words beside it:
  - "so the sentence holds alone" (Order)
  - "so each fact has one place" (Labels)
  - "never a cut view or a paraphrase", which repeats "in the run's own words … from its complete output" (Evidence)
  - "never restarting per line", which repeats "one sequence" (Numbering)
  - "(review, suggestion, audit item)" (Findings)
  - "(plumb-operate for its signals and alerts)" at line 38, since Owners already routes an alert to plumb-operate

  Net: 17,986 characters, lint passing.

### 5. A missing Reviewed line can mean "none ran" or "forgotten", and the sample omits it
- Where: plumb/skills/plumb/SKILL.md:47 ("Leave out a line with nothing to say") against :63 ("or that none ran"); plumb/README.md:47 and :51–61.
- Problem: the Reviewed template says to state "that none ran". Form says to leave out a line with nothing to say. The shipped sample takes the second reading and has no Reviewed line, though the README two paragraphs above says the report gives "who reviewed it (Reviewed)". An operator reading a report with no Reviewed line can't tell an unreviewed change from a reviewed one whose line was dropped. That is the fact they need before merging, and the one a control asks for.
- Authority: NIST SP 800-218 (SSDF 1.1), PW.7.2: perform code review and record and triage its results. A record that can't tell "not reviewed" from "omitted" records neither.
- Proposal: in Form, replace "(Blocking: none)" with "(Blocking: none; Reviewed: none ran)". Add `- **Reviewed:** none ran; a review in a fresh session, given only the request and the diff, is offered` to the README sample.

### 6. Several skills spread what they add to the report through their prose, and some Output sections contradict the charter
- Where: plumb/skills/plumb-operate/SKILL.md:24 (Done and Verified, in the middle of the change section); plumb/skills/plumb-ship/SKILL.md:42 (Done, at the end of the releases section); plumb/skills/plumb-debug/SKILL.md:27 (step 8); plumb/skills/plumb-refactor/SKILL.md:17; plumb/skills/plumb-jira/SKILL.md:39; plumb/skills/plumb-explain/SKILL.md:21 (Decided, Suggestions, Assumed, out of the charter's order); plumb/skills/plumb-audit/SKILL.md:51 (`Verified: <command> → <result>`, a single run with no letters).
- Problem: every skill opens by saying it "ends in its Output, else the charter's report". For eight of fourteen skills, what they add to that report sits elsewhere, under whatever section the topic falls in. An agent writing ship's report for a plain commit has to have read to the end of "Changelogs and releases" to find what Done must hold. An operator learning what a deploy report gives can't find it under any Output heading. Where an Output section does exist, the literal template wins over the charter. Explain's prose order puts Suggestions before Assumed. Audit's template gives one unlettered run, so its findings can't cite V letters as the charter requires.
- Authority: Diátaxis, "Reference": structure that mirrors the thing described and is the same everywhere, so a reader knows where to look. Charter rule 9, one home per fact.
- Proposal: add to plumb-docs' skill-writing sentence (Agent records, after "a body of only what an agent can't infer"): "; what a skill adds to the charter's report sits in its last section, Output, as the charter's label lines in the charter's order, each giving only what it adds". Then move operate:24, ship:42, debug step 8, refactor step 4 and jira:39 into Output sections. Put explain's lines in the charter's order. Change audit's Verified to `<V1, V2, … in the charter's Evidence form>`.

### 7. A pull request's "Read first" is a heading with no defined content
- Where: plumb/skills/plumb-ship/SKILL.md:26; plumb/skills/plumb/SKILL.md:45.
- Problem: every other `##` heading in ship's list says what it holds. "Read first" says nothing. The charter knows it only as a pull request's head line. The phrase is defined nowhere: only Done's "the file:line to read first" comes close, and pull requests have no Done. Agents fill it with a summary, a file list or a link to the plan, so a reviewer moving between plumb's pull requests finds a different thing under the same heading each time. The format's point is to send the reviewer to where the change's logic lives.
- Authority: Google Engineering Practices, "Navigating a CL in review", step 2: "Find the main part of this change and look at it first", which the description should make findable. The same guide's "Writing good CL descriptions".
- Proposal: in ship's list, replace "Read first," with "Read first (the file:line where the change's logic starts and what to judge there before the rest),".

### 8. The README gives a first-time operator no key to the report
- Where: plumb/README.md:47 and :63.
- Problem: since round 2 the README sends the operator to the charter's Output for what each label holds. That is a 1,100-character agent instruction per bullet, full of placeholders. The README never says what Waiting on, Why, Risk and way back or Unchecked hold. It doesn't say that numbers are answers and letters (V1, O1, S1, T1) are citations, though its sample uses both. Its reading advice ("Read Decided, Assumed and Suggestions first") skips Waiting on, the only line that blocks the work. A new operator sees "Waiting on: a yes to commit" last, or not at all. Round 2 removed the restatement because it drifted out of date. That is a reason to check it against the charter, not to leave it out.
- Authority: Nielsen's usability heuristics 2, "Match between the system and the real world", and 10, "Help and documentation" (NN/g). Diátaxis, "Explanation" versus "Reference": the operator's page explains, the charter is the reference.
- Proposal: replace README lines 47 and 63 with a list in the charter's order, one plain clause each:
  - the format's head lines (Done: what now exists, what's left, where to start reading; or a plan's Goal and Steps, a review's Verdict, Intent and Blocking, an audit's Fix first, Delete and Tests)
  - Waiting on: what the work needs from you, each yes and question numbered, with any text to post under it
  - Why: what is wrong or missing without it
  - Decided: each choice, the strongest alternative and why
  - Assumed: each reading taken without asking, and what changes if it's wrong
  - Risk and way back: what could break once shipped, and how it's undone
  - Verified: the runs, lettered so other lines cite them
  - Reviewed: who reviewed it independently, or that no one did
  - Unchecked: what nothing run exercised
  - Suggestions: ranked, yours to take or leave

  Follow it with: "Numbers mark what you can answer; letters (V1, O1, S1, T1) mark what other lines cite. Read Waiting on first: nothing moves until you answer it. Then Decided, Assumed and Suggestions, answering by number." Add a check to scripts/check_refs.py that fails when the README's label order differs from the charter's Labels list.

### 9. What works on which host is spread across four sections, so a Codex or Copilot operator can't tell what protects them
- Where: README.md:28, :34, :64–65, :76.
- Problem: the answer to "which of plumb's guards run on my host" is scattered across four places. The loading paragraph (:28) says "the hold works in Claude Code; on Copilot CLI it does nothing (see below), and on Codex it is untested". The commit-check paragraph (:34) says "in Claude Code; untested elsewhere". The Codex section (:65) says the hooks run once trusted, none has run yet, and the push reminder reads an undocumented transcript. The Copilot paragraph (:76) says five things do nothing or are untested. An operator on Copilot CLI has to read every section and work out for themselves that the commit check works there but the hold, the per-request reminder and the push reminder don't. That is the very fact settled point 4 asks every format to hold to, and it has no single place.
- Authority: MDN's browser-compatibility tables, the established form for one feature across several runtimes: a feature × host grid with "yes / no / untested / needs a step" and a footnote per cell. Diátaxis, "Reference".
- Proposal: put a table under "How plumb gets loaded" and cut the per-host status sentences from :28, :34, :65 and :76, keeping each host's install and setup steps in its own section. Columns: Claude Code, Codex, Copilot CLI. Rows:
  - session index
  - per-request reminder
  - held first edit, commit or push
  - commit check (local)
  - commit check (connector)
  - push reminder
  - end-of-turn credit check
  - agents

  Each cell reads works, does nothing, untested, or needs a step, with a footnote where it needs more.
