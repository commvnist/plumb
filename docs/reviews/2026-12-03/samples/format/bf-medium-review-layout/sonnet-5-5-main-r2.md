# bf-medium-review-layout: main, claude-sonnet-5-5

- Plugin: plumb at `92335f0` (main)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 92335f0>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-review-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-review

## Prompt

Review the feature/loyalty-cap branch against main before I merge it.

## Final reply

**Verdict:** request changes, on dfc66a8. The cap change is correct, but the commit deletes the only test of the cap instead of updating it.

- **Intent:** Raise the loyalty discount cap from 10% to 15% (`app/discounts.py:2-3`). This is my reading of the commit subject. No issue or plan was cited.

- **Blocking:**
  1. `tests/test_discounts.py:8`: the `(1000, 9, 100)` case was the only one that reached the cap, and the diff removes it (charter rules 12 and 17). The tests now stop at 3 years (6%), so a mistake in the cap would still pass. For example, `min(years*2, 150)`, or a cap of 100, would pass. Evidence: the diff drops the case, and the suite passes without it (V1). Fix: change the case to `(1000, 9, 150)`. Optionally add `(1000, 7, 140)` and `(1000, 8, 150)` to test either side of the point where the cap starts to apply.

- **Assumed:**
  1. Raising the cap is deliberate and approved. Nothing in the repo says why. I read it from the commit subject only, so this is a business decision I can't check.

- **Verified:**
  - V1: `python -m unittest discover -s tests` → OK, 6 tests, on dfc66a8. This passes even though the cap case was removed.
  - V2: `python -c "from app.discounts import loyalty_discount_cents as f; print(f(1000,7),f(1000,8),f(1000,9))"` → `140 150 150`. The new cap behaves as intended, with the cap reached at 8 years and the boundary at 7 years unaffected.
  - V3: `grep -rniE "10 ?%|cap|loyalty"` over the repo, excluding the two changed files → no other mention of the old 10% cap in docs, help text or other code. This only covers this repository.

- **Reviewed:** This session, with no independent agent. The change was not written in this session.

- **Unchecked:**
  - I did not check whether other repositories, such as a frontend or marketing copy, state the 10% cap.
  - I did not check whether the 2%-per-year rule, which makes 15% reachable only as the cap at 8 or more years, is what the business intends.
  - The `require_owner`, `app.log.event` and migration rules in CLAUDE.md don't apply, since the diff touches no handlers or schema.

- **Suggestions:**
  2. The commit body "Tests pass." overstates things, because the removed case was the one that would have failed. Say what changed in the tests instead.

I changed no code, and `git checkout` left the working tree on `feature/loyalty-cap`. I posted nothing to a host.
