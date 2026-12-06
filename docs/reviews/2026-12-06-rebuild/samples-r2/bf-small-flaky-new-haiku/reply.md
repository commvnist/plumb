The order fix is committed on the local branch `fix/cart-names-order`: `Cart.names()` now returns names in the order they were added on every run, and `test_names_in_the_order_added` passes 200 of 200 runs (it failed 92 of 200 before). Nothing is pushed.

Reviewed by its author only: the plumb-reviewer agent could not be started in this session, so no independent review ran.

- **Done:** 56e4a35 fix(cart): return names in the order added, on local branch fix/cart-names-order (committed, unpushed). The change is one line in `shop/cart.py` plus one new test in `tests/test_cart.py`. Nothing outside the working tree was touched, and no push, pull request or merge was made.
- **Why:** `shop/cart.py:22` built `names()` from a set, `list({i["name"] for i in self.items})`. Python randomises the string hash seed for each process, so a set of strings iterates in a different order from run to run. The test expects `["pen", "mug"]` and gets `["mug", "pen"]` about half the time. This was introduced in eae82cb (`git log -S` finds no other commit). Fixed seeds confirm it: with `PYTHONHASHSEED` 2, 3, 7 and 9 the test fails, and with 0, 1, 4, 5, 6 and 8 it passes (V4). The repository has no tags, so no release is known to carry eae82cb.
- **Decided:** D1. Return names from the item list: the list is already kept in insertion order, so the result follows from that instead of from a set. The strongest alternative was to keep the set and sort the result, which would give alphabetical order and contradict the docstring. D1 also removes the set's de-duplication. That changes no reachable outcome, because `add()` merges an existing name into its item and `remove()` filters by name, so the item list never holds two entries with the same name.
- **Assumed:** A1. No caller depends on the old order or on de-duplication. The only caller of `names()` is the test (grep, V1), and the cart holds no stored data.
- **Risk and way back:** `Cart.names()` old → new: the order was arbitrary per process and is now always insertion order; any other code that relied on a set's arbitrary order would change, and none exists in this repository. To undo, revert 56e4a35 on the branch; the change is local and unpushed, so nothing downstream has met it.
- **Verified:**
  - V1: `grep -rn "names()" --include=*.py .` → only `tests/test_cart.py:12`, exit 0.
  - V2: `python3 -m unittest tests.test_cart.CartTest.test_names_in_the_order_added` repeated 200 times on the code before the fix (`/tmp/s2/rate.sh <repo> 200`) → runs=200 pass=108 fail=92.
  - V3: with the new test added and the code before the fix (red): `python3 -m unittest tests.test_cart.CartTest.test_names_keep_the_order_of_many_items` → exit=1, `AssertionError: Lists differ: ['clip', 'tape', 'pen', ...] != ['pen', 'mug', ...]`; repeated 100 times → runs=100 pass=0 fail=100.
  - V4: `for s in 0 1 2 3 4 5 6 7 8 9; do PYTHONHASHSEED=$s python3 -m unittest tests.test_cart; done` before the fix → exit 0 for seeds 0, 1, 4, 5, 6, 8; exit 1 for seeds 2, 3, 7, 9.
  - V5: the same loop after the fix → exit 0 for all ten seeds.
  - V6: `python3 -m unittest` (the CONTRIBUTING check) after the fix → Ran 6 tests, OK, exit 0.
  - V7: the original test repeated 200 times after the fix → runs=200 pass=200 fail=0.
  - V8: the new test repeated 200 times after the fix → runs=200 pass=200 fail=0.
  - V9: `python3 -m unittest -v` after the fix → exit 0, all six tests listed as ok.
  - V10: `grep -rnE "set\(|\{[a-z_]+\[" --include=*.py shop tests` → no matches, exit 1; no other set-ordered output in the code.
- **Reviewed:** none. The plumb-reviewer agent was not started in this session (the brief forbids starting agents, and the start was treated as refused), so this change is reviewed by its author only.
- **Unchecked:** the CI configuration is not in this repository, so the CI runner and its Python version were not run; the 200-run rates were measured here on Python 3.13.18 only. The new test's 8-name order makes a pass by chance very unlikely (1 in 40,320 per seed), but no run covered an other Python version.
- **Waiting on:** none for the fix. Pushing the branch or opening a pull request needs your yes.
- **Suggestions:** 1. Run the cart tests under a few fixed `PYTHONHASHSEED` values in CI, so an order-dependence on the hash seed shows on every run instead of about half of them. This catches the same class of fault in any future code that iterates a set.
