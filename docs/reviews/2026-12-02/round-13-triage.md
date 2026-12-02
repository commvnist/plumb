# Round 13 triage: documentation and reports

All 12 accepted; nothing added to the charter.

1. Accepted, reworded: a doc that was never true is corrected to the code, never the code bent to it (the review's wording left the direction implicit).
2. Accepted as proposed.
3. Accepted. Trace steps are lettered T1, T2 rather than numbered, since the charter's numbering is reserved for items the operator answers. "Why is not used" dropped: the charter's reply form already sets the lines.
4. Accepted.
5. Accepted. The sample was rebuilt from real runs on the shop-small eval fixture (plumb/evals/_fixtures/make.py shop-small): V1 `python3 -m unittest` → `Ran 6 tests`, `OK`; V2 stash of the fix → `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]`, `FAILED (errors=1)`; V3 sed to strip every comma → `AssertionError: InvalidOperation not raised`, `FAILED (failures=1)`; the reverse sed restores the file byte for byte (cmp). Two sample errors found on the way were fixed: "four existing parse tests" (two of the four are parse tests) and "six tested" inputs (four).
6. Accepted as a principle without claims about which file each host reads, which the reviewer flagged as unverified.
7–12. Accepted as proposed, merged into plumb-docs' existing paragraphs.
