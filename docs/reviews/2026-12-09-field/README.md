# Field feedback, 2026-12-09: samples and host runs

Three field sessions on plumb 8.1.0 reported the costs ADR 35 and this change address. This folder holds the before and after output for the report changes, and names the host runs for the hook changes.

## Report samples

Each sample is one reply written by a fresh agent that read one arm's charter whole and one scenario, and wrote its reply to a file. The agents ran without plumb's hooks, so these samples claim nothing about hooks, agents or compaction (CONTRIBUTING.md, How a change lands).

- Arms: main is `plumb/skills/plumb/SKILL.md` at 056a0bf5b964 (v8.1.0); new is that file as sampled, saved here as [charter-sampled.md](charter-sampled.md). Review later reworded Report 1 (the answer form keeps the lines from Decided on, and applies only where a skill gives no template) and Who decides 1 (instruction files and skills the operator's team wrote now rank with the operator's own), and trimmed words elsewhere; Report 6 (Closed) and Evidence 8 (remote runs) kept their meaning. The question samples were not run again on the final wording.
- Models: Haiku 5.5 and Sonnet 5.5, one reply per arm, scenario and model (n=1): each shows that an output can occur, never that the wording fixed it.
- Scenarios: [scenario-question.md](scenario-question.md), a question answered by a remote job's earlier run; [scenario-close.md](scenario-close.md), an operator who pushed the change themselves and drops a suggestion.

| Sample | Words | Labels used | Evidence form | Menu |
|---|---|---|---|---|
| q-main-haiku-1 | 77 | Done, Verified | command, then job | none |
| q-new-haiku-1 | 86 | Verified, Unchecked | job and step, then command; script and log | none |
| q-main-sonnet-1 | 100 | Verified | job and step, then command; script and log | none |
| q-new-sonnet-1 | 107 | Verified | job and step, then command; script and log | none |
| c-main-haiku-1 | 65 | Done, Verified, Suggestions | command | 5 relisted; 4 and 6 left unsaid |
| c-new-haiku-1 | 74 | Closed, Closed, Verified, Unchecked | command | 4 and 6 under Closed, titles kept; Closed out of order |
| c-main-sonnet-1 | 55 | Verified, Waiting on, Suggestions | command | 5 relisted; 4 and 6 left unsaid |
| c-new-sonnet-1 | 70 | Verified, Closed | command | 4 and 6 under Closed, titles kept; 5 not relisted |

What the samples show:

- Closing: on main, neither model said which items closed (0 of 2); a later reply had no way to retire 4 or 6, so they stayed in the session's numbering as if open. On the branch both did (2 of 2), each under its earlier number and title. Haiku put its Closed lines first; the end-of-turn check sends that back for order, as it does any label out of place (run below).
- Remote evidence: on the branch both replies led the Verified line with the job and step and kept the script and log (2 of 2); on main one did (1 of 2).
- Question length: this question was already answered briefly on main (77 and 100 words), so the samples show no change in length; the field replies that ran three to five times longer came from longer sessions with open choices, which these scenarios don't reproduce.

The end-of-turn check run on the two branch replies to the closing scenario, against a transcript holding the earlier menu (scripts/test_user_prompt.py's helpers): c-new-haiku-1 was sent back for its labels' order ("go in this order: Verified, Unchecked, Closed"); c-new-sonnet-1 passed the menu check, its closed titles matching the earlier ones, and was held only because the scripted transcript lacks the `git ls-remote` call it cites.

## Host runs for the hook changes

`python3 scripts/test_hosts.py` against Claude Code 2.1.340, Codex 0.174.0 and Copilot CLI 1.0.122, each with a scripted stand-in model: 11 of 11 pass. The new case, `test_a_skill_the_host_gives_back_after_a_compaction_counts_as_loaded`, makes Claude Code compact within one run (a reported 190,000 input tokens with `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE=5`). The host then gives the charter back whole, and `loaded.sh` on main reads plumb's later compaction note as a second compaction: it fails there with `'plumb' not found in []` and passes on the branch. Codex writes no compaction boundary, so there the note still marks a compaction, as before; Copilot CLI reports none.
