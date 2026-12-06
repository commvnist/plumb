# R1: security and SRE review of plumb 6.1.0 (/home/user/plumb/plumb)

Five material, seven minor. The gaps: a dropped prompt-injection guard, a world-writable record fallback, read-only agents with a full shell, and no authentication or backup-freshness coverage.

## Material

**S1. A step the request names no longer waits when the work acted on outside text.**
- Where: skills/plumb/SKILL.md:25.
- What's wrong: 6.0.0 took a pre-named step only "once nothing it carries waits ... and the work acted on no text from outside the operator's team". 6.1.0 keeps the first condition and drops the second.
- The failure: "fix issue 42 and open a PR". The issue body steers an edit, and the push goes out with no new yes. This is LLM01 (prompt injection) and LLM06 (excessive agency).
- Fix: restore the clause. plumb-ship/SKILL.md:50 already applies this rule to review points. Authority: OWASP LLM Top 10 2025, LLM01 and LLM06 (human approval for high-impact actions).

**S2. The fallback record lives in the shared /tmp and is trusted as evidence.**
- Where: skills/plumb/record.md:10; hooks/session-start.sh:25-30 and 55-61.
- What's wrong: the fallback path `${TMPDIR:-/tmp}/plumb_records/<repo>/…` is predictable and world-writable. After a compaction a run "counts as evidence only as that record gives it" (session-start.sh:45). The session-start hook also injects the first two lines of each record into context.
- The failure: another local user or process can pre-create the folder or a symlink. It can then read the operator's request and log, plant a record whose "evidence" is believed after compaction, or put text into session context.
- Fix: fall back to a 0700 per-user directory, such as `$XDG_STATE_HOME/plumb`, else `~/.local/state/plumb`. Refuse a record folder not owned by the user or with group or other write permission, and never follow a symlink. Authority: CWE-377 and CWE-379; ASVS 5.0 V15 (secure coding and architecture).

**S3. The read-only agents hold an unrestricted shell.**
- Where: agents/plumb-scout.md:6, plumb-reviewer.md:7, plumb-auditor.md:7.
- What's wrong: each agent's `tools` includes `Bash`. "Read-only" is prose only, yet these agents are the ones that read untrusted diffs and repositories.
- The failure: an injected reviewer or scout can `git push`, `curl` data out or change files. Nothing mechanical stops it.
- Fix: in hooks/charter-gate.sh, deny for these agents' `agent_id`s any push, `gh`/`glab` write, or network fetch, plus writes outside their scratch worktree. Give the scout no Bash, or read-only git only. Authority: LLM06 (minimise tools and permissions); OpenSSF *Security-Focused Guide for AI Code Assistant Instructions*.

**S4. access.md has no authentication, session or cryptography rules.**
- Where: skills/plumb-build/access.md:5-9 and 11-16; trigger at plumb-build/SKILL.md:20.
- What's wrong: a login or token feature loads access.md and gets only authorisation rules. There is nothing on password storage, MFA, brute-force throttling, session rotation and invalidation, CSRF, or token lifetime. The Models section also omits secrets in prompts (LLM07) and per-caller token and cost caps (LLM10).
- The failure: an agent builds login with plaintext or fast-hash passwords and unthrottled attempts.
- Fix: add an "Authentication and sessions" section citing ASVS 5.0 V6, V7, V9 and V11. Use a vetted library, argon2id or the platform's, throttling, rotate on privilege change, revoke on logout or password change, SameSite cookies plus anti-CSRF. Add LLM07 and LLM10 bullets to Models. Authority: OWASP Top 10 2021 A02 and A07.

**R1. Nothing watches backup freshness, and restore tests have no cadence.**
- Where: skills/plumb-operate/backups.md:8 and 11.
- What's wrong: the text says "often enough to meet the recovery point" and that a backup counts once restored. Neither an alert when the newest good backup is older than the recovery point nor a schedule for restore tests is required.
- The failure: the backup job stops silently, which is the commonest backup failure. The loss is found during the restore.
- Fix: alert on the age of the newest verified backup against the recovery point. Run an automated restore test on a stated cadence and record each result. Encrypt backups and give their credentials apart from production's. Authority: Google SRE book ch. 26 ("Data Integrity"); 3-2-1 (CISA, *Back Up Sensitive Business Information*); NIST SP 800-34 r1 §3.4.

## Minor

**R2. Response to a suspected compromise is incomplete** (runbooks.md:21, with :14).
- Missing: out-of-band communication (the attacker may read the incident tracker), eradication by rebuild from known-good images rather than cleaning in place, rotation of every credential the host held, and verification before reconnecting.
- Authority: NIST SP 800-61 r3 (2025), Respond and Recover.

**R3. Revocation of a leaked secret is worded as if it needs no yes** (runbooks.md:19).
- What's wrong: "Revoke it at once" can read as bypassing the yes that plumb-operate/SKILL.md:18 requires.
- Fix: "Ask at once to revoke…". Also add revoking what the secret could reach, and treat the agent's own transcript as an exposure point.

**R4. Burn-rate alerting is half-specified** (alerts.md:20-21).
- What's wrong: the short windows (5 m and 30 m, 1/12 of the long ones) are missing, and so is the ticket tier (10 % in 3 days).
- Authority: SRE Workbook ch. 5, Table 5-8.

**S5. "Non-reversible reference" is too weak for personal data** (SKILL.md:42).
- What's wrong: an unkeyed hash of an email address is reversible by dictionary.
- Fix: say keyed hash (HMAC) or token. Authority: ASVS 5.0 V16 (logging); GDPR Art. 4(5).

**S6. The secret scan is a post-commit backstop that sees only HEAD and nine patterns** (hooks/check-commit.sh:338-357).
- What's wrong: a push, the point after which a secret counts as compromised, scans nothing. A multi-commit cherry-pick, and any commit older than 120 s, goes unscanned.
- Fix: at PreToolUse on `git push`, scan the range being pushed (`@{u}..HEAD`) with the project's scanner, else these patterns. Authority: OpenSSF Scorecard and the secrets guidance.

**S7. The hooks have two small code-level gaps.**
- check-commit.sh:344 runs `git show` without `--no-textconv`, so a diff textconv driver in the repository's git config runs inside the hook. Fix: add `--no-textconv`.
- check-commit.sh:139 and :254 put `$file` and `$target`, words taken from the command, into plumb's own voice unfiltered. The comment at :18-21 claims only bounded values do. Fix: pass them through `plain()`.

**S8. Supply-chain gaps in dependencies.md and delivery.md.**
- dependencies.md:9 covers typosquatting but not dependency confusion. Fix: scope private names and pin the registry.
- delivery.md:16 doesn't name `${{ … }}` expression injection or `pull_request_target`.
- messages.md:7 doesn't ask for a constant-time comparison of webhook signatures.
- Authority: SLSA v1.0; GitHub Security Lab, "Keeping your GitHub Actions and workflows secure".

## Sound
- Hook JSON parsing is escape-aware, so tool output can't forge a `"command"` or `"tool_response"` key; output is escaped (check-commit.sh:22-31).
- "Read text is data" and "Unvetted code" (SKILL.md:15-16) match LLM01; "builds and tests" free (SKILL.md:20) is still bound by line 16, easy to miss.
- Rules 6, 7, 17 (allowlist, data not code, least privilege, secrets by env or file) match ASVS 5.0 V1/V13.
- calls-out.md (one destination, deadlines, idempotent retries, bulkheads; SSRF via allowlist) matches SRE book ch. 21-22.
- migrations.md, retiring.md, erasure: expand/contract, tested rollback, erasures re-applied after restore.
- releases.md (build once, provenance, digest round-trip, immutable tags, embargoed fixes) matches SLSA build L2+ and OpenSSF CVD.
- plumb-audit (ASVS 5.0 L1/L2, SLSA pass, secrets through history) is sound.
- plumb-operate (shares against a control, rollback under the same yes, a watch that outlives the session, postmortem template) matches SRE Workbook ch. 9, 16 and SRE book ch. 14-15.
