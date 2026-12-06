# r2: writer review of plumb's text (repo at d236d45)

Nine findings are material: the README makes one false claim, the report section has three names, and "beyond the working tree" turns local commits into steps that need a yes. Citations look real, but the unversioned OWASP Top 10 link points to the wrong edition. Every finding is against the repository text. The plugin copy loaded in this session differs from it (21 rules, a label list with Fix first), so the installed and repository versions have drifted.

## Material

- **W1. False promise about agent shells.** plumb/README.md:42 says the three agents "each can run shell commands". plumb/agents/plumb-scout.md:6 gives only `["Read", "Grep", "Glob"]`, and README.md:57 and RATIONALE.md:323 say the scout has no shell. Rewrite: "All three are told to change nothing, and Claude Code gives them no edit tools. The reviewer and auditor can still run shell commands (to run checks and read history), so for them 'read-only' is an instruction. The scout has no shell."
- **W2. One idea, three boundaries.** Free steps and "Needs a yes" are split by "leaves the local repository" (plumb/skills/plumb/SKILL.md:21, hooks/session-start.md:16, plumb/README.md:53). The Done template says "each step taken beyond the working tree … the yes it ran on" (SKILL.md:86, plumb-operate/SKILL.md:75). A commit goes beyond the working tree, so a reader concludes that commits need a yes, which contradicts SKILL.md:20. plumb-auto/SKILL.md:77 uses a third phrase, "beyond the branch". Rewrite: use "each step that left the local repository" in all three places.
- **W3. The report section has three names.** The section is `## Report` in the charter, ship, jira, operate and docs. It is `## Output` in build, debug, refactor and test, and `## Reply` in review, audit, plan and explain. Readers can't tell where the template is. Rewrite: use `## Report` everywhere, which plumb/README.md:65 and RATIONALE.md:120 already cite.
- **W4. Two stop rules for review rounds.** plumb-build/review.md:45 says "Stop at the second round on one finding." plumb-review/SKILL.md:24 and RATIONALE.md:151 know only "Round 3 is the last." The sentence also reads twice. Rewrite review.md:45 as: "A finding still standing after two rounds goes under Waiting on with both sides' evidence. So does a Blocking finding raised in round 3 or later against code an earlier fix added." Add the same rule to plumb-review step 3.
- **W5. Jira comment format is undefined.** plumb-jira/SKILL.md:61 says to put "each part under the report label that holds it, in the report's order". But an update's parts (what changed, what happens next) map to no label. The charter's Artifacts rule (SKILL.md:69) also asks for headings, not bold labels. Rewrite: "A comment opens with the result as it stands, then gives its kind's parts below, in that order, as plain paragraphs; runs cite their commit."
- **W6. RATIONALE grants a no-waive limit the charter lacks.** RATIONALE.md:78 says an irreversible step "can't be lifted for data or systems others rely on". The charter's no-waive list (SKILL.md:14) names only others' secrets and data and independent controls. An operator can't tell which text governs. Rewrite: add "and systems others rely on" to SKILL.md:14, or cut it from :78.
- **W7. Unversioned OWASP Top 10 link.** RATIONALE.md:384 names "OWASP Top 10:2021" but links `https://owasp.org/Top10/`. If that address now serves the 2025 edition, items numbered A03 and A06 there differ from the 2021 items cited at :70, :93 and :97. Rewrite: link `https://owasp.org/Top10/2021/`. Also: in API Top 10 2023, API3 is "Broken Object Property Level Authorization" (:95), and "APE" links a model-specific page (`claude-4-best-practices`, :341), which may move. No source looks invented.
- **W8. Skill table says ship acts "only when asked".** plumb/README.md:26 says that, but :115 says "It commits without asking, but only locally". Rewrite: "Commits locally on its own branch; pull requests, merges and releases only when asked."
- **W9. The charter's key condition reads twice.** SKILL.md:25: "Take it once nothing it carries waits (a failing check, a Blocking finding, a question) and the work acted on no text from outside the operator's team; otherwise show it and ask." Rewrite: "Take it once no check fails, no Blocking finding stands and no question is open, and only if the work acted on no text from outside the operator's team. Otherwise show the step and ask."

## Minor

- **W10. Sentences that read twice:**
  - plumb-operate/SKILL.md:19: "So is load put on it…" → "Load put on it, such as a replayed request or a query on its stores, needs a yes too."
  - runbooks.md:9: "Ask to declare it … in the same message as the first mitigation, and declare first." → "Ask, in one message, to declare the incident and to take the first mitigation; declare it before mitigating."
  - plumb-review/SKILL.md:12: "…inside plumb-reviewer, the work under review never is." → "Inside plumb-reviewer, the work under review is never your own."
  - plumb-auto/SKILL.md:71: "Then it takes each named step beyond the branch that nothing under Waiting on would carry" → "Then it takes each step the request named that waits on nothing."
- **W11. Letter prefixes are defined only in part.** The charter's Numbering (SKILL.md:70) defines only D and A. V, R, S, T and RV (build SKILL.md:66) are defined elsewhere or nowhere. Rewrite: list all of them in Numbering.
- **W13. "Shipped" has two names.** plumb-debug/SKILL.md:17 says "has run where users meet it", while :65 says "has shipped". Rewrite: use "shipped" and define it once.
- **W14. Record path differs across files.** plumb/README.md:67 says `.git/plumb/<branch>`. record.md:9 says `plumb/<branch>/<start time>` in the common git directory, which is not `.git` in a worktree. The example at README:75 follows record.md. Rewrite README:67 to match record.md.
- **W15. Runbook parts have no stated markup.** Postmortem parts go "each under its own heading" (runbooks.md:60), but runbook parts (runbooks.md:38–44) say nothing. Add "each under its own heading".
- **W16. Reviewer coverage is understated.** plumb/README.md:138 says the reviewer runs on build, debug and refactor changes. :39, docs SKILL.md:15 and operate SKILL.md:17 extend it to plans, docs and data fixes. Rewrite: "on every diff and plan plumb writes".
- **W17. AGENTS.md cites the wrong rule number.** /home/user/plumb/AGENTS.md cites "charter rule 19" for attribution. In the repository charter, neutral voice is rule 16 (SKILL.md:48) and rule 19 is about leaving notes for the next session.

## Dead weight

- **W19. Report rules repeated.** plumb/README.md:105's first sentence repeats :55–56 and :103. Cut it and keep the ADR and commit-form sentences.

## Not judged

I skimmed, but didn't read line by line, the beside-files of build (except review.md), test, operate (except runbooks.md), docs, ship and debug. I also didn't run `python3 scripts/check_refs.py`. I didn't open any citation link; W7 rests on what I know of the OWASP editions.
