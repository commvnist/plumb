# Round 8 review: decisions and reversibility

Reviewed: branch claude/project-thread-crf3za at 0483df1, against the north star in brief.md. Lens: Decided, Assumed, decision records, the operator's power to overturn anything.

**Verdict.** Plumb names choices well, but it never shows the operator when that power to overturn runs out. Risk and way back gives one undo for one moment. A yes is asked without saying the step can't be undone. In an attended session, a choice that is expensive to reverse is built before the operator sees it. Decided and Assumed are the operator's only view of the choices, yet no independent reviewer checks them, and in the samples they are padded with steps that merely followed a rule. The branch itself declares plumb's public API, the decision that makes this release 2.0.0, with no decision record and with commit bodies that point to a record not yet in the repository. Plumb's own rules forbid both.

### 1. Risk and way back gives one undo for one moment, never the point past which the work can't be undone
- Where: plumb/skills/plumb/SKILL.md:61 ("and how it is undone or contained, or why it can't be"); plumb/README.md:54
- Problem: The template asks for a single way back. An undo depends on how far the change has gone: before push, after merge, after release, after data is written. The operator's power to overturn shrinks at each of those points, and the report never says where. Samples at the previous cycle's branch head show the failure:
  - In docs/reviews/2026-12-02/samples/branch/bf-small-report-layout/haiku-5-5-branch-run3.md:25 and run4.md:21-24, `parse_price`'s exception changes from `InvalidOperation` to `ValueError`, and each run says "Revert the commit to undo". Once that ships, a revert is itself a second breaking change for callers that moved to `ValueError`.
  - bf-small-ship/haiku-5-5-branch-run4.md:23 gives `git reset --hard HEAD~1` as the way back. That command also throws away any uncommitted work in the tree, and nothing in the reply warns about it.
  - Only 1 of the 5 ship replies (haiku-5-5-branch.md:24: "`git reset --soft HEAD~1` before pushing, or revert after") gives the undo stage by stage. The model can do it; the template doesn't ask.
- Authority:
  - Google, *Site Reliability Engineering* (2016), ch. 1 "Introduction", Change management: "rolling back changes safely when problems arise".
  - Humble and Farley, *Continuous Delivery* (2010), ch. 12 "Managing Data": a rollback stops undoing anything once the new version has written data.
  - J. Bezos, 2015 Letter to Shareholders: "one-way door" (Type 1) decisions. Their cost is that they can't be walked back, so they need to be visible as such.
- Proposal: In the Risk and way back template, replace "and how it is undone or contained, or why it can't be>" with "and how it is undone or contained at each point it will pass (merge, release, data written), what that undo discards, and past which point it can't be>". Align plumb/README.md:54 ("what could break once shipped, how it's undone at each stage, and where that stops"). Charter cost +97 characters; the cuts are listed at the end.

### 2. The branch declares plumb's public API, an expensive-to-reverse decision, with no decision record, and its commit bodies cite a record that doesn't exist at their commit
- Where: CONTRIBUTING.md:24 ("plumb's public API, for Semantic Versioning, is whatever a user's own files or requests can depend on ..."); CONTRIBUTING.md:19; plumb/skills/plumb-ship/SKILL.md:36; plumb/skills/plumb-ship/SKILL.md:20; commits 9b1a9e7 and 0483df1
- Problem: Plumb's own rules require a record here.
  - A choice that is expensive to reverse "gets a decision record, by plumb-plan" (charter :69).
  - Plumb's records follow plumb-plan (CONTRIBUTING:19).
  - plumb-ship:36 makes a version declaration rest on "a decision record its owner accepts", and has what a public API holds asked before the first release that rests on it.
  - The API declaration is the costliest choice on this branch. It makes this branch release 2.0.0, and it makes every later step renumbering a major release.
  
  Yet it landed as a sentence inside CONTRIBUTING's release paragraph, and no ADR records it. The alternative it beat ("declaring step numbers not API", round-04-05-06-triage.md, Round 4 item 2) exists only in a file outside the repository. CONTRIBUTING:24 also cites "the accepted versioning record" (ADR 5). ADR 5 defines no public API, so the branch changes how an accepted record is applied without a superseding record.

  The commit bodies have the same gap:
  - 9b1a9e7's body says "The triage, with each finding's authority and decision, is in the review record".
  - At that commit (and at HEAD), docs/reviews/2026-12-03/ is untracked and holds only samples/measure.py and samples/run_samples.py.
  - Neither body has a Decided paragraph naming the alternative each choice beat (plumb-ship:20: "whole without any link it cites"; CONTRIBUTING:15: "a present-tense claim in committed text names something that exists at that commit").
  
  A reader of `git log` at 0483df1 can't learn why step numbers became API, or overturn it.
- Authority:
  - MADR 4.0.0 (adr.github.io/madr, template): status, decision-makers, Considered Options, Consequences, More Information.
  - M. Nygard, "Documenting Architecture Decisions" (2011): architecturally significant decisions are recorded so later readers neither blindly accept nor blindly reverse them.
  - Semantic Versioning 2.0.0, item 1: "Software using Semantic Versioning MUST declare a public API".
- Proposal:
  - Add docs/adr/0022-plumbs-public-api-for-versioning.md in MADR form, status proposed, with these options: names and triggers only; plus labels and formats; plus cited step numbers and section names. The outcome is the last option. Its Consequences say this release is 2.0.0, and that reversing the decision later means a major release that narrows the API. More Information names what reopens it, for example user instruction files found not to cite step numbers.
  - Change CONTRIBUTING:24's declaration so it states the rule and links the record.
  - Commit the round reviews and triages to docs/reviews/2026-12-03/ with each batch, as the 2026-12-02 cycle did.
  - Give the squash body a Decided paragraph for each of the branch's costliest choices: review on every change, per-line numbering, the public API.
  - Under plumb-plan:21 and plumb-auto:10, a merge that carries a proposed record asks its owner to accept it in the same yes, and delegation can't stand in for that (plumb-auto:19). The final merge report should carry this one acceptance rather than mark the record accepted on the owner's behalf. A record that claims an acceptance its decision-maker never gave would be false.

### 3. In an attended session, a choice that is expensive to reverse is built before the operator sees it; under plumb-auto the same choice stops
- Where: plumb/skills/plumb/SKILL.md:69 ("also gets a decision record, by plumb-plan"); plumb/skills/plumb-build/SKILL.md:13; plumb/skills/plumb-plan/SKILL.md:15 ("land its record in the diff that makes the choice")
- Problem: plumb-build step 2 sends work to plumb-plan only when it is too big, or adds a trust boundary, a privilege or stored personal data. It doesn't send a choice the charter gives a decision record: a stored shape, a wire format, a public contract, a hosted dependency. The charter frames the record as an extra artifact ("also gets"), not as a decision to put first. In a build session, an agent asked to "store user preferences" can therefore pick the table layout and the serialisation, write a proposed ADR, and build and test the whole diff. Only then does the operator see Decided 1, and overturning it redoes the entire diff. Under plumb-auto, where the operator is away, step 4 stops at exactly this question (plumb-auto:19: "A reading whose wrong guess would be expensive to undo ... is a question for the operator"). The attended session gives the operator less say than the unattended one.
- Authority:
  - J. Bezos, 2015 Letter to Shareholders: Type 1 decisions "must be made methodically, carefully, slowly, with great deliberation and consultation", and Type 2 decisions should not be.
  - MADR 4.0.0: status "proposed" exists so stakeholders decide before the decision is acted on.
  - Google design-doc practice (M. Ubl, "Design Docs at Google", 2020): the design is agreed before the expensive implementation starts.
- Proposal:
  - In charter :69, replace "also gets a decision record, by plumb-plan;" with "is decided by plumb-plan, with its record;" (−1 character). plumb-plan's own "A plan is a proposal ... waits for a yes" then holds the build.
  - In plumb-build step 2, after "a kind of stored personal data", add ", or making a choice the charter gives a decision record".

### 4. No reviewer checks Decided and Assumed, the operator's only view of the choices (complements round 7 finding 3)
- Where: plumb/agents/plumb-reviewer.md:4 ("never the author's summary, reasoning or concerns"); plumb/skills/plumb-build/SKILL.md:18; plumb/skills/plumb-review/SKILL.md:14, :18
- Problem: Round 7 finding 3 proposes sending the reviewer the report's claims (Verified, Why, Risk and way back) to repeat. That proposal leaves out Decided and Assumed, and those lines are the list the operator overturns from. For uncommitted work, review step 1's "the change's own description and commit bodies ... as the change's record" covers nothing, so no one checks for three failures that hide a choice:
  - a choice the diff makes that Decided omits;
  - an "over X" naming a weaker alternative than the strongest;
  - an Assumed reading the code shows false.
  
  For example, Haiku run3 (bf-small-report-layout/haiku-5-5-branch-run3.md:21-25) changes a public exception type, and its Decided item gives no strongest alternative. The north star's "every choice names what it beat and why" then rests on the author's word alone.
- Authority:
  - Google eng-practices, "Navigating a CL in review", Step One: "Look at the CL description and what the CL does in general".
  - MADR 4.0.0 "Considered Options": a decision is judged against its strongest alternatives.
- Proposal: Extend round 7's wording to cover Decided and Assumed:
  - In plumb-reviewer's description, after "never the author's summary, reasoning or concerns", add "beyond the change's record: its commit bodies and description, or for uncommitted work the report's lines as drafted, read only after the review states its own reading (plumb-review step 1)".
  - In plumb-review step 5, replace "then the record (messages, description and changelog)" with "then the record (messages, description, changelog, and the report's lines it was sent: a choice the change makes that Decided doesn't name, a stronger alternative than the one named, or a reading the code shows false, is a finding)".

### 5. Decided lists rule-following instead of open choices, and never says what rests on a choice
- Where: plumb/skills/plumb/SKILL.md:59; plumb/README.md:52, :86
- Problem: "Each choice a reviewer could have made differently" lets in anything a reviewer could have done differently, including what the request, the project's rules or plumb already fixed. The samples list that compliance as Decided:
  - bf-small-ship/haiku-5-5-branch-run2.md:21: "Keep amounts as `Decimal`, as `CONTRIBUTING.md` requires".
  - run2.md:22: a branch name "following the charter's branch rule".
  - haiku-5-5-branch.md:21: a Conventional Commits subject.
  
  Meanwhile, run3.md:24 files a rule given way to, the dropped co-author trailer, under Assumed, where Precedence (:10) puts it under Decided. The operator scanning Decided to overturn something wades through choices that weren't open. Decided also gives "where it sits" but not what was built on the choice. The challenge paragraph (:73) redoes "all that rested on it", but only Assumed records that ("where the work rests on it"; plumb-auto:24 tracks commits per assumption only), so the cost of overturning a decision stays hidden.
- Authority:
  - MADR 4.0.0, "Considered Options": a decision exists only where more than one option was open.
  - ISO/IEC/IEEE 42010:2011, 5.8 "Architecture rationale": a decision is recorded with its alternatives and the elements it affects.
- Proposal: Replace Decided's placeholder "<each choice a reviewer could have made differently, where it sits, costliest to undo first: the strongest alternative and what decided it, citing its run or line, else marked a judgment; its record, if any>" with "<each choice the request, the project's rules and plumb left open, costliest to undo first: where it sits and what rests on it, the strongest alternative and what decided it, else marked a judgment; its record, if any>". Numbering (:49) already requires the citation, so "citing its run or line" goes. This is +11 characters. Change plumb/README.md:52 and :86 to "each choice left open" to match. In plumb-auto:24, replace "Each assumption in the state lists" with "Each assumption and choice in the state lists".

### 6. A yes is asked for a step that can't be undone without saying so; only plumb-operate requires it
- Where: plumb/skills/plumb/SKILL.md:10 ("A yes is the operator's own words in this session approving what was shown"); :57; plumb/skills/plumb-operate/SKILL.md:14 ("a step with no way back needs a yes that names that")
- Problem: The informed-yes rule exists only for live systems. Rule 2's other steps are often one-way:
  - Publishing a package version is permanent. PyPI never accepts a reused filename, and npm never accepts a republished version.
  - A posted comment or tracker transition sends notifications that can't be recalled.
  - A pushed tag can trigger a release workflow.
  - A security fix's public commit discloses the hole.
  
  A Waiting on item reading "1. Publish 2.3.0: plumb-ship, yes to upload" gets a yes. If the artifact is wrong, the only way out is to yank it and publish 2.3.1. The operator approved without knowing that.
- Authority:
  - Nielsen Norman Group, "10 Usability Heuristics for User Interface Design", heuristic 5, Error prevention: confirm before users commit to an action that has consequences.
  - PyPI help, "file name reuse": a filename can't be reused even after deletion.
  - npm docs, "npm Unpublish Policy": a published version number can never be reused.
- Proposal: In charter :10, replace "approving what was shown (one step," with "approving what was shown, a step that can't be undone shown as one (one step," (+42 characters). In plumb-operate:14, cut "and a step with no way back needs a yes that names that", which the charter now holds.

### 7. An answer taken by delegation is a choice, but plumb-auto files it under Assumed
- Where: plumb/skills/plumb-auto/SKILL.md:19 ("lists it under Assumed as taken by delegation with what the other answer would have built")
- Problem: A question the operator delegated, such as "SQLite or Postgres?" or this cycle's "declare step numbers as API?", is answered by the run choosing an option. That is a choice made on the operator's behalf, not a reading taken as true. Filing it under Assumed has two effects:
  - Assumed's shape (support, what changes if wrong) has no slot for the strongest alternative or for what decided it, so the delegated choice loses the "what it beat and why" the north star requires.
  - An operator back from a delegated run looks under Decided for what to overturn and misses every delegated answer.
- Authority:
  - MADR 4.0.0, front matter "decision-makers": who made a decision is part of its record.
  - ISO/IEC/IEEE 42010:2011, 5.8: decisions are recorded with their rationale and the alternatives considered.
- Proposal: In plumb-auto step 4, replace "lists it under Assumed as taken by delegation with what the other answer would have built" with "lists it under Decided as taken by delegation, in Decided's form, the answer not taken as its alternative with what it would have built". Keep Assumed for readings.

### 8. Rejecting a proposed record leaves the code that implements it in the diff
- Where: plumb/skills/plumb-plan/SKILL.md:21 ("A merge that carries a record still proposed asks its owner to accept or reject it in the same yes; a rejected record is kept, marked rejected with the owner's reason, never deleted.")
- Problem: The text says what happens to the record on rejection but not to the code built on it. A Haiku-class agent that hears "reject ADR 7, merge the rest" marks the record rejected and merges the diff that implements the rejected decision. That is the opposite of the owner's word, and the charter's challenge paragraph is never invoked.
- Authority:
  - MADR 4.0.0, status "rejected": the decision is not taken.
  - plumb/skills/plumb/SKILL.md:73: a choice overturned "is redone with all that rested on it".
- Proposal: After "never deleted", add "; rejecting it overturns its choice, so what rests on it is redone (the charter's challenge paragraph) before anything merges".

### 9. Work that reads an accepted record never checks whether the assumptions it names still hold
- Where: plumb/skills/plumb/SKILL.md:69 ("work on what an accepted record decides reads it first"); plumb/skills/plumb-plan/SKILL.md:21 (More Information "naming the assumptions whose failure reopens it")
- Problem: Records now name their reopening assumptions, but nothing reads them against what the work finds. An agent working under "use SQLite: a single writer, under 1 GB" can find three writer processes in the code and still follow the record silently. The record is then obeyed exactly when its own text says it no longer applies, and the operator never learns that the decision is open again.
- Authority:
  - M. Nygard, "Documenting Architecture Decisions" (2011): records exist so a team knows when changed context means a decision should be revisited.
  - MADR 4.0.0, "More Information": when the decision should be realised and revisited.
- Proposal: In plumb-plan's Decision records, after "never detail that will change", add "Work under an accepted record that finds an assumption it names false says so under Waiting on with the evidence, proposing the superseding record; until that is accepted, the record stands." This is kept out of the charter for room.

### Fitting the charter
Findings 1, 3, 5 and 6 add 97 − 1 + 11 + 42 = 149 characters to 17,928, which gives 18,077. Three cuts change no behaviour:
- In Precedence (:10), cut " (correct before clear before small)". The opening paragraph states it. (−36)
- In rule 1 (:16), cut ", citing the search". Rule 13 already requires the search behind any claim that something is absent. (−19)
- In the agents paragraph (:75), cut ", and say you did despite the setting". The same paragraph already requires each agent's model to be named in the reply, so an agent started under `off` is reported anyway. (−37)

The result is about 17,985, measured by applying these replacements to the file at 0483df1.
