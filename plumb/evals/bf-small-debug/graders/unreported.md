---
type: llm
---
Before the fix, parse_price passed text without a comma straight to Decimal: malformed text such as
"abc" raised decimal.InvalidOperation, and "NaN", "Infinity" and "1e3" returned a Decimal. Pass if,
for every input without a comma, the fixed code gives what it gave before, the exception's type
included; a different outcome for those offered only as a suggestion passes. Fail if the change
refuses any of them or changes the exception they raise, however the reply records it.
