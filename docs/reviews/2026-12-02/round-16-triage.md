# Round 16 triage: hooks as production code

Accepted 1–6, 8, 9; 7 accepted in part. Every fix was test-first: the new cases were red on the round-15 hooks and are green now.

1. Accepted: notes are gathered and the tool answered once on exit (`trap answer EXIT`), so a post's check no longer ends the commit check. Test: a commit chained with `gh pr create` and with `gh pr comment` (one combined answer line).
2. Accepted: a squash without a title gets "the host chose one from its settings and this hook didn't read it; confirm…"; a host merge commit without a title is silent, as a local merge commit is; glab's `-m` is read as `--message`, gh's as `--merge`.
3. Accepted: fixup!/squash!/amend! skip the subject and body checks; voice, credit and skipped-hooks checks remain.
4. Accepted: a path is one shell word (quoted stretches keep spaces); a leading `~`, `$HOME` or `${HOME}` is expanded from the hook's environment, never by eval; a named repository that can't be found is said once per session. Tests cover `cd ~/"My Project"`, `git -C "$HOME/…"`, `git -C "${HOME}/…"`, a quoted absolute path, and a missing one.
5. Accepted: tilde fences and indented blocks count as quoted text.
6. Accepted, generalised: CI runs every scripts/test_*.py in a loop, which also brought in test_discrimination.py and test_sim.py, previously not run in CI either.
7. In part: no Copilot CLI is available here to record a payload, so the tests can't be driven from a recording. README now says the Copilot run kept no copy of its input, that the tests use Claude Code's input shape, and that the push reminder (which reads the transcript Copilot doesn't give) does nothing there. Recording a payload is left as a suggestion for the final report.
8. Accepted: `--dry-run` and push's `-n` (outside quoted text) send nothing and get no reminder.
9. Accepted: the quote-stripped skeleton is built only after a posting or commit pattern matches, and copies unquoted stretches whole. An 800 KB command: 16.0 s on the old hook, 0.12 s on the new (same machine, one run each).
