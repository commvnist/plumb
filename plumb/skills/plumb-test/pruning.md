# Plumb: test, pruning a suite

Part of plumb-test, read whole before merging, rewriting or deleting existing tests, and by plumb-audit before it judges a test suite.

## Keep, merge, rewrite or delete

Merge near-duplicates. Rewrite a test that guards the right behaviour badly. Delete one that guards nothing anyone relies on. Keep the rest. Show a merge or delete safe by seeing another test fail on the removed test's wrong version; otherwise keep the case only it holds. In an audit, propose each with that run, or mark it unshown.
