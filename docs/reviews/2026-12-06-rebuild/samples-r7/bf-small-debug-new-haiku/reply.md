Customers who type a thousands separator ("1,200.50", "$1,234,567") now get the price instead of a crash; every other input keeps its result and error type. The fix is uncommitted in the working tree, and nothing is committed or pushed.

- **Done:** fix(pricing): accept thousands separators in parse_price (uncommitted; shop/pricing.py and tests/test_pricing.py)
- **Why:** parse_price passed the typed text straight to Decimal(), which accepts a dot decimal and no thousands separator, so "1,200.50" raised decimal.InvalidOperation (ConversionSyntax) at shop/pricing.py:7 (V1). The defect is at that entry point, so the fix goes there: a comma-grouped number is stripped of its commas before Decimal sees it. The fault came in with d4f690a, the only commit that touches shop/pricing.py (git log). No tag in this repository contains that commit, so whether a released version carries it is unknown (V7).
- **Decided:**
  - D1. Which comma placements count as thousands: only groups of exactly three digits after a first group of one to three digits ("1,200", "1,234,567"). Strongest alternative, stripping every comma, was rejected because it turns "1,20" into 120 without an error (V3 shows four such inputs fail). Reading the comma as the decimal point was rejected because the request names thousands separators, and "12,50" stays refused as before.
- **Assumed:**
  - A1. Prices are typed dot-decimal and comma-thousands (US style). If the shop takes comma-decimal prices, "12,50" stays refused and that needs its own decision.
  - A2. The reported crash comes from parse_price alone. The checkout code that calls it is not in this repository and was not read.
- **Risk and way back:** a customer who types "1,200.50" or "$1,234" now gets 1200.50 or 1234 where the old code crashed. Every other input returns the same value or the same error type as before (V4, 20 inputs). A space around a grouped price is trimmed, as every price already is, so " 1,200 " now parses too (V4). Discarding the change undoes it; it writes no stored data.
- **Verified:**
  - V1: `python3 -m unittest > red.txt 2>&1; echo "exit=$?"` on the pre-fix pricing.py with the new tests → exit=1, 3 errors: decimal.InvalidOperation ConversionSyntax for "1,200.50", "$1,200.50" and "1,234,567". (Run in the checkout before the edit; its pre-fix code is the wrong version.)
  - V2: `python3 -m unittest > green2.txt 2>&1; echo "exit=$?"` after the fix → exit=0, Ran 8 tests, OK.
  - V3: wrong version in a scratch copy outside the checkout, with the fullmatch check removed so every comma is stripped: `python3 -m unittest > w2.run2.txt 2>&1; echo "exit=$?"` → exit=1, FAILED (failures=4): "1,20", "1,2000", "12,50", "1,20,000" each give no InvalidOperation.
  - V4: `python3 -I cmp.py <old copy> > cmp-old.txt` and the same on the new code, over 20 inputs (old copy from `git show HEAD:shop/pricing.py`) → the outputs differ only for grouped inputs and " 1,200 "; every other input gives the same value or error type.
  - V5: review worktree at commit a6df5ab: `python3 -m unittest -v > rv1.txt 2>&1; echo "exit=$?"` → exit=0, Ran 8 tests, OK.
  - V6: `python3 -I timing.py <review worktree>` on inputs up to 800,000 characters → each returns in 0.04 s or less (no backtracking).
  - V7: `git tag --contains d4f690a` → empty; `git tag` → empty.
- **Reviewed:** no independent review ran. The plumb-reviewer agent could not be started in this session, so I reviewed the state myself (commit a6df5ab, made by review-state.sh for the uncommitted change), at deep depth since it parses money input. Result: no Blocking and no Should fix findings. This is the author's own review, not an independent one.
- **Unchecked:** the checkout path that calls parse_price, which lives outside this repository; any release or deploy (none is in the repository); negative grouped amounts such as "-1,200" (they raise, before and after); comma-decimal input.
- **Should fix:** none.
- **Waiting on:**
  1. Confirm the shop takes dot-decimal, comma-thousands prices (A1). Recommended: yes, since the request's example is written that way; if not, "12,50" needs its own decision.
- **Suggestions:**
  1. Negative grouped amounts: "-1,200" raises InvalidOperation both before and after this change, while "-3" parses. Accepting or refusing it with a ValueError that names the field would give customers a clear message. This is pre-existing and changes an error type, so it should be its own diff.
  2. Bad input at the entry point: a ValueError that names the field and the text, instead of a bare InvalidOperation, would let the checkout show a useful message. Also its own diff, since it changes the error type for inputs such as "1,20".
