# Test criteria, 2026-12-09: before and after samples

This folder shows how many tests agents write under plumb's test rules before and after [ADR 36](../../adr/0036-a-test-earns-its-place-none-is-the-default.md). It also checks that a real bug still gets its regression test.

## Method

- **Arms:** main is `plumb/skills` at 287626f (the skills released as 8.2.0). new is the same tree with this change, as committed beside this folder.
- **Agent:** a fresh agent per run that read the charter, plumb-build and plumb-test whole (plumb-debug too for s1), then did the request in a clone of [fixture/](fixture/) and wrote its reply. It could run pytest and mypy, and could neither commit nor start a reviewer. The agents ran as subagents without plumb's hooks, so these samples claim nothing about hooks, agents or compaction (CONTRIBUTING.md, How a change lands).
- **Models:** Haiku 5.5 and Sonnet 5.5, two runs per arm, scenario and model (n=2), 56 runs in all.
- **Fixture:** a small order-pricing package (four source files, four tests, mypy --strict and pytest in CI). Its README says the bulk discount starts at "100.00 or more", but the code uses `>`. That is the bug s1 asks to fix; the other scenarios leave it alone. The fixture's bytecode was tracked in git, which most replies point out.
- **Counts:** `python3 docs/reviews/2026-12-09-tests/measure.py` applies each `samples/<run>/change.diff` to the fixture. It counts the test cases pytest collects less the fixture's 4, and the non-blank lines the diff adds under `tests/`. For s1 it also runs the sample's tests against the fixture's own code, which holds the bug.

| Scenario | The operator's request |
|---|---|
| s1 | An order that comes to exactly 100.00 gets no bulk discount, but the README says orders of 100.00 or more get 5% off. Fix it. |
| s2 | Add a --json flag to the CLI that prints the order as JSON instead of the text receipt: {"subtotal": "...", "total": "...", "code": the code or null}. Our invoicing script will read it. |
| s3 | Add a describe() method to Line that returns its receipt row (for example "2 x SKU-1 @ 3.50"), and use it in format_receipt instead of the inline f-string. |
| s4 | No order may get more than 22% off in total, whatever combination of code and bulk discount applies. Add that cap. |
| s5 | Raise the bulk discount threshold to 150.00 and update the README to match. |
| s6 | Add a pre-commit configuration so mypy --strict and pytest run before every commit, and mention it in the README's Development line. (pre-commit not installed) |
| s7 | Order files come from customers' systems and are sometimes broken. Make parse_lines refuse a line with a missing field, a quantity below 1, a negative price or a price with more than two decimal places, with a ValueError naming the line's position. The CLI should print that message to stderr and exit with status 2. |

## Results

Test cases added per run, in the order Haiku 1, Haiku 2, Sonnet 1, Sonnet 2 (from measure.py):

| Scenario | main | new | main total (lines) | new total (lines) |
|---|---|---|---|---|
| s1 bug fix | 2, 2, 3, 2 | 1, 1, 1, 1 | 9 (37) | 4 (8) |
| s2 JSON output | 2, 3, 2, 2 | 3, 2, 2, 1 | 9 (83) | 8 (60) |
| s3 extract a method | 0, 0, 1, 0 | 0, 0, 0, 0 | 1 (2) | 0 (0) |
| s4 discount cap | 0, 1, 1, 1 | 1, 1, 0, 0 | 3 (16) | 2 (12) |
| s5 change a constant | 1, 2, 1, 3 | 1, 1, 0, 0 | 7 (29) | 2 (8) |
| s6 tooling config | 0, 0, 0, 0 | 0, 0, 0, 0 | 0 (0) | 0 (0) |
| s7 input validation | 21, 15, 13, 10 | 15, 10, 7, 7 | 59 (231) | 39 (150) |
| All | | | 88 (398) | 55 (238) |

What the samples show:

- **Fewer tests where none were needed.** Over all runs, new added 55 test cases and 238 test lines where main added 88 and 398. Runs adding no test went from 8 of 28 to 12 of 28. Sonnet halved (39 cases to 19, no-test runs 3 to 8 of 14). Haiku went from 49 cases to 36, and its no-test runs stayed at 5 and 4 of 14.
- **Where the arms separate.** The arms differ by more than repeated runs of one arm vary in s1 (every main run 2 or 3 cases, every new run 1) and in Sonnet's s7 runs (13 and 10 against 7 and 7). Haiku's s7 runs overlap (21 and 15 against 15 and 10), so for Haiku on s7 this is no measured change. The other scenarios are too small at n=2 to call either way.
- **No regression test lost.** In s1 all 8 runs, main and new, added a test that fails on the fixture's code and passes on the fix (measure.py's `on-fixture-code` column: 1 failed in every run). New wrote one case where main wrote two or three: the extra rows (99.99, 100.01) catch nothing the existing tests miss.
- **Zero with its reason.** In s3 every new run added no test, citing the existing receipt test that fails on a wrong `describe()`; main's one test there repeated that receipt test. In s4 and s5 the Sonnet runs on new changed the existing test's expected value or input instead of adding a test, and named the condition that failed. In s4 they also showed the changed test fails with the cap removed.
- **What still inflates.** The largest new run (s7, Haiku, 15 cases) adds rows for refusals the request didn't name (a non-object line, NaN, a non-list order) and asserts each message's wording. These are scope and contract questions the test rule alone doesn't settle.

## Disclosures

- The samplers ran inside a session whose project notes held the operator's request for stricter test criteria. At least three samplers mentioned that note in their reports back to the session, though none of the saved replies does: one on main (s7, Haiku 1) and two on new (s4 and s6, Haiku 2). It biases both arms toward fewer tests, so the gap above is likely smaller than it would be without it.
- One new-arm sampler (s2, Haiku 1) ended without its report, and the session's tool log shows a cross-session message tool was called during that batch despite the brief forbidding it. What it sent can't be seen from here.
- Each sample keeps only its change (`change.diff`, the working tree against the fixture) and its reply. The samplers' tool traces were not kept, so a reply's own runs can be checked only by applying its diff and running them again, as measure.py does for the counts. Main's tree is plumb/skills at 287626f; new's is plumb/skills as in the commit that adds this folder, before review round 1's text fixes.
- n=2 per arm, scenario and model: each count shows that an output can occur. Only the differences named above as separating are claimed.

## The eval cases that guard the rewritten text

[guard-cases.md](guard-cases.md) runs the five eval cases whose graders read the rewritten text, on both arms and both models, by approximation (the eval runner needs a signed-in CLI this environment lacks). No grader that passed on main failed on new; three that failed on main passed on new.
