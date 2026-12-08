# Misses from the field

Each file here records one failure of plumb's process in real use: work that reached a reviewer, a merge or a
user while wrong, and the step that let it through. A record lands before or with the fix, so a fix answers a
traced cause rather than a guess (ADR 32).

A record holds, in this order:

1. **What happened**, in neutral words, with no names of people, projects or repositories outside plumb.
2. **The steps it passed:** each plumb step the work went through, what that step asked, and why it didn't catch
   the miss.
3. **Its class:** one or more of these.
   - A text gap: no rule asked for the check.
   - A compliance gap: a rule asked for it and the session didn't do it.
   - A missing trace: the session may have done it, but its report gives no way to tell.
   - A review gap: the reviewer had what it needed and passed it.
   - An eval gap: no case reproduces it.
4. **The fixture that reproduces it on main:** its case name and the measure that fails. Until such a fixture
   exists, the record says so, and the fix's changelog entry calls the fix unmeasured.
5. **The fix:** the change and its pull request, and the measure on main against the fix.

| Date | Miss | Class | Reproduced |
|---|---|---|---|
| 2026-12-07 | [Shared logic copied on an unread fact](2026-12-07-shared-logic.md) | compliance gap, missing trace, review gap, eval gap | not on any fixture so far |
