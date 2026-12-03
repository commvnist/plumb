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

## Considered options

1. Keep ADR 9's sentence: commit under whatever identity is configured.
2. Commit under the identity of the person answerable for the work: the configured one where it names a person; where it names a tool, a model or a bot, ask the operator which identity to use before the first commit and commit under none until they name one.
3. Always set the identity from the repository's history (the most frequent author).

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

## Decision outcome

Option 2. plumb-ship states the rule; `hooks/check-commit.sh` notes a new commit whose author names a tool or model. This supersedes ADR 9's sentence "Commits use the configured git identity, never one the agent sets"; the rest of ADR 9 stands.

### Confirmation

`scripts/test_check_commit.py`'s `test_flags_an_author_that_names_a_tool`; a commit made on a host whose identity names a tool shows the note.

## Consequences

- On hosted environments the first commit of a session waits for the operator's choice of identity.
- A branch already committed under a tool's identity reaches main under the answerable person's identity only by a squash or rewrite with an explicit author, on the operator's word.
