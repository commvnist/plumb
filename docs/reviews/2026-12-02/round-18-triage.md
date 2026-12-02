# Round 18 triage: operator comprehension

All 9 accepted.

- Charter (findings 1–5): applied with the six cuts the review listed; charter at 17,986 of 18,000.
- Finding 6: Output sections added to plumb-operate, plumb-ship, plumb-debug, plumb-refactor and plumb-jira; explain's lines put in the charter's order; audit's Verified lettered; plumb-docs states the principle for skills. plumb-build, plumb-test and plumb-docs keep their single inline report clauses and end in the charter's report, as their opening line says; moving one clause each into an Output section was judged not worth the churn.
- Finding 8: the label-order check was shown to fail on a scratch copy with Why and Decided swapped (`python3 scripts/check_refs.py` → "plumb/README.md lists the report's labels as ['Waiting on', 'Decided', 'Why', …], but the charter's order is …").
- Finding 9: the table was added and the summary status sentences it replaces were cut from the loading and commit-check paragraphs; the Codex and Copilot sections keep their setup steps and the detail behind each cell.
