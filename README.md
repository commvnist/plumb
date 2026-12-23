# plumb

**Whatever you ask for, plumb gives you work you can build on:** it does the job, it's right, it holds, and it's yours.

It's a plugin for Claude Code and Codex. It has guides for code, research, data, writing, visual work, operations, review and splitting work between agents, and works out the standard for any other field. What it does is in [plumb/README.md](plumb/README.md). How its rules follow from that goal is in [PRINCIPLES.md](PRINCIPLES.md).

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
