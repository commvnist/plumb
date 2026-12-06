# Plumb: test, seams, interfaces, argued claims and test-first work

Part of plumb-test, read whole before adding a seam, testing an accessible interface, arguing an unrun claim, or working test-first.

## When the code meets these

- **Code not testable as it stands:** make a seam without editing it (a substituted module, a fake at the process boundary). Failing that, make only moves that keep every caller's behaviour, each under Decided.
- **An interface reached by keyboard or assistive technology:** where the project's tests can drive it, run the automated accessibility check and walk the keyboard path. List the screen-reader pass under Unchecked.
- **A claim about inputs no run covers** ("everything else as before" is one): argue it. Split the inputs by each condition on their path, cite each class's path at its file:line, and run each class at its edges.
- **Test-first work:** list the behaviours. Take each in turn: a test seen failing for the expected reason, the least code that passes it, a refactor with every check green. Verified shows each red run.
