# r9: security and SRE review of plumb's hooks and operations text (HEAD 573fde7)

Five material findings, all in the hooks or in the README's account of them:
1. A human co-author whose name or address holds `ai`, `gemini` or another tool's word as a word is held, and the agent is told to delete that person's credit.
2. Four ordinary push one-liners are held as "HEAD moved": `git pull [--rebase] && git push`, `git stash && git push`, and the same after `git worktree add`. In each, the hook could read exactly what is sent. Meanwhile `git rebase <local branch> && git push origin <branch>` passes unread.
3. The ignored-file note misses a force-added file when the commit is made from a subfolder of the repository, which is the usual case in a monorepo.
4. `gh repo create --source=. --push` sends the whole history with no credential scan. The README's table says a push carrying a credential is held.
5. The README says "a push carrying a credential" is held. The matcher knows 17 provider token shapes only, so a `.env` with a database password, AWS temporary keys (`ASIA…`) or a webhook URL goes out silently.

The operations and security skill text has nothing material to correct. check-reply.sh and user-prompt.sh are fast on a 50 MB and a 74 MB transcript.

Nothing in /home/user/plumb was changed (`git status --short` → empty before and after). The probes are Python scripts in `/tmp/r9sec/bin/`:
- `h.py` sends Claude Code's PreToolUse JSON to `sh plumb/hooks/charter-gate.sh`. It uses the payload shape of `scripts/test_charter_gate.py::run`, with `hooktest.isolate()`, a transcript holding the whole charter, and `cwd`.
- `p4.py`, `p5.py` and `p8.py` send PostToolUse JSON to check-commit.sh. Each carries the real command's stdout as `tool_response`, as `scripts/test_check_commit.py::hook_output` does.

The scratch repositories are built by the scripts themselves under `/tmp/r9sec/w*`, each with a bare `origin`.

## Material

### M1. A person credited as co-author is held, and the agent is told to remove that person's credit

- **Where:** the CREDIT pattern's trailer branch, `(co-authored-by|generated-by|assisted-by|[a-z]+-session):([^\\]|\\[^n])*(claude|anthropic|openai|codex|copilot|gemini|cursor|\bai\b)`, in three places: `plumb/hooks/charter-gate.sh:350`, `plumb/hooks/check-commit.sh:54` and `plumb/hooks/check-reply.sh:29`. The tool word may sit anywhere on the line after the key, so it also matches a person's given name and an email domain.
- **Runs:** `python3 /tmp/r9sec/bin/p8.py > /tmp/r9sec/p8.out 2>&1; echo "exit=$?"` → exit=0:
  ```
  Co-authored-by: Dana Reyes <dana@acme.ai>              -> gate: DENY: plumb held this commit (...): its message credits an AI tool
                                                            check-commit: It credits an AI tool (a co-author, generated-by or session line); remove t…
  Co-authored-by: Sam Lee <sam.lee@ai-labs.example.com>  -> gate: DENY …; check-commit: It credits an AI tool …
  Co-authored-by: Ai Tanaka <tanaka@example.co.jp>       -> gate: DENY …; check-commit: It credits an AI tool …
  Co-authored-by: Kim <kim@gemini-bank.example>          -> gate: DENY …; check-commit: It credits an AI tool …
  Co-authored-by: Priya N <priya@example.com>            -> gate: through; check-commit: (no note)
  ```
  check-reply.sh, given a reply whose fenced commit message carries `Co-authored-by: Dana Reyes <dana@acme.ai>` (inline Python in the session log, no transcript) → `{"decision":"block","reason":"plumb: quoted text in this reply … credits an AI tool …"}`.
- **What fails, and for whom:** pair-programming credit is how GitHub records a second human author. Any session whose co-author works at a `.ai` domain is affected, as is one at a company with a tool's word in its domain (gemini.com, cursor.com) or one whose co-author is named Ai, a common Japanese given name. The commit is held, and each note says "remove that, as charter rule 16 says". An agent that complies deletes a real person's authorship, so the hook makes a wrong record rather than preventing one.
- **Root fix:** judge the identity, not the line.
  - Match a tool by its whole name before the address: `co-authored-by:[[:space:]]*(claude|copilot|cursor( agent)?|gemini|codex|chatgpt|openai codex|[^<]*\[bot\])[[:space:]]*<`.
  - Or match it by a known tool address: `noreply@anthropic.com`, `*+copilot@users.noreply.github.com`, `cursoragent@cursor.com`. check-commit.sh:340 already identifies a tool author by address in this way.
  - Keep `\bai\b` only for `generated-by`/`assisted-by` values and the "generated with" line.
  - Add the four lines above to `CREDITS` in `scripts/hooktest.py` as near misses.
- **Authority:**
  - GitHub Docs, "Creating a commit with multiple authors": the `Co-authored-by` trailer is how a person is credited.
  - The charter's rule 16 forbids crediting a tool, not a person.
  - CWE-697 (Incorrect Comparison).

### M2. "HEAD moved" holds pushes whose content the hook can read exactly, and passes a named push whose content it can't

- **Where:** `plumb/hooks/charter-gate.sh:235` sets `moved` for `checkout switch reset rebase pull merge am cherry-pick revert commit worktree stash`. Then `:264` and `:266` turn a later `HEAD` or default push into `?	HEAD moved…`, which `:455-466` holds once. A push that names its branch skips the check (README.md:150 documents this).
- **Runs** (`python3 /tmp/r9sec/bin/p1.py`, `p6.py`, `p3.py` → exit=0; in `w1/repo` on `feat`, nothing in the unpushed commits looks like a credential):
  ```
  git pull --rebase && git push                                     -> DENY: plumb held this push …(HEAD moved by an earlier git call in the command)
  git pull && git push                                              -> DENY … (HEAD moved …)
  git pull --rebase origin main && git push                         -> DENY … (HEAD moved …)
  git fetch origin && git rebase origin/main && git push --force-with-lease -> DENY … (HEAD moved …)
  git stash && git push                                             -> DENY … (HEAD moved …)
  git stash && git pull --rebase && git stash pop && git push       -> DENY … (HEAD moved …)
  git worktree add -q ../wt2 -b other && git push                   -> DENY … (HEAD moved …)
  git rebase origin/main && git push --force-with-lease origin feat -> through
  ```
  In `w3/repo`, `main` is pushed and the local branch `side` adds a `ghp_` token:
  ```
  git rebase side && git push origin main   -> through   (main now carries side's token)
  git reset --hard side && git push origin main -> through
  git push origin main                      -> through
  ```
- **What fails, and for whom:**
  - `git pull --rebase && git push` is the standard recovery after a rejected (non-fast-forward) push, which agents meet whenever a teammate pushed first. Each such call costs a held turn, on every Claude Code session.
  - The hold protects nothing in these cases:
    - `git stash` and `git worktree add` leave this worktree's HEAD where it was.
    - What `pull` and `fetch` add came from the remote. The rebased local commits carry the same lines as the unpushed commits the hook would scan before the command. A conflict stops an `&&` chain, so no hand-written line reaches the push.
  - The form that does carry unread commits passes: a rebase onto, merge of, or reset to a local branch, followed by a push that names the branch.
- **Root fix:**
  - Drop `stash`, `worktree` and `pull` (and `fetch`, already absent) from the moving set.
  - For `rebase X`, `merge X`, `reset X`, `cherry-pick X`, `checkout X` and `switch X`, add X to the push's scan set. For checkout and switch, read HEAD as X.
  - Print `?` only where X can't be read (a variable, `-`, `@{-1}`).
  - The scan then reads the pre-command branch plus every local ref the command brings in, with no hold. The bypass at README.md:150 closes, and its paragraph can go.
  - Add the eight lines above to `test_holds_once_a_push_whose_head_moved_earlier_in_the_command`. The first seven should go through. `git rebase side && git push origin main` should be held, naming `conf.py:1`.
- **Authority:**
  - The brief's bar of no false hold on ordinary work.
  - CWE-367 (the state checked must be the state used), satisfied here by scanning what the earlier calls bring in, not by holding.
  - git-stash(1): "saves your local modifications away and reverts the working directory to match the HEAD commit". HEAD doesn't move.

### M3. The ignored-file check misses a force-added file when the commit is made from a subfolder

- **Where:** `plumb/hooks/check-commit.sh:374-375`. `git -C "$dir" show --name-only` prints paths from the repository's top level. `git -C "$dir" check-ignore --stdin` reads them relative to `$dir`, which is the session's folder.
- **Run:** `python3 /tmp/r9sec/bin/p5.py > /tmp/r9sec/p5.out 2>&1; echo "exit=$?"` → exit=0. `pkg/web/.gitignore` holds `/.env` and `/dist/`:
  ```
  (cwd pkg/web) echo 'DB_PASSWORD=x' > .env && git add -f .env && git commit -qm 'chore: env' -m 'Defaults.' -> (no note)
  (cwd .)       echo 'DB_PASSWORD=x' > pkg/web/.env && git add -f pkg/web/.env && git commit -qm …    -> plumb: the commit just made adds files the project's ignore rules exclude (pkg/web/.env) …
  ```
- **What fails, and for whom:** a Claude Code session started in a monorepo package is the ordinary layout for a JS or Python monorepo. Packages carry their own `.gitignore` with anchored `/.env` and `/dist`, and those rules never match there.
  - README.md:162 promises that a file the ignore rules exclude is named.
  - A `.env`'s values match none of the credential shapes (M5), so this note is the only guard that file has, and it is lost.
- **Root fix:** `top=$(git -C "$dir" rev-parse --show-toplevel)`, then `git -C "$top" check-ignore --no-index --stdin`. Add the subfolder case to `scripts/test_check_commit.py`.
- **Authority:**
  - git-check-ignore(1): a pathname is taken relative to the current directory.
  - git-show(1) `--name-only` prints paths from the top level unless `--relative` is given.
  - CWE-200: the protected file is what the check exists to catch.

### M4. `gh repo create --push` sends every local commit unscanned

- **Where:** the prefilter at `plumb/hooks/charter-gate.sh:296` needs the text `git … commit|push`. The word reader (`:229-266`) reads only git calls. `gh repo create --push` runs its own `git push` as a child process, which no hook sees.
- **Run:** `python3 /tmp/r9sec/bin/p2.py > /tmp/r9sec/p2.out 2>&1; echo "exit=$?"` → exit=0. `w2/repo` on `feat` holds an unpushed `ghp_` token:
  ```
  git push -u origin feat                                  -> DENY: plumb held this push …: a commit it sends adds what looks like a credential, at 0f65d94 conf.py:1
  gh repo create acme/x --private --source=. --push        -> through (0.01s)
  gh repo create --source . --remote upstream --push       -> through (0.01s)
  ```
- **What fails, and for whom:** "put this project on GitHub" is an ordinary request, and gh's own command for it is this one. It is the first push of the whole history, which r6 M3 identified as where an old committed key typically reaches a host.
  - README.md:41 says the edit gate "holds … a push whose commits add what looks like a credential". README.md:97 says it "holds … a push carrying a credential".
  - README.md:150 names git aliases as unread. It doesn't name gh's push, a script or make target that pushes, or a connector's file-push tool.
- **Root fix:**
  - In the prefilter and in `mode=targets`, read `gh repo create … --push` as `push` plus `C	<--source, else .>	HEAD`. The scan and hold then apply unchanged.
  - Add to README.md:150 that a push run by another program (a script, a make target, a release tool, a connector's file-push tool) is not read.
  - Add the two lines above to the held list in `test_charter_gate.py`.
- **Authority:**
  - GitHub CLI manual, `gh repo create`: "--push: Push local commits to the new repository" (https://cli.github.com/manual/gh_repo_create).
  - OWASP Secrets Management Cheat Sheet, "Detection": scan before a secret becomes public.

### M5. The README promises a push "carrying a credential" is held; the matcher knows 17 provider token shapes only

- **Where:** `SECRET` at `plumb/hooks/charter-gate.sh:393` and `plumb/hooks/check-commit.sh:365`. The README claims are README.md:41, :97 ("holds … a push carrying a credential"), :134 and :162. No README line lists the shapes or what they miss.
- **Run:** `python3 /tmp/r9sec/bin/p2.py` (same output file) → exit=0:
  ```
  feat2 adds .env: AWS_ACCESS_KEY_ID=ASIA… and AWS_SECRET_ACCESS_KEY=<40 chars>               -> git push -u origin feat2: through
  feat3 adds settings.ini: DATABASE_URL=postgres://app:<password>@db.internal/app and a hooks.slack.com/services/… URL -> git push -u origin feat3: through
  ```
- **What fails, and for whom:** an operator who reads the table relies on the hook for the secrets projects actually leak most: `.env` values, connection strings and cloud keys. Of those, only a long-term AWS key id (`AKIA`) and provider-prefixed tokens are matched.
  - AWS temporary credentials start with `ASIA`, which is one character off the pattern that is there.
- **Root fix:**
  - Say it in the README at :134: the hold matches private-key blocks and the listed provider token prefixes, so passwords, connection strings, AWS secret keys, webhook URLs and `.env` values pass unseen. It is a backstop, not a scanner; a dedicated scanner (gitleaks, or the host's push protection) covers more.
  - Change `AKIA` to `(AKIA|ASIA)` in both copies, with a row in `CREDENTIALS`.
- **Authority:**
  - AWS IAM User Guide, "Manage access keys for IAM users": IDs beginning `AKIA` are long-term and `ASIA` temporary.
  - OWASP Secrets Management Cheat Sheet, "Detection".
  - The brief's bar that the README be honest about coverage.

## Minor

- **m1. First-person false notes on code and numerals** (`check-commit.sh:57`).
  - A body naming the identifier `` `us` `` ("The `us` region key is renamed to `region`") is noted as first person.
  - So is "Phase I of the rollout" (`p4.py` → both "It is written in the first person").
  - Fix: blank backtick spans before matching, and drop bare `I` when the next word is capitalised or a digit follows.
- **m2. A remote push refspec scans refs/stash.**
  - With `remote.origin.push` set (common with Gerrit), `--default` becomes `--all` (`charter-gate.sh:414`). That includes `refs/stash` and notes.
  - Run: `p9.py` → `git push -u origin feat` through, then with the refspec, `git push` → held at a stash commit's `scratch.txt:1`, which isn't pushed.
  - Fix: read the configured refspecs' sources, or `--branches --tags`.
- **m3. `git checkout feat && git push` and `git switch feat && git push origin HEAD` are held.** M2's fix resolves them to `feat`.
- **m4. plumb-build/access.md:18.** "End the account's sessions at sign-out" reads as signing out every device on each sign-out.
  - OWASP ASVS 5.0 V7.4.1 ends the session at logout, and V7.4.3 offers ending the other sessions after an authentication factor changes.
  - Fix: "End the session at sign-out, and the account's other sessions at a password change."
- **m5. A connector's file-push tool** (for example a GitHub MCP `push_files`) commits file content to the host with no PreToolUse match, because hooks.json:35 doesn't name `mcp__`. Only its message is checked afterwards. This was inferred from hooks.json and README.md:70, not run. Covered by M4's README sentence.

## Raised before, still as they were, not raised again

- r6 m2: the push scan needs a readable transcript (README discloses it for Copilot).
- r6 m3: `--not --remotes` skips commits on any other remote.
- r6 m4: commit messages, files marked binary and submodule pushes are not scanned.
- r6 m6: no hook `timeout` in hooks.json.

The r6 M1–M4, r6 m1, m5, m7 and m8, and r7 pe 1–2 fixes hold on every form probed here (p1, p6, p7).

## Checked and sound

- **Ordinary pushes, nothing to find (p1, 37 forms):** each goes through in 0.16–0.21 s:
  - `git push`, `-u origin feat`, `--set-upstream`, `-u origin HEAD`, `--force-with-lease`, `-f`;
  - `"$(git branch --show-current)"`, `HEAD:refs/heads/feat`, `2>&1 | tail`, and a multi-line `git add -A` / `git status` / `git push`;
  - from a monorepo subfolder, `cd svc/api && git push`, `git -C svc push`;
  - in a worktree, in a shallow clone, in a new repository's first push, in a repository with no commits, and on a detached HEAD;
  - `--tags`, `--follow-tags`, `--delete`, `:old`, and `git push … && gh pr create`.
  The holds were M2's and two that a real push also fails on: a tag or branch that doesn't exist locally.
- **Credential forms held (p2, p3):** `--no-verify`, `git -c push.default=current push` and `jj git push`. A merge or cherry-pick followed by a push in one call meets the one-call hold.
- **Ordinary commits, no false note (p4):**
  - a scoped CC commit, `--amend --no-edit`, and a commit from a subfolder;
  - `GET /users/me`, a `/me` URL, and `I/O`;
  - `merge --squash` then commit, and `cherry-pick -x`.
- **Reviewer and auditor refusal (p7):**
  - These reads go through: `gh pr view --json`, `gh api --paginate …/comments`, GraphQL with `-F` variables, `gh run download`, `--log-failed`, `gh api -H Accept:…diff`, `gh auth status`, `git fetch`, `ls-remote`.
  - These are refused, as README.md:61 defines: `gh repo clone`, `gh pr checkout`, and GraphQL from `$(cat …)` or `@file`.
  - Python's `urlopen` and `pip download` go through, as README.md:64 discloses.
- **Performance** (dash and mawk 1.3.4; `/tmp/r9sec/bin/perf.sh`). The 50 MB transcript is built by `mk50.py`: 2,373 turns, 15 menus, the charter and plumb-build loaded, lines up to 197 KB. The 74 MB one adds ten 2 MB Write calls whose content holds a menu line.

  | Hook | 50 MB | 74 MB |
  |---|---|---|
  | check-reply.sh | 0.52 s | 1.46 s |
  | user-prompt.sh | 0.40 s | 1.10 s |
  | charter-gate.sh (edit) | 0.31 s | 0.34 s |
  | loaded.sh | 0.21 s | 0.24 s |
  | after-push.sh | 0.04 s | 0.06 s |

- **Hook suites at HEAD:** `python3 -B scripts/test_{charter_gate,check_commit,check_reply,user_prompt}.py` → each exit=0, OK.
- **review-state.sh:** `mktemp -d` (0700), and a temporary index, so no operator state moves. `git commit-tree` doesn't sign under `commit.gpgSign=true`: a logging `gpg.program` was not called (git 2.43), so no hardware-key prompt.
- **Skill text, read whole:** the charter's "Who decides" (`plumb/skills/plumb/SKILL.md:12-16`), "What needs a yes" (:18-29) and rule 17 (:49); plumb-operate's SKILL.md, alerts.md, backups.md, runbooks.md and retiring.md; plumb-build's access.md, dependencies.md, delivery.md and calls-out.md. Only m4 needs correcting.
  - Burn-rate pages (2%/1 h, 5%/6 h, ticket 10%/3 d, short window 1/12) match Google SRE Workbook ch. 5, Table 5-8.
  - The availability ceiling set by hard dependencies matches Treynor et al., "The Calculus of Service Availability" (ACM Queue 2017).
  - Backups (an off-domain copy, an immutable copy, keys held apart, a timed full restore) match NIST SP 800-34r1 §3.4.2.
  - Compromise handling and out-of-band contact match NIST SP 800-61r3. Revoke-first for leaks matches the OWASP Secrets Management Cheat Sheet.
  - Retries at one layer, with jitter, inside one deadline, and a bounded share for a failing dependency, match SRE book ch. 22.
  - `pull_request_target` and env-passing of untrusted text match GitHub's "Security hardening for GitHub Actions". argon2id matches the OWASP Password Storage Cheat Sheet. OWASP LLM07 and LLM10 (2025) are cited correctly.

## Unchecked

- BWK awk, macOS bash 3.2 and gawk. Only mawk 1.3.4 is installed here (`ls /usr/bin/*awk*`).
- Whether `gh pr create` pushes an unpushed branch when it can't prompt. No network to a GitHub host was used, so it isn't claimed.
- Codex and Copilot input shapes. Claude Code-shaped input only.
- A connector's file-push tool (m5): read, not run.
