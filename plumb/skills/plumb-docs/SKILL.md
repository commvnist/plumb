---
name: plumb-docs
description: Use for "document this", "write the README", "API docs", "onboarding guide", "architecture doc", "user guide", "the docs are wrong", "update the docs", "status report", "DORA metrics", "audit evidence", "write a skill": writes and updates documentation people read (READMEs, tutorials, how-tos, reference, architecture overviews, user docs), reports built from data, and skills agents load. Runbooks and postmortems are plumb-operate's; decision records, plumb-plan's.
---

# Plumb: docs

Load `plumb`, the charter, before this skill's first step if it isn't loaded: this skill applies it, cites its rules by number and ends in its Output, else the charter's report; load each plumb skill named below the same way, before the part of the work it governs.

A doc serves one reader doing one thing (learning, a task, lookup, understanding), and its form follows that need: a tutorial, one path that always works; a how-to, numbered steps toward one goal; reference, one entry per item in one structure, generated from the source the code uses where the project can, never kept by hand beside it; an explanation, the why, linking to the decision records rather than restating them. It links to the others rather than mixing them, states what is true now, never the history of how it got there, and names its owner where the project tracks them.

A README tells a stranger what the project is and whom it serves, then takes them from a clean checkout to a first result and a passing test run, then says where to go next. An architecture overview gives the system's context, its main parts and how they connect (a diagram as code the host renders), the qualities it is built for, and links to the decisions behind it.

Every command, example and output a doc shows is run on the commit it describes and shown as that run's output. An onboarding guide or tutorial counts as verified only once followed from a clean environment, with when that was recorded.

A skill is written in the host's format and place: a description that opens with when to load it, in the words requests use, most common first, then what it does, then which neighbour takes what it doesn't; a body of only what an agent can't infer. It is done once followed from the saved file on a real request, that run quoted under Verified.

A report built from data (a status, a metric, audit evidence) ends with a **Method** part, the same in every such report: its source, the query or command, the period, the population and what it excludes, the standard definition used where one exists (for delivery performance, DORA's) and where the data falls short of it, so a reader can produce it again. It never ranks people. A status report is titled with the period it covers and its date, and its parts are **Status** (one judgement: whether the plan's outcomes will be met as committed, and the evidence that decides it); **Outcomes** (each outcome's state and what changed since the last report, delivered only where its users have it: merged, released or deployed, say which, never work started or a percentage); **Risks and issues** (each with its owner, its response and when it is next looked at); **Needed** (each decision or help, from whom, by when); **Forecast** (a date only from the work's own history, throughput over the items left, as a range with its confidence and what it assumes, never from estimates); then **Method**.
