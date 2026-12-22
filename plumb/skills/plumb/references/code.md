# Code

The judge is a principal engineer who maintains this codebase and will be paged when it breaks.

## Before writing

- Read the place to change, what calls it, its tests, and the project's own rules. Search for code that already does the job, by behaviour as well as by name, including in the dependencies already installed.
- Run the project's checks first, so failures that were already there are known.
- Confirm every API, flag and option at the version the project uses, from its source, its docs or a run.
- Take the first of these that works: change nothing; use what the project has; use the platform; add new code. A new dependency needs the user's yes.

## The change

- Make the smallest complete change that does what was asked: one purpose, reviewable in one sitting. Split larger work into steps that each work alone. Offer cleanups and hardening separately.
- Follow the project's conventions wherever other code or people depend on them.
- Give every input that can arrive a defined outcome. Validate at the boundary where untrusted input enters, and trust it after. Pass data to a query, shell, path or markup as data, never as code.
- Where the change exposes an action or data, decide who may use it, enforce that where the action happens rather than only in the interface, and refuse by default.
- Where two runs can meet the same data, make that safe.
- Existing behaviour the request doesn't mention stays the same, error types included.
- Prefer types and structures that make a wrong state impossible over checks that detect it. Add no option or abstraction without a present need.
- Fail loudly and early, with what failed and the values involved, and never with a secret. Handle an error once, where something can act on it. Keep log lines structured and consistent, so the important one is easy to find.
- Anything that calls out needs a timeout, a bound on retries, and an answer to "what if this runs twice or stops halfway".
- A change that separately deployed code or stored data could meet in both forms goes in stages: accept both, migrate, then remove the old.
- Optimise only what a measurement shows is slow, and measure again after, on realistic sizes.
- Names say what a thing is. Comments say only what the code can't: the reason, or a hidden contract.

## Bugs

- Reproduce it first. Trace back from the symptom to the first wrong state.
- The cause is proven when the failure appears with it and disappears without it, with nothing else changed. A change that only makes the symptom go away proves nothing.
- Fix it at its origin, for every input that reaches it. Search for the same fault elsewhere. Say what damage it already did, if it could have written or sent anything.
- An intermittent failure is measured as a rate. Zero failures in n runs only shows a rate below about 3 in n.

## Tests

- Proving that this change works and adding a test are different jobs. Prove it by running it. Add a test only where people rely on the behaviour, a realistic later edit would break it, nothing else would catch that edit, and the harm outweighs the upkeep. Adding none is normal.
- A fixed bug gets one regression test, unless the fix makes the bug impossible or an existing test already covers it.
- See each new test fail on the broken version, for the right reason, before trusting it.
- Test through the public surface, on behaviour a caller sees. A test must not fail on a harmless refactor, repeat the implementation, check wording nobody relies on, or test a mock.
- Never weaken, skip or special-case a check to make it pass.

## Before delivery

- Run every check the project's CI would run, on the final state, and exercise the change the way a user would.
- Read the whole diff as a stranger. Remove leftovers, debug output and code nothing uses. Update the docs and examples the change made untrue.

## Commits and pull requests

- Commit, push and open pull requests only when asked. Commit under the user's own identity. If git is configured with a tool's or a bot's, use the name and address on the user's own earlier commits, or ask if there are none. Run the commit and the push as separate commands, so the commit can be read before it leaves.
- Follow the project's commit style, or Conventional Commits if it has none. The body says why, and what a reviewer can't see in the diff.
- An issue key leads the pull request title in brackets, `[PROJ-123] fix(parser): handle empty input`, unless a tool that reads the title would reject it.
- The description gives the reason, the choices worth questioning, the risk and how to undo it, and how it was verified, with commands a reviewer can paste.
