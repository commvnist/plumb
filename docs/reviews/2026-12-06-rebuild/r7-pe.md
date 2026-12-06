# r7: principal-engineer review of plumb HEAD 3be323a (base origin/main b63b998)

Request changes: five findings are material. Two are new hook defects, both reproduced. The push credential hold is skipped whole for `(cd repo && git push)`, the idiom the changelog names as fixed. A hold whose call quotes anything before `commit` or `push` never lifts, though the hold says to repeat the call. The other three are contradictions in the text: what "Should fix" holds, ADR 29's status, and a changelog security claim.

Method: I read the last two commits whole (`git diff 1ee53d7~1..HEAD`) and the hooks, skills, ADR 29 and docs they touch. I drafted these findings, then read r6-*.md and r6-fixes-*.md and dropped what they raised and fixed. Every run was in `/tmp/pe7r` (scratch repository `repo` with an unpushed `AKIA…` commit, bare remote `remote.git`, drivers in `h/`, patched copy in `fix/`). Nothing in /home/user/plumb was changed: `git status --short` was empty after the runs.

- **Verified:**
  - V1: `python3 plumb/evals/_fast/run.py --static-only` at 3be323a → 22 of 22 `ok`
  - V2: `python3 /tmp/pe7r/h/gate.py /tmp/pe7r '<command>'` (the hook run through `scripts/test_charter_gate.py::run`, charter loaded, cwd /tmp/pe7r) → PASS (not held) for `(cd repo && git push)`, `out=$(cd repo && git push)`. With cwd /tmp/pe7r/repo → PASS for `git push;echo done`, `git push&&echo ok`, `git push|cat`, `(git push)`, `git push>/tmp/log 2>&1`. DENY with the credential at `aad5d3e s.py:1` for `cd repo && git push`, `(cd repo && git push origin main)`, `git push`.
  - V3: the same V2 commands on `/tmp/pe7r/fix` (charter-gate.sh:296's last group changed to `([^[:alnum:]_-]|$)`) → DENY with the credential for all three; `cd repo && git status` → PASS; `python3 scripts/test_charter_gate.py` there → `Ran 29 tests … OK`
  - V4: `python3 /tmp/pe7r/h/lift.py /tmp/pe7r '<command>'` (the hold, then a transcript where the agent's next turn read it, then the same call again) → `git -C repo push origin main`: DENY then PASS; `git -C 'repo' push origin main`: DENY then PASS; `git -C "repo" push origin main`: DENY then DENY; `git -C "$REPO" push origin main`: unread hold, then the same unread hold again
  - V5: V4 on `/tmp/pe7r/fix` with charter-gate.sh:338's pattern changed to `git([^"\\]|\\.)*(commit|push)` → `git -C "repo" push origin main`: DENY then PASS; the test suite there → OK
  - V6: `MODE=sends sh /tmp/pe7r/words.sh '<command>'` (the hook's WORDS reader in sends mode; exit 0 means refused) → exit 1 (passed) for `docker push img`, `npm publish`, `scp f host:`, `git send-email a.patch`, `git -c alias.p=push p origin main`; exit 0 for `/usr/bin/curl x`, `gh pr comment`
  - V7: `docs/adr/0029-thirteen-report-labels.md:2` → `status: accepted`; `plumb/RATIONALE.md:62` → `| [29](…) | Thirteen report labels… | Proposed |`
  - V8: `r6-fixes-docs.md:34` → "ADR 29 is `status: proposed`, with no decision-makers, because records.md:11 lets only its owner accept it"; `git log --format='%h %s' -- docs/adr/0029-thirteen-report-labels.md` → one commit, 3be323a, whose body names no acceptance
  - V9: `grep -n "long_doc\|record_roots\|doc_sentences" scripts/test_lint_skills.py` → no match
  - V10: the lint's own split at `.?!` only (not `;`) over the four DOCS → plumb/README.md holds runs of 42 and 45 words that the lint passes

## Material

**1. The push credential hold skips `(cd repo && git push)` and any push followed directly by `)`, `;`, `&`, `|` or `>`.**
- Where: `plumb/hooks/charter-gate.sh:296`, the cheap prefilter. It is the hook's only gate before the word reader, and it ends with `(commit|push)([[:space:]]|\\|"|$)`. A push word followed directly by `)`, `;`, `&`, `|` or `>` fails the grep, and the hook exits 0 before reading anything.
- What fails, and for whom: (V2)
  - In the shell, `(cd repo && git push)` sends an unpushed commit holding an AWS key, and the hook does not hold it.
  - The same goes for `out=$(cd repo && git push)`, `git push;…`, `git push&&…`, `git push|…` and `git push>log`.
  - This affects every Claude Code session that pushes in a subshell.
  - The changelog's Security entry at `plumb/CHANGELOG.md:60` says the hold "also covers a push in a subshell (`(cd repo && git push)`)". README.md:145 says "in a subshell". The test comment at `scripts/test_charter_gate.py:425` calls that form "an ordinary idiom". But every subshell case in that test names a refspec, so the `)` never follows `push` directly. The word reader handles each of these forms; only the prefilter stops them reaching it.
- Same root, lower impact:
  - `plumb/hooks/after-push.sh:10` skips its reminder for these forms.
  - `plumb/hooks/check-commit.sh:194` skips the after-commit check for `(cd x && git merge feat)` and `git pull;`.
- Fix (root): end the prefilter with `(commit|push)([^[:alnum:]_-]|$)`, at charter-gate.sh:296, after-push.sh:10 and check-commit.sh:194. Add `(cd {name} && git push)` and `git push;echo` to the held list of `test_holds_a_push_in_a_subshell_…`. V3 shows the fix holds all three forms and passes the existing 29 tests.
- Authority: the changelog's own claim (charter rule 12: a claim rests on a run); CWE-184 (Incomplete List of Disallowed Inputs).

**2. A hold whose call quotes anything before `commit` or `push` can never be lifted, though it tells the agent to make the call again.**
- Where: `plumb/hooks/charter-gate.sh:338`, `holds[u] = … || (name == "Bash" && one ~ /git[^"]*(commit|push)/)`.
  - `one` is the call's JSON text, so a quote in the command appears as `\"`.
  - `[^"]*` stops at that quote, so `git -C "repo" push` is not counted as a call the hook can hold.
  - Its hold result is then never counted as read (:344), and `state()` stays `unread`.
- What fails, and for whom: (V4)
  - `git -C "$REPO" push origin main` gets the unread hold. The hold tells the agent to run it again "once you have read what it sends". Run again, it is held again, every time.
  - The same happens to a credential hold on a fixture (`git -C "/path with spaces" push …`) and to the commit-and-push hold.
  - The credit hold behaves the same where `plumb attribution: keep` is meant to apply and the call quotes something first (`git -c user.name="A B" commit …`).
  - The way out these holds name does not work. The agent loops, or rewrites the command until it finds a form the check doesn't read.
  - Quoting `"$REPO"` is the form ShellCheck (SC2086) asks for.
- Fix (root): match across escaped characters: `one ~ /git([^"\\]|\\.)*(commit|push)/`. Add the quoted forms to the read-then-repeat cases at `scripts/test_charter_gate.py:458-466`. V5 shows the fix lifts the hold and passes the suite.
- Authority: the hold's own text ("make the call again as it is"); README.md:33 ("the same call made again in a later turn goes through").

**3. The charter's report template files a reviewer's Blocking finding the author left unfixed under Should fix, which a review defines as "no failure now".**
- Where: five templates say "each reviewer finding left unfixed": `plumb/skills/plumb/SKILL.md:94`, `plumb-docs/SKILL.md:58`, `plumb-operate/SKILL.md:87`, `plumb-plan/SKILL.md:84` and `plumb-test/SKILL.md:84`. `plumb/README.md:62` says the same.
- Against them:
  - `plumb-build/SKILL.md:84` and `plumb-build/review.md:52` put only "each Should fix finding … left unfixed" there.
  - `review.md:45-46` sends every finding still standing after the next round, and every one after round 3, to Waiting on with both sides' evidence.
  - `plumb-review/SKILL.md` and `plumb-audit/SKILL.md:41` define Should fix as a grade that "causes no failure now".
- What fails, and for whom: a plan, doc, runbook or test reply follows its own template. There, a reviewer's Blocking finding the author left unfixed goes under Should fix. The operator reads a defect as non-blocking. And the charter's condition for taking a requested step, "no Blocking finding stands" (SKILL.md:25), reads as met. This rests on reading the text; no model run was made.
- Fix: in the five templates, `<each Should fix finding of the reviewer's left unfixed, and why; a Blocking finding still standing goes under Waiting on> (or none)`; in plumb/README.md:62, "and, in a report of a change, each reviewer Should fix finding left unfixed" (text fix).
- Authority: CONTRIBUTING.md "One term per concept"; ADR 29's driver "Each fact has one home".

**4. ADR 29's status contradicts RATIONALE, and its source can't be checked.**
- Where: `docs/adr/0029-thirteen-report-labels.md:2` reads `status: accepted`, with `decision-makers: commvnist`. `plumb/RATIONALE.md:62` reads `Proposed` (V7).
- How it got here: plumb-plan's records.md:11 says a record "reads accepted … only after that owner reads it and says yes". The fixer wrote it proposed with no decision-maker (V8). The commit that landed it reads accepted, and its body records no acceptance.
- Its sources: one of the three, "The rebuild's comparison review of 2026-12-06 (outside this repository), finding E3", is not in the repository. records.md:15 says a record of a decision already made "cites its source … for each part". A reader can't open this one.
- What fails, and for whom: a contributor following ADR 22 needs to know whether the label list, which is public API, is settled. One file says yes and the other says no.
- Fix: if the owner accepted it, set the RATIONALE row to `Accepted` and name the acceptance in the commit. If not, set the front matter back to `status: proposed` and remove the decision-maker. Either way, commit the comparison review's finding E3 under `docs/reviews/2026-12-06-…` and link it, as ADR 28 links `docs/reviews/2026-12-05-ux` (text fix).
- Authority: MADR 4.0 (status); plumb-plan records.md:11 and :15.

**5. The changelog says the reviewer and auditor are refused any command that "reaches the network". Only curl and wget are.**
- Where: `plumb/CHANGELOG.md:58`: "`hooks/charter-gate.sh` refuses any command from plumb-reviewer or plumb-auditor that pushes, writes to a host through gh or glab, or reaches the network".
- What fails: (V6) `docker push`, `npm publish`, `scp`, `git send-email` and a Python HTTP call all pass. README.md:59-63 states the true list ("`curl` or `wget`"), as does charter-gate.sh's own refusal text. An operator who trusts the Security entry gives the reviewer credentials it can still send out.
- Fix: "… that pushes, writes to a host through gh or glab, or runs curl or wget; anything else its shell can do rests on its instructions (README, What plumb can and can't stop)" (text fix).
- Authority: charter rule 12; the README's own section.

## Minor

- **Git aliases.** `git -c alias.p=push p …` and a user's configured alias (`git p`) pass both the push hold and the reviewer refusal (V6). README "What plumb can and can't stop" should name aliases.
- **Codex: reading AGENTS.md cancels the operator's line.** `rules.sh` in_written prints `?` for any Codex `function_call` line holding the file's name, so on Codex a `cat AGENTS.md` cancels the operator's own `~/.codex/AGENTS.md` `plumb attribution: keep` or `agents: off`. CHANGELOG:67 ("reading the project's CLAUDE.md no longer cancels your own …") holds on Claude Code only. This is from reading the code; Codex was not run.
- **The new lint checks have no tests.** `long_doc_sentences` and `record_roots` (scripts/lint_skills.py:295-338) have none in test_lint_skills.py (V9).
- **The sentence lint splits at `;`.** Runs of 42 and 45 words in plumb/README.md pass (V10), so the 40-word bar is looser than CONTRIBUTING says.
- **plumb-build's Should fix line has no "(or none)".** plumb-build/SKILL.md:84 leaves it out, while plumb/README.md:65 and its example (:86) show `Should fix: none`. By the charter's Form, the line is left out.
- **rules.sh may trust a fork remote.** It walks `origin`, then every other remote, for HEAD, main or master. If origin's default is another name and origin/HEAD is unset (as after `git remote add` and a fetch), it trusts another remote's main, which may be the agent's fork. From reading the code.
- **A named branch moved earlier in the same command is scanned at its old commit.** `git checkout side; git reset --hard X; git push origin side` is a limit r6-fixes-hooks records, but README "How the push hold finds commits" doesn't.

## Checked and sound

- The other word-reader forms: `git push origin main:main`, `refs/heads/main`, `main~0` and `@`; `--recurse-submodules=…`; `git -c push.default=matching push`; `if …; then git push …; fi`; `git stash push` and `git grep push` (not held); a `for` loop and `$b` (held as unread).
- The reviewer's sends mode for `gh api` with `-f`, `-X` or `--method`, a GraphQL query against a mutation, `GH_HOST=… gh pr comment` and `/usr/bin/curl`.
- review-state.sh's top-level apply and its fallback paths, from reading the code.
- check-reply's SKIP forms against README.md:179-183.
- ADR 29's label homes against plumb-ship, plumb-review, plumb-plan and plumb-audit.
- The Git 2.44 autosquash claim.
- plumb-debug's k and Fisher wording.
