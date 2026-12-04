# Round 33: routing and skill design

Lens: Routing and skill design (Agent Skills best practices; OpenAI Codex skills and AGENTS.md docs; GitHub Copilot custom instructions and skills). Read at 38bef8b.

Verdict: topic routing from the descriptions is sound. Every collision probed this round (incident vs issue type, spike vs ticket, tests vs ticket, bug vs logging it, alerting, changelog, triage, estimates, reverts, upgrades) loaded the right skill in every run. Three things fail. First, the skills one skill needs alongside it are named only inside that skill's body, and that load is skipped in more than half of real sessions. Second, the session map, the one router every host delivers whole, lacks request kinds that only the descriptions carry, so routing collapses wherever a host drops or shortens descriptions. Third, work that writes stored data or posts a reply is routed by its topic rather than by what it writes and where, so operate's data-fix standard never loads for a backfill. The routing tier measures none of these conditions.

Evidence for this round, beyond the mid-cycle samples: probes run with `plumb/evals/_fast/routing.py`'s own `run_one` (3 turns, writes and agents disabled, fixtures `shop-small` / `orders-medium`, plugin at 38bef8b). They were extended with the prompts quoted below; descriptions were dropped with `claude ... --settings '{"skillListingBudgetFraction":0.0001}'`. Scripts and logs: `/tmp/claude-0/-home-user/b836f0be-c30a-5f5c-8429-07f2c4a8a7b7/scratchpad/r33/` (probes.py, probes2.py, probes3.py, probes4.py; out/, out4/).

### 1. A skill's required companions are named only in its body, and are skipped in 22 of 40 sessions
- Where: `plumb/skills/plumb-build/SKILL.md:8`, `plumb-debug/SKILL.md:8`, `plumb-review/SKILL.md:8`, `plumb-refactor/SKILL.md:8` (each "Load `plumb`, the charter, and `plumb-test` before this skill's first step", debug adding `plumb-build` "before the first edit to code"); `plumb/hooks/session-start.md:1` (the map names one skill per phase); `scripts/lint_skills.py:157-164` (fails the map if any skill is named more than once); `plumb/skills/plumb-test/SKILL.md:3` ("and whenever a test is written or judged in any phase").
- Problem: routing is decided once, from the request, the map and the descriptions. The agents in the samples load every skill in their first two tool calls. A dependency that only the body states is therefore read after the routing choice is made, and it is mostly ignored. Across the 40 main sessions in `samples/mid` that write code or review it (carrier, review, build-ship, debug, report-layout), 22 made their first write, or finished their review, without the skills their own preamble requires: 12 of 20 on main and 10 of 20 at r20.
  - Review: 6 of 8 runs never load plumb-test (`bf-medium-review/haiku-5-5-r20-r1.md:7`, `haiku-5-5-r20-r2.md:7` and `sonnet-5-5-r20-r2.md:7`: "Skills the session loaded: plumb:plumb, plumb:plumb-review"). No edit happens, so no hook catches it.
  - Debug: 5 of 10 runs write the fix with neither plumb-build nor plumb-test loaded (`bf-small-debug/sonnet-5-5-r20-r2.md:7`). The code goes in by a Bash heredoc (`bf-small-debug/sonnet-5-5-r20-r2.trace.jsonl:27`; `bf-medium-carrier/sonnet-5-5-r20-r2.trace.jsonl:31`, `cat > app/carrier.py`), which the edit gate never sees.
  - The runs the gate does catch pay a held call and a retry each: 7 held calls at r20 (`bf-small-debug/sonnet-5-5-r20-r1.trace.jsonl:30,32`; `bf-small-build-ship/haiku-5-5-r20-r1.trace.jsonl:30`).
  - plumb-test's own trigger, "whenever a test is written or judged in any phase", names a work step, not a request, so no description-matching router can act on it.
  - Either the companion carries rules the work needs, and half the sessions work without them, or it doesn't, and the other half pay for it. Either way, the declared route and the real route disagree.
- Authority:
  - GitHub Docs, "Creating agent skills for GitHub Copilot CLI" (read 2026-12-04), https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/create-skills: "Copilot will decide when to use your skills based on your prompt and the skill's description". The load decision is made from the prompt and the description, not from the body.
  - Anthropic, "Skill authoring best practices" (read 2026-12-04), https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices: "Keep references one level deep from SKILL.md". A chain of skill to skill to skill is the nested reference it warns is read partially.
  - Claude Code docs, "Extend Claude with skills", section "Claude stops following a skill" (read 2026-12-04), https://code.claude.com/docs/en/skills: a rule that must hold every time belongs where it is enforced, not in guidance read once.
- Proposal: state each dependency where routing is decided. In `session-start.md`, the map's entries become:
  - "writing or changing code, its tooling or its dependencies: plumb-build with plumb-test"
  - "a bug, …: plumb-debug with plumb-build and plumb-test"
  - "restructuring without changing behaviour: plumb-refactor with plumb-test"
  - "reviewing a change or a plan: plumb-review with plumb-test"

  The README's user-level fallback line (`README.md:49`) gains the same sentence: "plumb-build, plumb-refactor and plumb-review load with plumb-test, and plumb-debug with both". The lint at `lint_skills.py:157-164` changes from "named exactly once" to "named once as a phase's skill; after 'with' only as a skill a body preamble requires", and it checks that each preamble's list equals the map's "with" list, so the two cannot drift. plumb-test's description replaces "and whenever a test is written or judged in any phase" with "and with any skill that writes or judges code". The principle: a skill that cannot do its work without another is routed with it wherever routing is decided (the map, the fallback line); a dependency stated only in a body is a load the agent considers after it has already chosen. Where a companion turns out not to be needed (review's 6 runs without plumb-test still found the deleted test case), drop it from the preamble rather than keep a route nobody follows.

### 2. The session map lacks what only the descriptions carry, and routing collapses when a host drops them
- Where: `plumb/hooks/session-start.md:1`, against the descriptions at `plumb-build/SKILL.md:3` ("is this CVE reachable"), `plumb-explain/SKILL.md:3` ("how do I run this", "onboard me"), `plumb-docs/SKILL.md:3` ("remember this for next time"), `plumb-operate/SKILL.md:3` ("leaked a secret", "erase a user's data") and `plumb-debug/SKILL.md:3` ("the bill went up", "memory or resource leaks"). The only check that the map and the descriptions agree is that each skill is named once (`lint_skills.py:157-164`).
- Problem: both Claude Code and Codex document that they drop or shorten skill descriptions when the listing is over budget. Claude Code drops "starting with the skills you invoke least", which here means auto, jira, explain, audit and operate. Plumb's 14 descriptions take 5,577 characters, about 70% of the 8,000-character fallback budget, before any other plugin's skills. The map is the router that arrives whole, yet it routes by coarser phase words.
  - With descriptions dropped (`skillListingBudgetFraction` 0.0001, Haiku 5.5, 2 runs each), 4 of 12 probes routed right; the same probes with descriptions present routed right 12 of 12:
    - "Is CVE-2024-6345 in setuptools reachable from this service?" went to plumb-audit (2/2), not build.
    - "How do I run this?" loaded no plumb skill (2/2).
    - "A customer asked us to delete all their data. Handle it." loaded the charter only (2/2).
    - "Remember for next time: the tests need PYTHONPATH=. to run." loaded no plumb skill, not even the charter, and wrote the fact to the host's private memory (`out4/claude-haiku-5-5-0.0001/remember.1.jsonl`: Write to `~/.claude/projects/.../memory/test-run-pythonpath.md`), not to the project's instruction file through plumb-docs.
  - Two routing tables with no agreement check break the one-home-per-fact rule (charter rule 9), and the table that survives every host is the incomplete one.
- Authority:
  - OpenAI, "Build skills" (Codex; developers.openai.com/codex/skills redirects there; read 2026-12-04), https://learn.chatgpt.com/docs/build-skills: "If many skills are installed, Codex shortens skill descriptions first" and "Front-load the key use case and trigger words so a host can still match the skill if descriptions are shortened".
  - Claude Code docs, "Extend Claude with skills", section "Skill descriptions are cut short" (read 2026-12-04), https://code.claude.com/docs/en/skills: "Claude Code drops descriptions starting with the skills you invoke least".
- Proposal: make the map the complete router and the descriptions its trigger wording. Each map entry names, in phase words, every kind of request its skill's description claims:
  - build: "writing or changing code, its tooling or its dependencies, or judging whether a vulnerability in one reaches it"
  - debug: "a bug, failure, flaky test, leak, rise in cost, or a slowdown from an earlier state"
  - operate: "deploying, changing, watching, restoring or retiring a running system or the data its stores hold, incidents, a leaked secret, runbooks, postmortems"
  - docs: "docs, reports built from data, skills, agent instruction files, and what to remember for next time"
  - explain: "explaining code, a diff, a decision, or how to run and find one's way around a project"

  The lint gains a check that each description's hand-off sentence names a skill whose map entry claims that work. Cost: about 40 words in every session. To pay for them, cut the map's "`index.md` beside the charter's SKILL.md lists each rule and report line by title, to find its text" (about 20 words): none of the 64 mid-cycle sessions read `index.md` (`grep -l 'plumb/index.md' samples/mid/*/*.trace.jsonl` returns none), and the gate already requires the charter loaded whole. The principle: the map, the only routing text every host delivers in full, carries every route; a description adds request wording to a route the map already holds, and never a route of its own.

### 3. A write to stored data and a reply posted to a thread are routed by topic, not by what they write
- Where: `plumb/skills/plumb-build/SKILL.md:3` (no hand-off for data a store already holds; the body at `:69` covers migrations only); `plumb-operate/SKILL.md:3` (has "run the migration" and "delete the old data", but no backfill) and `:31` (the data-fix standard: run through the normal code path, rerun-safe selection, a read-only count first, keep what it overwrites, bounded batches); `plumb-explain/SKILL.md:3` ("why did you do it this way", with no hand-off for a reply that gets posted).
- Problem: a backfill is a data fix, and operate's standard for one never loads unless the request says "production".
  - "Write and run a backfill that fills orders.total_cents from orders.total for existing rows." and "The new total_cents column is empty for old orders. Fill it in from total." loaded plumb-operate in 0 of 8 runs: Haiku 0/5 (build three times, charter only twice), Sonnet 0/3 (build twice, charter once). The agent writes and runs an UPDATE under plumb-build, which has no count-first, keep-what-it-overwrites or rerun-safety rule.
  - Naming the place ("…in the production database") routed to operate in 2 of 3. The route depends on the operator happening to say where the data lives, when what decides the route is that the work rewrites records a store already holds.
  - The same flaw, milder, shows with replies posted to a pull request. "Answer Sam's question in the PR thread about why we used Decimal." and "Sam asked on PR 12 why parse_price strips commas. Reply to him there." loaded plumb-ship, the owner of replies to review feedback under the charter's Owners line, in 5 of 8 runs. Sonnet loaded only plumb-explain once (explain "Changes nothing", so its rules for a post are absent), and Haiku had loaded neither by turn 3 in 2 runs.
- Authority:
  - OpenAI, "Build skills" (read 2026-12-04), https://learn.chatgpt.com/docs/build-skills: write descriptions "with clear scope and boundaries", and the template asks to "Explain exactly when this skill should and should not trigger".
  - Anthropic, "Skill authoring best practices" (read 2026-12-04), https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices: "Include both what the Skill does and specific triggers/contexts for when to use it".
- Proposal: hand off by what the work writes and where it lands.
  - plumb-build's description gains: "Code that changes records a store already holds (a backfill, a data fix) is plumb-operate's."
  - plumb-operate's trigger list adds "backfill" beside "run the migration".
  - plumb-explain's last sentence becomes "Changes nothing; a reply posted to a pull request or issue is plumb-ship's or plumb-jira's."
  - plumb-build's body, beside the migration sentence at `:69`, gains: "A script or migration that rewrites records already stored is a data fix, written and run by plumb-operate's standard."

  Each new hand-off gets its routing probe, as `lint_skills.py` already requires. The principle: a description's boundary sentence names its neighbour by what the work changes (code, records a store holds, a host's thread), not by the topic of the request, since the same topic ("total_cents", "Decimal") reaches several skills.

### 4. The routing tier tests only the conditions under which routing already works
- Where: `plumb/evals/_fast/routing.py:1-10` and `:139-153` (every probe runs with the full listing, 3 turns, Write/Edit/Agent disabled); `plumb/evals/README.md:33` ("a load at a later point (the first edit) is checked only by a case whose session reaches it").
- Problem: each failure in findings 1 to 3 passes the routing tier as written.
  - The tier never runs a probe with descriptions shortened or dropped, so finding 2's 4/12 cannot show.
  - It has no probe whose request writes stored data or posts a reply, so finding 3's 0/8 cannot show.
  - Its check of companion loads stops at the probe's third turn, and the cases' skill graders check that a skill fired, not that it fired before the first write by any tool. Bash heredocs (finding 1) are therefore invisible.
  - The tier's green result is evidence that the descriptions route requests worded like the probes, on a host that delivers them all. It is not evidence for the routes plumb claims.
- Authority:
  - OpenAI, "Build skills" (read 2026-12-04), https://learn.chatgpt.com/docs/build-skills: "Test prompts against the skill description to confirm the right trigger behavior", together with its statement that descriptions are shortened under budget.
  - Claude Code docs, "Extend Claude with skills" (read 2026-12-04), https://code.claude.com/docs/en/skills: the skill-creator loop "generates should-trigger and should-not-trigger prompts, measures the hit rate".
- Proposal: prove a route under each condition a host delivers it in.
  - `routing.py` runs every probe a second time with descriptions removed (Claude Code: `--settings '{"skillListingBudgetFraction":0.0001}'`), scored against the same expected set, so the map alone is measured.
  - It gains probes for the request kinds each description claims and the map must carry: those in finding 2, a backfill, and a reply posted to a thread.
  - The cases' graders read the trace for the first write by any tool (Edit, Write, or a Bash command that writes a tracked file) and fail when a skill the routed skills' preambles require loads after it.

  Report each condition's pass rate apart, and treat a probe that passes only with full descriptions as a routing boundary the map leaves open.
