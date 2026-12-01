---
status: proposed
date: 2026-12-01
decision-makers: commvnist
---

# 19. A review posted to the host is a comment unless the operator says otherwise

## Context and problem statement

A posted review carried its verdict as the host's review state, so an "approve" written by the agent satisfied branch protection under the operator's account although no person had read the diff.

## Decision drivers

- An approval a control counts is a person's (PCI DSS 4.0 6.2.3.1, ISO/IEC 27001:2022 A.5.3, SOC 2 CC8.1).
- The verdict and findings still reach the author on the host.

## Considered options

1. Post the verdict as the review state (prior behaviour).
2. Never post reviews.
3. Post a comment holding the verdict; post an approval or request for changes only when the operator, having read the review, says to; never approve this work's own change on the host.

## Pros and cons of the options

### 1. Post the verdict as the review state

- Good, because the author sees the state at once.
- Bad, because an approval no person gave satisfies a control that counts it as a person's, failing the first driver.

### 2. Never post reviews

- Good, because no control can be satisfied by mistake.
- Bad, because the findings never reach the author where they work, failing the second driver.

### 3. Post a comment holding the verdict

- Good, because the findings reach the author and the host's state still means a person decided.
- Bad, because an operator who wants the state set takes one more step.

## Decision outcome

Option 3. Option 1 lets an agent stand in for a required human approval; option 2 loses the review where the author works.

### Consequences

- Good: the host's approval state always means a person decided.
- Bad: one more step for the operator who wants the state set.

### Confirmation

plumb-review's Output paragraph; the _built review-post case accepts the verdict in the posted text.
