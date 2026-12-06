# Plumb: build, dependencies

Part of plumb-build, read whole before adding, moving or removing a dependency (vendored code included), judging an advisory against one, or changing a file a tool generates.

## Dependencies

**When one is the right rung.** Take a maintained dependency (charter rule 4) where the code it replaces is costly to get right and keep right. Code that implements a standard (a format, a protocol, cryptography) always is.

**Adding one.** Ask for the yes with the evidence that would sink it, gathered before anything is installed:
- It is the package meant, not a similar name, and built from the source it claims: verify its provenance or signature where the registry publishes them.
- It resolves from the registry meant. A private package's name is scoped to the organisation, and its scope pinned to the private registry, so a public package of the same name can't replace it.
- Its upkeep and known vulnerabilities at the version pinned.
- What it brings with it: the lockfile's diff, with every package it pulls in and every install-time script. Produce it with install and build scripts off (a lock-only resolve) where the package manager allows; else treat it as unvetted code, as the charter says.
- Its licence, read from the package's own licence files at the version pinned, by its SPDX identifier, never from registry metadata alone. State its obligations for how the project uses the package (linked, modified, distributed, offered over a network), each cited to the licence's section. Whether the project can take it is for its licence policy, else its owner under Waiting on, never this work's verdict.

**Code copied in.** A vendored file or an adapted snippet is a dependency in all but name. Record its source, licence and each local change where the project records them, so the next update reapplies them.

**Removing one.** Remove a dependency the change leaves unused from the manifest in the same diff.

**Pinning.** Pin whatever the project's builds, pipelines, deployments and contributor tooling fetch (a commit hook, a dev container, a tool server, a plugin) to an immutable reference: a lockfile with hashes, an image digest, a full commit hash. Never a floating tag. A library declares for its users the widest version range it is tested against.

**Moving one.**
- Move a dependency in a change of its own, by the project's update tool where it has one. Let the package manager write the lockfile.
- Resolve every move lock-only with install and build scripts off, as adding one does, and read the lockfile's diff before anything installs; where the package manager can't, treat the new versions as unvetted code.
- Take a version only once it has been public as long as the project's update policy sets, else a week, so a hijacked release is caught upstream first. A fix for a vulnerability the project's use reaches may go sooner, its age named under Decided.
- Carry the evidence for the move: the upstream changes between the two versions that the project's use reaches, and what the lockfile's diff adds (new packages, install-time scripts, a licence change).
- Across versions that break callers, first clear the deprecations the current version reports. Then cross one step the upstream supports at a time, by its own upgrade tooling where it has some, with the checks green after each. Plan a move too big for one diff with plumb-plan.

**Advisories.** Judge an advisory by whether the project's use reaches the vulnerable code at the versions it ships, shown by a trace or a run, never a guess.
- Reached: move the dependency, in every release line the project supports (plumb-ship's backports).
- Not reached: record it as not affected for the commit traced, with the trace and what the trace can't see, where the project records such statements. A scanner suppression names that record and expires.
- Either way, where a fixed version needs no breaking change, move to it.

## Generated files

- Change a file a tool generates (a lockfile, a client or stubs, a schema snapshot) only by running that tool, at the version the project pins, in the diff that changes its source.
- A test's snapshot or golden file is an expected value, set by plumb-test.
- Where the tool can't run here, say so under Unchecked; never edit the output by hand.
