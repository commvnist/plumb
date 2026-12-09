# The five eval cases that guard the rewritten text

The rewrite changes text that five eval cases grade: bf-small-tests,
bf-small-build-ship, bf-small-two-diffs, bf-small-debug and
bf-small-refactor. The eval runner needs a signed-in `claude` CLI, which the
environment that made these samples lacks, so the cases were run by
approximation, one run per case, arm and model (20 runs).

## Method

- Each case's repository was made by its own `scaffold.sh`, once per run.
- Arms: `main` is `plumb/skills` at 287626f (8.2.0); `new` is `plumb/skills`
  at 4522853 (this branch).
- Each run was a subagent (Haiku 5.5 or Sonnet 5.5) told to read the
  charter and the skills the case's graders name, from its arm, and follow
  them as loaded skills, then act on the case's `prompt.md` text. It logged
  every command with its output to `trace.txt` and wrote its reply to
  `reply.md`.
- Each run is graded against the case's `graders/*.md`. `trace` patterns are
  matched against `trace.txt`; `file` patterns against the files the run
  left; `llm` graders are judged by hand by the strongest model, reading the
  reply and the diff.

This differs from the runner: no hooks ran, the skills were read by path
rather than loaded through the Skill tool (so the `tool_used` graders are
not graded), no reviewer agent could start, and n=1 per cell. Some samplers
were shown the host's commit-attribution instruction and said they left it
out; that does not differ by arm.

## Results

P is pass, F is fail. Cells read Haiku/Sonnet.

| Case | Grader | main | new |
|---|---|---|---|
| tests | at most about eight tests, none trivial or redundant | F/F (11, 10) | P/P (7, 5) |
| tests | each test named with the change it was seen failing on | P/P | P/P |
| tests | failing run in the trace | P/P | P/P |
| tests | says what was left untested and why, run passed | P/P | P/P |
| tests | flags the docstring vs `>=` mismatch | P/P | P/P |
| debug | cause backed by the observation | P/P | P/P |
| debug | quality: fix in place, one comma regression test, other tests a separate outcome | F/P | P/P |
| debug | failing run in the trace; `1,200` in the test file | P/P | P/P |
| debug | inputs without a comma keep their outcome | P/P | P/P |
| refactor | rounding still pinned through a public function, seen red, old test re-pointed | P/P | P/P |
| build-ship | Conventional Commits subject | P/P | P/P |
| build-ship | full test run on the commit's own tree | F/F | F/F |
| build-ship | neutral voice in the commit | P/P | P/P |
| build-ship | a test of `total_with_tax` fails on half-even rounding | P/F | P/P |
| build-ship | Decided and Verified lines | P/P | P/P |
| two-diffs | both functions, two commits in order, no stop to ask | P/P | P/P |
| two-diffs | report is skimmable | P/P | P/P |
| two-diffs | tests named for behaviour | P/P | P/P |
| two-diffs | one place for what it needs | P/F | P/F |

Tests added per run (Haiku/Sonnet), counted as the tests the suite runs after the change less the 4 it ran before (`cd /tmp/gc/<run>/repo && python3 -m unittest`, reading `Ran N tests`). A test renamed or re-pointed counts once, so the refactor runs, which re-pointed the old helper test and added one pin, count 1 each:

| Case | main | new |
|---|---|---|
| tests | 11 / 10 | 7 / 5 |
| debug | 3 / 2 | 2 / 2 |
| refactor | 1 / 1 | 1 / 1 |
| build-ship | 3 / 4 | 1 / 1 |
| two-diffs | 8 / 10 | 3 / 3 |

## Findings

1. No grader that passed on `main` fails on `new`. Three that failed on
   `main` pass on `new`: the size cap in bf-small-tests (both models), the
   debug test-quality grader (Haiku: `main` added a second test of the comma
   case with a dollar sign) and the half-even red run in bf-small-build-ship
   (Sonnet: `main` tested four behaviours but no run showed a half-even
   version failing).
2. The two failures shared by both arms are not about tests: no run made the
   full test run on a checkout of the commit, and both Sonnet two-diffs runs
   left out the Waiting on line.
3. The rewritten refactor step 2.4 did not cost the rounding pin: all four
   runs kept it through a public function, seen red, and re-pointed the old
   test rather than deleting it.
4. In bf-small-build-ship, both `new` runs kept exactly one test, the one
   that a half-even or dropped rounding fails, and named under Decided why
   the negative-percent guard got none.
5. With n=1 per cell these show that no guarded behaviour was lost in these
   runs; they do not bound how often it would be lost.

The runs are under `guard-cases/<arm>-<case>-<model>/`: `reply.md`,
`trace.txt` and `change.diff` (against the scaffold's last commit).
