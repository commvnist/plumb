# r7 fixes: docs and skill text (HEAD 3be323a, uncommitted)

Every item the brief names is fixed in the working tree of /home/user/plumb. Nothing is committed. `python3 plumb/evals/_fast/run.py --static-only` exits 0 with 22 of 22 `ok`, and that run includes the other agent's hook and test edits. No model eval was run (see Unchecked).

## 1. What Should fix holds (pe 3)

- Before, in the charter `plumb/skills/plumb/SKILL.md:94` and in `plumb-docs/SKILL.md:58`, `plumb-operate/SKILL.md:87`, `plumb-plan/SKILL.md:84` and `plumb-test/SKILL.md:84`: `<each reviewer finding left unfixed, and why> (or none)`
- After, in all five: `<each Should fix finding of the reviewer's left unfixed, and why; a Blocking finding still standing goes under Waiting on> (or none)`. This is r7-pe's proposed text, word for word.
- `plumb-build/SKILL.md:84`:
  - Before: `each Should fix finding of the reviewer's left unfixed, as review.md's "After the verdict" says.`
  - After: `<n>. <title>: <each Should fix finding of the reviewer's left unfixed, and why, as review.md's "After the verdict" says; a Blocking finding still standing goes under Waiting on> (or none)`
- `plumb/README.md:61`:
  - Before: `… and, in a report of a change, each reviewer finding left unfixed`
  - After: `… then Should fix, those worth fixing that don't. In a report of a change, Should fix holds each reviewer Should fix finding left unfixed, and a Blocking one still standing goes under Waiting on`
- Charter token cap: the new wording adds about 73 characters, so I made two cuts to stay under 4,950 tokens. It now holds about 4,943 (`lint_skills.tokens`). No guard phrase was cut, and the record.md link is untouched. The two cuts:
  - `:70` Numbering: dropped `Each item opens with a short title.`. Every numbered template line already shows `<title>`, and "keeps its number and title" stays.
  - `:96` Suggestions: dropped `, and offers to record what was costly to find`. It restated rule 19, which already says to offer under Suggestions.
- ADR 29 `:44` and `plumb/CHANGELOG.md:43` were changed to match.

## 2. ADR 29: its status and its source (pe 4)

- `plumb/RATIONALE.md:62`: `| Proposed |` → `| Accepted |`.
- `docs/adr/0029-thirteen-report-labels.md:16` source:
  - Before: `(outside this repository), finding E3`
  - After: ``(`docs/reviews/2026-12-06-rebuild/comparison.md`), finding E3``
- Which file raised the label issue: E3 sits in `comparison.md:68`, "### E3. Twenty report labels and a 1,036-word Output section". That is the pre-round comparison review, not an r1 or r2 file. Copy comparison.md into `docs/reviews/2026-12-06-rebuild/` under that name.
- The path is in backticks, not a link, so `check_refs.py` passes before the folder exists.
- `:80` gains: "The owner accepted this record under the standing grant for the 2026-12-06 rebuild: full authority to rewrite plumb, record its decisions as ADRs, then merge and release."
- The other ADR this branch adds is `0028-*` (from `git diff --name-only b63b998 -- docs/adr`). `grep -n "outside this repository"` over it finds nothing. It cites `docs/reviews/2026-12-05-ux`, which is in the repository.

## 3. Changelog claim about network commands (pe 5)

`plumb/CHANGELOG.md:58`:
- Before: `refuses any command from plumb-reviewer or plumb-auditor that pushes, writes to a host through gh or glab, or reaches the network, and its pre-push …`
- After: ``On Claude Code, `hooks/charter-gate.sh` refuses any command from plumb-reviewer or plumb-auditor that runs a `git push`, a write through `gh` or `glab`, or `curl` or `wget`; anything else their shell can do rests on their instructions (README, What plumb can and can't stop). Its pre-push …``

This matches README.md:59-63 item for item. I did not touch the hold's own wording.

## 4. plumb-debug's k from a lower bound (test 4)

- `plumb-debug/SKILL.md:27`, a new bullet in step 1:
  - Before using p, repeat until at least 5 failures are seen.
  - p is then "the lowest rate at which that many failures or more still has a 5% chance (the one-sided 95% Clopper-Pearson bound)".
  - Worked example: 5 of 20 gives 0.104, not 0.25.
  - A one-line, scipy-free `python3 -c` command prints p for f failures in n runs.
- `:35` (bisect):
  - Before: "For a failure at rate p … so the whole search misjudges a step under 1% of the time."
  - After: "For a failure at step 1's rate p … The whole search then misjudges a step under 1% of the time, at 95% confidence."
- `:52` (lock):
  - Before: "for the failure's rate p. It then still passes … at most 1 run in 1,000."
  - After: "for step 1's rate p (k = 63 for 5 failures in 20 runs). It then … at most 1 run in 1,000, at 95% confidence."
- `:54`: Verified now gives "the failures and runs p rests on, p, k, …".
- RATIONALE's debug step 1 row cites Clopper and Pearson 1934. CHANGELOG:34 says both counts use the lower bound.
- Arithmetic, from `python3 /tmp/r7d/cp.py`, a bisection on the binomial tail:

  | Failures in runs | p_L | k at p_L | k at the point estimate | Miss at p_L with that k |
  |---|---|---|---|---|
  | 2/10 | 0.0368 | 185 | 31 | 0.313 |
  | 1/10 | 0.0051 | 1347 | 66 | — |
  | 5/20 | 0.1041 | 63 | 25 | 0.064 |

  - These match r7-test's figures.
  - 0.0368 is the known Beta(2,9) 5% quantile.
- The command as written in the skill prints `0.1041` for 5/20 and `0.0368` for 2/10. `ceil(log(0.001)/log(1-0.1041))` gives 63.

## 5. Minor items

**a. Chance verdicts across ten checks (evals/README.md:55).**
- Before: "with ten checks and no real effect anywhere, a chance 'land' or 'fell' turns up in about two runs in five."
- After: "The exact test is conservative: a check with no real effect lands by chance at most 1.9% of the time at 6 runs a side, 3.3% at 18 and 2.8% at 30 (`python3 _built/sim_inflation.py --size`, worst pass rate from 5% to 95%). So with ten independent checks … 18% of runs at 6 runs a side, 28% at 18 and 25% at 30."
- Run: `cd plumb/evals && python3 _built/sim_inflation.py --size` → exit 0:
  - "6 runs a side: size 1.9% (at a pass rate of 50%); any of ten checks 18%"
  - "18 …: size 3.3% (… 50%); … 28%"
  - "30 …: size 2.8% (… 70%); … 25%"
- This agrees with `/tmp/r7t/stats.py`: 0.0193, 0.0326, 0.177 and 0.282.

**b. False landings, now measured (owed.md:176, evals/README.md:55, gate.py:21-22).**
- New file `plumb/evals/_built/sim_inflation.py`:
  - It is deterministic and finishes in about 2 s.
  - It drives `gate.decide` itself at stages 6, 18 and 30, on one model with no real effect, with 20,000 trials per rate and seed 1.
  - It caches `stratified_p` and `power` by their arguments; the verdicts are unchanged.
- Run: `cd plumb/evals && python3 _built/sim_inflation.py` → exit 0. False landings among reproduced cases:

  | Main pass rate | 20% | 30% | 40% | 50% | 60% | 70% | 80% | 90% |
  |---|---|---|---|---|---|---|---|---|
  | False landings | 3.7% | 5.1% | 5.8% | 6.5% | 7.0% | 7.5% | 7.7% | 5.8% |

  - A second run gives the same md5 (75d11456…).
  - r7-test's own simulation gave 6.4% to 7.9% at 50% to 90%. It used its own loop, not `decide`.
- The README sentence "by an amount no script in this repository measures" now cites the run.
- The gate.py docstring now names the script.
- The owed row now records the one-model figure. It still owes the two-model stratified case, which the simulation doesn't run.

**c. A wrong version that deletes code (plumb-test).**
- `failure.md:9`:
  - Before: "…and see the test fail without it."
  - After: "…and see the test fail on a wrong version that removes or weakens only it (the lock dropped, the check moved out of its transaction). A missing guard is the fault this test exists for, so here that edit is the realistic wrong version."
- `SKILL.md:68`: "…never code deleted or bypassed" gains ", except a concurrency mechanism as failure.md says."

**d. The sentence lint (scripts/lint_skills.py:305-388).**
- `doc_prose` drops ``` and ~~~ fences. It also drops indented code blocks, but not indented text that continues a list item.
- `doc_sentences` changes:
  - It splits only after `.`, `?` or `!`, never at `;`.
  - It never splits after e.g., i.e. or vs.
  - It holds each code span as one unit, so neither a `.` nor a `|` inside a span splits it.
  - It keeps `\|`.
- `long_doc_sentences(docs=None)` and `record_roots(readme=None, hook=None)` now take texts as arguments.
- `record_roots` ignores the hook's comment lines (r7-test's minor).
- The stricter splitter found 3 sentences over 40 in plumb/README.md, all hidden before by a `;` split. I split each:
  - `:53` "the head lines": 42 words.
  - `:61` "findings": 43 words.
  - `:69` "Every other item…": 45 words. It is now "…T1 an explanation's trace). You overturn a choice by its letter (D2), and the work built on it is redone."

**e. Tests (scripts/test_lint_skills.py:131-190).**
- `DocSentences` has 4 tests and `RecordRoots` has 4, each with passing and failing inputs. They include a check that the repository itself passes.
- The static tier finds the file through `glob(scripts/test_*.py)` (`_fast/run.py:48`), and it shows `ok   python3 scripts/test_lint_skills.py`.
- Run: `python3 scripts/test_lint_skills.py` → "Ran 21 tests … OK".
- Wrong versions: `python3 /tmp/r7d/mut/run.py` copies lint_skills.py and the test file, replaces one string in the copy and runs the suite. Each wrong version fails its own test:
  - M1: split at `;`
  - M2: no abbreviation merge
  - M3: code spans not held
  - M4: ~~~ fences kept
  - M5: indented code kept
  - M6: comment lines count
  - M7: indented list text dropped as code
  - In each copy `test_the_repository_passes` also errors, because the copy's ROOT has no docs.

## Final runs (from /home/user/plumb)

- `python3 scripts/check_refs.py` → "references ok".
- `python3 scripts/lint_skills.py --update`, then `python3 scripts/lint_skills.py` → "skills ok (1485 words loaded in every session)".
  - The lock's diff holds only my files' word counts and the new Should fix repeat. No hook text count moved.
  - Words before → after: charter 2827 → 2824; plumb-build 1733 → 1748; plumb-debug 2208 → 2340, mostly the inline command; plumb-docs, operate and plan +13 each; plumb-test 1664 → 1685; failure.md 204 → 241.
- `cd plumb/evals && python3 _fixtures/write_cases.py --check` → "cases ok". No guarded phrase changed, so the guards were not regenerated.
- `python3 scripts/build_codex.py` → exit 0.
- `python3 plumb/evals/_fast/run.py --static-only` → exit 0, 22 of 22 `ok`.

## Unchecked and notes

- No model eval was run.
  - `_fast/run.py --dry-run` → exit 0. It reports "full suite: the selection covers 100% of the suite", because it diffs against main across the whole rebuild, and it lists many "owed a case" lines. It can't select cases for this change alone.
  - The Should fix wording and the plumb-debug bound have no before/after samples. ADR 21 asks for them before release.
- `docs/reviews/2026-12-06-rebuild/comparison.md` doesn't exist yet. ADR 29 cites it by that name.
- `plumb/evals/_built/gate.py` was not in the brief's file list. I changed only its docstring (2 lines) so it no longer says the inflation is unmeasured.
- `scripts/hooktest.py` (untracked) and the hooks and test_* changes are the other agent's. I didn't touch them.
