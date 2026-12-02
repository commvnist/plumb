# Round 17 triage: agentic organisation

All 8 accepted as proposed.

- Charter room for findings 2 and 3: cut rule 17's plumb-test pointer (plumb-test holds the rule and loads for every test) and line 10's "standing rule to push" example (the clause before it already says no written rule can give a yes). Charter at 17,985 of 18,000.
- Finding 1's caveat (whether Copilot gives custom agents skills some other way) is untested here; the fallback (read SKILL.md from a sent path, else say so and give no verdict) holds either way.
- Finding 6 is a deliberate second copy of three charter clauses in the scout, which loads no skill; lint's repeat lock pins it. The two agents' shared loading sentence is pinned the same way, since each agent prompt must stand alone.
- CI on round 16's commit 30eac8e: check-refs (ubuntu-latest) success, check-refs (macos-latest) success, including every scripts/test_*.py.
