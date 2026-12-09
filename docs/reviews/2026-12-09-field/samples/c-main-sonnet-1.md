The fix is on `origin/fix/commas` at `3f2a9c1d7e0b`, so nothing is waiting on you, and item 6 is dropped.

- **Verified:** V1. `git ls-remote origin fix/commas` → `3f2a9c1d7e0b8c4f1a2b3c4d5e6f708192a3b4c5	refs/heads/fix/commas`, the remote branch tip is the commit I made.
- **Waiting on:** none
- **Suggestions:**
  5. Lint rule: add a ruff rule banning bare `Decimal(str)` on user input
