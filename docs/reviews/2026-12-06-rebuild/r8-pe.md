# r8: principal-engineer review of plumb HEAD ff8e450 (base origin/main b63b998)

Five material findings: plumb-debug's new Clopper-Pearson command crashes or stalls on any failure rarer than about 1 in 200 and rounds its bound the unsafe way; the "at least 5 failures" rule has no budget or fallback; ADR 29's fix for an uncheckable source cites a path that does not exist; plumb-build's review.md gives a Should fix finding left unfixed two homes; and eight known non-equivalent mutant survivors, two of them README promises, are recorded nowhere a contributor reads. The r7 hook fixes hold on every form probed. Nothing in /home/user/plumb was changed; scratch work is in /tmp/r8pe.

- **Verified:**
  - V1: `python3 plumb/evals/_fast/run.py --static-only > /tmp/r8pe/static.txt 2>&1; echo "exit=$?"` → exit=0, 22 of 22 ok.
  - V2: `python3 scripts/mutate_hooks.py > /tmp/r8pe/mutate.txt 2>&1` → exit=0, "61 of 73 killed; 12 survived; control B0 survived"; survivors G10, G14, R13, R16, K08, K10, K16, K18 plus G13, G16, R07, K14 (marked likely equivalent); 25 min 54 s on 4 cores.
  - V3: plumb-debug's one-liner as written, f, n = 5, 20 → `0.1041`; f, n = 5, 400 → `0.005` after 14.0 s; f, n = 5, 1000 → no result within 120 s; f, n = 5, 2000 → exit=1, `OverflowError: int too large to convert to float`.
  - V4: `/tmp/r8pe/cp.py` (exact lower bound by bisection, complement sum in log space): 5/20 → 0.104081 (grid 0.1041, k 63 both); 5/200 → 0.009901 (grid 0.0100, k 688 instead of 695, miss 0.00106); 5/1000 → 0.001972 (k 3451 instead of 3500, miss 0.00110); 5/5000 → 0.000394 (miss 0.00111).
  - V5: the replacement one-liner in finding 1 → 5/20 `0.104081`, 5/200 `0.009901`, 5/5000 `0.000394`, 5/100000 `2e-05`, 20/1000 `0.013293`, each instant.
  - V6: `cd plumb/evals && python3 -I _built/sim_inflation.py --size` → 1.9% / 3.3% / 2.8%; any of ten 18% / 28% / 25%. `python3 -I _built/sim_inflation.py` → 3.7% (20%), 5.1%, 5.8%, 6.5%, 7.0%, 7.5%, 7.7% (80%), 5.8% (90%), 2.5 s. Both match the README and owed.md.
  - V7: `git cat-file -e HEAD:docs/reviews/2026-12-06-rebuild/comparison.md; echo "exit=$?"` → `fatal: path ... does not exist in 'HEAD'`, exit=128; `test -e` on the working tree → 1.
  - V8: `/tmp/r8pe/scr/probe_gate.py` (a repo whose unpushed commit adds a GitHub-token-shaped line) → held on all 24 forms: `git push;echo`, `(git push)`, `git push>/dev/null`, `git push 2>&1|tail -1`, `git push&&echo ok`, `HEAD:refs/heads/x`, `main~0`, `@`, `+main`, `"$(git branch --show-current)"`, `$(git symbolic-ref --short HEAD)`, `command`/`nice`/`exec git push`, `GIT_TRACE=1`, `--repo=origin`, `--follow-tags` and others.
  - V9: `/tmp/r8pe/scr/probe_commit.py` → check-commit answers `git commit -m x;echo`, `&&git log`, `(git commit -m x)`, `>/dev/null`, `2>&1|tail`, `git commit;`, `--amend`, `-qm`. `/tmp/r8pe/scr/probe_merge.py` → a local `git merge -m "I merged side"` with a credit trailer, `(git merge ...)` and `git pull --no-rebase` are each flagged for the credit.
  - V10: `/tmp/r8pe/scr/probe_k10.py` → a commit body opening `Why:` gets the label note today; `grep -n "Why:" scripts/test_check_commit.py` → only :148, a case asserting something else.
  - V11: the k arithmetic: ln(0.001)/ln(1−0.104) = 62.90, so 63; (1−0.104)^63 = 0.00099.

## Material

**1. plumb-debug's Clopper-Pearson command fails on the rare failures it exists for, and rounds the bound in the unsafe direction.**
plumb/skills/plumb-debug/SKILL.md:27: `python3 -c "from math import comb; f, n = 5, 20; tail = lambda p: sum(comb(n, i) * p**i * (1 - p)**(n - i) for i in range(f, n + 1)); print(min(j / 10000 for j in range(10001) if tail(j / 10000) >= 0.05))"`
- What fails: the step asks for 5 failures, so a failure at 1 in 200 needs about 1,000 runs, and 1 in 1,000 needs about 5,000.
  - The command sums the upper tail term by term over a 10,001-point grid. It takes 14 s at n = 400 and more than 120 s at n = 1,000 (V3).
  - Above about n = 1,030 it exits 1 with `OverflowError`, because `comb(n, i)` passes the float range (V3).
  - The grid takes the first point at or above the bound, which rounds p up. A larger p gives a smaller k. At 5/200, k is 688 where the exact bound gives 695, so the miss on the code before the fix is 0.00106. That breaks :52's "at most 1 run in 1,000, at 95% confidence". It is worse at rarer rates, 0.00111 at 5/5000 (V4).
  - The worked figure 0.104 is right; the command prints 0.1041 (V3, V4).
- Who meets it: an agent locking or bisecting a rare flake, which is the case that has no forced reproduction.
- Root fix: sum the lower tail, which has only f terms, and bisect, keeping the lower end:
  `python3 -c "from math import comb; from functools import reduce; f, n = 5, 20; tail = lambda p: 1 - sum(comb(n, i) * p**i * (1 - p)**(n - i) for i in range(f)); print(reduce(lambda b, _: (b[0], sum(b) / 2) if tail(sum(b) / 2) >= 0.05 else (sum(b) / 2, b[1]), range(60), (0.0, 1.0))[0])"`
  This prints 0.104081 for 5/20 and 2e-05 for 5/100000, each at once (V5). A test in scripts/ that runs the skill's command at n = 20 and n = 5,000 against known quantiles would keep it working.
- Authority: Clopper and Pearson (1934), whose lower bound is the α-quantile Beta(f, n−f+1) and is taken as an inf, so it rounds down. The charter's rule 12 bars claiming more than a run shows.

**2. "Repeat until at least 5 failures" has no budget and no fallback.**
plumb/skills/plumb-debug/SKILL.md:27: "Where a later step uses the rate p, repeat until at least 5 failures are seen".
- What fails: for a slow or rare failure, the instruction is open-ended. At 1 in 2,000 with a 30 s run, it takes about 3.5 days.
  - No text says what to do when the runs that fit end with 1 to 4 failures. Steps 2, 5 and 7 then have no p to use.
  - plumb-test:52 caps the same kind of repeat at "a run budget named under Decided" and reports the bound reached. plumb-debug has neither.
- Root fix: cap the repeats at a budget named under Decided. With f ≥ 1 failures inside it, take the bound at that f, which is valid for any f, and report it. Below 5 failures, say that k grows sharply: 1347 at 1/10 against 63 at 5/20 (r7-fixes-docs table). With none, report the 3/N bound and treat the failure as not reproduced.
- Authority: Clopper and Pearson (the bound needs no minimum f); the cap is plumb-test:52's own pattern.

**3. ADR 29 cites a source that does not exist, and its acceptance cites a grant no file holds.**
docs/adr/0029-thirteen-report-labels.md:16: "The rebuild's comparison review of 2026-12-06 (`docs/reviews/2026-12-06-rebuild/comparison.md`), finding E3"
- What fails: the path is absent from HEAD and from the working tree (V7). r7 finding 4 was that this source "can't be checked", and the fix points a reader at nothing.
  - CONTRIBUTING.md:36 says a present-tense claim in committed text names something that exists at that commit.
  - check_refs.py misses it because the path is in backticks, not a link.
  - :80 records "The owner accepted this record under the standing grant for the 2026-12-06 rebuild". The grant is in no file of the repository, so the Accepted status rests on a claim a reader can't check.
- Who meets it: a later contributor who has to follow or supersede ADR 29, the label list that is public API (ADR 22).
- Root fix: commit the comparison review at the cited path, or cite where it is kept, as a link check_refs resolves. Record the grant as a quote with its date and where it was given, or set the status to Proposed until the owner accepts it in their own words.
- Authority: MADR (decision-makers and sources are part of the record); CONTRIBUTING.md:36.

**4. A Should fix finding left unfixed has two homes in plumb-build's review rounds.**
plumb/skills/plumb-build/review.md:34 and :52 put a Should fix finding left unfixed "under the report's Should fix". :45 says "A finding raised in one round and still standing after the next goes under Waiting on", and :46 says every finding standing after round 3 does too.
- What fails: a Should fix finding left because its fix would widen the diff still stands in the reviewer's next round, so :45 sends it to Waiting on and :52 sends it to Should fix.
  - The new template text in every skill ("each Should fix finding of the reviewer's left unfixed ... a Blocking finding still standing goes under Waiting on") reads as Should fix. The charter's Form ("a fact goes on the first line whose definition it meets") picks Should fix.
  - The result is that the operator is asked to decide a finding that blocks nothing, or the finding is reported twice. check-reply.sh's one-number-per-item check passes neither case.
  - r7 finding 3 fixed the Blocking half of this; the round rules weren't updated with it.
- Root fix, `(text fix)` for review.md:45: "A Blocking finding raised in one round and still standing after the next goes under Waiting on, with both sides' evidence; a Should fix finding left unfixed stays under Should fix." Make the same change at :46.
- Authority: the charter's Form ("one home per fact", rule 8).

**5. Eight known non-equivalent mutant survivors, two of them README promises, are recorded only in a commit count.**
scripts/mutate_hooks.py:12 says "A survivor is a missing test". The commit body of ff8e450 says "a mutation tool (61 of 73 killed)".
- What fails: G10, G14, R13, R16, K08, K10, K16 and K18 survive every suite (V2). The tool exits 0 regardless.
  - K10 drops `Why` from check-commit's report-label check, which README.md:158 promises by that very example. No test asserts that note (V10).
  - K18 drops `transition` from the tracker verbs. README.md:71 promises that a move's comment is read.
  - K16 removes the exit after "nothing to commit"/"fatal:", so a failed commit would be answered about the previous commit.
  - None is in owed.md or an issue. The commit gives the count without its command, which CONTRIBUTING.md:32 requires.
- Root fix: add a test that kills each of K10, K16 and K18 at least, since those break documented output. Add a row to owed.md for the rest, or move each into `EQUIVALENT` with its reason. Make `mutate_hooks.py` exit non-zero on a survivor outside `EQUIVALENT`, so the list can't grow silently.
- Authority: the charter's rule 15 ("a test earns its place by catching a realistic fault"); plumb-test:70 ("kill each surviving mutant with a test, or name it ... as equivalent or not worth a test"); CONTRIBUTING.md:34.

## Minor

- **gate.py contradicts its own figure.** plumb/evals/_built/gate.py:22 says reuse and fresh looks "raise the chance of a false landing above the nominal 5%" and then quotes 3.7% to 7.7%. At a 20% pass rate the measured rate is 3.7%, below nominal (V6). Fix: "raise it above the single test's real size (at most 3.3%), to 3.7% to 7.7%".
- **The ten-checks figure is for one look.** plumb/evals/README.md:55 gives 18%, 28% and 25% from a single stage's size. The staged procedure lands a null check up to 7.7% of the time, which is about 55% across ten checks (1 − 0.923^10). The sentence is true as worded, but it isn't the figure a reader of a full gate run needs.
- **The README contradicts itself on which commits are read.** README.md:69 says "made by commit, revert or cherry-pick". README.md:154 and the hook also read merge and pull (V9). Add "merge or pull" at :69.
- **The mutation run time.** scripts/mutate_hooks.py:4 says "about 23 minutes on four cores"; this run took 25 min 54 s (V2). That is close, but it is a duration from one machine.
- **Other checks.** The charter's rule-number citations across the skills and hooks all point at the right rule after renumbering (grep of "charter rule N"). The sim_inflation figures, the k = 63 example and the Fisher wording are right (V6, V11).

## Dropped as raised and fixed in r7

- The push prefilter after `)`, `;`, `&`, `|`, `>`.
- A hold on a quoted call that never lifts.
- A Blocking finding filed under Should fix in the templates.
- ADR 29's status against RATIONALE.
- The changelog's "reaches the network".
- Git aliases, now documented.
- Codex reading AGENTS.md.
- rules.sh trusting a non-origin remote.
- A named branch moved earlier.
- Hermetic suites.
- The credential and credit tables.
- k from a point estimate.
- The ten-checks overstatement.
- The unmeasured inflation.
- The wall-clock test.
- failure.md against Proof.
- The lint tests.

Each holds at HEAD (V1, V2, V6, V8, V9).

## Unchecked

- Codex and Copilot runs of the hooks; only Claude Code-shaped inputs were probed.
- plumb-operate's new SIGKILL data-fix bullet, which no case exercises.
- The skills not touched by ff8e450 were read only for contradictions with the changed text.
