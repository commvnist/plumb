# r1: plumb, read as an agent-behaviour engineer

Seven findings are material: two report templates break the session-wide menu numbers, docs and operate work has no route to the review protocol, plumb-auto contradicts plumb-plan, review rounds have no overall cap, a record is opened for one-line fixes, the Stop hook misses where users are told to put `plumb agents: off`, and refactor points to plumb-test text that lives in side files it never names. Paths are relative to `plumb/`.

Context cost (V1, `wc -w`): a typical bug fix loads 8,388 words into the main context (session-start, charter, debug, test, build, review.md), on top of 895 words of skill descriptions that are always there. The reviewer loads another 10,316.

## Material

**M1. Hard-coded menu numbers.** `skills/plumb-docs/SKILL.md:56-57` and `skills/plumb-operate/SKILL.md:82-83` write `1.` under both Waiting on and Suggestions. This goes against `skills/plumb/SKILL.md:70` and ADR 28.
- *What goes wrong:* a model that copies the template gives Suggestions 1 under Waiting on 1, and restarts at 1 in later replies. `hooks/check-reply.sh` then sends the whole reply back, which costs an extra turn.
- *Fix:* use `<n>.` as every other template does.

**M2. Docs and operate work never reaches the review protocol.** The charter says every diff is reviewed by plumb-build step 7 (`skills/plumb/SKILL.md:53`). But neither file list in `plumb-docs/SKILL.md:12-14` or `plumb-operate/SKILL.md:12-16` names `review.md`. Refactor (`:12`), plan (`:44`) and auto (`:19`) all do.
- *What goes wrong:* after any Edit, `hooks/check-reply.sh:136-158` blocks the reply until a reviewer starts. So the model sends plumb-reviewer an improvised brief: no Judge line, no Drafted lines, and `review-state.sh` never runs. The verdict then covers none of the claims (`agents/plumb-reviewer.md:31`).
- *Fix:* add `[review.md](../plumb-build/review.md): every change, before it is reported` to both file lists.

**M3. Auto and plan disagree on who approves the plan.** `plumb-auto/SKILL.md:15` says "Build once the plan's review allows". `plumb-plan/SKILL.md:45` says "A plan changes no code before the operator's yes". `plumb-auto/SKILL.md:26` lists what the request approves, and the plan isn't on that list.
- *What goes wrong:* an unattended run either stops after planning to wait for a yes no one will give, or breaks the plan skill's rule.
- *Fix:* at auto:26, add "and to its own plan, once reviewed".

**M4. Review rounds have no overall cap.** `plumb-build/SKILL.md:61` says rounds go on until no Blocking finding stands or the stop rule applies. That stop rule (`review.md:45`) only caps rounds per finding, and code an earlier fix added. Meanwhile `plumb-review/SKILL.md:23` still allows a new Blocking finding on code earlier rounds passed.
- *What goes wrong:* each round can bring a new Blocking finding, so rounds don't end. Each one re-reads about 10k words in the reviewer.
- *Fix:* add to review.md:45: "After round 3, every finding still standing goes under Waiting on, with both sides' evidence."

**M5. A record is opened for one-line fixes.** `skills/plumb/SKILL.md:82` starts a record at "its first wait on the operator". Almost every report has a Waiting on item; the debug example at `plumb-debug/SKILL.md:84` has one.
- *What goes wrong:* a one-line fix loads `record.md` (569 words), writes a file under `.git/plumb/`, and names it under Done. That is ceremony nothing reads afterwards.
- *Fix:* change the trigger to "its second review round, its second diff, or a wait that leaves uncommitted work open across turns".

**M6. The Stop hook misses `plumb agents: off` where users are told to put it.** `hooks/check-reply.sh:156-158` only reads `$cwd/CLAUDE.md`, `$cwd/AGENTS.md` and `~/.claude/CLAUDE.md`. But `README.md:144` tells users to put the line in `CLAUDE.local.md`, and the hook also misses the root file when the session's directory is a subfolder.
- *What goes wrong:* on Claude Code, the hook demands a reviewer the operator has turned off. The model either starts one anyway or argues with the hook.
- *Fix:* also read `CLAUDE.local.md`, and look for both files from the session's directory up to `git rev-parse --show-toplevel`.

**M7. Refactor names plumb-test text that lives in side files.** `plumb-refactor/SKILL.md:21-23` points to "characterization tests" (`plumb-test/data.md:9`), "bound on work" (`failure.md:7`) and "seam" (`approaches.md:7`). None of the three is in `plumb-test/SKILL.md`. And the load trigger for failure.md (`plumb-test/SKILL.md:13`) doesn't cover a refactor.
- *What goes wrong:* a small model searches the loaded SKILL.md, finds nothing, and makes up its own pinning.
- *Fix:* name the file in each place, e.g. "as plumb-test's [failure.md] says".

## Minor

**m1. Debug asks for the introducing commit even when it says not to bisect.** `plumb-debug/SKILL.md:17` drops bisecting for faults that haven't shipped. But `:65` still asks Why for the introducing commit, backed by `git bisect log`.
- *What goes wrong:* the model bisects anyway, or pads the line.
- *Fix:* add "once shipped" to :65.

**m2. Auto calls a list a table.** `plumb-auto/SKILL.md:27` refers to the "second or third row of the charter's 'What needs a yes' table". The charter (`:20-29`) is a list of bullets, and two lists sit under that heading.
- *Fix:* name the bullets "Needs a yes" and "Needs a yes to an irreversible step".

**m3. An example breaks the evidence form.** `plumb-review/SKILL.md:103` (V2) runs `grep` without the `> file 2>&1; echo "exit=$?"` form the charter requires (`:75`). V3 (`:104`) writes a file read in backticks, as if it were a command.
- *What goes wrong:* models copy examples, so Verified lines drift from the form.
- *Fix:* correct both lines.

**m4. "This session" reads two ways.** `plumb-review/SKILL.md:12` and the reviewer's description (`agents/plumb-reviewer.md:4`) say "work … this session wrote".
- *What goes wrong:* inside the reviewer, "this session" can be read as including the work under review. Separately, "check my work" after a build starts a second full review.
- *Fix:* say "work you wrote in this conversation, never from inside plumb-reviewer". When the head has already been reviewed, report the existing verdict.

**m5. A challenge can be routed to explain.** The phrase "why did you do it this way" in plumb-explain's description (`plumb-explain/SKILL.md:3`) also catches a challenge, which belongs to the charter's When challenged (`:59`).
- *What goes wrong:* the model traces a case and adds Suggestions instead of re-checking and conceding where the operator is right.
- *Fix:* add to the description: "a dispute of a choice is the charter's When challenged".

**m6. Explain runs too much for "How do I run this".** `plumb-explain/SKILL.md:83` runs every CI check for that question, while `:77` requires `git status` to read the same before and after.
- *What goes wrong:* long runs, and build output that dirties the tree.
- *Fix:* run the test command a contributor runs first, and put the other checks under Unchecked.

**m7. Every reply gets report lines.** `hooks/session-start.md:16` says "Every reply ends in the charter's report". The Stop hook (`check-reply.sh:165`) excuses replies that report no work, but the session-start text doesn't.
- *What goes wrong:* quick factual answers get report lines.
- *Fix:* say "Every reply on software work".

**m8. Text a bug fix never uses.** Several parts of a typical bug fix's load never change what the model does:
- `plumb-test/SKILL.md:69-71`, which is audit-only;
- property and mutation testing (`plumb-test/SKILL.md:31,65`);
- the Artifacts and Text to send parts of the charter (`:69,71`);
- the Beyond the diff section of plumb-build (`:66-69`).

*Fix:* move "Keep, merge, rewrite or delete" into a side file that plumb-audit loads. Measure any further trimming with the fast eval tier.

**m9. Cross-host gaps.**
- Copilot drops the user-prompt text (`user-prompt.sh:5`), and the charter gate lets every call through when there is no transcript (`charter-gate.sh:11`). So on Copilot, session-start.md is the only thing that makes the model load the skills.
- On Codex, the reminder of menu numbers used so far never fires (`user-prompt.sh:15-16`).
- The review loop's continuation is named only for Claude Code (`SendMessage`, `review.md:31`).

*Fix:* add one sentence to session-start.md on carrying menu numbers forward. Name the "fresh agent with its findings" fallback in review.md:31 as the default on other hosts.

## Routing

The descriptions mostly separate the skills well: build and debug on slowdowns, plan and refactor on renames, docs and plan on decision records. The real competitions are m5, ship and jira on posts to a pull request (the session-start map's split, "outside its review threads", holds), and review against an already-reviewed head (m4).

## Verified

- V1: `wc -w hooks/session-start.md skills/plumb/SKILL.md skills/plumb-debug/SKILL.md skills/plumb-test/SKILL.md skills/plumb-build/SKILL.md skills/plumb-build/review.md` → 8,388 words in total. Descriptions: 895 words. The reviewer's load: 10,316 words.
- V2: `grep -n "Waiting on:\*\* 1\.\|Suggestions:\*\* 1\." -r skills` → docs:56-57, operate:82-83 and debug:84 (the last is an example).
- V3: `grep -rn characteri skills` → found only in refactor:21 and test/data.md:9.
