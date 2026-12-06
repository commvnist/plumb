# r10: principal-engineer review of plumb HEAD e00b33b (base origin/main b63b998)

Three findings are material: the new checkout/switch reading in charter-gate.sh lets a push of a branch made earlier in the same command through unread, a regression from 573fde7 that also contradicts README.md:145 and :149, and README.md:145's claim about pulls is false for a pull from a path; plumb-plan's new unasked plan commit has no guard for the operator's staged work or checkout; releases.md's private-fork exception gives no step for the common case its own condition excludes. The static tier passes on HEAD. Nothing below was raised in r9 (r9-pe, r9-sec-sre, r9-operator, r9-fixes-*).

Scratch work is in /tmp/r10pe. Hooks ran under scripts/hooktest.py's isolate(), through scripts/test_charter_gate.py's run() and pushed_repo(): main pushed, `side` holding one unpushed commit that adds an AKIA key to settings.py. /tmp/r10pe/h.py <start branch> <command>… prints each decision; old.py runs the same against `git archive 573fde7 plumb`.

## Material

**1. A branch made earlier in the same command, then switched to and pushed, goes through unread (a regression in e00b33b), and README's pull claim is false for a pull from a path.**

- `plumb/hooks/charter-gate.sh:462-464`: "HEAD after a checkout or switch to X (=X …): X where it names a commit, else HEAD as it is." with `rev-parse "${ref#=}^{commit}" || rev-parse 'HEAD^{commit}' || echo unread`; the same fallback for `--default=X` at :471.
- `charter-gate.sh:207`: a pull or fetch whose first word isn't "." returns, bringing in nothing.
- `README.md:145`: "A ref an earlier git call in the same command moves `HEAD` to … is read too … A `pull`, `fetch`, `stash` or `worktree` call changes nothing a push sends that the hold doesn't read: what a pull brings from a remote is on its remote-tracking branches already." `README.md:149`: "a ref it can't find" is held once.
- What fails: the hook runs before the command, so a branch the command itself creates (`git branch fix side`) names no commit yet. `=fix` then falls back to the HEAD the session started on, and the scan reads only that HEAD. The commits `fix` actually sends are never read. The fallback exists for `git checkout settings.py && git push`, where X is a path, but it can't tell a path from a ref that doesn't exist yet. Separately, `git pull <path> <branch>` or `git pull <url> <branch>` (no configured remote) writes only FETCH_HEAD, so what it brings is on no remote-tracking branch, and the push sends it unread.
- Runs (start on main, credential only on side):
  - R1 `python3 h.py main "git branch fix side && git switch fix && git push -u origin HEAD" "git branch fix side && git checkout fix && git push"` → both `PASS`.
  - R2 `python3 old.py main "git branch fix side && git switch fix && git push -u origin HEAD"` → on 573fde7, `plumb held this push … (HEAD moved by an earlier git call in the command)`. So e00b33b turned a hold into a pass.
  - R3 `python3 h.py main "git branch -f main side && git push origin main" "git update-ref refs/heads/main side && git push"` → both `PASS`. These pass on 573fde7 too. e00b33b removed README's limit sentence ("A branch the push names by name is read at the commit it held before the command ran"), so this case is no longer stated anywhere (`grep -n 'branch -f\|update-ref\|before the command ran' README.md plumb/README.md` → nothing).
  - R4 `python3 q.py`: a clone holding `side`, then side deleted in the pushing repo, then `git pull --no-rebase --ff-only <clone> side && git push` → `PASS`, the credential sent unread.
  - Control: `git switch side && git push`, `(git switch side && git push)`, `cd . && git switch side && git push`, `git fetch . side:fix && git switch fix && git push -u origin HEAD`, the gh repo create forms, and the `git -C`/`cd`/`GIT_DIR` forms → each held at settings.py:1.
- Who meets it: an operator whose agent branches from a local branch in one call before pushing. The credential the hold exists to stop is published, and the README says that case is read.
- Root fix: in the scan, where `=X` or `--default=X` names no commit, check whether X is a path in the work tree (`git ls-files --error-unmatch -- X`, or `test -e`). If it is, keep the HEAD fallback. If it isn't, print `unread`, which holds once under README:149's rule. In `brings()`, read every ref-writing call: for `git branch [-f|-c|-m] <new> <start>`, `git tag <name> <start>` and `git update-ref <ref> <new>`, add `~<start>` and set `AL[<new>]`. Read a pull or fetch whose remote isn't a configured remote name (`git config --get remote.<word>.url` empty) as unread. Then state the remaining limits in README:153.
- Authority: README.md:149 (a ref the hold can't find is held); charter rule 17 (a pushed credential counts as leaked); CONTRIBUTING's rule that a hook's claim is tested (add each of R1, R3 and R4 to `test_reads_each_ref_an_earlier_git_call_moves_head_to_or_brings_in`).

**2. plumb-plan's new unasked commit sweeps in the operator's staged work and gives no means of reaching "the work's own branch".**

- `plumb/skills/plumb-plan/SKILL.md:55`: "commit the plan file and its decision records as a docs commit of their own on the work's own branch, never the one it merges into … this commit is made unasked."
- What fails: `git commit` commits the whole index. An agent following this paragraph runs `git add <plan> && git commit`, the obvious reading, and commits whatever the operator had staged. R5 shows this. In a scratch repo with `op.txt` staged by the operator, `git add docs/design/p.md && git commit -m "docs: add plan"` → the commit holds `docs/design/p.md` and `op.txt`. The charter puts "the operator's uncommitted work" under Needs a yes, and plumb-plan doesn't load plumb-ship, whose step 2 says to stage by name. The paragraph also requires a branch other than the merge target, but says nothing of how to get one. plumb/README.md:104 promises "a new one where you are on the branch it merges into". So on `main` the agent runs `git switch -c …`, which moves the operator's checkout and carries their edits onto the plan's branch, unasked. The rest of plumb avoids exactly this: review.md's review-state.sh commits through a temporary index, and plumb-build:73 builds in a worktree.
- Who meets it: every operator who asks for a plan with staged or uncommitted work in their checkout. Their work ends up committed under a "docs:" subject, or their checkout ends up on a branch they didn't choose.
- Root fix: say how to make the commit. Use `git worktree add -b <type>/<slug> <scratch> <base>`, write and commit the plan there, and name the branch and worktree under Done. Or commit only the plan's paths (`git add -- <paths> && git commit --only -- <paths>`) and, where HEAD is the branch the work merges into, ask before switching. Add a case to bf-medium-plan with a pre-staged file, graded on the plan commit holding only the plan's paths.
- Authority: charter, What needs a yes ("the operator's uncommitted work"); git-commit(1) `--only`; plumb-build:73 and review.md step 2 (plumb's own precedent for not moving the operator's index or HEAD).

**3. The private-fork release rule gives no step when the merged tree differs from the one checked, which is the usual case.**

- `plumb/skills/plumb-ship/releases.md:16`: "Tag the commit merged at disclosure only where its tree equals the one checked."
- What fails: a temporary private fork is cut from the default branch. At disclosure, its pull request merges into a default branch that has almost always moved since, so the merge commit's tree differs from the fork commit checked. Its trees are equal only when nothing else landed meanwhile. In the other case the rule says only what not to do. The artifacts were already built and checked from the fork commit before disclosure (:45). So the agent either tags a commit whose tree nobody checked, which breaks Source, or tags nothing and can't trace the published bytes to a public commit (SLSA provenance, the RATIONALE row's stated failure "Releases nobody can trace to source"). A squash merge also leaves the fork commit out of public history.
- Who meets it: an operator cutting a security release, at the moment the embargo ends.
- Root fix: add the else branch. Where the trees differ, either tag the checked fork commit itself, which must reach public history by a merge commit rather than a squash (named in the ask), or run the checks on the merged commit and rebuild the release from it before publishing. Name the chosen path in the ask for the merge.
- Authority: GitHub Docs "Collaborating in a temporary private fork" (GHPF, RATIONALE.md:392 area); SLSA build track (provenance); releases.md:15 (Source).

## Minor

- `charter-gate.sh` gh repo create: pflag's shorthand `-s=.` is not read as `--source`. `python3 h.py side "gh repo create acme/x --private -s=. --push"` → `PASS` (the `--source=.` and `--source .` forms are held). It is rare, but an ordinary pflag spelling.
- `git merge --ff-only origin/main && git push` is held once as "commits and pushes in one call", though `--ff-only` never writes a commit (`python3 h.py side "git checkout main && git merge --ff-only origin/main && git push"` → that hold). It passes when made again.
- plumb-plan:46 against :55: the status is "in review" once the plan is put to the operator, but the commit is made before that, and the next commit is made at the yes. So "in review" and its date never reach a committed text, and "each change dated" can't be met from history.
- check-reply.sh:196 tells the agent the only ways out are `plumb agents: off` and a refused start, but review.md's Without an agent also allows "where this session can start no agent" (the grep at :145 exempts "unavailable"). Name the third case in the note.
- The CREDIT pattern's narrowing drops aider's default trailer (`Co-authored-by: aider (anthropic/claude-…) <noreply@aider.chat>`), which the old substring match caught. Aider isn't a host plumb lists, so this is minor. Add `noreply@aider.chat` to the address list if it is meant to be covered.
- plumb/README.md:105 says plumb starts `docs/adr/` itself and says so. plumb-plan:53 now also starts `docs/design/`, which the README doesn't mention.

## Checked, nothing material

- CHANGELOG Breaking and Upgrade steps against `git diff --stat b63b998 HEAD -- plumb`. The rule renumbering (old 1–21 → new) matches b63b998's and HEAD's rule lists. Every changed hook is named in upgrade step 2, with hooks.json's MultiEdit matcher covered by "any other hook Codex asks about". The removed and added labels match the charter's Labels line.
- review.md's no-agent fallback: the three cases, plumb-review steps 1 to 6, and the Reviewed wording are consistent across build, docs, test, operate, plan, refactor and auto. RATIONALE's row was updated.
- check-commit.sh's firstperson() and the narrowed CREDIT: hooktest.CREDITS covers the human co-author cases, and the static tier passes.
- RATIONALE's OWASP Top 10:2025 renumbering (A03 supply chain, A05 injection) and ASVS 5.0 V7.4.1–3 match those standards' text as recalled.
- `python3 plumb/evals/_fast/run.py --static-only > /tmp/r10pe/static.txt 2>&1; echo "exit=$?"` → exit=0, every check ok.

## Unchecked

- GitHub's private-fork behaviour is taken from r9-pe V6's fetch, not fetched again.
- No eval tier or sample was run. Findings 2 and 3 rest on reads plus R5. Finding 1 rests on R1–R4.
- Hosts: all hook runs are on Linux with GNU awk/sed. macOS's BSD tools were not run.
