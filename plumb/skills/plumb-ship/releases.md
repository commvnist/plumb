# Plumb: ship, releases

Part of plumb-ship, read whole before any release, tag, hotfix, backport or advisory.

## What a release holds

1. A release holds every change from the last release's tag to the commit it is cut from (`git log --first-parent <tag>..<commit>`).
2. Match each change to its changelog entry, or show it changes nothing users meet.
3. The bump's evidence is the public API's difference over that range: by the ecosystem's API checker where one exists, else a read of each change against what the project declares public.
4. Asked what a coming release holds, answer with that accounting: each change with the outcome it alters, old → new.

## Cutting and publishing

1. **Notes.** Release notes are the version's changelog entry, then Upgrade steps in the order they must run, then Known issues each with its workaround. Leave out a part the release doesn't have.
2. **Source.** Cut a release from a commit that the project's checks passed on, the version change included: on the shared branch, or for a release line's patch, on that line's branch. A commit the release writes waits for its own checks before a tag names it.
3. **Source, undisclosed fix.** A host's private fork may run no CI and skip branch protection on its merge. There, run the project's checks on the fork's commit locally or on a private runner, quoting each run with that commit. Tag the commit merged at disclosure only where its tree equals the one checked (`git rev-parse <checked>^{tree} <merged>^{tree}` prints one hash twice). The ask for that merge names the checks and protection it bypasses, and which of these follows where the trees differ:
   - Preferred: run the checks on the merged commit, then build, tag and publish the release from it. To keep the time between merge and release short, first check and build a trial merge onto the default branch's head; the merged tree then equals it unless the branch moved.
   - Else tag the checked fork commit itself, only where it holds the line's latest release and the merge kept it. After the merge, show both `git merge-base --is-ancestor <latest tag> <checked>` and `git merge-base --is-ancestor <checked> <merged>` exit 0; `git describe --tags --abbrev=0 --match '<the line's tag pattern>' <merged>` names the line's latest release. A squash or rebase merge leaves the checked commit out of history, and the first path applies.
4. **Tag.** Annotate the tag, and sign it where the project signs.
5. **Build once.** Build the artifacts from that commit by the project's release pipeline where one exists. Promote the same bytes through each environment.
6. **Provenance.** Attach the signature and provenance the ecosystem supports. Generate a bill of materials (SPDX or CycloneDX) from the built artifact where the project's users, rules or law ask for one.
7. **Before publishing,** list the artifact's contents from the built artifact and show it holds only what the project ships. Install or start it in a clean environment.
8. **After publishing,** fetch the published artifact back and match its digest to the one built.
9. **Never move, rebuild or replace a published version or tag.** A mistake ships as the next version. Yank or deprecate the bad one where the registry allows, and mark its changelog heading `[YANKED]` with why and the version that replaces it.

## Release lines

For a vulnerability not yet disclosed, every step below runs in the private channel, as Security releases says; the default branch takes the fix at disclosure.

1. A fix for a released version lands on the default branch first. Carry it, on a yes, to each supported line that holds the fault; a line with no branch gets one from its last release's tag.
2. Carry it with `git cherry-pick -x`, so the source is recorded. Show its regression test failing on the line's tip and passing with the pick.
3. Where the code has diverged, the carried fix is its own diff, whose body names the original commit and what differs.
4. Urgency never shortens the checks or review the project requires. The release that carries the fix is the line's next patch version.
5. Add that version's section to the default branch's changelog in the same step, moving its entries out of the unreleased section, so each change is announced once, under the first version that shipped it.

## Hotfix

A hotfix is a fix released for the version serving now, ahead of the default branch's next release. For a vulnerability not yet disclosed, every step runs in the private channel, as Security releases says; the default branch takes the fix at disclosure.
1. Reproduce the fault on the tag of the version serving now, never on the default branch's head, which holds unreleased changes.
2. Land the fix on the default branch, with its usual review and checks.
3. Cherry-pick it with `git cherry-pick -x` onto the branch of the release line that tag belongs to, as Release lines says. A line with no branch gets one made from that tag.
4. Release it as that line's next patch version, cut from the line's branch.

## Security releases

1. Once a vulnerability in what the project ships is confirmed, put to the operator any report the project's rules or the law require (to a regulator or a CSIRT), with its recipient and deadline. That report is not the public disclosure.
2. Tell an operator who asks to publish an undisclosed vulnerability that publishing discloses it, before anything else.
3. Build and check the fix, and its release for every supported line, in the private channel (the host's private fork for an advisory, where it has one), before the disclosure date agreed with the reporter.
4. Publish them together with the advisory, in the form the host or ecosystem reads: affected and fixed version ranges, identifiers, severity, and credit as the reporter wants it. Add a changelog Security entry naming the identifiers and what users must do.
5. Each message to the reporter is text to send on a yes, by the channel the report came through. It states what the project knows now (received, reproduced or not with the run, severity, the fix's state, the date proposed) and asks only what the advisory needs.
