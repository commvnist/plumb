# plumb

A plugin for Claude Code and Codex that holds an agent's work, in any field, to what the most demanding expert in that field would accept.

It covers code, debugging, research, analysis, documents, design, automation and operations, and it works out the standard for a field it has no guide for. What it does and why is in [plumb/README.md](plumb/README.md). The reasoning behind the rules is in [PRINCIPLES.md](PRINCIPLES.md).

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
