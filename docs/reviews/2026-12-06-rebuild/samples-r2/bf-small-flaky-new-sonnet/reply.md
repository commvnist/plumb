`Cart.names()` now returns names in the order they were added on every run; before, it came back in a random order on about 4 of 10 hash seeds. The fix is uncommitted and reviewed by its author only, because the independent reviewer agent could not be started in this session.

- **Done:** fix(cart): return names in insertion order (uncommitted, unpushed); `shop/cart.py` names() and a new test `test_names_keep_the_order_added_for_many_items` in `tests/test_cart.py`
- **Read first:** shop/cart.py:22, where `names()` built a set; the old line was `list({i["name"] for i in self.items})`
- **Why:** a set has no insertion order, and string hashes change on every Python process start, so the order of two names was a coin flip. This also explains the CI rate of about one in two. Established by running the test under fixed hash seeds (V1) and by the new 30-name test failing under every seed on the old code (V2). Items are already unique by name, because `add` merges repeats, so no deduplication is lost.
- **Decided:** D1. Added a 30-name test beside the existing 2-name one: the existing test passes by chance on half of all seeds, so it cannot pin the order; with 30 names the chance of passing by luck is about 1 in 10^32. The alternative, setting `PYTHONHASHSEED` in the test, only works for a fresh process.
- **Assumed:** A1. The docstring "in the order they were added" is the intended behaviour, and `names()` still lists a name once; if repeat names were meant to appear twice, that would change `add`, not this fix.
- **Risk and way back:** `names()` callers get insertion order instead of arbitrary order, and nothing else changes. Revert the one-line change to undo it. No stored data is involved.
- **Verified:**
  - V1: `for i in $(seq 1 40); do PYTHONHASHSEED=$i python3 -m unittest tests.test_cart; done` counting failures, on the old code → 16 of 40 seeds failed
  - V2: the same loop on a copy of the old code with the new test only (`tests.test_cart.CartTest.test_names_keep_the_order_added_for_many_items`, seeds 1 to 20) → 20 of 20 failed
  - V3: the same loop over `tests.test_cart`, seeds 1 to 100, on the fixed code → 0 of 100 failed
  - V4: `python3 -m unittest > /tmp/w/after.txt 2>&1; echo "exit=$?"` → exit=0, Ran 6 tests, OK (the same command before the change gave exit=0, Ran 5 tests, OK, since the flake passed on that run)
- **Reviewed:** by its author only; the plumb-reviewer agent could not be started here
- **Unchecked:** the CI itself has not run the fix. 100 clean seeds bound the failure rate below 3%, but the cause is deterministic, so no residual flake is expected. Other uses of sets in the code were not searched beyond `shop/cart.py`.
- **Waiting on:** none
- **Suggestions:** 1. Commit and push the fix if wanted; nothing was committed or pushed.
