# Changelog

What changes for people using plumb. Versions follow semantic versioning. Notes for 8.3.0 and earlier are on the [releases page](https://github.com/commvnist/plumb/releases).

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
