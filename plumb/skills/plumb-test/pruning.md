# Plumb: test, pruning a suite

Part of plumb-test, read whole before merging, rewriting or deleting existing tests, and by plumb-audit before it judges a test suite.

## Keep, merge, rewrite or delete

Merge near-duplicates. Rewrite a test that guards the right behaviour badly. Delete one that guards nothing anyone relies on, or that fails step 1 of plumb-test (it can't fail, restates the code, pins what nothing reads, or repeats another check). Keep the rest. Show a merge or delete safe by seeing another test fail on the removed test's wrong version; otherwise keep the case only it holds. A test no realistic wrong version fails holds no case. In an audit, propose each with that run, or mark it unshown.
