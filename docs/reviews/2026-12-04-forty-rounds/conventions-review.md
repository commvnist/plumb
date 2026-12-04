# Commit, history, PR and merge conventions: kernel-derived changes against Conventional Commits and the squash-merge flow

Reviewer lens: a principal engineer from large SaaS, platform teams and open source. Read at d2cfa1f (branch claude/project-thread-4fofp7) against main e055c92: `git diff e055c92 HEAD -- plumb/skills/plumb-ship/ plumb/skills/plumb/SKILL.md plumb/hooks/check-commit.sh plumb/hooks/charter-gate.sh CONTRIBUTING.md scripts/release.py`, the current plumb-ship SKILL.md, history.md and releases.md, and the triage files that changed plumb-ship (round 1 in round-01-02-07-08-09-triage.md; rounds 3, 6, 11, 16, 17, 22, 26, 30, 33 and 40 in the later files). Read-only: nothing in the repository was changed.

## Verdict

The cycle did not swap Conventional Commits for kernel practice. Conventional Commits is still the default subject form, the PR title is still the squash subject that drives the release bump, and nothing from the kernel that does not carry over (the email patch flow, a required `Signed-off-by`, maintainer trees, a ban on squash) came in. Most of the borrowed rules are strictly better than main: revert-alone granularity, citations a clone can resolve, `Fixes:`, showing the PR title before the yes, a second change on its own branch under squash, and the lease and autosquash hygiene. Four rules need adapting because they assume the kernel's merge-preserving history or because they break Conventional Commits tooling:
- the back-merge "reason" rule and its hook note should apply only where merges are kept;
- the trial-merge step should take the PR merge-ref CI that GitHub and GitLab already run;
- history-form detection should read commit-lint and release configuration first and define "share";
- the merge body's 72-column wrap must not reflow Markdown.

Separately, two rules that predate the cycle break CC parsers and are fixed here too: a Jira key leading the PR title, and a revert body that leaves out git's "This reverts commit" line.

## Conventions, old against new

| # | Convention | Old (main e055c92) | New (branch d2cfa1f) | Verdict | Reason and source |
|---|---|---|---|---|---|
| 1 | Granularity | "One logical change per commit" | "...one that can be reverted alone without losing anything else wanted, a breaking change always its own" | KEEP | This makes "logical" testable. It matches git's "separate each logical change" and Google's small CLs. Under squash, the PR is the revert unit, and row 12 already gives a separate change its own PR. https://git-scm.com/docs/SubmittingPatches#split-changes · https://google.github.io/eng-practices/review/developer/small-cls.html |
| 2 | Hunk staging | Files staged by name | A file that also holds edits the change didn't write is staged by hunks (`git apply --cached`) | KEEP | Not a kernel rule. It stops an agent committing the operator's unrelated edits. https://git-scm.com/docs/git-apply |
| 3 | Subject form | Conventional Commits, unconditionally | "the form the shared branch's recent subjects share (`git log --format=%s -20`, merges and reverts aside), else Conventional Commits" | ADAPT | Following the project's history is correct: the charter already ranks project practice above plumb's formats. Three gaps remain. (a) A commitlint, semantic-release or release-please config is the project's rule and must be read before the history, because a history can be messy while the config is strict. (b) "Share" is undefined, so it is unclear what 11 CC subjects out of 20 means. (c) On a squash-merge repo every subject on main ends in ` (#123)`, which GitHub appends; an agent copying the "shared form" would type that suffix by hand. https://www.conventionalcommits.org/en/v1.0.0/ · https://commitlint.js.org/reference/configuration.html · https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/configuring-commit-squashing-for-pull-requests |
| 4 | Imperative, lowercase, no period | Same | Same (unchanged) | KEEP | Git (SubmittingPatches, "imperative-mood"), Google ("as though it were an order (an imperative sentence)") and Angular/commitlint all agree. CC itself is silent on mood, so this does not conflict with it. https://git-scm.com/docs/SubmittingPatches · https://google.github.io/eng-practices/review/developer/cl-descriptions.html |
| 5 | Header length | 72 for the commit header | 72, and for a PR title "its limit counting the number the host's merge appends" | KEEP | This is a squash-flow fix, not a kernel one. GitHub appends ` (#NNNN)`, so a 72-character title produces an 80-character subject. It sits inside commitlint config-conventional's 100-character `header-max-length`. https://github.com/conventional-changelog/commitlint/tree/master/%40commitlint/config-conventional |
| 6 | Commit citations in history text | None | Only what a clone of the shared branch holds: "a commit by twelve or more hash characters and its subject", anything else by a lasting link | KEEP | This is strictly better under squash: branch hashes die at merge, and a bare short hash becomes ambiguous as a repo grows. It matches git's `git show -s --pretty=reference` (hash plus subject) and the kernel's 12-character rule. https://git-scm.com/docs/SubmittingPatches · https://docs.kernel.org/process/submitting-patches.html#describe-your-changes |
| 7 | `Fixes:` footer | None | For a fix whose fault history reaches: "in the project's form, else `Fixes: <12-character hash> (\"<subject>\")`" | KEEP | `Fixes:` is a valid git trailer and so a valid CC footer (CC spec item 8 follows the git trailer convention). Mesa, systemd and QEMU use it outside the kernel, and it makes backports and stable selection mechanical. It does not trigger GitHub's closing keywords, because a hash is not `#N`. Git's SubmittingPatches says git itself does not use `Fixes:`, which is why "the project's form" comes first, and that is correct. https://www.conventionalcommits.org/en/v1.0.0/#specification · https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue |
| 8 | Commit body content | One paragraph for each description part, every part | The description's parts "each only where it tells the later reader something not true of every commit", each fact keeping its status | KEEP | This trims boilerplate the old text forced, and it is closer to Google's "what is being changed and why" body. https://google.github.io/eng-practices/review/developer/cl-descriptions.html |
| 9 | Certifying trailers | `Signed-off-by`, `Reviewed-by`, `Tested-by`, `Acked-by` only on the person's yes, "never because a hook, a bot or a guide expects one" | The same rule, shortened | KEEP | The DCO is a personal legal statement, so an agent never adds `-s` on its own. A DCO-enforcing project gets "absence reported under Waiting on", which is right. https://developercertificate.org/ |
| 10 | Commits on the shared branch | "Commit where the work can still be reviewed: one branch off the one it merges into" | "never on the shared branch itself unless the operator or the project's rules say work lands there or the repository has no remote" | KEEP | Trunk-based development lets small teams commit straight to trunk, and the operator and rules override the default for exactly that case. An agent defaulting to a short-lived branch is TBD's own scaled form, and a push needs a yes either way. https://trunkbaseddevelopment.com/committing-straight-to-the-trunk/ · https://trunkbaseddevelopment.com/short-lived-feature-branches/ |
| 11 | Branch name | `<type>/<slug>` (`<type>/<KEY>-<slug>`), unless the repo has its own | Project's convention, else `<type>/<slug>` | KEEP | No change in effect. The key in the branch name is still stated in the key sentence, and Jira links a PR by it. https://support.atlassian.com/jira-cloud-administration/docs/reference-issues-in-your-development-work/ |
| 12 | Second change under squash | Later work stacked until review starts, unless the operator asks otherwise | "...or, where the merge squashes, it is a logical change of its own", which gets its own branch | KEEP | This is the most important squash-flow rule in the cycle: one squash commit is one CC header, one bump and one changelog line. release-please "highly recommend[s] that you use squash-merges" for exactly this reason. Stacking stays where the method is unknown. https://github.com/googleapis/release-please#linear-git-commit-history-use-squash-merge |
| 13 | Review fixes before the report | None for unpushed fixes; a fixup after review "squashed only when the branch merges" | Unpushed fixes, a review's included, "folded into it before the report (`git rebase --autosquash`)", each commit checked with `rebase --exec` where the merge keeps commits; fixes to commits others reviewed still land as new fixups | KEEP | Folding only what nobody else has seen is standard git hygiene. The rule keeps GitHub's reviewer expectation (new commits after review), and `--exec` is required only where commits survive. https://git-scm.com/docs/git-rebase |
| 14 | Pre-merge check | "the branch as merged into the base as it stands now, through the host's merge queue ..., else after the branch is updated by the project's method and its checks run again" | "...else on a trial merge into the base in a scratch worktree" | ADAPT | A local trial merge is the kernel maintainer's tool. On GitHub, `pull_request` CI already runs on the trial merge (`GITHUB_SHA` is "the last merge commit of the pull request merge branch", `refs/pull/N/merge`), and GitLab has merged-results pipelines. Those host runs are what branch protection counts, and a scratch-worktree run is not. Taking the host's merge-ref run as that check, with the local trial merge as the fallback, avoids duplicate work and keeps the required checks the ones the host enforces. https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#pull_request · https://docs.gitlab.com/ci/pipelines/merged_results_pipelines/ |
| 15 | Back-merge reason (skill text and hook) | Any local merge commit ignored by check-commit.sh | "The branch takes the base only for a reason its merge commit's body names"; the hook notes every local merge commit without a body and suggests undoing it | ADAPT | The kernel rule is about maintainer trees, where merges are kept forever and "the merge commit should explain why the merge has been done ... people will read those changelogs" (Documentation/maintainer/rebasing-and-merging.rst). Under squash or rebase merge, a back-merge never reaches the shared branch, so a required reason has no reader. The hook's "undo it" also fights GitHub's own Update branch button and the "require branches to be up to date" protection, both of which make exactly this merge. Keep the rule where the merge keeps commits; drop it under squash or rebase. https://docs.kernel.org/maintainer/rebasing-and-merging.html · https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches#require-status-checks-before-merging |
| 16 | Squash body from the description | "a body read from the description as it stands ..., never drafted again, shaped as any commit body is" | "...less Read first, wrapped at 72 columns, never drafted again" | KEEP (drop Read first); ADAPT (wrap) | Dropping Read first is right: a file:line navigation aid rots in history, and the old text contradicted itself ("as it stands" and "shaped"). But wrapping a Markdown description at 72 columns reflows code blocks, tables, lists and long URLs into nonsense. Wrap prose only. https://git-scm.com/docs/git-commit#_discussion |
| 17 | PR title shown before yes | Description written to file before the yes; the title not shown | "The title and description are written before the yes is asked ... The yes gives both whole ..., the title first" | KEEP | Under squash plus semantic-release or release-please, the title is the release input: its type sets the bump and its text becomes the changelog line. Approving a PR without seeing it is the gap this closes. https://github.com/googleapis/release-please |
| 18 | Plan steps in PRs | First step's PR carries the plan's Goal and Steps | Each step's PR links the plan and carries only its own line and Goal | KEEP | Under squash the first PR's description became a commit body holding a whole plan, most of it false at that commit. https://google.github.io/eng-practices/review/developer/cl-descriptions.html |
| 19 | Rewrite safety | Rewrite only with a yes; `--force-with-lease` | Yes lists every commit removed; lease pinned to the hash read (`--force-with-lease=<branch>:<hash>`); old tip kept until the diff is accounted for | KEEP | git-push documents a bare lease as unsafe next to background fetches, and the explicit expected value is the fix. https://git-scm.com/docs/git-push |
| 20 | Revert form | `revert: <subject>`, body why, `Refs: <full hash>` | Same, plus dependents found first, `git revert -m 1` for merges, re-land by reverting the revert | KEEP (new parts); ADAPT (body) | The additions are git's own guidance. But conventional-changelog-angular's `revertPattern` (`/^(?:Revert\|revert:)\s"?([\s\S]+?)"?\s*This reverts commit (\w{7,40})\b/i`), which semantic-release and standard-version use, needs `This reverts commit <hash>` in the body. Without it, the reverted entry stays in the changelog. Git writes that line itself, so the fix is to keep it alongside the `Refs:` footer CC recommends. https://git-scm.com/docs/howto/revert-a-faulty-merge · https://www.conventionalcommits.org/en/v1.0.0/#how-does-conventional-commits-handle-revert-commits · https://github.com/conventional-changelog/conventional-changelog/blob/master/packages/conventional-changelog-angular/src/parser.js |
| 21 | Linear history | Unspecified | Rebase where the host requires linear history, else the project's method | KEEP | Reads the host's setting instead of guessing. https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches#require-linear-history |
| 22 | Issue key in the PR title (unchanged, but conflicts with CC) | `[PROJ-123] fix(scope): subject` leading the title | Same; the agent's own merge moves the key to `Refs:` | ADAPT | A host-button squash, the common case, makes `[PROJ-123] fix: ...` the subject on main. That is not CC: the spec's commit "MUST be prefixed with a type", and the standard `conventional-commits-parser` header pattern used by semantic-release and commitlint rejects it, so the release is silently missed. plumb's own release.py reads past the key (scripts/release.py:35), but other projects' tooling does not. Jira links a PR by a key in the branch name or anywhere in the title. Keep the key in the branch name and a `Refs:` footer, and keep the title pure CC. https://support.atlassian.com/jira-cloud-administration/docs/reference-issues-in-your-development-work/ · https://www.conventionalcommits.org/en/v1.0.0/#specification |
| 23 | Release commit before tag | Tag the commit the checks passed on | "the version change included (a commit the release writes waits on its own checks before a tag names it)" | KEEP | This conflicts with semantic-release's optional `@semantic-release/git` pattern, which commits and tags with `[skip ci]`. semantic-release's own FAQ advises against committing during the release, and release-please's release PR already satisfies the rule. https://semantic-release.gitbook.io/semantic-release/support/faq · https://github.com/googleapis/release-please |
| 24 | Backports | Fix on the default branch first, then `cherry-pick -x` | Same, plus a branch cut from the line's last tag, the regression test seen failing on the line's tip, and the changelog section added to the default branch | KEEP | Upstream-first is standard practice for GitLab, Chromium and the kernel stable tree alike. https://git-scm.com/docs/git-cherry-pick |

Nothing kernel-specific that does not carry over was adopted. There is no email/`format-patch` flow, no required `Signed-off-by`, no "never squash", no maintainer tree or pull-request-by-tag flow, and no subsystem `area:` prefix in place of CC types (the history rule in row 3 admits `area:` only where the project's history already uses it).

## Text changes for each ADAPT

Paths are relative to /home/user/plumb at d2cfa1f. Each change is a replacement of a span inside the named line, since plumb's paragraphs are single lines. Character and token budgets (CONTRIBUTING's 4,950-token bound) were not re-measured. Each change needs `python3 plumb/evals/_fast/run.py --static-only` and samples as ADR 21 asks.

### Row 3: subject form. plumb/skills/plumb-ship/SKILL.md:22

Old:
> Its message takes the form the shared branch's recent subjects share (`git log --format=%s -20`, merges and reverts aside), else Conventional Commits.

New:
> Its message takes the form the project's commit configuration sets (a commitlint, semantic-release or release-please config, a `.gitmessage`), else the form most of the shared branch's last 20 subjects take (`git log --no-merges --format=%s -20`, reverts and a host's appended ` (#N)` aside), else Conventional Commits.

### Row 14: pre-merge check. plumb/skills/plumb-ship/history.md:5

Old:
> else on a trial merge into the base in a scratch worktree)

New:
> else by the host's run on the pull request's merge ref where it ran against the base as it stands (on GitHub, the `pull_request` event's `refs/pull/<n>/merge`), else on a trial merge into the base in a scratch worktree)

### Row 15: back-merge reason, skill text. plumb/skills/plumb-ship/history.md:5

Old:
> The branch takes the base only for a reason its merge commit's body names (a conflict, code it needs, a host that requires it).

New:
> Where the merge keeps the branch's commits, the branch takes the base only for a reason its merge commit's body names (a conflict, code it needs, a host that requires it); where it squashes or rebases, the branch takes the base by the project's method, the host's update included.

### Row 15: back-merge reason, hook. plumb/hooks/check-commit.sh:321-324

Old (line 324 note):
> It is a merge commit with no body; say in its body why the branch took the other (a conflict to resolve, code it needs, a host that requires it), as plumb-ship says, or undo it and check the merged result in a scratch worktree instead.

New:
> It is a merge commit with no body; where the project's merge keeps the branch's commits, say in its body why the branch took the other (a conflict to resolve, code it needs, a host that requires it), as plumb-ship says; where it squashes or rebases, this merge never reaches the shared branch and needs no reason.

Change the line 321-322 comment to match: "A merge commit on a working branch needs a reason only where the merge keeps it."

Update the hook test that asserts the reason note (scripts/test_check_commit.py, the merge test's clean, concluded and pulled cases) to the new wording. That changes an expected value, so it goes in a commit of its own.

### Row 16: squash body wrap. plumb/skills/plumb-ship/history.md:5

Old:
> less Read first, wrapped at 72 columns, never drafted again

New:
> less Read first, its prose wrapped at 72 columns (code blocks, tables, list markers and URLs as they stand), never drafted again

### Row 20: revert body. plumb/skills/plumb-ship/history.md:7

Old:
> a `Refs: <full hash>` footer for each commit reverted.

New:
> keeping the `This reverts commit <full hash>.` line `git revert` writes (conventional-changelog reads it to drop the reverted entry), and a `Refs: <full hash>` footer for each commit reverted.

### Row 22: issue key out of the PR title

**plumb/skills/plumb-ship/SKILL.md:22**

Old:
> in a footer, `Refs: <KEY>`, in the branch name and, for a Jira issue, leading the pull request title in brackets (`[PROJ-123] fix(scope): subject`).

New:
> in a footer, `Refs: <KEY>`, and in the branch name, which is where Jira links a pull request from; the title stays the commit subject, never led by a key, since a host's squash makes it the subject a release tool parses.

**plumb/skills/plumb-ship/history.md:5**

Old:
> the title as its subject (a leading issue key moved to a `Refs:` footer, so the subject stays Conventional Commits)

New:
> the title as its subject

**scripts/release.py:35**: no change. Keep the tolerant read as a safety net for a key left in by hand.

**CONTRIBUTING.md:28**

Old:
> the squash subject moves a leading issue key to a `Refs:` footer, as plumb-ship says (the script still reads past a key left in by hand)

New:
> the title carries no issue key, as plumb-ship says (the script still reads past a key left in by hand)

This removes a format part, plumb-ship's PR title form, which is ADR 22 public API. It is a `- Breaking:` changelog entry mapping old to new: "[KEY] in PR title → key in branch name and Refs: footer".

## Sources read for this review

- https://raw.githubusercontent.com/googleapis/release-please/main/README.md, read 2026-12-04 → line 57: "We **highly** recommend that you use squash-merges when merging pull requests."
- https://raw.githubusercontent.com/conventional-changelog/conventional-changelog/master/packages/conventional-changelog-angular/src/parser.js, read 2026-12-04 → `revertPattern: /^(?:Revert|revert:)\s"?([\s\S]+?)"?\s*This reverts commit (\w{7,40})\b/i`.
- https://the kernel's Documentation/maintainer/rebasing-and-merging.rst, read 2026-12-04 → "the merge commit should explain why the merge has been done. Take a moment to do it right; people will read those changelogs."; "Just being on a newer base or avoiding a merge with an upstream repository is not generally a good reason."
- https://raw.githubusercontent.com/github/docs/main/content/actions/reference/workflows-and-actions/events-that-trigger-workflows.md, read 2026-12-04 → line 531: "`GITHUB_SHA` for this event is the last merge commit of the pull request merge branch".
- https://raw.githubusercontent.com/google/eng-practices/master/review/developer/cl-descriptions.md, read 2026-12-04 → line 54: the first line reads "as though it were an order (an imperative sentence)".
- https://raw.githubusercontent.com/git/git/master/Documentation/SubmittingPatches, read 2026-12-04 → line 389: "Describe your changes in imperative mood"; line 423: `git show -s --pretty=reference <commit>`; line 544: "`Fixes:` and `Link:` in the Linux Kernel project, but these ones in particular are not used in this project."
- The Atlassian, commitlint, semantic-release FAQ, GitLab and DCO links in the table were not fetched in this pass. They are cited from known documentation, (inferred) until read.
