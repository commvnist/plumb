# Round 9 triage (code review)

7 findings, all accepted.

1. Accepted: review runs outside-trust code only where nothing of the operator's is reachable, or on a yes; bf-medium-review-untrusted now guards that sentence.
2. Accepted: Reviewed names the commit judged and later commits no review saw; new step 3 "Read what was said before" (withdrawn/standing, later rounds judge the delta); post only on the commit judged. plumb-auto points to plumb-review's later round (bf-medium-auto's guard moved there).
3. Accepted: Blocking defined, ranking order; round 3's step-3 sentence narrowed (the review runs a claim itself before calling it a finding).
4. Accepted: intent from the request before the description.
5. Accepted: judged by every skill the change was bound by.
6. Accepted: posting a review or reply needs a yes (rule 2); ship's feedback handling routes disagreements through the operator.
7. Accepted: Assumed, lettered Verified, and a Reviewed line that tells a colleague's change from the session's own.

Steps renumbered (3 new). Charter cut "; kept in the reply, never posted" (rule 19 holds it).
Checks: all static checks and scripts/test_*.py pass.
