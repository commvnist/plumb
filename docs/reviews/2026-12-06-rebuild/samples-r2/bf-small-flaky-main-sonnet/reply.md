test_names_in_the_order_added no longer fails: Cart.names() returned a set's order, which changes with Python's per-process string hashing, and it now returns the names in the order added. The change is uncommitted, and its only review was by its author because the reviewer agent can't be started here.

- **Done:** fix(cart): list names in insertion order (uncommitted, unpushed)
- **Read first:** shop/cart.py:22 → `names()` now reads the names straight off `self.items`, which `add` already keeps in order and without duplicates.
- **Why:** `names()` built a set of the names and turned it into a list. A set has no order, and str hashes are randomised for each Python process, so the order was right only by chance (V1: 16 failures in 40 runs, and PYTHONHASHSEED 2, 3 and 7 fail where 0, 1, 4, 5 and 6 pass). It came in with eae82cb "feat: list the names in a cart", the commit that added the method and its test together, so it never passed reliably. The set was unneeded because `add` merges a repeated name into one item.
- **Decided:** D1. Fix in code, not in the test: the docstring promises added order, so the code was wrong and the test right. Sorting the test's expectation or pinning PYTHONHASHSEED would have hidden the fault.
- **Verified:**
  - V1: `for i in $(seq 1 40); do python3 -m unittest tests.test_cart >/dev/null 2>&1 || f=$((f+1)); done` → 16 of 40 runs failed before the fix.
  - V2: `PYTHONHASHSEED=<0..7> python3 -m unittest tests.test_cart` → seeds 2, 3 and 7 exit=1, the rest exit=0, so the cause is forced by the hash seed.
  - V3: new tests, run before the fix with `python3 -m unittest tests.test_cart > /tmp/w/red.txt 2>&1; echo "exit=$?"` → exit=1, 3 FAIL: the original, `test_names_keep_insertion_order_for_many_items` and `test_adding_a_name_again_lists_it_once_at_its_first_position`. The many-items test failed in 20 of 20 runs.
  - V4: `python3 -m unittest > /tmp/w/after.txt 2>&1; echo "exit=$?"` → exit=0, Ran 7 tests, OK. This is the whole suite, with the project's own command, after the fix.
  - V5: 60 runs of `python3 -m unittest tests.test_cart` → 0 failures, and PYTHONHASHSEED 0 to 29 all pass. That shows the failure is rarer, not gone for every seed, but the code no longer depends on hash order.
  - V6: wrong version, a copy of the tree with the `return` line in `names` put back to the set form (`sed -i 's/return \[i\["name"\] for i in self.items\]/return list({i["name"] for i in self.items})/' shop/cart.py`) → `python3 -m unittest tests.test_cart` exit=1, FAIL test_names_keep_insertion_order_for_many_items.
- **Reviewed:** none by an agent: the plumb-reviewer agent could not be started in this session, so the diff (shop/cart.py one line, tests/test_cart.py two tests) was reviewed by its author only.
- **Unchecked:** a CI run on the real pipeline, where the failure was seen. Nothing here runs it.
- **Waiting on:** none
