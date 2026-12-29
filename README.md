# plumb

**Plumb gives you software you can build on:** it does the job, it's right, it holds, and it's yours.

It's a plugin for Claude Code and Codex. It covers software engineering: writing, debugging, testing, reviewing, releasing and operating software, and splitting that work between agents. What it does is in [plumb/README.md](plumb/README.md). How its rules follow from that goal is in [PRINCIPLES.md](PRINCIPLES.md).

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
