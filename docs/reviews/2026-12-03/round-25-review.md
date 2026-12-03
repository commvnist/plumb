# Round 25 review: small-model robustness

Read at bcc5687. Lens: instruction clarity for Haiku 5.5-class models, nested clauses and ambiguity, plus the open numbering and bold-paragraph gaps.

**Verdict.** Eight Haiku 5.5 sessions on this branch's text show the reply format holding better than it did at 5ee2d90 in reports, reviews and commits: no AI trailer, labels written as bullets, and each line's items numbered from 1 as round 5 now defines it. Three problems remain:
- Explanations still set their labels as bold paragraphs (2 of 2).
- The reviewer that round 1 made mandatory never ran in a fix session (2 of 2). One reply offered it as optional "since this is a small change".
- Waiting on was misplaced or missing in 3 of 4 change reports.

Each problem traces to specific text: a pointer to another skill's step where an instruction should be, a template that hides what the format requires, or a body description that invites headings. Each can be fixed by replacing words rather than adding them.

**Evidence base.** Each sample is one fresh session, made by this command:

```
MODELS=claude-haiku-5-5 python3 docs/reviews/2026-12-02/samples/run_samples.py '{"h1": ["bcc5687", "<dir>"], "h2": ["bcc5687", "<dir>"]}' <out> bf-small-report-layout,bf-small-explain,bf-medium-review-layout,bf-small-ship
```

`<dir>` holds `git archive bcc5687 plumb`. That gives 2 runs for each of the 4 cases, 8 replies in all. Format counts come from `python3 docs/reviews/2026-12-02/samples/measure.py <files>`. The replies are saved beside this file in `round-25-samples/<case>/haiku-5-5-h{1,2}.md`, and are cited below as S-<case>-h<n>.

Counts are given as k of n, from one arm only (HEAD). They show that an output occurs, not that a wording caused it (CONTRIBUTING:19). Where a 5ee2d90 sample exists for the same case, it is compared.

### 1. The reviewer is skipped in fix sessions, because the instruction reaches the session only as a pointer, with an exit

- **Where:**
  - plumb/skills/plumb-debug/SKILL.md:27 (step 8)
  - plumb/skills/plumb-refactor/SKILL.md:17 (step 4)
  - plumb/skills/plumb-build/SKILL.md:18 (step 7)
  - plumb/skills/plumb/SKILL.md:61 (the Reviewed template)
  - plumb/README.md:58
- **Problem:** Both bf-small-report-layout sessions loaded plumb-debug, plumb-test and plumb-build and had the Agent tool, yet both report `Reviewed: none ran`. S-report-h1 adds: "This is a small change; an independent review can run if you want one". That offers the operator the size exemption round 1 removed. The three Haiku report samples at 5ee2d90 also said "none ran", so round 1's change has not changed what Haiku does. Three things in the text cause this:
  - plumb-debug's step 8 says only "Have it reviewed as plumb-build's step 7 says". CONTRIBUTING:13 itself says "a pointer inside a step … is not a load point, and agents pass it by".
  - plumb-build step 7 runs to about 330 words. Its action, "send it to the plumb-reviewer agent", is the fourth clause of the first sentence, and a shell incantation and three exit conditions follow it.
  - The Reviewed template ends "or that none ran", and README:58 says "or that no one did". Both present a skipped review as an ordinary value of the line. The charter's agents paragraph allows it only with `plumb agents: off` or when no agent can start.
- **Authority:**
  - Anthropic, "Claude prompting best practices: be explicit with your instructions" (docs.anthropic.com, read 2026-12): models follow what is stated, not what a reference implies.
  - Anthropic, "Skill authoring best practices: avoid deeply nested references" (docs.anthropic.com, read 2026-12): referenced content may be only partly read.
  - CONTRIBUTING:12–13: plumb's own rules, "One instruction per sentence" and "a pointer inside a step … agents pass it by".
- **Proposal:** Make sending to the reviewer the step's own first instruction, and close the exit.
  - Replace plumb-debug step 8 with: "**Send the change to the plumb-reviewer agent** before reporting, whatever its size, by plumb-build's step 7 protocol; then **report** as Output says." Replace plumb-refactor step 4 the same way.
  - Open plumb-build step 7 with one imperative: "Send every change, whatever its size, to the plumb-reviewer agent before reporting, after reading the diff itself as its reviewer." Nest the rest of the step under it as sub-bullets, one instruction each, in this order: what to send; the round loop; the reviewer's questions; a finding still standing after round two; the reviewer's Suggestions; the state judged, with its shell line.
  - In the Reviewed template (charter:61), replace "; or that none ran" with "; or that none ran, and which case of the agents paragraph stopped it". This adds 46 characters, paid for by finding 2.
  - In README:58, replace "or that no one did" with "or, where no reviewer agent could start or agents are off, that none did".

### 2. The report template hides what the format requires, so Haiku misplaces lines, drops them and invents labels

- **Where:** plumb/skills/plumb/SKILL.md:52–63 (template), :45 (Form's exception), :43 (Labels)
- **Problem:** The charter states the line order in Labels' prose, and states which lines always appear in a clause at the end of Form. The template, which a small model copies, shows neither. The samples:
  - S-ship-h1 put Waiting on after Suggestions, as a bold paragraph `**Waiting on:**`.
  - S-ship-h2 put Waiting on after Unchecked.
  - S-report-h2 left out both Waiting on and Reviewed, which Form requires.
  - S-report-h2 also invented a label, `- **New tests:**`, which Labels forbids ("adds none outside the list"). The template is the source: the Verified line ends `; each new test: <the wrong version> → <the failing line>`. That is a `Word:` pattern outside `<…>`, which CONTRIBUTING:12 says models read as a label.
- **Authority:**
  - Anthropic, "Prompting best practices: use examples" (docs.anthropic.com, read 2026-12): output follows the shape shown more reliably than a description of it.
  - CONTRIBUTING:12: no `Word:` pattern in a template.
  - Settled point 5: each fact in the same place every time.
- **Proposal:** Let the template carry the format. Four edits:
  - Replace "End every change with:" with "End every change with these lines, in this order:" (+28 characters).
  - End the Waiting on template with " (or none)" (+10).
  - Cut "; each new test: <the wrong version> → <the failing line>" from the Verified template (−63). Move its shape to plumb-test:18, which every code session now loads: "… reported under Verified as `<the wrong version> → <the failing line>`, only once it has been seen failing …".
  - Replace Form's "Leave out a line with nothing to say, except a change's Done, Waiting on and Reviewed and a review's Blocking, which say none where so." with "Leave out a line with nothing to say unless its template gives it a none." (−57). Done is never empty, Waiting on now shows "(or none)", Reviewed shows "none ran", and plumb-review's Blocking already reads "<findings, or none>".

  Net change: about −82 characters. That covers the additions in findings 1, 5 and 7.

### 3. Explanations still set labels as bold paragraphs: plumb-explain's Output invites body headings and cites a section that no longer exists

- **Where:** plumb/skills/plumb-explain/SKILL.md:23 (Output), :20 (step 6)
- **Problem:** This is the open bold-paragraph gap. measure.py counts 8 bold-paragraph labels in S-explain-h1 (`**Decided**`, `**Assumed**`, `**Verified**`, `**Unchecked**`, `**Suggestions**`, `**One check to run:**`) and 4 in S-explain-h2. Both arms at 5ee2d90 showed the same, so round 5's fix has not reached explanations. S-explain-h2 also renamed two labels: `**Choices the code made (none recorded)**` for Decided and `**Runs**` for Verified. Both samples bolded every trace step (`**T1**`) and the titles of numbered items, against Form's "bold marks nothing else". The text behind this:
  - Round 5's cause-level fix ("each part opened by a plain sentence") lives only in the charter's Order. plumb-explain's Output never says it.
  - That Output names two body parts, "the trace" and "the explained code's choices". Haiku gives each a bold heading (`**Trace …**`, `**Why the rounding is done this way**`) and carries the heading style on into the labelled lines.
  - "The charter's labelled lines follow, in its Form" points to the shape instead of stating it.
  - The body's "choices" and Decided's "choices this explanation made" use one word for two things. h2 merged the two.
  - The Output's last words cite "the charter's Findings form". Round 17 moved that bullet to plumb-review's Output, so the reference is dangling.
- **Authority:**
  - Anthropic, "Prompting best practices: control the format of responses; match your prompt style to the desired output" (docs.anthropic.com, read 2026-12).
  - CONTRIBUTING:11: one term per concept.
  - CONTRIBUTING:19: a claim in committed text names something that exists.
- **Proposal:** Replace plumb-explain's Output paragraph with:

  > Each part of the body opens with a plain sentence, never a heading or a bold line: first the trace, one step per hop (T1, T2, …), each a file:line and what it does with the case's values; then the reasons behind the explained code, each with its alternative and what decided it, cited to its record, commit or review thread, else marked (inferred). The labelled lines then end the reply, each a `- **Label:**` bullet from the charter's list and no other, bold on nothing else: Decided holds only choices this explanation made (its scope, its case); each claim the code doesn't show goes under Assumed; step 6's check under Verified or Unchecked; where the code could misbehave, under Suggestions, each in plumb-review's finding form.

  This adds about 20 words, outside the charter.

### 4. Three wordings have not stopped bold-paragraph labels; have the Stop hook plumb already runs catch them

- **Where:** plumb/hooks/check-reply.sh (the Stop hook), plumb/skills/plumb/SKILL.md:45 (Form)
- **Problem:** Three wordings have each left this failure standing:
  - "never a bold paragraph" (44cd458)
  - its restored sentence (b903135)
  - "bold marks nothing else" (round 5)

  Haiku still writes `**Label**` paragraphs in 2 of 2 explanations and 1 of 2 commit replies (S-ship-h1's `**Waiting on:**`). This is the failure settled point 5 names: an operator scanning for "- **Waiting on:**" misses the line. plumb already runs a Stop hook, check-reply.sh, that sends a reply back once when its quoted text breaks rule 19. The hook reads the reply on Claude Code, Codex and Copilot CLI alike (`last_assistant_message`, else the transcript).
- **Authority:**
  - Claude Code docs, "Hooks guide": hooks give "deterministic control … ensuring certain actions always happen rather than relying on the LLM to choose to run them" (docs.anthropic.com/en/docs/claude-code/hooks-guide, read 2026-12).
  - CONTRIBUTING:15, "Fix the cause". After three wordings, the cause is a small model's prior toward headings, and wording has not moved it.
- **Proposal:** Add a second, independent check to check-reply.sh.
  - It fires on a line outside quoted text that starts with a bold label from the charter's list: `^\*\*(Done|Waiting on|Why|Decided|Assumed|Risk and way back|Verified|Reviewed|Unchecked|Suggestions|Verdict|Intent|Blocking|Questions)\b[^*]*\*\*`.
  - It continues the turn once with: "plumb: the labelled lines are bullets, `- **Label:**`, in the template's order; send the whole reply again in that form." It stays one-shot through `stop_hook_active`.
  - Add tests: S-explain-h1's reply must be held (this test fails on the current script), and S-report-h1's must pass.
  - Cost: a second reply, only when the rule is already broken. The charter's text is unchanged.
  - Order and missing lines are left to the template (finding 2). A hook would need to know the reply's kind to judge them, and it can't read that reliably.

### 5. A line's only answerable item goes unnumbered, and commit replies drop run letters

- **Where:** plumb/skills/plumb/SKILL.md:48 (Numbering), :60 (Verified template)
- **Problem:** Under per-line numbering, every line with several items was numbered correctly in these samples. Lines with one item were not:
  - S-ship-h1's Assumed is one bare sentence, with no number and no title, so the operator cannot answer "Assumed 1".
  - S-explain-h2's Assumed is an unnumbered bullet.
  - Both commit replies dropped run letters: S-ship-h2 lettered 0 of its 3 Verified items, and S-ship-h1 lettered 1 of 2. Nothing in those replies can cite a run by letter.

  The template shows "1. <title>", which reads as the first of several items. measure.py's "one sequence" column is also stale since round 5. It reports `one sequence no` for 7 of these 8 replies, which are numbered as the charter now asks.
- **Authority:** Anthropic, "Prompting best practices: be clear and direct" (docs.anthropic.com, read 2026-12): state the edge case. Settled point 5.
- **Proposal:**
  - In Numbering (charter:48), replace "is numbered from 1 under its line" with "is numbered from 1 under its line, a line's only item too" (+23).
  - In the Verified template, replace "<V1, V2, … in Evidence's form>" with "<each run lettered V1, V2, … in Evidence's form>" (+17). Finding 2's net cut covers both.
  - In the measure owed at owed.md:32, replace the one-sequence column with a per-line check.

### 6. Most of the text a small model must act on sits in long single sentences, against CONTRIBUTING's own rule

- **Where:**
  - CONTRIBUTING.md:12
  - plumb-ship:36 (263 words)
  - plumb-jira:35 (238 words)
  - plumb-ship:18 (226 words)
  - plumb-audit:10 (190 words)
  - plumb-review:17 (180 words)
  - plumb-build:18 (step 7)
- **Problem:** Round 12 adopted CONTRIBUTING:12's rule: "A sentence gives one thing to do … a rule that grows a clause is split". Shipped skills and agents still hold 73 sentences over 70 words, counted by a split at `.`/`;` before a capital. The behaviours that failed in this round sit in such sentences:
  - the reviewer action (finding 1)
  - the lines that always appear (the end of Form)
  - the new-test shape (end of the Verified template line)

  plumb-ship:18 puts the Conventional Commits header rules, the rule a commit session uses most, after about 150 words of staging, signing and trailer clauses. Both commit headers were right here, so this is a risk, not yet a failure. The risk is in the release, changelog and tracker sentences no sample case reaches, and in each clause every review round adds. Round 12 declined a sentence-length lock because a lock "rubber-stamps" the long sentences already there. Nothing replaced it, so the principle has no check.
- **Authority:**
  - CONTRIBUTING:12.
  - Anthropic, "Skill authoring best practices: use workflows with clear steps for complex tasks" (docs.anthropic.com, read 2026-12).
  - US Federal Plain Language Guidelines (rev. 1, 2011), "Write short sentences".
- **Proposal:** Check the rule on new text without exempting old text.
  - Add a check to `scripts/lint_skills.py` that fails any skill or agent sentence over 70 words that differs from main. Find changed sentences as `_fast/affected.py` already does. Keep no exemption list, so every sentence a round touches gets split.
  - Split build step 7, review step 4 and ship's commit paragraph as finding 1 shows: the action first, as one imperative, then its conditions as nested bullets.
  - Add to CONTRIBUTING:12: "`scripts/lint_skills.py` holds it for every sentence a change writes."

### 7. A clause about when a yes lapses reads two ways

- **Where:** plumb/skills/plumb/SKILL.md:10
- **Problem:** The clause is "it lapses if what it approves changes, or leaves the context, first". It parses two ways: either the yes leaves the context, or what it approves does. Its "first" also has no stated "before what". This sits in the paragraph every session reads before any other, and it decides whether a step may be taken. No sample in this round reaches a lapsed yes, so this is lower impact. A Haiku-class reader still has to guess here.
- **Authority:**
  - CONTRIBUTING:12: "actor named".
  - Anthropic, "be clear and direct" (as above).
- **Proposal:** Replace the clause with: "a yes lapses if, before its step is taken, what it approves changes or the yes leaves the context" (+18, from finding 2's surplus).

Sessions: 8 Haiku 5.5 sessions at bcc5687 (2 per case), saved in `round-25-samples/`. No Sonnet 5.5 sessions ran in this round, so every count above is Haiku's only.
