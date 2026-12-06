# r5: test and writer review (repository text, 2026-12-06)

Four findings are material: the debug lock test is permitted by one sentence and forbidden by the next, the review flow puts unfixed Should fix findings on a line most templates lack, the audit template has no line for a choice the audit must record, and the bisect and lock statistics assume independent repeats without saying so. Paths are under /home/user/plumb/plumb/skills. Rule numbers are those of the repository charter (plumb/SKILL.md), not the installed plugin copy, which still differs (21 rules, a different label list). I dropped what r2-test.md and r2-writer.md raised and the current text fixes: T1, T2, T4 to T8, W2 to W4 and W13 are now in the text.

## Material

**1. The debug lock test is allowed, then forbidden (contradiction left after T3's fix).**
- plumb-debug/SKILL.md:50: "the test repeats the scenario inside itself k times ... so it fails before the fix on at least 999 runs in 1,000."
- :51: "The test never itself passes and fails on the same code; one that would is no lock."
- plumb/SKILL.md:47 (rule 15): "No test ... both passes and fails on the same code."
- Problem: before the fix, the k-repeat test passes 1 run in 1,000, so it passes and fails on the same (unfixed) code. Read literally, :51 and rule 15 rule out the test :50 prescribes. An agent either drops the lock or breaks the rule.
- Fix: in both places, say a test's outcome must be fixed on the correct code, and its miss rate on the faulty code bounded and reported (as :50 does).

**2. Unfixed Should fix findings have nowhere to go.**
- plumb-build/review.md:133: "Put each Should fix finding left unfixed under the report's Should fix".
- review.md:84 says debug, refactor and plan send their reviews by this file. Plumb-docs, plumb-operate and plumb-test also send changes for review.
- Only plumb-build's template (SKILL.md:81) has that line. The charter's default template (plumb/SKILL.md:86-95), which debug and refactor fill ("Fill these lines of the charter's report", plumb-refactor/SKILL.md:61), has no Should fix line. Neither do the test, docs, plan and operate templates.
- Problem: after a refactor or debug review, an agent either drops a reviewer's finding or adds a label its template doesn't use. Formats then differ between skills.
- Fix: add a Should fix line to the charter's default template, or name in review.md where those skills put the finding.

**3. The audit records a choice under a line its template doesn't have.**
- plumb-audit/SKILL.md:32: "run the suite shuffled a bounded number of times ... the count named under Decided".
- The template (:51-57) has Verdict, Assumed, Verified, Unchecked, Blocking, Should fix and Suggestions, but no Decided.
- Problem: the run count that sets what "no order dependence found" means either goes missing or gets a label the audit's template doesn't use.
- Fix: put the count under Assumed or Verified, or add a Decided line to the template.

**4. The bisect and lock statistics assume every run is independent.**
- plumb-debug/SKILL.md:33: "(1−p)^k below 0.01 divided by log2 of the commits".
- :50: "k ≥ ln(0.001)/ln(1−p) for step 1's rate p".
- Both formulas are right only if each repeat fails independently with probability p. Step 1 (:26) measures p over separate runs, but :50 repeats the scenario inside one process, where warmed caches, a fixed hash seed or reused state can make repeats fail together or not at all. The real miss rate can then be far above 1 in 1,000.
- :61 ("Fisher's exact test separates the old and new counts") names no significance level and doesn't say whether the test is one-sided.
- Fix: measure p the way the lock test repeats the scenario (inside one process), or reset state between repeats. Say "one-sided, p < 0.05".

## Minor (sentences that must be read twice)

- plumb-refactor/SKILL.md:137: "bugs included and marked as "Tests ahead of a change" in plumb-test's data.md says." The sentence doesn't parse; it needs "marked, as ... says."
- plumb-test/SKILL.md:49: "Scale the proof charter rule 15 asks for to what the test is said to cover". Rewrite: "Prove the test against each property it is said to cover, as Proof below says."
- plumb-build/review.md:126-127: "raised in round 3 or later", next to "Round 3 is the last." "Or later" can never apply.

## Checked and sound

- Rule 12's bound (3n clean runs put the rate below 1 in n at 95%).
- plumb-test step 7's N = 3/target.
- The bisect union bound, given independent runs.
- Stub reds no longer count as proof of every property (plumb-test :59).
- Brittle assertions are a proof finding (plumb-review :36).
- Characterization tests are an exception to "never from the code's output" (plumb-test :28).
- Charter rule references in plumb-test, plumb-review, plumb-build and plumb-debug point at the right rules.
- The README's label list (13 labels, in order) matches the charter's (:66).
