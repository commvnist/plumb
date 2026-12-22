# Code

The bar is the principal engineer who maintains this codebase and gets paged when it breaks.

## It does the job

- Read the place to change, its callers, its tests and the project's rules before writing. Run the project's checks first, so you know what was already failing.
- Search for code that already does this, by behaviour as well as by name, including in installed dependencies. Take the first that works: change nothing, use what the project has, use the platform, write new code. A new dependency needs the user's yes.
- Make the smallest complete change: one purpose, reviewable in one sitting. Split larger work into steps that each work alone. Leave out options and abstractions nothing needs yet.
- Behaviour the request doesn't mention stays the same, error types included.

## It's right

- Confirm each API, flag and option at the version the project uses, from its source, its docs or a run.
- Give every input that can arrive a defined outcome. Validate untrusted input where it enters and trust it after. Pass data to a query, shell, path or markup as data, never as code.
- Prefer types and structures that make a wrong state impossible over checks that detect it.
- Follow the project's conventions wherever other code or people depend on them.
- Run every check the project's CI would run, on the final state, and use the change the way a user would. Never weaken, skip or special-case a check to make it pass.

## It holds

- Fail loudly and early, with what failed and the values involved, never with a secret. Handle an error once, where something can act on it. Keep log lines structured and consistent, so the one that matters stands out.
- Give anything that calls out a timeout, a bound on retries, and an answer to "what if this runs twice, or stops halfway?"
- Where two runs can meet the same data, make that safe. Where the change exposes an action or data, decide who may use it, enforce that where the action happens, and refuse by default.
- Where deployed code or stored data could meet a change in both its old and new form, release it in stages: accept both, migrate, remove the old.
- Optimise only what a measurement shows is slow, and measure again at a realistic size.

## It's theirs

- Names say what a thing is. Comments give only what the code can't: a reason, or a hidden contract.
- Read the whole diff as a stranger. Remove leftovers, and update the docs and examples the change made untrue.

## Bugs

- Reproduce it, then trace back from the symptom to the first wrong state.
- The cause is proven when the failure comes with it and goes without it, nothing else changed. A change that only makes the symptom disappear proves nothing.
- Fix it at its origin, for every input that reaches it, and look for the same fault elsewhere. If it could have written or sent anything wrong, say what.
- Measure an intermittent failure as a rate. No failures in n runs only shows a rate below about 3 in n.

## Tests

- Showing that a change works and adding a test are different jobs. Show it by running it. Add a test only where people rely on the behaviour, a realistic edit would break it, nothing else would catch that edit, and the harm outweighs the upkeep. Adding none is normal.
- A fixed bug gets one regression test, unless the fix makes the bug impossible or a test already covers it.
- See each new test fail on the broken version, for the right reason.
- Test behaviour a caller sees. A good test survives a harmless refactor, and doesn't restate the code, check wording nobody relies on, or test a mock.

## Commits and pull requests

- Commit, push and open pull requests only when asked. Commit under the user's identity. If git is set to a tool's or a bot's, use the name and address on the user's own earlier commits, or ask. Commit and push in separate commands, so the commit can be read before it leaves.
- Use the project's commit style, else Conventional Commits. The body gives the reason and what the diff can't show.
- An issue key leads the pull request title in brackets, `[PROJ-123] fix(parser): handle empty input`, unless a tool that reads the title would reject it.
- The description gives the reason, the choices worth questioning, the risk and how to undo it, and the verification, with commands a reviewer can paste.
