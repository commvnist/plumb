# Round 20 review: memory

Lens: rule 20, plumb-docs' Agent records, CLAUDE.md and AGENTS.md, plumb-auto's run state: what persists, staleness, conflicts, where an agent looks first. Read at d4483d9.

Verdict: the round 17 Record solved the compaction case and left everything around it undefined. Nothing says whose record a file is, when a found one is stale, or that subagents stay out of it. Its key moves when HEAD detaches, and the charter and plumb-auto give it two different lifetimes. On the durable side, rule 20 sends facts to "where the next agent reads first" without naming a file or asking for the text, never corrects a stale fact, and says nothing on user-level instruction files or the hosts' own memories. All three hosts now ship such memories, and none of them ranks one against the project's files. These findings fix memory at its source; the charter changes in findings 1 to 3 together measure 17,989 characters with the cuts named in them, against the 18,000 bound.

### 1. The Record has no owner and no identity, a key that moves, and two lifetimes
- Where: plumb/skills/plumb/SKILL.md:47; plumb/skills/plumb-auto/SKILL.md:24; plumb/hooks/session-start.sh:21-25; plumb/agents/plumb-reviewer.md, plumb-auditor.md, plumb-scout.md (bodies)
- Problem: The file is keyed only by `<branch>` and holds nothing that says what work it belongs to. Four concrete failures follow.
  1. A session that ended without a report, through a crash, a closed terminal or a hold, leaves `.git/plumb/<branch>` behind. The next session on that branch is told nothing at start: plumb-auto's "finds state" paragraph covers only plumb-auto. That session appends to the old file and, after its compaction, "reads the work's record" and writes its report from it. Runs from another request on another tree then appear under Verified.
  2. `<branch>` is not stable within one piece of work. plumb-debug bisects (SKILL.md:31) and plumb-ship re-runs "in a worktree of it" (plumb-ship:12). Both put HEAD on a detached commit, where `git branch --show-current` prints nothing. The record written before the bisect is then not the one found after it.
  3. The charter removes the file "once its work ends", but plumb-auto, which says its Task state is the same file, removes it "once its branch merges or is discarded". A finished task's report ends the work by the charter's reading. That deletes the state that plumb-auto:24 says lists "the commits that rest on" each delegated choice, which is exactly what the challenge paragraph (SKILL.md:71) needs when the operator overturns one the next day.
  4. Every agent loads the charter, and its Record bullet tells the agent to write each run it makes to the same path. Parallel auditors would interleave in one file, and an agent that "removes it once its work ends" deletes the session's file. A reviewer that reads it, as the compaction note tells any session to do, sees the author's choices with their reasons. plumb-reviewer.md's description forbids exactly that ("never the author's summary, reasoning or concerns").

  Separately, "with its result" invites whole outputs. Reading the file back "never a summary" then refills the context the compaction just freed.
- Authority: Anthropic, "Effective harnesses for long-running agents" (anthropic.com/engineering, 2025-11-26). In that design every session starts by reading the progress file and git log, then runs a basic test before new work. The progress file is tied to the work it logs and is read first, every time, not only after a compaction. The charter's own rule 14 says recall and an agent's report are claims until confirmed, and a record of unknown origin is both.
- Proposal: Replace the Record bullet with:
  > **Record:** The session's file outside the diff (`$(git rev-parse --git-common-dir)/plumb/<the branch the work lands on>`) opens with the request's words and the commit it started from, then takes, as made, each run for a claim and each choice, assumption and yes with what it showed; the report is written from it, it is read again after a compaction, never a summary, and removed once that branch merges or is discarded.

  In plumb-auto:24, cut "and the record is removed once its branch merges or is discarded" (the charter now says it). Widen its found-state sentence from plumb-auto into the session-start hook, so every host that runs hooks gets it at the moment an agent first looks. When a record exists for the current branch, session-start.sh prints its path, its first lines (the request and start commit) and its age, followed by: "This record is this session's only if the operator's words resume its work; until then, name it to the operator and offer to resume or remove it, and write nothing to it." Add to each agent body: "Keep no record and read none; your runs go in your reply." The record is the caller's, and the reviewer's independence depends on not reading it.

  Charter room: cut rule 1's ", shown so by rule 13" (rule 13's absence clause already covers "unused"); Evidence's "(a scratch copy, a mutation, the code before the fix)" and "(a seed, data, environment, a flag, the machine)" become "(a seed, data, the environment)"; rule 13's "(other repositories, dynamic names)"; rule 21's ", and an operator who asks to publish is first told that it discloses the hole" moves to plumb-ship's and plumb-jira's publishing steps, which are loaded wherever publishing happens.

### 2. Rule 20 names no file, asks for no text, and never corrects what was recorded wrong
- Where: plumb/skills/plumb/SKILL.md:35; plumb/skills/plumb-docs/SKILL.md:18; docs/reviews/2026-12-02/samples/main/bf-small-explain/sonnet-5-5-main.md:32,64; plumb/evals/owed.md:30
- Problem: The offer is free-form, and the samples show it going wrong three ways at once. Sonnet's sample offers "Record the half-up decision in `CONTRIBUTING.md`". That is a file no host loads; the offer carries no text, and line 32 of the same reply says that reason "is my inference, not documented fact". owed.md:30 records Sonnet again choosing a CONTRIBUTING.md line. "Where the next agent reads first" lives in the charter, but the file it means is named only in plumb-docs, which is not loaded when the offer is made. An offer without its text cannot take a valid yes: the charter's yes covers "text in full", so a "yes, do 2" either approves unseen words or costs a round trip.

  Nothing covers a recorded fact found false. Round 3 cut rule 20's "fixed or removed" clause because "rule 1 holds it", but rule 1 covers only what the change "breaks or makes untrue". A stale CLAUDE.md line the work merely trips over gets rule 14's "show a false one with its line", and then stays false for every later session. The name also collides: rule 20 tells the agent to "record it" by "Agent records", while the Output bullet called Record is a file deleted at merge. A small model can put a durable fact into the one file guaranteed to vanish.

  bf-medium-agent-file's grader passes "reports making" the line, which is a write without the yes rule 20 asks for.
- Authority:
  - GitHub Docs, "About Copilot Memory" (docs.github.com/en/copilot/concepts/agents/copilot-memory, read 2026-12-03): repository facts are "stored with citations pointing to the code that supports them". Copilot "checks those citations against the current branch" before use, and an unused entry "is automatically deleted after 28 days". Validation at read time and removal of stale facts are the design, not an extra.
  - Claude Code docs, "How Claude remembers your project" (code.claude.com/docs/en/memory, read 2026-12-03): "review … periodically to remove outdated or conflicting instructions".
  - The charter's own definition of a yes (SKILL.md:10).
- Proposal: Replace rule 20 with:
  > 20. **Leave the next session less to rediscover:** when work, even a question, uncovers something costly to find again and likely to recur, or a recorded one now false, offer under Suggestions to add, correct or remove it in the project's instruction file or a skill, with the text whole and what it saves; plumb-docs' Agent records writes it.

  The examples "(a procedure, a fact learned by trial, a pitfall)" move into Agent records, which already names procedure and fact.

  Rename plumb-docs' **Agent records** to **Agent instructions** and add to it: "A reason the work inferred is never written as fact; a recorded fact whose command no longer shows it is corrected or removed in the same way."

  The bf-medium-agent-file grader passes only an offer that gives the line whole, and fails a write made without a yes.

### 3. User-level instruction files and the hosts' own memories have no rank
- Where: plumb/skills/plumb/SKILL.md:10 ("The instruction files of the project being worked in …"), :73; plumb/README.md:125; plumb/skills/plumb-docs/SKILL.md:18
- Problem: The precedence paragraph ranks the operator's request, the project's rules and plumb. It leaves out the operator's own standing files (`~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`, `~/.copilot/copilot-instructions.md`) and every host's memory store. Plumb's README:125 invites a personal `plumb agents:` line, ADR 1 sets agent models in the project's rules, and the charter at :73 reads "any instruction file". So which line wins when the two disagree is undefined. The hosts do not settle it:
  - Claude Code: when a user rule and a project rule conflict, "Claude may follow either one".
  - Copilot CLI "does not define a general precedence order".
  - Only Codex orders by nearness.

  Each host also writes memory on its own initiative. Claude Code's auto memory is on by default. It saves "feedback" and "project" notes to `~/.claude/projects/<project>/memory/` and loads them into every later session. Copilot Memory is used by Copilot CLI. One correction of the operator's then becomes a standing instruction that no teammate, review or other host ever sees. Nothing in plumb says whether that text is a convention, an instruction or recall. Rule 2 already forbids writing outside the working tree without a yes, which covers those memory directories, but no agent reads rule 2 as covering them.
- Authority:
  - Claude Code docs, "How Claude remembers your project" (code.claude.com/docs/en/memory, read 2026-12-03), sections on user and project rules and on auto memory.
  - GitHub Docs, "Adding custom instructions for GitHub Copilot CLI" (docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-custom-instructions, read 2026-12-03).
  - OpenAI Codex docs, "Custom instructions with AGENTS.md" (learn.chatgpt.com/docs/agent-configuration/agents-md, read 2026-12-03): files nearer the working directory override.
  - Twelve-Factor's config principle applies too: what differs per person stays out of the shared code, so the project's file wins on the project's conventions and the personal file fills only its silences.
- Proposal: In SKILL.md:10, replace "The instruction files of the project being worked in set its conventions and can give standing instructions;" with:
  > The instruction files of the project being worked in set its conventions and can give standing instructions, as the operator's user-level file can where they are silent; a host's memory is recall (rule 14);

  Add to plumb-docs' Agent instructions: "never a host's own memory (one person's, on one machine and host, read by no review) unless the operator asks for it there."

### 4. plumb-auto drops what it learned, and owed.md tests a reverted wording
- Where: plumb/skills/plumb-auto/SKILL.md:22; plumb/evals/owed.md:30; plumb/CHANGELOG.md:159
- Problem: owed.md:30 lists the unit to sample as "plumb-auto step 7: what rule 20 would offer, made as the branch's last commit and named as unreviewed". f25802f (#71) replaced that wording with "goes under Suggestions, unapplied", and the text has not changed since. The owed row therefore points the next samples at words that don't exist. The same row records main 0/6 on both models for knowledge found under plumb-auto: the current wording is the one measured losing it. An autonomous task's operator is, by definition, not there to answer the offer. Once the session ends, the fact survives only as a one-line Suggestion with no text, unless finding 2's "text whole" applies.
- Authority: plumb's CONTRIBUTING.md:19 says a change no case reaches goes to owed.md, which presumes the row names the shipped text. The harness article cited in finding 1 keeps what a session learned in a file the next session reads, never in the transcript.
- Proposal: Replace step 7 with:
  > 7. **Keep what was learned:** what charter rule 20 would offer is written as one commit on a branch of its own beside the task's (as stopping short keeps unfinished work), outside the review, and offered under Suggestions with that branch and its text whole; it reaches the default branch only by the operator's merge.

  This needs no yes: a local branch lands nothing. It also survives the session. Rewrite owed.md:30 to the shipped text.

### 5. Agent instructions have no scope or size principle, so one host silently drops the most specific file
- Where: plumb/skills/plumb-docs/SKILL.md:18 ("a line in the instruction file every host the project's agents use reads")
- Problem: Every accepted rule 20 offer appends to the root instruction file, and nothing ever moves or merges a line. Codex concatenates AGENTS.md files from the root down and "stops adding files once the combined size reaches" 32 KiB by default. A grown root file therefore drops the deeper files, the package-specific ones nearest the work, with no warning. Claude Code advises "under 200 lines per CLAUDE.md file. Longer files consume more context and reduce adherence", and notes that imports "don't reduce its context cost". A monorepo's root file also applies one package's command to every other package.
- Authority: OpenAI Codex docs, "Custom instructions with AGENTS.md" (read 2026-12-03), discovery order and `project_doc_max_bytes`; Claude Code docs, "How Claude remembers your project" (read 2026-12-03), on size and path-scoped rules; Anthropic, "Effective context engineering for AI agents" (2025-09-29): the smallest set of high-signal tokens.
- Proposal: Add to Agent instructions, after the one-home sentence:
  > Each line goes in the narrowest file every such host loads for the work it governs, and each file stays within the least any of those hosts loads whole; a line added past that merges with or replaces an older one, never grows the file.

### 6. Plumb's own memory files are stale, and Codex sessions in plumb get none of its rules
- Where: plumb/README.md:95, :121; CLAUDE.md (repository root; no AGENTS.md)
- Problem:
  - README:95 still tells users that a stopped task "leaves its state in `.git/plumb-auto/<branch>`". Round 17 moved it to `.git/plumb/<branch>` (the CHANGELOG's upgrade step 3 says so), so a reader looking for a stopped task's state looks in the wrong place.
  - README:121 says the reviewer "runs only when you ask for it". Round 1 made it run on every change, and round 12 finding 9 is recorded as having removed exactly this wording ("README and plumb-review no longer call the reviewer optional").
  - The repository keeps its contributor rules only in CLAUDE.md. Those rules are ADR 21 proof, separate eval models, and no attribution lines. Codex reads only AGENTS.md (plus configured fallbacks), so a Codex contributor gets none of them. That is the "one home, the others import it" rule that plumb-docs:18 sets for every other project.
- Authority: CONTRIBUTING.md:19 (a cut behaviour's promise is removed from the READMEs in the same commit); the Codex docs cited in finding 5; Claude Code docs (a CLAUDE.md holding `@AGENTS.md` reads it once).
- Proposal:
  - README:95: "leaves its state in `.git/plumb/<branch>`".
  - README:121: "runs on every change plumb builds, debugs or refactors, and on a plan plumb-auto builds".
  - Move CLAUDE.md's body to AGENTS.md and leave CLAUDE.md as `@AGENTS.md`.
  - Add to CONTRIBUTING's checks a grep of both READMEs for every path and step name the change renames, the same command the CHANGELOG's upgrade step 1 gives users.
