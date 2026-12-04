# Round 32: context and progressive disclosure

Lens: context and progressive disclosure (Anthropic Agent Skills documentation and "Equipping agents for the real world with Agent Skills"). Read at 38bef8b (branch claude/project-thread-4fofp7, after the rounds 26 to 30 batch). The evidence is the shipped text, Claude Code's current documentation on compaction, and the 64 mid-cycle traces in samples/mid (arms main=e055c92 and r20=1d16e98). None of those traces compacts.

Verdict: plumb has all three levels of disclosure in place: descriptions, SKILL.md bodies and five linked files. But its sizes and bookkeeping assume a host that keeps every loaded skill whole, and no host does. Measured in the sessions' own usage, the charter, plumb-build, plumb-operate and plumb-ship each run past the 5,000 tokens that Claude Code re-attaches of a skill after a compaction, and the cut falls on their Output parts. The reference files that the last two batches split out are invisible to everything that restores or passes on context: the record, the reviewer's brief, the compaction note and the gate. To fix this, size every file so the host returns it whole, put each file's load point where its work starts, and move the remaining single-kind standards out of the bodies every session loads.

### 1. Four skills exceed the host's re-attach cap, and the part cut is their Output
- Where: scripts/lint_skills.py:11-15 and :42 (`SKILL_TOKENS = 4500`, "characters / 4"); plumb/skills/plumb/SKILL.md:51-71; plumb/skills/plumb-operate/SKILL.md:65 (Output starts at character 17,171 of 17,466); plumb/skills/plumb-ship/SKILL.md:40 (Output starts at 16,604 of 16,956); plumb/hooks/session-start.sh:35 ("load again each plumb skill it names whose full text isn't in context now").
- Problem: the lint counts tokens as characters / 4, and its own docstring admits this undercounts. The sessions show by how much:
  - In bf-small-explain/sonnet-5-5-r20-r1.trace.jsonl, context goes from 23,651 tokens (line 4) to 30,396 (line 13) when the charter (17,764 characters at r20) and plumb-explain (2,995) load.
  - In bf-small-ship/sonnet-5-5-r20-r1.trace.jsonl, it goes from 23,645 (line 4) to 34,702 (line 11) when the charter and plumb-ship (17,475) load.
  - The same deltas recur within ±1% in all 16 explain, ship and deploy-drop traces, on both models.
  Solving the two loads together gives 3.36 characters a token for plumb-ship and 3.05 for the charter. The charter therefore costs about 5,800 real tokens, against the 4,500 the lint believes.

  At today's sizes and 3.05 to 3.3 characters a token, these files pass the 5,000-token cap:
  - The charter (18,000 characters, about 5,900 tokens) loses its last ~2,700 characters: the Suggestions template line, the decision-record paragraph, "Ask only…", "When challenged…" and the agents line.
  - plumb-build (17,905 characters) loses Pipelines, Generated files and Migrations.
  - plumb-operate (17,466 characters) loses the end of Incidents and its whole Output.
  - plumb-ship (16,956 characters) loses the end of its changelog paragraph and its whole Output.

  The host documents that truncation keeps the start of the file. So after a compaction the agent holds cut copies of exactly the parts that shape its reply. Three things make this worse:
  - The compaction note asks the agent to judge "whose full text isn't in context now", and a cut copy does not show that it was cut.
  - charter-gate.sh catches a cut charter only at the next edit or commit. A compaction after the last edit, which is common in a long session ending in a report, leaves the reply to be written from a cut copy, and no hook checks it.
  - Where recovery does work, the session pays twice: about 20,000 tokens re-attached cut, then the same skills reloaded whole.

  The 12-03 triage (round-16-17-18-triage.md:9) answered this with a docstring. Since then all four files have grown to their caps, and owed rows 46 and 49 (plumb/evals/owed.md) still have no case that compacts.
- Authority: Claude Code docs, "Explore the context window", section "What survives compaction" (https://code.claude.com/docs/en/context-window, read 2026-12-04): "Invoked skill bodies | Re-injected, capped at 5,000 tokens per skill and 25,000 tokens total; oldest dropped first"; "Truncation keeps the start of the file, so put the most important instructions near the top of `SKILL.md`." Anthropic Engineering, "Equipping agents for the real world with Agent Skills" (2025-10-16, https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills): "When the `SKILL.md` file becomes unwieldy, split its content into separate files and reference them."
- Proposal: replace the lint's Bound and `SKILL_TOKENS` with a measured bound: "Bound: every SKILL.md but the charter's, and every file beside one, fits whole in the 5,000 tokens a host re-attaches of a skill after a compaction: at most 15,000 characters, 5,000 tokens at the 3.0 characters a token measured for the charter, plumb's densest text (the others measure 3.2 to 3.4, which is the margin). The density is re-measured from each sample set's traces."
  - Findings 3 and 4 give the moves that bring build, ship and operate under the bound. plumb-plan, at 15,076, trims about 80 characters.
  - The charter alone stays at 18,000. Its cut copy is recovered by mechanism, not by the agent's judgement. The compaction note's last clause becomes: "the charter comes back cut; every other plumb skill the host kept comes back whole. Load again each plumb skill the record names that isn't in context, then the charter, last."
  - check-reply.sh holds the first reply after a compaction whose context lacks the whole charter, once, using the test charter-gate.sh already applies to an edit.
  - Cost: no words in any session's load. The ~20,000-token double load after each compaction becomes one charter reload.

### 2. Reference files leave no trace in the record, the brief, the compaction note or the gate
- Where: plumb/skills/plumb/SKILL.md:47 (Record: "each plumb skill followed"); plumb/skills/plumb-build/SKILL.md:26 (brief: "Followed: <each plumb skill the work followed>"); plumb/agents/plumb-reviewer.md:9 ("each plumb skill the brief's Followed names"); plumb/hooks/session-start.sh:35 ("load again each plumb skill it names"); plumb/hooks/charter-gate.sh:45 (marks only `*/SKILL.md`).
- Problem: decisions D1 to D4 (round-21-to-25-triage.md:5, round-26-to-30-triage.md) moved several rule sets out of the SKILL.md bodies the host re-attaches:
  - history.md: the lease, stacked-branch and conflict rules;
  - releases.md: release lines and security releases;
  - dependencies.md: dependency evidence and advisory reachability;
  - runbooks.md: runbook and postmortem formats;
  - retiring.md: erasure on retirement.

  Every path that carries context forward still counts skills only:
  - The record lists skills, so the compaction note reloads only skills.
  - After a compaction the host re-reads at most five files, "most recently modified first". A reference file nobody edits loses that ranking to the project files the work changed.
  - The reviewer loads what Followed names, and Followed names only skills.
  - The gate marks only SKILL.md files.

  Two failures follow directly from the text:
  - A session compacts while integrating a stacked branch. history.md's "`--force-with-lease=<branch>:<hash>`, after `git log <new tip>..<hash>`" survives only as the summary's paraphrase, and nothing reloads the file.
  - A dependency bump goes to plumb-reviewer with "Followed: plumb-build". The reviewer loads plumb-build but walks none of its steps, so it never reaches step 4's mid-sentence pointer. It then judges provenance, lockfile and licence evidence without the file that sets the bar.

  owed.md:114 records that no case shows any reference file being read.
- Authority: "Equipping agents for the real world with Agent Skills" (2025-10-16, URL above): linked files are "the third level (and beyond) of detail", and "Monitor how Claude uses your skill in real scenarios and iterate based on observations." Claude Code docs, "Explore the context window" (URL above): "Files Claude read or edited | Claude Code re-reads up to five, most recently modified first"; "Context that hooks added earlier | Summarized with the rest of the conversation".
- Proposal: make the unit that is recorded, briefed and reloaded "a plumb skill and each file beside it that the work read":
  - Charter Record: "each plumb skill followed" → "each plumb skill and linked file followed". Pay for the words by cutting "outside the diff" from the same bullet, since the path into git's directory already implies it.
  - Brief: "Followed: <each plumb skill, and each file beside one, the work followed>".
  - plumb-reviewer.md: "then each plumb skill and linked file the brief's Followed names".
  - session-start.sh's note: "load again each plumb skill and linked file it names".
  - Cost: three to five words in each place, and no new mechanism.

### 3. Load points for linked files sit inside steps, against plumb's own load rule
- Where: plumb/skills/plumb-build/SKILL.md:15 (the dependencies.md link is the second sentence of step 4, "Climb the ladder … and make the change"); plumb/skills/plumb-ship/SKILL.md:32 (the history.md link is the last of ten sentences in the review-feedback paragraph); CONTRIBUTING.md:13 ("a pointer inside a step or a statement of fact is not a load point, and agents pass it by").
- Problem: dependencies.md governs decisions made before step 4:
  - "One too large for a single diff is planned (plumb-plan)" is step 2's sizing decision.
  - Its evidence list (provenance, lockfile diff, the version's age) defines done, which is step 3.
  - Its advisory rule answers "is this CVE reachable", a phrase plumb-build's description routes to this skill. That question changes nothing, so the work never reaches "make the change", and the file that says "shown by a trace or a run, never a guess" is never named on its path.

  The other load points have the same problem:
  - history.md is linked only after nine sentences about review threads. A "rebase onto main" request has to read past an unrelated paragraph to find its load point.
  - plumb-operate's two links have their own headings, but they sit at lines 59 and 63 of 67, the tail that a cut copy loses (finding 1).

  CONTRIBUTING:13 names exactly this failure, and the shipped text commits it twice.
- Authority: Anthropic, "Skill authoring best practices", "Progressive disclosure patterns" (https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices, read 2026-12-04): "`SKILL.md` serves as an overview that points Claude to detailed materials as needed, like a table of contents in an onboarding guide". Its domain example lists each file at the top: "**Finance**: Revenue, ARR, billing → See [reference/finance.md]". Claude Code docs, "Explore the context window" (URL above): "put the most important instructions near the top of `SKILL.md`".
- Proposal: in CONTRIBUTING:13, replace "linked where that work starts" with: "Each SKILL.md names its linked files in one paragraph right after its load preamble, one line each: the kind of work, by the request or the paths it touches, then the file, read whole before the skill's first step; a link anywhere else is a citation, not a load point."
  - plumb-build's step-4 sentence moves into that paragraph, and its line names "an advisory to judge" among its kinds.
  - plumb-ship's link from the end of its review-feedback paragraph moves there too.
  - plumb-operate's two section load sentences and plumb-ship's releases sentence also move there. Their headings stay, each holding "see [file]", so part citations still resolve.
  - The lint's link check requires the link to be in that paragraph.
  - Cost: no words added. Each skill gains a map at its top, which is the part truncation keeps.

### 4. Single-kind standards still load into every build, debug, ship and reviewer session
- Where: plumb/skills/plumb-build/SKILL.md:59 (Models, 407 characters), :61 (Accountability, 344), :65 (Pipelines, images and infrastructure, 998), :67 (Generated files, 365), :69 (Migrations, 780); plumb/skills/plumb-ship/SKILL.md:28 (merge, revert and re-land, 1,888); round-10-to-15-triage.md:62 (round 15 finding 5, deferred to this round).
- Problem: across the 64 mid-cycle traces, plumb-build loaded 54 times: in 28 main agents and 26 reviewer rounds. The diffs were a carrier quote handler, `total_with_tax`, and two `parse_price` fixes. None touched a model call, an access grant, a pipeline, image or infrastructure file, a generated file or a migration. Yet every load carried those five sections: 2,894 characters, about 950 tokens. They also keep plumb-build over the re-attach cap (finding 1).

  The carrier case shows why the split has to follow the kind of change, not the size of the section. Its reply applies Calls out, Bounds and Configuration throughout: bf-medium-carrier/sonnet-5-5-r20-r1.md:29 sets one deadline that "covers connect, headers and body", and :28 records "The URL and deadline are constants" under Decided. Those sections must stay inline.

  plumb-ship has the same pattern. Its merge, revert and re-land paragraph loaded in all 16 "Commit this." and build-then-commit sessions and in 6 reviewer rounds, and none of them merged or reverted.

  Round 15 objected that prose loads get skipped. The gate now answers that for preamble co-loads (966788f), and nothing stops the same mechanism from holding a kind of change that a path identifies.
- Authority: "Equipping agents for the real world with Agent Skills" (2025-10-16, URL above): "If certain contexts are mutually exclusive or rarely used together, keeping the paths separate will reduce the token usage." "Skill authoring best practices" (URL above), Pattern 2, "Domain-specific organization": "organize content by domain to avoid loading irrelevant context".
- Proposal: add this principle to CONTRIBUTING, after finding 3's sentence: "A standard only one kind of change meets lives in a file beside its skill. Where a path marks that kind, the file's opening line lists the paths, and charter-gate.sh holds the first edit to one of them until the file is in the context, once, as it holds a preamble co-load." Then make these moves:
  - plumb-build's Models, Accountability, Pipelines, images and infrastructure, Generated files and Migrations sections move, unchanged, into plumb/skills/plumb-build/kinds.md. Its paths: a migration directory; a pipeline, image or infrastructure file; a lockfile or other generated file. Its acts: a call to a language model; a grant or use of access. Its map line goes in finding 3's paragraph.
  - plumb-ship:28 moves into history.md, which becomes the file for "integrating, merging, reverting or rewriting a branch".
  - plumb-operate's Backups and recovery (1,314) and Signals and alerts (2,388) each move into a file of their own, since each is reached by one kind of operate work.
  - Bounds, Calls out, Calls in, Signals, Configuration and Qualities stay inline.
  - Cost: one more read in the sessions that meet those kinds. Saved: about 950 tokens in every other build load, main and reviewer alike, and about 600 in every ship load.

### 5. Every session is told about an index that no session reads and that holds nothing the charter lacks
- Where: plumb/hooks/session-start.md (the sentence "`index.md` beside the charter's SKILL.md lists each rule and report line by title, to find its text"); plumb/skills/plumb/index.md:3-5 ("It carries none of that text, so it never replaces loading the charter whole"); scripts/build_index.py; the `index.md` exceptions at scripts/lint_skills.py:83 and scripts/check_refs.py:86 and :150.
- Problem: in all 64 traces, index.md appears only inside the session-start hook's own output. No session opens it, and its design explains why. With the charter loaded, the rule titles are already in context. Without the charter, the index "never replaces loading the charter whole", so it saves no load. The reason given for it (owed.md:55: "reloading the charter after compaction costs context") is solved by finding 1, not by a list of titles. Meanwhile it costs about 25 words in every session's load, one generated file, and special cases in three scripts. It inverts progressive disclosure: always-loaded text pointing to a third-level file that discloses nothing.
- Authority: "Equipping agents for the real world with Agent Skills" (2025-10-16, URL above): each level loads only as needed, and an author should "Monitor how Claude uses your skill in real scenarios and iterate based on observations."
- Proposal: delete the session-start.md sentence, plumb/skills/plumb/index.md, scripts/build_index.py with its CI step, and the three `index.md` exceptions. Close owed.md:55 as answered by finding 1's measured bound and reply hold. Cost: none; about 25 words leave every session.

Runs behind these findings:
- R1: `python3 /tmp/claude-0/-home-user/b836f0be-c30a-5f5c-8429-07f2c4a8a7b7/scratchpad/tr.py '*/*.trace.jsonl'`, run in samples/mid. It lists each session's skill loads, edits, commits and agent starts, main (M) and subagent (S). Result: no `compact_boundary` in any of the 64 traces; plumb-build loaded by 28 main agents and in 26 reviewer rounds; no Read of any file under `skills/` outside the Skill tool.
- R2: for each trace, the context size before and after the turn that loaded the charter plus one skill (bf-small-explain, bf-small-ship, bf-medium-deploy-drop, bf-medium-review; both arms, both models). Result: charter plus explain added 6,516 to 6,950 tokens for 19,962 to 20,759 characters; charter plus ship added 10,965 to 11,905 tokens for 34,760 to 35,239 characters; charter plus operate added 10,088 to 10,883 tokens for 32,380 to 34,507 characters. The ratio is 2.9 to 3.2 characters a token across all 32.
- R3: `wc -c plumb/skills/*/SKILL.md plumb/skills/*/*.md`, plus a character count of each section of plumb-build, plumb-ship and plumb-operate. Results as cited above.
- R4: `grep -l 'index.md' */*.trace.jsonl` in the same folder. All 64 match, each only in the SessionStart hook's output; no tool call names the file.
