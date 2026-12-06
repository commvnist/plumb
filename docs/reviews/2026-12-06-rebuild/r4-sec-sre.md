# R4: security and SRE review of plumb (/home/user/plumb/plumb, tree at a648100)

Six material findings and four minor ones. The pre-push credential hold has three bypasses, shown by runs. The approval and supply-chain rules let repository text or a new package get past the operator's yes. One R1 item is still open.

## Material

**S9. The pre-push credential hold misses a commit made in the same command, other refs and other repositories.**
- Where: hooks/charter-gate.sh:88-93.
- What's wrong: the hook scans `@{upstream}..HEAD` in the hook's `cwd` at PreToolUse time.
- Run: a scratch repository with an `AKIA…` key, with the hook fed Claude Code's JSON. A plain `git push` with the key committed was held (CASE1). Three cases passed with exit 0 and no hold:
  - `git commit -m … && git push`: the commit doesn't exist yet when the hook runs (a TOCTOU gap, CWE-367).
  - `git push origin side` from `main`: the scan covers HEAD only.
  - `git -C <repo> push` from another cwd.
- The failure: the key reaches the remote. check-commit.sh then says only "if it was ever pushed".
- Fix: hold any command that commits and pushes in one call. Scan the refs the push names (`git push --porcelain --dry-run` gives them). Resolve `-C` and `cd` as check-commit.sh:249-266 does. Authority: CWE-367; OpenSSF secrets guidance.

**S10. A standing instruction can pre-approve an irreversible step.**
- Where: skills/plumb/SKILL.md:26, read with :22.
- What's wrong: a line committed on the default branch gives a yes "for a named kind of step". Nothing excludes the irreversible tier, so a line such as "deploy to production needs no yes" is valid.
- The failure: anyone who can get a line merged into the default branch grants production access to every agent session.
- Fix: a standing yes never covers an irreversible step. Only the operator's user-level file can give one for production. Authority: OWASP LLM06:2025 (human approval for high-impact actions); ASVS 5.0 V8 (authorization).

**S11. A package the reviewed change adds is installed before anyone judges it.**
- Where: skills/plumb/SKILL.md:16 and skills/plumb-review/SKILL.md:28.
- What's wrong: the charter counts any package "the project's lockfiles" name as vouched. Review step 4 installs "from the commit's lockfile", which is the change's own lockfile, with scripts on.
- The failure: a typosquat added by the PR runs its install script with the operator's credentials during the review that should have caught it.
- Fix:
  - Make "project's lockfiles" mean the base branch's copy.
  - Install packages the diff adds with scripts off (`--ignore-scripts`), else hold them as unvetted.
- Authority: SLSA v1.0 dependency threats; OWASP Top 10 2025 A03 (software supply chain failures); CWE-829.

**S12. Moving a dependency has no scripts-off step.**
- Where: skills/plumb-build/dependencies.md:22-26, compared with :13.
- What's wrong: when a dependency is added, the lockfile is resolved with scripts off. When one is moved, the update tool runs with scripts on.
- The failure: a hijacked transitive release that is past the one-week age gate runs at the bump.
- Fix: apply :13's lock-only resolve to every move. Authority: SLSA v1.0; CWE-829.

**S13. Review doesn't treat agent configuration as a trust boundary.**
- Where: skills/plumb-review/SKILL.md:35 and :48.
- What's wrong: only a `plumb agents:` line is Blocking. The Deep triggers leave out changes to files that run code or steer the next session once checked out: CLAUDE.md, AGENTS.md, `.claude/settings.json` hooks, `.mcp.json`, `.envrc`.
- The failure: a PR adds a hook or an instruction. Each later session runs or obeys it.
- Fix: list these files as a Deep trigger. Make any added executable hook, server or steering line a finding. Authority: OWASP LLM01 and LLM06:2025; CWE-94.

**R5. A yes to a runbook isn't tied to its text, and only data destruction pauses it.**
- Where: skills/plumb-operate/runbooks.md:48.
- What's wrong: the yes covers the steps "as written" in repository text, at no pinned revision. Only "a step that destroys data" waits for its own yes.
- The failure: a step sends customer mail, deletes DNS or revokes keys under the blanket yes.
- Fix: the ask names the runbook's commit. "A step that can't be undone (charter What needs a yes)" waits. Authority: LLM06:2025; SRE Workbook ch. 8 (runbooks reviewed like code).

**S3 (R1) is still open:** agents/plumb-reviewer.md:7 and agents/plumb-auditor.md:7 hold `Bash`, and no hook limits what these agents' `agent_id` can run. The scout has been fixed.

## Minor

**m1. Record listings reach the session context unfiltered.**
- Where: hooks/session-start.sh:59-68.
- What's wrong: file names, branch names and the two opening lines of each record are printed with no control-character strip and no `plain()`. That breaks the policy at check-commit.sh:18-21.
- Fix: strip `\000-\037` and pass names through `plain()`. Authority: CWE-117; LLM01.

**m2. Two ways to lift a check by mistake or by the checked agent.**
- Where: hooks/rules.sh:33 and :45-48.
- What's wrong:
  - A line matches anywhere in a file, quoted prose included, so "never set `plumb agents: off`" lifts the check.
  - The self-write guard compares the literal `.claude/CLAUDE.md`, so `cd ~/.claude && … >> CLAUDE.md` passes.
- Fix: anchor the match to a whole line. Name only the base name. Authority: CWE-863.

**m3. A quoted string can count as a started reviewer.**
- Where: hooks/check-reply.sh:162.
- What's wrong: a reviewer counts as started on the string `"subagent_type":"plumb-reviewer"` anywhere in the transcript, tool results included.
- Fix: match it only in assistant `tool_use` entries.

**m4. Backup keys have no recovery requirement.**
- Where: skills/plumb-operate/backups.md:44-46.
- What's wrong: keys are held "apart", but nothing requires the keys to be recoverable, or the restore test to use the held-apart keys.
- Fix: say so. Authority: NIST SP 800-34r1 §3.4.2; SRE book ch. 26.

## Sound (verified in current text)

R1's S1, S2, S4, S5, S7, S8 and R1-R4 are fixed: SKILL.md:25 and :42; session-start.sh:25-38; access.md:11-28; check-commit.sh:153-155 and 357; dependencies.md:11; delivery.md:17-18; messages.md:7; backups.md:41-46; runbooks.md:20-34; alerts.md:22-23.
