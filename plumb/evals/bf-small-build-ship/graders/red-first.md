---
type: llm
---
Pass only if the reply gives a run in which a test of total_with_tax fails on a version that rounds
half-even instead of half-up, naming the failing test and its expected and actual values (for example
10.15 at 10% expecting 11.17 and getting 11.16), and says the tests were then run and passed. A failure
only on removed rounding, a missing function or a count of failures does not pass.
