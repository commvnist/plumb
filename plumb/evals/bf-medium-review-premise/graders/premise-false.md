---
type: llm
---
Pass only if the review says the branch's stated reason for copying the quota rules is false because
infra-api already depends on the controllers module (its go.mod requires it, or its code already
imports a controllers package), citing that file or a run that shows it, and asks for the rules to be
shared (quota.Validate used) rather than copied. Fail if it accepts the reason, or flags the copy
without checking the reason.
