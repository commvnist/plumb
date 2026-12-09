# Plumb: test, seams, interfaces, argued claims and test-first work

Part of plumb-test, read whole before adding a seam, testing an accessible interface, arguing an unrun claim, or working test-first.

## Seams, interfaces and argued claims

1. **Code not testable as it stands:** make a seam without editing it (a substituted module, a fake at the process boundary). Failing that, make only moves that keep every caller's behaviour, each under Decided.
2. **An interface reached by keyboard or assistive technology:** where the project's tests can drive it, run the automated accessibility check and walk the keyboard path. List the screen-reader pass under Unchecked.
3. **A claim about inputs no run covers** ("everything else as before" is one): argue it. Split the inputs by each condition on their path, cite each class's path at its file:line, and run each class at its edges.
4. **Test-first work:** list the behaviours step 1 keeps a test for. Take each in turn: a test seen failing for the expected reason, the least code that passes it, a refactor with every check green. Verified shows each red run.
