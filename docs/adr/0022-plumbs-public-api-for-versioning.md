---
status: accepted
date: 2026-12-03
decision-makers: commvnist
---

# 22. Plumb's public API, for versioning, is the names a user's text can cite

## Context and problem statement

Semantic Versioning 2.0.0 §1 requires a project to declare its public API, and §8 bumps the major version for any incompatible change to it. ADR 5 releases plumb from Conventional Commits and lets the merger correct the bump, but plumb never declared what its public API is, so each merger judged "what callers can observe" from memory. The 1.0.0 changelog called renumbered steps breaking because users' instruction files cite them ("define done as plumb-build step 2 says"); a later branch renumbering steps of plumb-build and plumb-plan would otherwise release as a minor version, and those files would silently point at different steps.

## Decision drivers

- A user's instruction file or standing request keeps doing what it did unless a major version says otherwise (SemVer §8).
- The merger's bump is checkable against a written rule, not recall (the north star: a claim rests on what a skeptic can check).
- Freedom to improve plumb's text without a major release for every edit.

## Considered options

1. Names and claims only: skill and agent names and the work each one's description claims.
2. Option 1 plus the report's labels and their order, the formats each skill sets, and hook outputs.
3. The set of names a user's text can cite or a tool can match: option 2 plus step numbers and titles and each format's headings and head lines; a change to the judgement a step asks for, under unchanged names, is not part of it, and neither is an example trigger phrase within a description's unchanged claim, since the host's model routes on meaning, so no user's text or tool can observe one phrase's removal.

## Pros and cons of the options

### 1. Names and claims only

- Good, because most text changes release as minor or patch.
- Bad, because a renamed label, a changed format or a renumbered step changes what users' files and parsers rely on with no major bump.

### 2. Plus labels, formats and hook outputs

- Good, because tools and readers that parse plumb's output are protected.
- Bad, because instruction files that cite steps by number break silently.

### 3. The names a user's text can cite

- Good, because everything a user's file can point at is covered, matching the 1.0.0 precedent, and the test is a list a merger can check, not "acts differently", which almost every improvement does.
- Bad, because reordering steps costs a major version, which pushes changes to keep step numbers stable or to batch renumbering.

## Decision outcome

Option 3. Option 2 leaves the commonest user dependency, a step cited by number in an instruction file, unprotected, and the 1.0.0 changelog already treated it as breaking.

### Consequences

- Good: the bump for any change is checked against CONTRIBUTING's list; the release that carries this record (with plumb-build's and plumb-plan's renumbered steps and per-line numbering) is 2.0.0.
- Bad: renumbering a step is a major release; citing steps by their bold names in plumb's own text reduces how often that bites.
- Reversing this later narrows the declared API, which is itself a major release.
- A change to what a step asks for under its unchanged name and number is a feature or fix, even where it makes a request act differently; the changelog says what changed.

### Confirmation

CONTRIBUTING's release paragraph lists the public API and links this record; CI fails a `!` or `release:major` that the changelog's Breaking entries don't match, and the merger checks the reverse against the list: each removed, renamed, renumbered or redefined name has a Breaking entry mapping old to new.

## More Information

Reopened if users' instruction files are found not to cite plumb's steps by number, or if plumb's text stops citing steps by number, either of which would make option 2 enough.
