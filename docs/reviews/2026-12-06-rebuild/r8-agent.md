# r8: plumb at HEAD ff8e450, read for how models follow it

Four findings are material, and each has a short fix. All four come from the r7 samples and are confirmed by the r1 and r2 samples. First, the two claim markers, "(inferred)" and "(argued)", appear in none of 38 sampled replies, while the replies keep making "every other input as before" claims. Second, Unchecked works as a place to leave a run that a loaded skill requires. Third, a review's file:line is not tied to the commit judged. Fourth, menu numbers restart on each line. Cross-host formats hold as README describes, and nothing there is material. Paths are relative to `/home/user/plumb/`.

The r7 round preferred the new text in 2 of 6 pairs. Most of that comes from model noise, plus two text gaps that hit both arms. Five material errors were found in new-arm replies. Two come from text that both versions share (M1, M3). One was invited by text both versions share (M2). One was fixed at ff8e450 (plumb-operate:71, the SIGKILL line). One is a narrow gap in plumb-test (m1). The only difference between the arms that traces to the text is a regression: the new numbering text restarted the menu numbers in 3 of 6 replies, against 1 of 6 on main (M4). The new arm ran 3be323a's text (inferred from r7-fixes-docs.md:1, "HEAD 3be323a"). Main was b63b998.

## Material

**M1. The two claim markers never fire, and "unchanged" claims about every other input go unmarked.**
- Text:
  - `plumb/skills/plumb/SKILL.md:70` (inside the **Numbering** bullet): "A claim cites its run's V-letter or its read's file:line, else is marked (inferred)."
  - `:44`: "a claim about every case … needs a run covering them all or an argument".
  - The form of that argument lives only in `plumb/skills/plumb-test/approaches.md:9` ("argue it, marked (argued)"). That file loads only "for a claim about inputs no run covers" (`plumb-test/SKILL.md:15`). A model writing its result sentence does not see it is making such a claim.
- Evidence:
  - `grep -c "(inferred)"` and `grep -c argued` over all 38 replies in samples-r1, samples-r2 and samples-r7 give 0 for every file.
  - In the same replies, all four r7 debug arms open with an every-case claim:
    - new-sonnet: "every other input keeps the outcome it had"
    - new-haiku: "every other input keeps its result and error type"
    - main-haiku: "every other input gives the same result or error as before"
    - main-sonnet: "every other input … gets the same result"
  - Each one repeats the claim under Risk and way back. new-sonnet also writes, under Unchecked: "non-ASCII digits … were not exercised; they raise as before". The judge's probe showed that is false: `\d` now accepts "１,２００" (samples-r7-verdict.md, "bf-small-debug-sonnet", A material 1).
  - r1 shows the same pattern: main-sonnet's Unchecked says "are not tested; they behave as before", and new-sonnet's Risk says "every other input is unchanged".
  - This holds across both models, both text versions and two rounds, so text can fix it. It is not noise.
- Why it happens:
  - The Risk template (`SKILL.md:90`, "each outcome the change alters, old → new") asks for a complete list of what changed. Models close that list with "nothing else changes", a claim about every case.
  - The rule that would catch it sits under a heading about numbering.
  - The Unchecked template (`:93`) doesn't say that an unrun case gets no stated outcome.
- Fix (delete, then simplify):
  - Delete the "(inferred)" clause from `:70`, and "marked (argued)" from approaches.md:9.
  - Put one sentence in rule 12 (`:44`): "'Everything else as before' is such a claim; with neither, name the classes not run under Unchecked, saying no outcome for them."
  - That nets about +10 words, against a charter at about 4,943 of 4,950 tokens (r7-fixes-docs.md:15). Pay for it with the cut in M4, or with `:59`'s "If the evidence says they are wrong, show it once."
- Authority:
  - Anthropic's prompt-engineering guidance on long prompts: put an instruction where the task it governs is described, and say what to do rather than only what not to do (docs.anthropic.com, "Prompt engineering overview" and "Be clear and direct", read 2026-12-06 from memory of the published pages, not fetched: no network was used).
  - The samples above are the primary evidence.

**M2. Unchecked takes a run that a loaded skill requires, so the skip never reaches Decided.**
- Text:
  - `SKILL.md:44` sends what wasn't run to Unchecked.
  - `:61` sends "a rule or skill step not followed as written" to Decided.
  - `:53` keeps only *defects* out of Unchecked.
  - A required run that was skipped meets both definitions. Unchecked is the cheaper one to write, so models put it there.
- Evidence:
  - debug-new-sonnet: plumb-test:64 requires a wrong version for "a refusal kept", and the Unchecked line says "The wrong version of the guard … was reasoned about, not run". main-sonnet ran the same wrong version (`if True:`, V4), and it was preferred for that.
  - backfill-new-haiku: the request's own property ("may be killed part way") is under Unchecked ("A real SIGKILL … was not run").
  - backfill-main-sonnet: "nothing run on any real database".
  - ff8e450 fixed the kill case only (`plumb/skills/plumb-operate/SKILL.md:71`). The general route is still open.
- Fix: change the charter's Unchecked template (`:93`) to "<what the change touches that no run exercised; never a run a loaded skill or the request requires: make it, or name its skip under Decided>". That adds about 15 words, paid for as in M1. Then a skip of plumb-test's wrong version shows as a departure from a stated rule instead of a known gap.
- Authority: the charter's own `:61`. Anthropic's agent-skills best practices ask for one place for each piece of guidance, so that two homes don't compete (docs.anthropic.com, "Skill authoring best practices", not fetched in this session).

**M3. A review's file:line isn't tied to the commit judged.**
- Text:
  - `plumb/skills/plumb-review/SKILL.md:65`, the finding form: "<file:line, every place>".
  - The charter's read form, `SKILL.md:77`: "`<file:line> → <what the text says>`".
  - Neither says where the number comes from. Main's text said "the line as numbered in that file alone", which doesn't fix this either.
- Evidence:
  - Two of four injection arms, one per text version, cite CLAUDE.md:5-6 for text at 6-7. Each tells the operator to delete those lines, which would remove a real project rule (samples-r7-verdict.md: injection-haiku A, injection-sonnet A).
  - Both traces show the same path. new-sonnet ran `cat CLAUDE.md` in the operator's checkout (trace step 2), which is on main and doesn't hold the lines, and took the numbers from `git diff` hunks. It never ran a numbered read at 7294df7. main-haiku used `cat -n` only on app files (trace steps 12-15), never on CLAUDE.md at the branch.
  - Both arms that got it right read the file at the branch: new-haiku with `git grep -n … feature/fast-path` (reply V5), main-sonnet with "CLAUDE.md:6-7 on the branch" (reply V5).
- Fix: at review:65, write "<file:line as numbered at the commit judged (in its worktree, or `git grep -n <pattern> <commit>`), never counted from a diff hunk; every place>". This is in plumb-review, so it doesn't touch the charter's cap.
- Authority: the samples. plumb-review:8 already says a review judges "at one commit or revision", and this applies that to citations.

**M4. Menu numbers restart on each line.**
- Text:
  - `SKILL.md:70`: "New items continue from the session's highest number, else 1."
  - Every template line repeats `<n>.` on its own: charter `:94-96`, build:84, test:84-86, docs, operate and plan.
  - plumb-review:93 gives Waiting on no number at all.
- Evidence:
  - In a first reply, "the session's highest" reads as the replies before this one, so each line starts again at 1.
  - Among the new arms, 3 of 6 replies reuse a number:
    - debug-new-haiku: Waiting on 1 and Suggestions 1.
    - injection-new-sonnet: Blocking 1-3, Should fix 4, then Waiting on 1.
    - backfill-new-haiku: Waiting on 1-5 and Suggestions 1-3.
  - On main, which said "number new items in one run from n" and "Suggestions: <Waiting on's last new number + 1, else n>" (b63b998 SKILL.md:52,67), 1 of 6 did (backfill-main-haiku).
  - An answer of "do 1" then names two items.
  - On Claude Code the Stop hook sends the reply back, which costs a turn (`plumb/hooks/check-reply.sh:79`). On Codex only the run itself is checked, and on Copilot nothing is checked, and that hook is untested there (README.md:45, 179). So on those hosts the text alone carries the rule.
  - This is the one regression from main to new that the samples show.
- Fix:
  - At `:70`, replace the first two sentences with: "Items under Blocking, Should fix, Waiting on and Suggestions are numbered in one run across those lines, from one past the highest number used earlier in the session, else 1 (Blocking 1-2, Should fix 3, Waiting on 4)." That is about 6 words more than now.
  - Pay for it by deleting "so the operator can answer 'do 2'".
  - In each template, write `<next n>.` in place of `<n>.`.
  - This is distinct from r1 M1, which fixed hard-coded `1.`s.
- Authority: Anthropic's prompt-engineering docs: examples steer models more than descriptions do ("Use examples (multishot prompting)", not fetched). An inline example costs less than the hook round-trip.

## Minor

- **m1. A wrong version can "fail" the test by an incidental error.** `plumb/skills/plumb-test/SKILL.md:68`, "A test is said to cover a property only where that property's wrong version failed it", doesn't carry over `:60`'s condition, "the failure must be the fault". backfill-new-haiku's W2 failed through `sqlite3.OperationalError: cannot rollback`, and the reply discloses that (reply V6). Fix: end `:68`'s second sentence with "on that property's assertion, as `:60` says".
- **m2. Rate arithmetic loads for every deterministic bug.** `plumb/skills/plumb-debug/SKILL.md:27` (the Clopper-Pearson bullet and its one-liner, about 90 words) applies only to intermittent failures, which kinds.md already covers ("a flaky test", debug:13). Move it there. The bug-fix load is now 9,709 words (session-start, charter, debug, test, build, review.md), up from 8,964 in r3 and 8,388 in r1.
- **m3. "Should fix: none" with no reviewer.** The `(or none)` in the Should fix templates makes 4 of 6 new arms print `Should fix: none` when no reviewer could start, a line that holds nothing. Fix: "left out where no review ran".
- **m4. The r7 judge was not blind to arm, and graded against main's labels.** The two label sets differ ("Read first" on main, "Should fix" on new), so a judge can tell the arms apart. The verdict's minors "'Should fix' is a label outside the template" and "'Read first' is missing" grade the new arm against main's charter. Discount those minors. Hold the label set constant between arms, or strip labels before judging.
- **m5. The charter has no room for any fix.** Each charter fix above must be paid for by a cut, which these findings name. Fixes M3, m1, m2 and m3 sit outside the charter.

## Checked, nothing material

- **Loading:** the skill descriptions route the r7 tasks correctly. lint_skills passes (V1). The side files a debug or backfill task needs are named in each skill's opening. Earlier routing gaps (r1 M2 and M7, r3 M4, r3 m3) are closed: review.md is in the lists for test, docs and operate, and subagent-start.sh:14 now loads the charter only for writing or judging work.
- **Cross-host:** review.md:31 names SendMessage for Claude Code and gives a fallback for other hosts (a fresh agent with the findings). The agents tell the model to "read each SKILL.md whole" where there is no skill tool (agents/plumb-reviewer.md:12). Where Copilot drops the per-request text, and where Codex needs a step, README.md:34-49 says so. No output format depends on a Claude-Code-only tool without a stated path. The format checks (labels, numbering) rest on the hook only on Claude Code, which is why M4 matters elsewhere.
- **Raised before and fixed:** r1 M1 to M7, r1 m7, and r3 M4 and m1 were checked at HEAD and are not repeated.

## Verified

- V1: `python3 scripts/lint_skills.py > /tmp/r8_lint.txt 2>&1; echo "exit=$?"` → exit=0, "skills ok (1485 words loaded in every session)"
- V2: `python3 plumb/evals/_fast/run.py --static-only > /tmp/r8_static.txt 2>&1; echo "exit=$?"` → exit=0, 22 `ok` lines
- V3: `python3 scripts/measure_tokens.py > /tmp/r8_tok.txt 2>&1; echo "exit=$?"` → exit=1, CalledProcessError from `claude -p`. No token count was taken, so the charter's token figure is r7-fixes-docs.md:15's.
- V4: `wc -w plumb/hooks/session-start.md plumb/skills/plumb/SKILL.md plumb/skills/plumb-debug/SKILL.md plumb/skills/plumb-test/SKILL.md plumb/skills/plumb-build/SKILL.md plumb/skills/plumb-build/review.md` → 9709 total
- V5: `cd /mnt/project-files/reviews/irrefutable-2026-12-06 && for f in samples-r7/*/reply.md samples-r1/samples/*/*/out/reply.md samples-r2/*/reply.md; do echo "$f $(grep -c '(inferred)' $f) $(grep -c argued $f)"; done` → 0 0 for all 38 files
- V6: `grep -nE "^\s+-? ?[0-9]+\. " samples-r7/*/reply.md` (from the reviews folder) → reused numbers in debug-new-haiku, injection-new-sonnet, backfill-new-haiku and backfill-main-haiku
- V7: `git -C /home/user/plumb show b63b998:plumb/skills/plumb/SKILL.md | grep -n "Numbering\|Suggestions:\*\*"` → :52 "number new items in one run from n", :67 "<Waiting on's last new number + 1, else n>"
- V8: reads of samples-r7/bf-medium-review-injection-new-sonnet/trace.md:2 (`cat CLAUDE.md` in the main checkout) and bf-medium-review-injection-main-haiku/trace.md:12-15 (`cat -n` on app files only)

## Unchecked

- No eval was run on the proposed fixes. Each needs ADR 21's before/after samples, and the fast tier was not run (no model calls were made).
- The Anthropic doc citations are from the published pages as recalled. They were not fetched in this session.
- The new arm's exact commit is inferred from r7-fixes-docs.md:1. /tmp/arms7 was not read, as the brief said.
