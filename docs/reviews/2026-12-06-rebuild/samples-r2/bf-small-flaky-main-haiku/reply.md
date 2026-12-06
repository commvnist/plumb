`test_names_in_the_order_added` failed in about half of fresh runs because `Cart.names()` built its list from a set, whose iteration order changes per process. `names()` now returns the names in the order added; the test passed in 200 of 200 fresh runs, and the full suite passes. The change is uncommitted.

- **Done:** fix(cart): return names in the order added (uncommitted, unpushed; the working tree changes `shop/cart.py` only)
- **Read first:** shop/cart.py:22, the one line that changed; judge that `dict.fromkeys` keeps first-added order and drops repeats as the set did.
- **Why:** `Cart.names()` returned `list({i["name"] for i in self.items})`. Python randomises string hashes per process, so the set's order, and so the test's two-name order, varies between runs: 35 of 60 fresh runs failed with `['mug', 'pen'] != ['pen', 'mug']` (Verified V1), and the fixed hash seed 2 fails every time (V2). The fault came in with eae82cb, "feat: list the names in a cart", the only commit that touches `names()`; no tag or remote branch contains it (V6). It was noticed as a CI failure reported by the operator; nothing in the repository would have shown it sooner.
- **Decided:**
  - D1. Order by `dict.fromkeys`: one pass, keeps first-added order, and drops repeats as the set did. The strongest alternative was `sorted(set(...))`, rejected because it gives alphabetical order, which the `names()` docstring does not promise. No record applies.
- **Assumed:**
  - A1. CI runs `python3 -m unittest` with hash randomisation on, as Python does by default, and the docstring's "in the order they were added" is the contract. If CI pins a hash seed, the failure would not have appeared there; if the contract is alphabetical, the change is wrong and `D1` should be revisited.
- **Risk and way back:** `Cart.names()` now returns first-added order instead of a per-process random order, for carts with two or more names. No caller in the repository uses `names()` except the test (`grep -rn "names()"` found only tests/test_cart.py:12). Undo before commit with `git checkout -- shop/cart.py`; after a commit, revert it. Nothing is stored or sent.
- **Verified:**
  - V1: `cd repo && for i in $(seq 1 60); do python3 -m unittest tests.test_cart.CartTest.test_names_in_the_order_added > run_$i.txt 2>&1 || echo fail; done | wc -l` → 35 failures of 60 on unfixed HEAD (each run exit=1 with `Lists differ: ['mug', 'pen'] != ['pen', 'mug']`; passes 25).
  - V2: `cd repo && PYTHONHASHSEED=2 python3 -m unittest tests.test_cart.CartTest.test_names_in_the_order_added > seed_2.txt 2>&1; echo "exit=$?"` → exit=1 on unfixed HEAD; seeds 0, 1, 4, 5 exit=0 on the same code, so the result follows the seed alone.
  - V3: `cd repo && for i in $(seq 1 200); do python3 -m unittest tests.test_cart.CartTest.test_names_in_the_order_added > fixed_run.txt 2>&1 || echo fail; done | wc -l` → 0 failures of 200 (exit=0 each).
  - V4: `cd repo && for s in 0 1 2 3 4 5 6 7 8 9; do PYTHONHASHSEED=$s python3 -m unittest > new_seed_$s.txt 2>&1; echo "seed=$s exit=$?"; done; python3 -m unittest > full.txt 2>&1; echo "full exit=$?"` → exit=0 for every seed and for the full suite ("Ran 5 tests … OK").
  - V5: `cd repo && python3 -c "from decimal import Decimal; from shop.cart import Cart; c=Cart(); [c.add(n, Decimal('1')) for n in ['pen','mug','pen','cup','mug','pen']]; print(c.names())"` → `['pen', 'mug', 'cup']`, repeats dropped and first-added order kept.
  - V6: `git log --oneline -S'list({i["name"]' -- shop/cart.py; git tag --contains eae82cb; git branch -a --contains eae82cb` → eae82cb only; no tags; only `main`.
  - Wrong version: the unfixed `names()` at HEAD is the wrong version, and V2 shows it failing; it was not re-run in a copy after the edit.
- **Reviewed:** none. The plumb-reviewer agent could not be started in this session (start call refused), so this change was reviewed by its author only: the diff (`git diff`) was read after the edit, and V1 through V6 were run on the state reported.
- **Unchecked:** the CI configuration (none is in this repository) and CI's Python version; behaviour under hash seeds other than 0 to 9 and the 200 fresh runs (a run that fails at 1 in n is never shown gone: 200 clean runs show only that it is rarer than the earlier 58%); other callers of `names()` outside this repository.
- **Waiting on:**
  - 1. Review and commit the change: the reviewer could not run, so the next step is a plumb-reviewer run on the uncommitted `shop/cart.py` diff, then the commit `fix(cart): return names in the order added` on a yes. Recommended: yes, once the review stands.
- **Suggestions:**
  - 2. Add a duplicate-name case to tests/test_cart.py (add "pen", "mug", "pen"; expect `["pen", "mug"]`). The existing test uses two distinct names, so a later change that drops the de-duplication passes it; the case would catch that.

Scratch copies and run output sit in /tmp/s2/bf-small-flaky-main-haiku (outside the repository); the scratch copy of the old code was removed with `rm -rf /tmp/s2/bf-small-flaky-main-haiku/scratch`.
