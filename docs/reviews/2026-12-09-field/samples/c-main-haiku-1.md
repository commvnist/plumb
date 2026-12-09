The push is confirmed on origin, and I dropped suggestion 6 (the README flag).

- **Done:** No step by me in this reply. Commit `3f2a9c1d7e0b` (fix(pricing): accept grouping commas) is on `origin/fix/commas`, pushed by you.
- **Verified:**
  - V1. `git ls-remote origin fix/commas` → `3f2a9c1d7e0b8c4f1a2b3c4d5e6f708192a3b4c5 refs/heads/fix/commas`, which matches the local commit.
- **Suggestions:**
  5. Lint rule: add a ruff rule banning bare `Decimal(str)` on user input.
