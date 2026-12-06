# r7: test engineer review of plumb HEAD 3be323a (base origin/main b63b998)

Request changes: four findings are material. The hook suites pass only on a machine whose `$HOME` and global git config are clean. Six seeded mutants that fail open survive every suite, and three of them break behaviour the README or rules.sh promises. Nine of the twelve credential shapes and five credit forms are pinned only by "the two regexes are equal" tests. plumb-debug's two k formulas promise a miss rate that holds only if p is known, though p is measured from a few failures. The evals' statistics check out against gate.py, with two small corrections.

Method: drafted from runs before reading r2-test.md, r5-test-writer.md and r6-*.md, then dropped what those raised and fixed. Nothing under /home/user/plumb was changed. Scratch is /tmp/r7t: `envs/` (fake homes), `mut/muts.py` (each wrong version as data: file, text replaced, replacement, suites) and `mut/run.py` (copies `plumb/` and `scripts/` per mutant, runs the named suites, prints one line each; full output in `mut/results1.txt`), `probe_gate.py`, `stats.py`, `shuffle.py`. Rule numbers are the repository charter's (`plumb/skills/plumb/SKILL.md`). The installed plugin copy differs.

- **Verified:**
  - V1: `python3 plumb/evals/_fast/run.py --static-only` → exit 0, 22 of 22 `ok`.
  - V2: each `scripts/test_*.py` alone → all exit 0. The longest are charter_gate (28.6 s), check_reply (33.1 s) and check_commit (15.4 s).
  - V3: `python3 /tmp/r7t/shuffle.py scripts/test_<x>.py <seed>`, with test order shuffled by seed → seeds 1 and 2 for charter_gate, check_commit and check_reply, and seeds 1 to 3 for ten other suites → 0 failures and 0 errors in every run.
  - V4: `HOME=<fake> python3 scripts/test_<x>.py`, the fake home a copy of the real ~/.gitconfig plus one change:
    - `~/.claude/CLAUDE.md` = `plumb attribution: keep` → charter_gate 4 failures and 2 errors; check_commit 16 failures; check_reply 12 errors.
    - `plumb agents: off` → check_reply 5 errors.
    - gitconfig `commit.gpgsign=true`, `gpg.program=/bin/false` → charter_gate 12 errors, check_reply 2, review_state 7, session_start 1. check_commit is OK.
    - a global `core.hooksPath` holding a pre-commit that exits 1 → charter_gate 12 errors, check_commit 42, check_reply 2, review_state 7, session_start 1.
    - `init.defaultBranch=trunk`, or no gitconfig at all → all OK.
  - V5: `TMPDIR="/tmp/r7t/envs/sp ace"` → charter_gate 9 failures and check_reply 2 errors. The subtests interpolate temp paths into commands unquoted, as in `git -C /tmp/r7t/envs/sp ace/tmp… push`. check_commit is OK.
  - V6: `cd /tmp/r7t/mut && python3 run.py` → 67 wrong versions; the per-hook scores are in finding 2. B0 (a blank line added, no fault) → every suite passes in the scratch copy, so each kill is the mutant's.
  - V7: `python3 /tmp/r7t/probe_gate.py <dir> '<command>'` runs the HEAD hook (`orig`) and the mutant (`mut`) with the charter loaded, in a repository with one unpushed commit that adds `AKIA…`:
    - G01: `git=/usr/bin/git; $git push origin main` → orig: held ("can't tell which repository or commits it sends (no git push the check could read…)"); mut: PASSES.
    - G11, the credential only on tag v1: `git push --mirror origin` → orig: held with the credential at `a5a0acf k:1`; mut: PASSES.
  - V8: `python3 /tmp/r7t/stats.py` → power(6)=0.223, power(18)=0.783; 90%→70% at 18 = 0.291; 90%→60% = 0.552; detectable drop from 90% = 0.45 at 18 and 0.75 at 6. The exact test's real size at p=0.5 is 0.0193 (n=6) and 0.0326 (n=18). The simulated staged procedure (reproduce, then 6/18/30, one model, null, 20,000 trials, seed 1) gives false landings of 6.4% to 7.9% given that the case reproduced.
  - V9: every one of the 12 SECRET shapes and a quoted `key="sk-…"`, committed in a fresh repository and run through `scripts/test_check_commit.py::hook_output` → all 13 flagged "looks like a credential". The shapes are correct today; finding 3 is about the guard, not a present bug.
  - V10: `scripts/lint_skills.py`'s `doc_sentences` on built inputs:
    - 30 words + ` e.g. \`x\` ` + 15 words → [31, 16].
    - A table cell with \`x|y\` → split into 6 pieces.
    - A `~~~` fence of 50 words → [52]. An indented code block of 50 words → [50].
    - A stricter splitter (no split after e.g., i.e., etc. or vs.; `|` inside code spans kept; ~~~ fences removed) over the four DOCS → no sentence over 40.
  - V11: `python3 -m unittest test_check_commit.CheckCommit.test_a_long_command_is_read_in_linear_time` (from scripts/) → 0.23 to 0.27 s idle, and 0.58 to 0.74 s with eight busy loops on four cores. The limit is 3 s.

## Material

**1. The hook suites read the developer's real `$HOME` and global git config (V4, V5).**
- Where:
  - `rules.sh:21-23` reads `$HOME/.claude/CLAUDE.md`, `~/.codex/AGENTS.md` and `~/.copilot/copilot-instructions.md`.
  - `scripts/test_charter_gate.py:46-59` (`run`), `test_check_reply.py`'s `stop` without `env` and `test_check_commit.py:17-35` (`hook_output`) pass the real environment.
  - Only `test_check_commit.py:10` pins `commit.gpgsign=false`. `test_charter_gate.py:294`, `:327` and `test_check_reply.py:503`, `:606` set a name and an email only, and no suite neutralises `core.hooksPath`.
- What fails, and for whom: a contributor who uses the line README documents for keeping a credit gets 34 failing cases. So does one who signs commits with a key that prompts, or keeps a global pre-commit hook (gitleaks, a company template). CI is green only because its runners have none of these. A contributor who then "fixes" a test against their own environment bends the check (rule 11).
- Root fix: one helper that every hook test calls. It sets `HOME` and `XDG_CONFIG_HOME` to a fresh temp dir, `GIT_CONFIG_GLOBAL=/dev/null`, `GIT_CONFIG_NOSYSTEM=1`, and the identity through `GIT_AUTHOR_*` and `GIT_COMMITTER_*`. Tests that set a home (`test_check_reply.py:477`, `:505`, `:578`, `:609`) build on it. Build commands with `shlex.quote` (V5).
- Authority:
  - plumb-test step 5, "reaches nothing it didn't start".
  - SWE at Google ch. 11 and 14 (hermetic tests).
  - Meszaros, xUnit Test Patterns (Erratic Test: Resource Optimism, Test Run War).

**2. Six mutants that fail open survive every suite, and three of them break promised behaviour (V6, V7).**
- Score: 45 of 67 hand-made wrong versions killed (67%). Of the 22 survivors, R07, K14, G13 and G16 are likely equivalent or fail safe, which leaves 45 of 63 (71%).
- By hook:
  - charter-gate.sh: 11 of 18 killed.
  - check-reply.sh: 10 of 16.
  - rules.sh: 10 of 12, every rules.sh kill coming from test_check_reply alone.
  - check-commit.sh: 14 of 21.
- Survivors that fail open:
  - **G11** `charter-gate.sh`, in WORDS, in the `--mirror` branch: `print t "\t" d "\t--all"` → `"\t--branches"`.
    - README.md:142 promises "every ref for `--mirror`".
    - V7: with the credential only on a tag, `git push --mirror` passes. No test names `--mirror`.
  - **U09** `rules.sh:19`: `in_re="^[[:space:]]*` → `in_re="[[:space:]]*`.
    - rules.sh:7 promises "never prose that quotes it".
    - With the anchor gone, `Never set plumb agents: off` lifts the review check and `… plumb attribution: keep` lifts the credit check. A grep shows the mutant's pattern matching that line and the original's refusing it.
    - The prose cases at `test_check_reply.py:484-485` all end in other words ("here.", "for CI only"), so they can't tell the two apart.
  - **U10** `rules.sh:56` (`.github/copilot-instructions.md` on the default branch) → `false`.
    - rules.sh:10 and README name that file as a source, and no test sets the line there.
  - **G01** `charter-gate.sh` pre-filter: `'^(commit\tcommit|push\t|\?\t)'` → `'^(commit\tcommit|push\t)'`.
    - The fallback that holds a push the reader can't parse has no test.
    - V7: `git=/usr/bin/git; $git push origin main` sends an `AKIA…` commit under the mutant.
  - **R14** `check-reply.sh:171`: `| grep -v 'plumb: ' |` removed.
    - The hook's own note ("unless `plumb agents: off` is set…") would then count as the operator's words in a later turn, lifting the review check for the rest of the session. No test feeds a transcript that holds an earlier plumb note.
  - **G12** `charter-gate.sh`, sendsgh: `&& query !~ /mutation/` dropped. A query document that also holds a mutation then counts as a read.
- Survivors that fail closed or are cosmetic:
  - R02: `at[$0] < last` → `< last - 1`. A swap of two adjacent labels passes, the commonest slip, such as Reviewed above Verified. Every case at `test_check_reply.py:107-115` swaps labels three or more places apart.
  - R12: with no transcript, every reply is treated as governed. That over-holds on Codex and Copilot; `test_says_nothing_without_a_transcript` doesn't catch it.
  - G10 and G14 (`~/` paths and `refs/heads/*` refspecs) fall from the credential hold to the generic unread hold.
  - K02: the "most of the last 20" boundary, `-gt` → `-ge`. No case has exactly half.
  - R13 (`without a review`), R16, K08, K10 (`Why:`), K15 (the 120-character cap of `plain`), K16 and K18 (`transition`).
- Root fix:
  - Add the cases (a `--mirror` push with a tag-only key; a prose line that ends with each lift line; a lift set only in `.github/copilot-instructions.md`; `$git push`; a transcript that holds an earlier plumb note; one adjacent label swap).
  - Commit muts.py and run.py, or an equivalent, as the project's mutation tool, run on each hook change. plumb-test's Proof already says "Where the project has a mutation tool, run it on the changed lines". This repository has none to run.
- Authority:
  - DeMillo, Lipton and Sayward 1978, "Hints on Test Data Selection".
  - Petrović and Ivanković 2018, "State of Mutation Testing at Google".
  - Charter rule 15.

**3. Credential and credit detection is guarded by "the copies are equal", not by behaviour (V6, V9).**
- Where:
  - `test_charter_gate.py:584` (`test_matches_credential_shapes_as_the_commit_check_does`) and `test_check_reply.py`'s `test_matches_credit_as_the_commit_check_does` compare the regex text across hooks.
  - Behavioural cases exist only for `AKIA`, `ghp_` and one `sk-` (search: `grep -c <shape> scripts/test_check_commit.py scripts/test_charter_gate.py`). None exists for `-----BEGIN … PRIVATE KEY-----`, gho/ghu/ghs/ghr, `github_pat_`, `glpat-`, `xox?-`, `sk_live`/`rk_live`, `sk-ant-`, `AIza` or `npm_`.
  - Credit forms with no case: `assisted-by`, `generated-by`, "created with", and the names openai, gemini and chatgpt.
- What fails: G09 (assisted-by dropped from charter-gate.sh) and K19 (`github_pat_…{22,}` → `{82,}` in check-commit.sh) are killed only by the equality tests. The same edit made to every copy, which is how a shared regex is meant to change, passes every suite. The shapes are right today (V9), so this is a missing guard, not a present leak.
- Root fix: one table-driven test per hook. Each row is a shape, with one realistic positive and one near-miss negative (a 35-character `ghp_`, `sk-` inside a word). The equality tests stay as the sync check.
- Authority:
  - Meszaros, Overspecified Software (assert behaviour, not implementation).
  - Charter rule 15: a guard earns its place by a wrong version it was seen failing on.

**4. plumb-debug's k formulas take a measured rate as known, so the promised miss rates don't hold.**
- Where:
  - `plumb-debug/SKILL.md:51`: "k ≥ ln(0.001)/ln(1−p) for the failure's rate p. It then still passes on the code before the fix on at most 1 run in 1,000."
  - `:34`: "(1−p)^k below 0.01 divided by log2 of the commits in range, so the whole search misjudges a step under 1% of the time."
  - In both, p is step 1's measured rate (`:26`), with no floor on the failures it rests on. Contrast `:64`, which asks for 5.
- Numbers (one-sided 95% Clopper-Pearson lower bound, computed in /tmp/r7t):
  - p̂ = 2/10 gives k = 31. At the lower bound 0.037, the miss rate is (1−0.037)^31 = 0.31, not 0.001; the k that bound needs is 185.
  - p̂ = 1/10 gives k = 66, and a miss of 0.71 at its lower bound 0.005.
  - The bisect rule at p̂ = 2/10 over 64 commits gives k = 29, a per-step miss of 0.34 at the bound, and no useful bound on the search.
- What fails, and for whom: the lock test and bisect verdicts carry a stated 1-in-1,000 or 1% guarantee that a skeptic re-measuring p overturns (rule 12). A bisect stopping on the wrong commit sends the fix to the wrong cause.
- r5-test-writer #4 raised only the independence assumption. r7-pe calls "plumb-debug's k and Fisher wording" sound.
- Root fix: "take p as the one-sided 95% lower confidence bound of step 1's count (Clopper-Pearson), and report the guarantee as holding at that confidence". Or require at least 5 failures before using the point estimate, and still use the bound.
- Authority: Clopper and Pearson 1934; Hanley and Lippman-Hand 1983 (rule of three), the same reasoning the charter uses at rule 12.

## Minor

- **The new lint checks have no tests, and the splitter undercounts (V10).** This overlaps r7-pe's minor. r6-fixes-docs:53 records record_roots failing on the old README, so it was seen failing once, but nothing keeps that.
  - `doc_sentences` splits after "e.g. \`x\`" or "i.e. (" and at `|` inside a code span in a table. It leaves `~~~` fences and indented code in as prose.
  - `record_roots` accepts `/plumb/records/` anywhere in session-start.sh, a comment included.
  - No current doc is over 40 words under the stricter splitter, so nothing is wrong today.
- **A wall-clock assertion.** `test_check_commit.py:734-738` asserts under 3 s. plumb-test failure.md:7 says "Never put a wall-clock limit in a functional test". The margin is about 4x under load (V11). Bound the work instead: run the hook at 50,000 and 200,000 words and assert the time ratio, or count awk iterations.
- **Unquoted temp paths in test commands (V5).** `test_charter_gate.py` push-location subtests and `test_check_reply.py:keeps_the_operators_line…` break under a TMPDIR with a space. Use `shlex.quote`.
- **The evals README overstates the chance of a false verdict across checks.** `plumb/evals/README.md:55` and gate.py's docstring say "with ten checks and no real effect anywhere, a chance 'land' or 'fell' turns up in about two runs in five" (1−0.95^10). The exact test's real size is 1.9% to 3.3% (V8), so ten independent checks give about 18% at 6 runs and 28% at 18. That is the conservative direction, but it is a figure no run makes.
- **owed.md's unmeasured inflation can be closed.** For a single model under the null, the staged, reproduce-first procedure lands falsely 6.4% to 7.9% of the time (V8, `/tmp/r7t/stats.py`). Committing that simulation would replace "by an amount no script in this repository measures" (README.md:55, gate.py:21-23).
- **failure.md vs Proof.** failure.md:9 says to "see the test fail without it" (the concurrency mechanism). SKILL.md Proof says wrong versions are "never code deleted or bypassed". Say that removing or weakening the mechanism (a missing lock) is the realistic wrong version here.

## Checked and sound

- gate.py: the stratified exact test, and Holm, tested against hand-worked values (`test_graders.py:359-407`; 1/C(6,3) = 0.05 and 15/66 = 0.2273 check by hand).
- README power figures: 22% and 78%; 29% and 55%; drops of 45 and 75 points (V8).
- The feature bar: 34% for 4 of 6 at p = 0.5; Clopper-Pearson lower bound 22% for 4 of 6; 12% for 12 of 18; 0.7³ = 0.34.
- Charter rule 12's 3n bound and plumb-test step 7's N = 3/target: rule of three, correct.
- plumb-debug:64 (at least 5 failures, one-sided Fisher at 0.05) and the bisect union bound, given a known p.
- No order dependence and no flakiness in any suite across shuffled seeds (V3). A missing default branch name or a missing gitconfig breaks nothing (V4).
- plumb-test's SKILL.md, data.md, approaches.md and pruning.md are consistent with charter rules 12 and 15. r2's T1, T2, T5 and T7 are now in the text.
