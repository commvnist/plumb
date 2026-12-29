# Contributing

The guidance is judged from first principles, not by evals. A line stays only if a capable agent would get it wrong without it, and it's worth reading on every use. Each command, and each claim about a tool, is checked by running it or in the tool's own docs, and the pull request says which.

A change to a script or hook is code. It needs a test only where a realistic later edit would break something people rely on and nothing else would show it.

Run every check before pushing; CI runs the same command:

```
python3 scripts/check.py
```

Commits, pull requests and comments are impersonal, and carry no attribution, "generated with" or session line, whatever a tool adds by default.

## Releases

What users install is the head of `main`, so every merge that changes a file under `plumb/` (its changelog aside) releases a version. `.github/workflows/release.yml` does it, using `scripts/release.py`:

- The pull request title sets the bump, as a [Conventional Commit](https://www.conventionalcommits.org): `feat` is minor, `fix` and `perf` are patch, and `!` is major. A `release:major`, `release:minor`, `release:patch` or `release:none` label overrides it.
- Describe what changes for users under `## Unreleased` in [plumb/CHANGELOG.md](plumb/CHANGELOG.md). A major version opens with its `- Breaking:` entries and ends with `### Upgrade steps`. CI fails the pull request if the two disagree.

A breaking change is one that removes or renames a skill, or makes it stop doing work its description claims.
