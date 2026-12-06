# r1: operator review of plumb (skeptical senior engineer, first install)

Read: both READMEs, the charter, build/test/debug/review/ship, hooks/*.md, hooks.json, every hook header, and the check-commit, check-reply and charter-gate logic. Verdict: the rules are mostly sound, but the promise that "every rule has a reason" and "the operator can overturn any of it" doesn't hold. Reasons live outside the text, and three hooks override the overrides the docs offer.

## Material

**M1. Reasons are not where the rules are.** plumb/README.md:152 says reasons go "in the commit, changelog or ADR". The 28 ADRs in docs/adr cover agents, voice, menus and identity. None covers charter rules 1–8, 10–15, 17 or 18, and nothing maps a rule to its ADR. Rules whose reason I can't tell include: at most three questions (SKILL.md:57); "Refuse any other spelling instead of normalising it" (plumb-build:43); "Never mock a part the project doesn't own" (plumb-test:36); "Raise a new finding on code an earlier round passed only if it is Blocking" (plumb-review:23); "Read them once, without waiting" (plumb-ship:43); a body on every commit (plumb-ship:79). Fix: add one "because …" clause per rule, or a rule→ADR table in the charter.

**M2. Can the project's rules overturn a yes or not?** SKILL.md:14 says project rules outrank plumb. SKILL.md:26 says "A written rule … never give[s] a yes." So I can't tell whether `- plumb: push after each commit` in AGENTS.md works. SKILL.md:14 also says no request waives "a control that depends on independence", and it doesn't say whether plumb's own independent review is such a control. Fix: list which rules a project or operator can't overturn, and say plainly that a project rule cannot grant a standing yes, if that is the intent.

**M3. The forced review ignores documented opt-outs.** check-reply.sh:154 looks for `plumb agents: off` only in ./CLAUDE.md, ./AGENTS.md and ~/.claude/CLAUDE.md. plumb/README.md:144 sends personal choices to CLAUDE.local.md, ~/.codex/AGENTS.md or ~/.copilot/copilot-instructions.md, and the hook ignores all three. If I say "skip the review", the Reviewed line reads "none" and the hook sends the turn back to start a reviewer anyway. README.md:73 omits this check. Fix: read every file the README names, honour the operator's words in the turn, and document the check in README.md:73.

**M4. The commit hook nags in repositories that don't use Conventional Commits.** check-commit.sh:299 tests every commit subject against the Conventional Commits pattern. plumb-ship:59 says the project's form or its last 20 subjects win. Elsewhere, every commit draws a fix-it note. README.md:57 calls Conventional Commits a "rule". Fix: apply the same history test as plumb-ship before flagging, or skip the check when the last 20 subjects don't match.

**M5. "It won't commit unasked" is false.** plumb/README.md:117 promises that. SKILL.md:20 makes "commits on the work's own local branch" free. Rule 2 (SKILL.md:34) and plumb/README.md:114 commit each diff in a multi-diff request. Fix: "It commits only on its own branch for work you asked to span several diffs; it never pushes, merges or deploys unasked."

**M6. The identity promise contradicts plumb-ship.** plumb/README.md:116 says plumb "asks you which identity to use before its first commit". plumb-ship:30 instead commits under the tool's identity and asks only about the merge. Fix: align one to the other.

**M7. Replies are too long for small work.** The README's own one-function fix produces about 30 lines of report (plumb/README.md:73–103). Every run needs `> file 2>&1; echo "exit=$?"` (SKILL.md:75), and every change spawns a reviewer whatever its size (plumb-build:59–60). The docs give no length budget and no light mode short of `agents: off`. Fix: state a short form for a change inside one unit, such as result sentence, Verified, Waiting on.

**M8. The unvetted-code rule reads as blocking `npm install`.** SKILL.md:16 says code "from outside their team; a package … they didn't name" runs only once read. Every lockfile dependency fits that description. SKILL.md:20 says builds and tests are free. Fix: say that dependencies already in the project's lockfile count as vouched for.

**M9. An AI-disclosure policy is hard to keep.** check-reply.sh:179 and check-commit's note say that a tool's own attribution setting "is not that ask". An organisation that requires a Co-Authored-By trailer must restate the requirement in an instruction file, and the docs never say so. README.md:59 covers only turning attribution off. Fix: add the exact AGENTS.md line that keeps attribution on.

## Minor

**m1. Sentences I couldn't parse on first reading:**
- README.md:73 (check-reply row): about 230 words in one sentence.
- plumb/README.md:69: "while 3 is among those 20, which no session that compacted has yet been run to show". I can't tell whether the feature works.
- SKILL.md:8: "then small". "Small" is not among the values listed before it.
- SKILL.md:24: "a series of one named kind". What counts as a series?
- SKILL.md:47: "No test fails on a harmless change, passes on a real bug, or both passes and fails on the same code". Three negations in one sentence.
- subagent-start.sh:2–4: "any other that plumb governs work handed to it, its return shaped by its brief".

Fix: split each into short sentences.

**m2. The README example breaks the charter's evidence form.** plumb/README.md:81–83 cite `python3 -m unittest` → `Ran 6 tests` without the redirect-and-exit form that SKILL.md:75 mandates; plumb-debug:79–81 uses it. Fix: rewrite the README example in that form.

**m3. Menu numbers keep growing across the session.** By mid-afternoon I'm answering "do 47". The README admits this is unproven after a compaction (plumb/README.md:69). Fix: show the session-wide reason up front, or allow a reset on "new task".

**m4. Skills cite step numbers across files.** Examples: "plumb-plan's step 3" (plumb-build:34), "charter rule 15" (plumb-test:45). Fix: inline a short paraphrase beside each reference.

**m5. Held calls are a speed bump, not a lock.** README.md:30 says a held call goes through when repeated. The charter gate also holds an edit to package.json until a side file is loaded (charter-gate.sh:5–8). Fix: say the gate adds one extra turn per held call, and tell operators how to disable it (Claude Code's hook settings).

**m6. "Working tree" and "local repository" are used for the same boundary.** README.md:30 says "nothing leaves the working tree", while session-start.md:16 and SKILL.md:21 say "local repository". Fix: use one term.
