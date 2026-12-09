# Plumb: test, data and existing tests

Part of plumb-test, read whole before testing output other code reads, building a case from live data, or changing what the suite expects.

## Data and existing tests

1. **Data another component reads** (a response, a message, a stored record): test the bytes or schema it reads, against consumers' recorded expectations where the project keeps them, verified by the provider's own pipeline. For a transform or report, run old and new code on the same realistic input and trace each difference. A value computed in two places gets one home (charter rule 8); only where it can't have one, a test that they agree.
2. **Test data:** make it for the test. A case from live data keeps only the shape that triggers the failure, every personal or secret value replaced (charter rule 17), and still fails with them replaced.
3. **Tests ahead of a change** (characterization): pin what callers rely on or the docs state that the change can reach, expected values read from the code as it is. A pinned value the docs call wrong says so in the test's name or a comment citing its issue. After the change, keep only the tests step 1 would keep, and remove the rest in the same diff.
4. **An expected value already in the suite:** change it only where the request means that behaviour to change, each old and new value under Decided. Regenerate a snapshot only with the project's tool, never to turn a run green. A test that pins what no reader depends on is the defect: rewrite it first, in its own diff.
