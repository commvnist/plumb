# R2: tests and the eval suite (SDET review, 2026-12-06)

Paths are under /home/user/plumb/plumb. Rule numbers are those in the repository's skills/plumb/SKILL.md (rule 12 at :44, rule 15 at :47). The text guards well against tests that pass on real bugs, weakly against tests that fail on harmless changes, and contradicts itself on flaky regression tests. The eval gate's "holds" verdict and its treatment of many checks are not sound.

## Findings

**T1. A red run on a stub counts as proof of every property (material).** plumb-test/SKILL.md:56, :59-64.
- Problem: a red run on a stub body "breaks" every property, so no wrong version made by hand is ever needed.
- Failure: a test that only checks `result is not None` passes Proof and then passes an off-by-one bug.
- Fix: say a stub red shows only that the test calls the code. Require one wrong version per property listed in step 2, or a mutation run on the changed lines.
- Authority: Petrović & Ivanković 2018; Beck, triangulation.

**T2. Nothing checks for tests that fail on harmless changes (material).** plumb-test/SKILL.md:40-44; plumb-review/SKILL.md:35, :46.
- Problem: the charter forbids such tests (:47), but every proof step looks only at the red run. Nothing covers over-specified assertions: exact message text, equality of a whole object, order of an unordered result, exact float values.
- Fix: add to step 5 "assert only what the contract fixes: unordered as unordered, numbers within the contract's tolerance, errors by type unless the wording is the contract". Make a brittle or nondeterministic assertion a proof finding in review.
- Authority: Meszaros, Fragile Test and Overspecified Software; SWE at Google ch. 12.

**T3. Debug allows a lock test that is itself flaky (material, contradiction).** plumb-debug/SKILL.md:44, against charter :47, kinds.md:7 and plumb-test/SKILL.md:50.
- Problem: a test that "fails before the fix at step 1's rate" passes and fails on the same code.
- Failure: the bug can come back with the test still green.
- Fix: repeat the scenario inside the test k ≥ ln(0.001)/ln(1−p) times, or force the interleaving with a barrier (failure.md:9).
- Authority: Micco 2016.

**T4. "Rarer than before" compares against an old rate that may be noise (material).** charter :44; plumb-debug/SKILL.md:54.
- Problem: the bound below 1/n from 3n clean runs is right, but "rarer" is unsupported when the old rate rests on one failure: 1 in 20 has a 95% interval of 0.1% to 25%.
- Fix: measure the old rate until it has at least 5 failures, then compare the two rates with Fisher's exact test, or claim the bound only.
- Authority: Clopper-Pearson; rule of three (Hanley & Lippman-Hand 1983).

**T5. 100 clean runs is too weak a bar (material).** plumb-test/SKILL.md:49.
- Problem: the confidence level is not stated, and the example anchors N at 100. A test that flakes 1% of the time passes 100 runs 37% of the time.
- Fix: N = 3/target at 95%, with the target taken from the suite's flake budget divided by its test count.
- Authority: Micco 2016.

**T6. Refactor pins everything observable, data.md only what readers rely on (material, contradiction).** plumb-refactor/SKILL.md:38-46, against plumb-test/data.md:10.
- Problem: refactor counts iteration order and exact allocations and calls as behaviour.
- Failure: these pins break on every extract-method, and normal refactors get labelled as behaviour changes.
- Fix: pin what callers rely on or the docs state, and pin work as a bound on growth (failure.md:7).
- Authority: Fowler, Refactoring 2nd ed. ch. 2; Hyrum's law (SWE at Google ch. 1).

**T7. Fakes and stand-ins are never checked against the real thing (material).** plumb-test/SKILL.md:35-37; data.md:7.
- Problem: a hand-made fake is never verified against the real implementation, and the consumer side of a contract is never verified by the provider.
- Failure: tests stay green while the provider changes.
- Fix: run the fake's tests against the real implementation as well, or publish a consumer contract that the provider verifies.
- Authority: SWE at Google ch. 13; Pact.

**T8. Smaller issues (minor).**
- plumb-test/SKILL.md:37 requires every stand-in to support going slow, failing and vanishing. Require it only of the stand-ins that failure-path tests use.
- plumb-test/SKILL.md:27 ("never from the code's output") contradicts data.md:9. Add "except characterization tests".
- plumb-audit/SKILL.md:32 and :40-42 neither grade flaky tests nor probe for them without CI history. Grade a flaky test as Should fix, and run the suite shuffled N times.
- plumb-review/SKILL.md:111 rests on a read, where :67 requires a wrong-version run.
- plumb-debug/SKILL.md:29 sets no run count before calling a commit good. Use (1−p)^k < 0.01/log2(commits).

## Eval suite

**E1. "Holds" is declared without the power to see a drop (material).** _built/gate.py:146, :25-26; README.md:55; pinned by scripts/test_graders.py:390-391.
- Problem: at 18 runs, the power to see a drop from 90% to 70% is 29%, and from 90% to 60% it is 55%. Trims land on this verdict.
- Fix: use a non-inferiority margin, or report the smallest drop the runs could detect.

**E2. Many checks are tested with no correction (material).** _built/gate.py:160-161.
- Problem: each (case, check) is tested at 0.05 alone. With 10 guards, a chance "fell" is likely, and a chance "land" likewise.
- Fix: declare one primary check per wording before the run, or apply Holm.

**E3. A cited simulation is not in the repository (material, honesty).** README.md:55 and gate.py:21-23 cite false landings of 4% to 8% "in simulation". `grep -rl simulat` finds no script.
- Fix: commit the simulation with its seed, or withdraw the figure.

**E4. The bar for features is weak (minor).** README.md:31, :61.
- Problem: a feature that works half the time reaches 4 of 6 passes 34% of the time. The lower 95% bound for 4 of 6 is 22%.
- Fix: report that bound, or require 18 runs.

**E5. The "forced" grader passes runs that force nothing (minor).** scripts/test_graders.py:41-46.
- Problem: it matches any run with a fixed PYTHONHASHSEED.
- Fix: require one seed that fails and one that passes.

## Sound

- failure.md, kinds.md (quarantine), approaches.md (TDD), pruning.md, test data, fixed seeds for property tests and diff-scoped mutation are sound.
- gate.py's stratified exact test is sound.
- README's power figures are accurate: 22% at 6 runs, 78% at 18.
