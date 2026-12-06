# r8 fixes: skill, doc and ADR text (working tree /home/user/plumb, base ff8e450, uncommitted)

Every finding the brief listed is fixed in the working tree. The charter stays under its cap at about 4,944 of 4,950 tokens. `python3 plumb/evals/_fast/run.py --static-only` exits 0 with 23 of 23 ok, the new scripts/test_debug_bound.py included. Nothing is committed. docs/reviews/2026-12-06-rebuild/ is untouched. No hook, mutate_hooks.py, test_check_*.py, test_charter_gate.py or owed.md was edited.

## Per finding

**1. Claim markers (agent M1)**
- plumb/skills/plumb/SKILL.md:44 (rule 12). Before: "a claim about every case (any input, all callers, no regression, fixed) needs a run covering them all or an argument, else it holds only for the cases run and the rest go under Unchecked." After: "a claim about every case (any input, all callers, no regression, fixed, "everything else as before") needs a run covering them all or an argument; else it holds only for the cases run, and Unchecked names the classes not run, claiming no outcome for them."
- SKILL.md:70. Deleted "A claim cites its run's V-letter or its read's file:line, else is marked (inferred)."
- plumb-test/approaches.md:9. Before: "**A claim about inputs no run covers:** argue it, marked (argued)." After: "**A claim about inputs no run covers** ("everything else as before" is one): argue it."
- plumb-test/SKILL.md:15. The approaches.md load line now says the same, so the file loads when a reply makes that claim.
- Marker uses removed elsewhere:
  - plumb-debug/SKILL.md:85,89 (the example) now cites importer/dates.py:17 in place of "(argued…)".
  - plumb/README.md:79 drops "argued;".
  - plumb-build/operability.md:34: "Mark the figure (inferred)…" → "Where the load is unmeasured, say so beside the figure."

**2. Unchecked absorbs required runs (agent M2)**
- SKILL.md:93. Before: `<what the change touches that no run exercised>`. After: `<…that no run exercised; never a run a loaded skill or the request requires: make it, or name its skip under Decided>`. The guarded prefix `- **Unchecked:** <what the change touches` is kept.

**3. file:line at the commit judged (agent M3)**
- plumb-review/SKILL.md:67 has a new bullet under the finding form: "A file:line is the line as numbered at the commit judged: read it in that commit's worktree, or by `git grep -n <pattern> <commit>`. Never count it from a diff hunk or from another checkout."
- It is a separate bullet so that the guarded phrase `<file:line, every place>` (bf-large-audit-all) stays, and so that no backtick sits inside the code span.
- The charter's read form is unchanged. The fix needs about 10 tokens, and the cap has about 6 left.

**4. Menu numbering (agent M4)**
- SKILL.md:70. Before: "…are numbered so the operator can answer "do 2". New items continue from the session's highest number, else 1." After: "…are numbered in one run across those lines, from one past the session's highest number, else 1 (Blocking 1-2, Should fix 3, Waiting on 4)."
- `<n>.` → `<next n>.` in every menu template line: the charter (:94-96), test, build, operate, plan, docs, auto, explain, jira and ship, plus review's finding form (:65).
- plumb-review:94 Waiting on is now `<next n>. <title>: <each question …; then the yes to post> (or none)`.
- Hooks agree, from a read only. plumb/hooks/check-reply.sh:79-80 and menu.sh items_of number Blocking to Suggestions in one sequence from the session's next number, and they take an inline `N. ` after the label or nested items.

**5. Clopper-Pearson command (pe 1, agent m2)**
- The whole rate bullet moved from plumb-debug/SKILL.md:27 to plumb-debug/kinds.md:7-15, as a new kind, "An intermittent failure".
- kinds.md's load line at SKILL.md:13 now opens "an intermittent failure (a flaky test included)", and its own opening says "one of the kinds below".
- SKILL.md:26 keeps "Measure an intermittent one as a rate…" (guarded) and adds "kinds.md gives the rate p that steps 2, 5 and 7 use, and the run budget it needs."
- The command now sits in a fenced block (the lint counts backticked text as a sentence). It departs from r8-pe's version in one way: r8-pe's `comb(n, i) * p**i` still overflows at large f (V3), and an `lgamma` form lost precision at n = 100,000 (V4). The command used is:
  `python3 -c "from math import exp, log, log1p; from itertools import accumulate; from functools import reduce; f, n = 5, 20; c = list(accumulate((log((n - j) / (j + 1)) for j in range(f - 1)), initial=0.0)); tail = lambda p: 1 - sum(exp(c[i] + i * log(p) + (n - i) * log1p(-p)) for i in range(f)); print(reduce(lambda b, _: (b[0], sum(b) / 2) if tail(sum(b) / 2) >= 0.05 else (sum(b) / 2, b[1]), range(60), (0.0, 1.0))[0])"`
- The text calls the result exact "to about 12 digits", not "rounded down", because float bisection lands within about 1e-12 of the bound on either side (V5).
- New test: scripts/test_debug_bound.py. It extracts the fenced command line holding `f, n = 5, 20` and checks:
  - 5/20 gives a value in [0.1040, 0.1041];
  - for 1/10, 5/200, 5/2000, 5/100000 and 300/2000, each run finishes under 5 s and lands within 1e-10 relative of a 60-digit Decimal bisection.

**6. Budget and fallback (pe 2)** (kinds.md:8,13,14)
- "Repeat until at least 5 failures are seen, capped at a run budget named under Decided, as plumb-test's step 7 caps a flaky test's runs."
- "Where the budget ends with 1 to 4 failures, take the bound at that f and report it. The runs a lock or a bisect needs then grow sharply: 1 failure in 10 runs gives step 5's k = 1347, against 63 for 5 in 20."
- "With no failure in N runs, report only that the rate is below 3/N at 95% confidence. The failure is not reproduced, and no lock or bisect can be sized from a rate."

**7. ADR 29 (pe 3)**
- docs/adr/0029-thirteen-report-labels.md:16: the backticked path is now the link `[docs/reviews/2026-12-06-rebuild/comparison.md](../reviews/2026-12-06-rebuild/comparison.md)`. check_refs resolves it, but only while that directory is in the tree, and it is still uncommitted.
- :80. Before: "The owner accepted this record under the standing grant…". After: "commvnist's request of 2026-12-06 for the rebuild gave "full authority to rewrite, … ADRs, formats and the repo layout ... record decisions as ADRs ... After an independent final review, merge and release." This record is accepted under that request."

**8. review.md two homes (pe 4)**
- plumb-build/review.md:45. After: "A Blocking finding raised in one round and still standing after the next goes under Waiting on, with both sides' evidence; a Should fix finding left unfixed stays under Should fix."
- :46 now says "Every Blocking finding still standing after it…"

**9. Minors**
- plumb-test/SKILL.md:68: "…only where that property's wrong version failed it on that property's assertion, never by an incidental error."
- "Should fix: none" with no review: every Should fix template now ends "(or none, where a review ran)". This agrees with the charter's Form at :67: a line with nothing to say is left out unless its template gives a none.
- plumb/evals/_built/gate.py:22-24 now reads: "above a single stage's size (at most 3.3%): … 3.7% to 7.7% … above the nominal 5% at every rate but 20%."
- plumb/evals/README.md:55 adds: "The ten-check figures above are for a single stage: at up to 7.7% per check across the stages, ten independent checks with no real effect give a chance "land" in up to about 55% of gate runs (1 − 0.923¹⁰)."
- README.md:69: "made by commit, revert, cherry-pick, merge or pull" (matches :154 and check-commit.sh:194).

**Paid for in the charter**
- Cuts:
  - "If the evidence says they are wrong, show it once." (:59)
  - "Decided, Assumed and Verified items are lettered D1, A1 and V1." (:70; every template already letters them)
  - "(plumb-build's step 7)" at :53 (the Reviewed template still names it)
  - the "(inferred)" sentence
  - "so the operator can answer "do 2""
- Rule 12's "chosen so that it would show the claim false if it were" is kept: guard claim-bounded quotes it.

**Also updated**
- plumb/RATIONALE.md: rows for rule 12, Evidence, Numbering, debug 1 and kinds.md (Clopper-Pearson moved there, with the budget), review step 6, and build review.md.
- plumb/CHANGELOG.md Unreleased: the example line that "marks … as argued" is corrected; the round-3 line now says Blocking only; four new bullets cover markers and Unchecked, numbering and Should fix, the review file:line, and the plumb-test assertion.
- scripts/lint.lock (--update): word counts changed and pinned repeats were renamed `<n>` → `<next n>`. plumb-debug's own load fell 8363 → 8309; kinds.md rose 282 → 563 words, mostly the command.

## Verified
- V1: `python3 plumb/evals/_fast/run.py --static-only > /tmp/static.txt 2>&1; echo "exit=$?"` → exit=0, 23 `ok` lines, including scripts/test_debug_bound.py
- V2: `python3 scripts/test_debug_bound.py` → exit=0, Ran 2 tests, OK
- V3: wrong versions, with the test copied to /tmp/wv/scripts and kinds.md copied to /tmp/wv/plumb/skills/plumb-debug with its command line replaced:
  - by the old grid command → exit=1, FAILED (failures=2, errors=3): 1/10 printed 0.0052 and 5/200 printed 0.01, both above the exact bound; 5/2000, 5/100000 and 300/2000 exited 1 (OverflowError);
  - by r8-pe's comb bisection → exit=1, FAILED (errors=1): 300/2000 overflows.
- V4: an `lgamma` variant printed 1.9701695665e-05 for 5/100000 against the exact 1.9701695640e-05. That is 1.3e-9 above the exact bound, so it was rejected.
- V5: the final command against the Decimal bisection:
  - 5/20 0.104081, 5/200 0.009901, 5/2000 0.000986, 5/100000 1.97e-05, 300/2000 0.137003, 1/10 0.005116, 5/10^7 and 3000/10^6;
  - relative error at most 1.1e-12, each run 0.02 to 0.09 s.
  - `ceil(ln 0.001/ln(1−p))` gives 63 for 5/20 and 1347 for 1/10.
- V6: `cd plumb/evals && python3 -I _built/sim_inflation.py` → 3.7% (20%) … 7.7% (80%), 5.8% (90%). `--size` → 1.9% / 3.3% / 2.8%, any of ten 18% / 28% / 25%. 1−(1−0.077)^10 = 0.551.
- V7: `python3 scripts/check_refs.py` → exit=0, "references ok". An earlier run failed on the claim-bounded guard, so that phrase was restored. `python3 scripts/lint_skills.py` → exit=0, "skills ok (1485 words loaded in every session)".
- V8: charter tokens by lint_skills' own `tokens()`: 4943.3 before, 4944.0 after (cap 4950).
- V9: `cd plumb/evals && python3 _fixtures/write_cases.py` → exit=0, no case file changed. `python3 scripts/build_codex.py` → exit=0.

## Unchecked
- The fast eval tier was not run: no model runs, so there are no before/after samples of real output for these text changes, as ADR 21 asks. That must be done before landing.
- ADR 29's link and RATIONALE's citations of docs/reviews/2026-12-06-rebuild/r8-agent.md resolve only once that directory is committed.

## For the coordinator (files outside this brief)
- plumb/evals/owed.md:75 still describes "an argument marked (argued)" and "an (argued) claim citing lines". That is now stale.
- CONTRIBUTING.md:32 still says an inferred count "stays marked (inferred)". This is contributor guidance for commit bodies, not the reply marker, but it uses the same word.
- plumb/hooks/check-commit.sh:3's header comment says "(by commit, revert or cherry-pick, or a merge on the host)", while its code at :194 also reads local merge and pull.
