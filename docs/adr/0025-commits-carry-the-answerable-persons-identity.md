---
status: proposed
date: 2026-12-03
decision-makers: commvnist
---

# 25. Commits carry the identity of the person answerable for the work

## Context and problem statement

[ADR 9](0009-artifacts-in-the-operators-voice.md) decided that "commits use the configured git identity, never one the agent sets". Hosted agent environments configure that identity for the agent: on the host this repository's own 2026-12-03 cycle ran on, `git log --format='%an <%ae>' 92335f0..` lists every branch commit under `Claude <noreply@anthropic.com>`, while every earlier commit on main is commvnist's or the release bot's (round 30 of that cycle). Following ADR 9's sentence there credits an AI tool in the author field, which charter rule 19 and ADR 9's own decision forbid.

## Decision drivers

- Charter rule 19: nothing committed credits or mentions how it was produced.
- Never setting an identity the operator didn't choose (ADR 9's reason for its sentence).
- A host's configuration is not the operator's words.
- Work left to run without the operator (plumb-auto) goes on without stopping for anything a later answer can still fix: a question stops it only where a wrong guess is costly to undo (plumb-auto step 4).

## Considered options

1. Keep ADR 9's sentence: commit under whatever identity is configured.
2. Commit under the identity of the person answerable for the work: the configured one where it names a person; where it names a tool, a model or a bot, ask the operator which identity to use before the first commit and commit under none until they name one.
3. Always set the identity from the repository's history (the most frequent author).
4. Commit on the work's own branch under the configured identity, ask which identity to use under Waiting on, and let nothing reach the shared branch under a tool's identity: the merge is authored by the identity the operator names, and a merge that keeps the branch's commits as they are takes them re-authored by it first.

## Pros and cons of the options

### 1. The configured identity

- Good, because the agent never chooses an identity.
- Bad, because on hosted environments every commit credits an AI tool.

### 2. The answerable person's identity, asked where the configured one names a tool

- Good, because rule 19 holds on every host and the identity is still never chosen by the agent.
- Bad, because the first commit on such a host waits for one answer.

### 3. The history's most frequent author

- Good, because it needs no question.
- Bad, because it commits under a person's name without their word, which may not be the operator's.

### 4. The configured identity on the work's branch, the answerable person's on the shared branch

- Good, because unattended work commits, pushes its branch and is reviewed as it would anywhere, and the question waits for the one step that needs it, the merge, which needs the operator's yes anyway (charter rule 2).
- Good, because the history that lasts, the shared branch's, carries only an identity the operator named, and the agent still chooses none.
- Bad, because until the merge the work's branch and its pull request's commit list show the tool's identity.
- Bad, because a project that merges commits as they are (a merge commit or a rebase) needs the branch rewritten with the named author before merging, a rewrite of the work's own branch done with a lease on the operator's yes.

## Decision outcome

Option 4. Option 2 stops a plumb-auto task at its first commit on every host whose default identity names the tool (this repository's own 2026-12-03 cycle ran on one), leaving the operator uncommitted work and a question, for a credit that option 4 keeps off the shared branch just the same; option 2's one advantage, no tool identity on the work's branch, does not outweigh losing the commits that make unattended work reviewable and resumable. plumb-ship states the rule; `hooks/check-commit.sh` notes a new commit whose author names a tool, a model or a bot, so the question is asked before the merge. This supersedes ADR 9's sentence "Commits use the configured git identity, never one the agent sets"; the rest of ADR 9 stands.

### Confirmation

`scripts/test_check_commit.py`'s `test_flags_an_author_that_names_a_tool`; a commit made on a host whose identity names a tool shows the note.

## Consequences

- On hosted environments, work commits and pushes its branch as before; the merge waits for the operator's choice of identity, asked under Waiting on, and plumb-auto lists it there without stopping.
- A branch committed under a tool's identity reaches the shared branch under the answerable person's identity only by a squash merge authored by them, or by a rewrite with an explicit author before a merge that keeps commits as they are, on the operator's word.
- Reversing this record means choosing option 2 (commits wait for the answer) or option 1 (the tool's identity reaches the shared branch); either is a text change to plumb-ship and the commit hook.
