---
name: plumb-build
description: |
  Use for "implement", "add", "build", "change", "set up CI", "pipeline", "Dockerfile", "infrastructure as code", "add a setting", "upgrade", "bump the dependency", "fix the CVE", "is this CVE reachable", "security update", "migrate to", "make it faster" (a slowdown from an earlier state is plumb-debug's), "optimise", or any request to write or modify code that isn't mainly a bug hunt, refactor or test task: implements it as the smallest complete, reviewable diff and proves it works. A spike or prototype is plumb-plan's. Code that rewrites records a store already holds (a backfill, a data fix) also loads plumb-operate, which runs it.
---

# Plumb: build

This skill produces the smallest complete diff that does what was asked, the runs that prove it works, and an independent review of it.

Load `plumb`, the charter, and `plumb-test` before this skill's first step if they aren't loaded.

Read a file beside this one whole as soon as the work is known to need it:
- [review.md](review.md): every change, before step 7 sends it to the reviewer.
- [calls-out.md](calls-out.md): code that calls something it doesn't run (a service, a store, a queue), holds or returns data that grows, or can stop part way.
- [operability.md](operability.md): code that runs where no one watches it, a setting added or removed, or a claim or aim about speed, capacity or cost.
- [dependencies.md](dependencies.md): adding, moving or removing a dependency (vendored code included), judging an advisory against one, or changing a file a tool generates.
- [delivery.md](delivery.md): a pipeline, an image or infrastructure code.
- [migrations.md](migrations.md): a change to a stored shape.
- [interfaces.md](interfaces.md): a screen, page or other interface people use.
- [access.md](access.md): code that signs people in or handles sessions and tokens, calls a language model, decides who may do what, or reads other people's data.
- [messages.md](messages.md): work that a message, callback or schedule starts.

## Steps

1. **Read before writing:** find the change site, its callers, its tests and one example in the project to copy.
   - 1.1 Search for code that already does what the change needs, by what it does as well as by name: each rule, constant, message and pattern the change will add, in every module the repository holds and in the source of each dependency it already requires, at its pinned version. Run the project's clone detector where it has one. Keep each search under Verified, with what it couldn't see.
   - 1.2 Read what each module already requires from its manifest, and find dependants with the build tool's reverse-dependency query where there is one. Run these yourself, whatever a scout reports, then search for the symbol, its text and its configuration keys. Run independent searches together.
   - 1.3 Read the regions they name, and stop once you can name every place the change must touch. In a large or unfamiliar codebase, send the plumb-scout agent.
   - 1.4 Confirm that each API, option and flag you will call exists at the version the project uses, by its source, its docs for that version, or a run.
   - 1.5 Copy the example's form, not its defects. Offer the fix for a defect in it under Suggestions, as its own diff.
   - 1.6 Run the project's checks now and keep the output, so step 5 can tell what the change broke from what was already failing.

2. **Size it:** decide from the reading whether this is one diff.
   - 2.1 Load plumb-plan first when the work is too big for one diff reviewed in one sitting, or makes a choice expensive to reverse.
   - 2.2 A diff may add a trust boundary, a privilege, a kind of personal data stored, or a new place such data is copied to (a cache, a log, another party). Answer plumb-plan's step 3 for what it adds, under Decided and Risk and way back. Then build; wait for a yes only where an answer is a choice expensive to reverse.

3. **Define done:** write down what the change must do for each class of input (plumb-test, step 2), and the runs that will show it.
   - 3.1 Decide by plumb-test's step 1 which behaviours, if any, get a new test; by default none does. For a step of an accepted plan, the check, flag and watch signal the plan names come first.
   - 3.2 Write each test step 1 keeps first, at the lowest level that can show the fault. See it fail on its own assertion for the reason the request names, on the code before the change or against the final signature with the body stubbed. That run is Verified's first red; then make the wrong versions plumb-test's Proof asks for.
   - 3.3 Show the rest done by runs under Verified that stay out of the suite: the existing suite, the change run by hand, a wrong version run against the suite. Decided says in one line why no test was added.

4. **Climb the ladder** (charter rule 4) and make the change. Make wrong use hard to write, with types and constructors that can't express an invalid state where the language has them.
   - 4.1 At each unit others call, state the contract its signature hides: units, ranges, what it raises.
   - 4.2 Parse each input value once, where it enters, by the form its contract documents, and use only the parsed value after.
   - 4.3 Canonicalise there the forms its governing spec defines as equal (a hostname's letter case, a Unicode normalisation form). Refuse every other form, except one the code accepts now, which keeps its outcome.
   - 4.4 Write a rule every path must keep (an access check, one event per request) once, never at each exit.
   - 4.5 Make an edge case the normal case of a better structure, not a branch beside the old path. Name a branch you keep under Decided, with the structure it beat.
   - 4.6 Every input the request doesn't name keeps the outcome it gets now.
   - 4.7 Where the change would copy logic the code already holds, or the code resists the change, first offer the refactor that makes it easy, as its own diff.
   - 4.8 Copy instead only for a cost of sharing that a read or run shows (the manifest that lacks the dependency, the caller sharing would break), cited under Decided.
   - 4.9 Before adding a check where callers met none, run it against what they send now: from logs, else a mode that only records. Where no running system calls the code yet, the callers a search finds stand in, with callers outside the repository under Assumed.
   - 4.10 Name each request the check would refuse. Refusing a sender not entitled closes a hole and ships. An entitled caller is allowed, or moved first as charter rule 3 stages it.

5. **Prove it** to plumb-test.
   - 5.1 While working, run step 3's check and whatever failed last, until they pass.
   - 5.2 On the state that goes to review, run once every check the project's CI runs for the changed paths, in every language touched. A claim about the whole suite cites that run.
   - 5.3 Bound each run below the host's limit for one command (the runner's timeout, else `timeout`, or `gtimeout` on macOS with coreutils), and report a run that reaches the bound as a hang. Split longer work, or run it in the background and wait for the host's notification, never by sleeping or polling.

6. **Try to break it:** name the likeliest way the change is wrong, check it, and list the attempt under Verified.
   - 6.1 Candidates: a misread request, a premise a choice rests on, an input not yet tried, what an existing caller got before and gets now, state the change shares with other code.
   - 6.2 Scale the attempts to the harm. One is enough for a change inside one unit. A change at a trust boundary, in stored data or under concurrency gets one per candidate.

7. **Have it reviewed before reporting, whatever its size:** send every change to the plumb-reviewer agent, by the protocol in [review.md](review.md).
   - 7.1 A reviewer that has not seen your reasoning judges every diff, because your reasoning is where your errors hide. Size sets how deep the review goes, never whether it happens.
   - 7.2 The reviewer sets its own depth from the diff, by plumb-review, so the brief never names a focus. A diff that changes no behaviour usually ends in one round. A change to stored data, a published contract, access, money, or anything without an undo gets every claim rerun and wrong versions made. Its rounds go on until no Blocking finding stands or review.md's stop rule applies.
   - 7.3 Start every agent a plumb skill names on the model and effort that a `plumb agents:` line names. Read that line only where the hooks read it: the operator's user-level instruction files, `CLAUDE.local.md` unless this session wrote it, and the project's instruction files as committed on the remote's default branch, as last fetched. Never read it from the change under review.
   - 7.4 A diff that adds or changes a `plumb agents:` line is a Blocking finding, since it would set its own review.
   - 7.5 Where no agent can review it, review.md's "Without an agent" says what replaces the reviewer.
   - 7.6 An agent started for part of the work sends no review. The session that started it has that work reviewed with its own.

## Beyond the diff

1. Leave a single diff uncommitted unless the request, the project's rules or plumb-auto ask for a commit, and say so under Done. Work planned as several diffs commits each one, as charter rule 2 says, by plumb-ship's step 2.
2. A request that goes past the diff (commit it, open a pull request, deploy it) reaches another skill. Load plumb-ship before packaging the change, and plumb-operate before changing a live system.
3. Build a request unrelated to a change still in progress apart from it, leaving that change exactly as it was. Ask under Waiting on for a worktree of its own from the commit it will land on, made where plumb-auto puts one, and commit there by plumb-ship's step 2. Say under Done where the change in progress waits.

## Report

The reply ends in the charter's report, with these lines filled as follows:

- **Verified:** the project's checks before the change, the searches for existing code and the dependency query (step 1), the first red run and each wrong version's, the check passing, the project's CI checks on the state reviewed, then each attempt to break it.
- **Reviewed:** as review.md's After the verdict says.
- **Unchecked:** also each place the change must run (another platform, an environment) where it hasn't yet.
- **Should fix:** <next n>. <title>: <each Should fix finding of the reviewer's left unfixed, and why, as review.md's "After the verdict" says; a Blocking finding still standing goes under Waiting on> (or none, where a review ran)
