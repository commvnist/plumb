# plumb

**Plumb teaches a coding agent to use five tools, and to offer to install the ones you don't have:** Beads, Context7, Serena, Semgrep and Playwright CLI.

It's a plugin for Claude Code and Codex. What each tool is for, and what it does on your machine, is in [plumb/README.md](plumb/README.md). It also keeps AI credits out of what you publish.

## Install

In Claude Code:

```
/plugin marketplace add commvnist/plumb
/plugin install plumb@plumb-marketplace
```

In Codex, from a terminal:

```
codex plugin marketplace add commvnist/plumb
codex plugin add plumb
```

To update in Claude Code, run `/plugin marketplace update plumb-marketplace`, then `claude plugin update plumb@plumb-marketplace` in a terminal, and restart.

## Development

`python3 scripts/check.py` runs every check. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Security

See [SECURITY.md](SECURITY.md).

## License

GPL-3.0-or-later. See [LICENSE](LICENSE).
