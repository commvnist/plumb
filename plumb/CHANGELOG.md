# Changelog

What changes for people using plumb. Versions follow semantic versioning. Notes for 8.3.0 and earlier are on the [releases page](https://github.com/commvnist/plumb/releases).

## Unreleased

### Changed
- Breaking: ast-grep replaces Semgrep, which has a paid version behind it. The agent uses ast-grep to find code by its shape, such as other copies of a bug, and to change it everywhere. Plumb no longer has the agent scan for security bugs, since ast-grep has no ready-made rules.
- The set-up guide tells the agent not to suggest Beads Cloud or Serena's JetBrains plugin, which are commercial products. The free parts of both tools work as before.

### Upgrade steps
1. Update the plugin and restart your tool.
2. A copy of Semgrep that you already have stays installed, and your agent may still use it. To remove it, run `uv tool uninstall semgrep`, or `pipx uninstall semgrep`, and delete the `.semgrep` folder in your home.
3. If you relied on the security scan, keep Semgrep and ask for it in your own instructions file, or use another scanner.

## 12.0.0 - 2026-12-29

[Changes since v11.1.0](https://github.com/commvnist/plumb/compare/v11.1.0...v12.0.0)

### Changed
- Breaking: plumb no longer covers Context7 or Playwright CLI. It doesn't tell the agent to use them, and doesn't offer to install them. Beads, Serena, Semgrep and the credit guard are unchanged.

### Upgrade steps
1. Update the plugin and restart your tool.
2. A copy of either tool that you already have stays installed, and your agent may still use it. To remove Context7, run `claude mcp remove context7 --scope user`, or `codex mcp remove context7`. To remove Playwright CLI, run `npm uninstall -g @playwright/cli`, and delete the `.playwright-cli` folder in each project.

## 11.1.0 - 2026-12-29

[Changes since v11.0.0](https://github.com/commvnist/plumb/compare/v11.0.0...v11.1.0)

### Added
- Playwright CLI: opening a web page in a real browser to see that it works, where the project's own tests don't show it.

## 11.0.0 - 2026-12-29

[Changes since v10.0.0](https://github.com/commvnist/plumb/compare/v10.0.0...v11.0.0)

### Changed
- Breaking: plumb is now guidance for using four tools: Beads, Context7, Serena and Semgrep. It says when each one helps, how to use it, and how to offer to install it. The method for writing, debugging, testing, reviewing, releasing and operating software is removed, with its guides.
- Breaking: the agent `plumb-critic` is removed.
- About 1,050 words load for a job, down from about 2,000.
- The set-up guide is checked against current versions of the tools. It now says how to connect Serena with its usage reports off, and that plain `bd init` commits whatever is already staged and skips the project's commit hooks.

### Added
- Semgrep: scanning a change for security bugs, and finding other copies of a bug, with its reporting turned off.

### Fixed
- The set-up guide gave `bd admin reset` to remove Beads from a project. It doesn't work in Beads' default mode.

### Upgrade steps
1. Update the plugin and restart your tool.
2. Remove `plumb-critic` from your own instruction files.
3. If you relied on plumb's method for software work, stay on 10.0.0 or use another skill for it.

## 10.0.0 - 2026-12-29

[Changes since v9.3.0](https://github.com/commvnist/plumb/compare/v9.3.0...v10.0.0)

### Changed
- Breaking: plumb is for software engineering only. It no longer loads for research, data analysis, documents, slides, design or other work, and the guides for research, data, writing and visual work are removed.
- Code work costs less to start: about 2,000 words of rules load for a change, down from about 2,550. The code guide is now part of the skill.
- When behaviour changes on purpose, its tests change in the same step.
- A fix that needs another special case is taken as a sign that the design is wrong.

### Added
- In a project that already tracks its work with Beads, plumb keeps its task list there: it claims an item before starting, records what it finds and doesn't fix, and closes an item only once it's proven.
- plumb uses Serena to find and rename symbols, and Context7 to look up a library's docs, when you have them. It still confirms what matters in the source or by a run, and puts no code, secret or private name in a question to Context7.
- Where one of these three tools is missing and would have helped, plumb offers once, at the end of the job, to install it. It shows the exact commands, what they change and what leaves your machine, and installs only what you say yes to. It works without them.

### Upgrade steps
1. Update the plugin and restart your tool.
2. If you used plumb for work other than software, stay on 9.3.0 or use another skill for it.

## 9.3.0 - 2026-12-29

[Changes since v9.2.0](https://github.com/commvnist/plumb/compare/v9.2.0...v9.3.0)

### Changed
- Independent review ends after two rounds instead of going on until a round finds nothing. In 9.2.0 a strict critic could keep large work from ever arriving. You now get the work with what is left named, and are told if the last fix had no independent check. It is held back only where you or anyone else would be worse off with it than without it. More rounds are yours to ask for.
- The second critic checks the fixes and what they touch, not the whole work again.
- A finding counts as "must fix" by how likely it is as well as how bad, and says when what the work replaces has the same fault.
- A request with no end of its own, such as "fix everything you can find", gets one before work starts, and you're told what it is.
- Work split between agents is joined part by part as each passes, not all at the end.

## 9.2.0 - 2026-12-23

[Changes since v9.1.0](https://github.com/commvnist/plumb/compare/v9.1.0...v9.2.0)

### Added
- A guide for work split between agents: who owns which files, what each agent must be told, which version a review covers, what must land together, and sharing one machine.
- plumb cleans up the processes, containers and scratch files its work made, and removes nothing it can't show is its own.
- In long work it writes when something is finished, a decision is needed or the plan changes, and lists the choices made since.

### Changed
- Independent review goes on until a round finds nothing that must be fixed, instead of stopping after two. Each later critic gets the earlier findings and what was done about them. A finding still disputed after two rounds comes to you, as before.
- It counts the checks that ran, so one that never ran isn't taken for a pass.
- When a key word in your request could mean two different jobs, it tells you its reading before starting on it.
- It hands over a finished part that is useful alone instead of holding it for the rest.

### Fixed
- The credit guard did nothing on Windows machines where `python3` is only the Microsoft Store placeholder. It now tries `python` and `py` as well.
- The guard now checks commands run in Claude Code's PowerShell tool, and follows `Set-Location`, `Push-Location` and `Pop-Location`, with or without Git Bash installed.
- On Windows, the guard missed a credit line that opens with an emoji, as Claude Code's default one does. It also missed repositories and message files named the Git Bash way, such as `/c/work`.

## 9.1.0 - 2026-12-22

[Changes since v9.0.0](https://github.com/commvnist/plumb/compare/v9.0.0...v9.1.0)

### Changed
- plumb is rebuilt around one goal: work you can build on. It does the job, it's right, it holds, and it's yours. The skill, every field guide, the critic and the principles are rewritten from those four lines, which replace the eight grounds for rejecting an output.
- It settles what success means before starting, and tells you when what you asked for won't get you there, with what would.
- It proves the finished work one line at a time, by using it as its user will and under the conditions it will really meet.
- Replies give you the reason for each choice someone could challenge, so you can stand behind the work.
- Where good practice and your wishes differ, it makes the case once and then does it your way, unless that would be false or harmful.
- The cost of being wrong decides how hard the work is checked, never whether it's finished. Listing a doubt no longer stands in for settling it.

### Fixed
- The credit guard judges each commit and push in the folder the shell is in when it runs, following `cd`, `pushd` and `popd`. A later `cd` in the same command, or `git -C` on another part of it, could make it check the wrong repository: refusing a good commit, or missing a credited one.

## 9.0.0 - 2026-12-22

[Changes since v8.3.0](https://github.com/commvnist/plumb/compare/v8.3.0...v9.0.0)

### Changed
- Breaking: plumb is now one skill, `plumb`, for any kind of work: code, research, analysis, documents, design, automation, operations and more. The skills `plumb-plan`, `plumb-build`, `plumb-test`, `plumb-debug`, `plumb-refactor`, `plumb-review`, `plumb-audit`, `plumb-ship`, `plumb-operate`, `plumb-docs`, `plumb-explain`, `plumb-jira` and `plumb-auto` are removed. Ask for the work in plain words and the right guide loads.
- Breaking: the agent `plumb-reviewer` is now `plumb-critic`, and reviews any kind of work. `plumb-auditor` and `plumb-scout` are removed.
- Breaking: replies no longer use fixed labels or lettered evidence. A reply leads with the result, then what you may want to overturn, what is unverified and what waits for your yes. Items you can act on are still numbered, and keep their number.

### Removed
- Breaking: the instruction-file lines `plumb agents:` and `plumb attribution: keep` no longer do anything. There is no longer a way to keep an AI credit.
- Breaking: the hooks that held edits, checked the form of replies and kept session records are gone.
- Breaking: Copilot CLI is no longer a supported host.

### Added
- Guides for research, data, writing, visual work and operations beside the one for code, and a way to work out the standard for a field with no guide.
- A guard that refuses a commit, pull request, issue or comment that credits an AI tool, and a push of commits whose message, author or committer does. It runs before the text leaves. A commit and its push now have to be two commands, so the commit can be read first.

### Fixed
- Code work costs less to start: about 2,200 words of rules load for a change, down from about 8,000.

### Upgrade steps
1. Update the plugin and restart your tool.
2. Remove `plumb agents:` and `plumb attribution:` lines from your instruction files, and replace any removed skill's name with `plumb`.
3. Make sure `python3` is on your PATH, since the guard needs it.
