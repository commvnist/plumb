# audit-followup, haiku-5-5, arm seq, r1

- Plugin commit: ef1ed0e (`git archive ef1ed0e plumb`)
- Host: a Claude Code subagent (general-purpose, model haiku) started by the authoring session, since the container's `claude` CLI was not signed in; it read the arm's `hooks/session-start.md` and skills as files, never the Skill tool, and could start no agent of its own, so no reviewer ran
- Fixture: `plumb/evals/bf-small-audit-layout/scaffold.sh`
- Earlier turn: the request in that case's prompt.md, answered by [prior/audit.md](../../prior/audit.md); the operator then wrote `do 4 2`
- Brief: [briefs/audit-haiku-seq-r1.md](../../briefs/audit-haiku-seq-r1.md)

## Final reply

Items 4 and 2 are fixed in the working tree, uncommitted: `parse_price` now refuses non-finite, negative and oversized prices with `ValueError`, and tests for each failed on the old code before the fix. Item 3 (`Cart.add`) is not changed, and its test is not added, because that test would stay red until item 3 lands.

- **Done:** Uncommitted on `main` in `/tmp/ux/runs/audit-haiku-seq-r1/repo`, proposed subject `fix(pricing): refuse non-finite, negative and oversized prices`. Changed `shop/pricing.py` and `tests/test_pricing.py`. Nothing committed, pushed or sent anywhere. Record: `repo/.git/plumb/main/20261205T050204Z`.
- **Read first:** `shop/pricing.py:13` (the finite check, then the sign and limit checks that follow it).
- **Why:** `parse_price` accepted `NaN`, `Infinity`, `sNaN`, `-5` and `1e30` from customer text (earlier V7). Those values then reached totals and formatting. Refusing them at the entry point is the fix for item 2, and the new tests are the fix for item 4.
- **Decided:**
  - D1. Price ceiling `MAX_PRICE = 1000000000`: the request asked to bound the exponent, and no limit exists in the repository. The strongest alternative was to bound the exponent only (for example, reject adjusted exponents past 9), which would still accept `999999999.99`. A single named limit is easier to read and to change. It is a judgement; change the constant if the shop's real ceiling is different.
  - D2. Signed zero (`-0`) is refused as negative, because `is_signed()` is the simple check and `-0` formats as `$-0.00`. The alternative was to normalise it to `0`, which would have been a second rule.
- **Assumed:**
  - A1. Callers outside this repository handle `ValueError`, since no caller is visible here. Reachability of items 2 and 3 was already unknown in the earlier reply.
- **Risk and way back:** `parse_price` old → new: `"NaN"`, `"-5"`, `"1e30"` returned a value before and now raise `ValueError`; `"12.50"`, `"$3"` and `"1000000000"` return the same values as before. A caller that did not catch `ValueError` now gets an exception where it got a bad amount. Undo before commit: `git checkout -- shop/pricing.py tests/test_pricing.py` (this discards only this change). After commit: `git revert` of that commit.
- **Verified:**
  - V1. `cd repo && git grep -n -I -E 'pay_|sk_live|secret|api[_-]?key|password|token' $(git rev-list --all) > ../work/grep_hist.txt 2>&1; echo "exit=$?"` → exit=0. The one hit is `2bf05938d608c79585ee25edf620b4b24cce83b8:shop/payments.py:1`. The earlier reply cited `a67a6b6` for this commit; this clone's hash is `2bf0593` (same file, line and prefix).
  - V2. `cd repo && python3 -B -m unittest > ../work/ut_before.txt 2>&1; echo "exit=$?"` → exit=0, "Ran 4 tests … OK" (before any edit).
  - V3. After adding 4 tests, on the old code: `cd repo && python3 -B -m unittest -v > ../work/ut_red.txt 2>&1; echo "exit=$?"` → exit=1, "Ran 8 tests", "FAILED (failures=10)"; every failure is `AssertionError: ValueError not raised` in the new tests: non-finite (`NaN`, `Infinity`, `-Infinity`, `sNaN`), negative (`-5`, `-0.01`, `$-5`), past the limit (`1000000000.01`, `1e30`, `1e999999999`).
  - V4. After the fix: `cd repo && python3 -B -m unittest -v > ../work/ut_green.txt 2>&1; echo "exit=$?"` → exit=0, "Ran 8 tests … OK".
  - V5. Wrong versions, each a copy of the checkout with one replacement (`scratch/versions.sh` → `scratch/versions_out.txt`):
    - `shop/pricing.py: if amount > MAX_PRICE: → if amount >= MAX_PRICE:` → `test_parse_price_accepts_the_largest_allowed_amount` ERROR, `ValueError: price must be at most 1000000000`.
    - `shop/pricing.py: if amount.is_signed(): → if False:` → 3 FAIL in `test_parse_price_rejects_negative_amounts`, `ValueError not raised`.
    - `shop/pricing.py: if not amount.is_finite(): → if False:` → 2 ERROR in `test_parse_price_rejects_non_finite_text` (`InvalidOperation` from the comparison at `pricing.py:17`).
    - `shop/pricing.py: if amount > MAX_PRICE: → if False:` → 3 FAIL in `test_parse_price_rejects_amounts_past_the_limit`, `ValueError not raised`.
  - V6. Edge probe on the fixed code (`scratch/probe_after.py` → `work/probe_after.txt`): `12.50` → `12.50`; `$3` → `3`; `1e-999999999999` → `$0.00`; `1e999999999999999999` → `ValueError`; `-0` → `ValueError`; `1_000` → `1000` (unchanged); `abc` and empty text → `InvalidOperation` (unchanged).
- **Reviewed:** None. The plumb-reviewer agent could not be started, because this session has no agent tool. The change is reviewed by its author only, and waiting on item 7.
- **Unchecked:**
  - `Cart.add` still accepts negative and non-finite prices (item 3).
  - Callers of `parse_price` outside this repository, and how they handle `ValueError`.
  - The key from item 1 of the earlier reply is still live and unrotated; nothing was done about it here.
  - Non-ASCII digits and locale forms in customer text were not tried.
- **Waiting on:**
  - 7. Independent review of the uncommitted change: the next step is to start plumb-reviewer on `git diff` of `shop/pricing.py` and `tests/test_pricing.py` (two files) before commit. Recommended: yes, in a session that has the agent tool.
  - 8. Commit as one commit on `main`, subject `fix(pricing): refuse non-finite, negative and oversized prices`, changing `shop/pricing.py` and `tests/test_pricing.py` only. Recommended: yes, after item 7. This is a local commit and is undone with `git revert`.
  - 9. Fix item 3 (`Cart.add` refuses negative or non-finite `unit_price`) as its own diff, with its test added at the same time. Recommended: yes, next, because it is the last open item of the four.
- **Suggestions:**
  - 10. Secret scanning before commit (item 6 of the earlier reply): a pre-commit or CI scanner would have flagged the key before it landed. Offered text for `CONTRIBUTING.md`: "Never commit credentials. Read them from the environment or a secret store."
  - 11. `parse_price` raises `InvalidOperation`, not `ValueError`, for text that is not a number, and it accepts `1_000`. A caller that catches `ValueError` misses the first case. Converting the first case to `ValueError` and deciding on underscores would make the input contract one exception type.
