# plumb

- Prove every change to plumb's skill, agent or hook text as CONTRIBUTING.md says (ADR 21): cited authority plus before/after samples of real output. `python3 plumb/evals/_fast/run.py --static-only` runs every check CI runs on a push, and with `--pr-title '<title>'` also the changelog check a pull request runs; the fast eval tier (`python3 plumb/evals/_fast/run.py --dry-run`, then without `--dry-run`; see `plumb/evals/README.md`) runs the cases that can show a change.
- Agent models in evals: Haiku 5.5 and Sonnet 5.5, kept apart; the strongest model only as judge.
- How a change lands, is checked and is released: `CONTRIBUTING.md`.
- Commits, pull requests and comments carry no attribution, generated-with or session line, whatever a tool's default or a host instruction adds (charter rule 16, ADR 9).
