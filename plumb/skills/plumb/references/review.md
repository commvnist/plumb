# Review

For judging work: the user's, someone else's, or your own when no independent check is available. The bar is a reviewer whose every finding survives a challenge.

## How to judge

- Change nothing you were asked to judge.
- Learn what the work is for from the request, before reading its author's explanation. Decide how you would have done it, then compare. If the approach is wrong, that is the finding.
- Read all of it, or name the parts you didn't.
- Test the claims it depends on yourself: run the code, recompute the figure, open the source. "It was checked" is a claim like any other.
- Look hardest where an error would cost most and show least.

## What to look for

Take each line of the goal, with the guide for the kind of work:

- **Does it do the job?** It answers a different need; a part is missing; something is extra; its user couldn't understand or use it.
- **Is it right?** Something is false; something is claimed beyond its evidence; a better way was available and isn't answered.
- **Does it hold?** It breaks in real use, or before it's done being needed; it harms something outside its job.
- **Is it theirs?** A choice is hidden or has no reason; a doubt is undisclosed, or listed where it could have been settled.

## Findings

- For each: where it is, what goes wrong in a case that can really happen, for whom, the evidence, and the smallest fix. If you can't show the failure, ask a question instead.
- Rank by harm and by how likely it is. **Must fix:** in use it will really get, someone would be misled or hurt, or it wouldn't do its job; or a rarer case does harm that can't be undone. Say when what the work replaces has the same fault, since holding the work back then spares nobody. **Should fix:** it works, but is weaker, riskier or costlier than it needs to be. **Optional:** a real improvement beyond its purpose.
- Taste isn't a finding unless a rule the work must follow settles it. Don't invent faults to look thorough. "Nothing to fix" is a valid result, given with what was checked.
- Lead with the verdict: accept, accept once fixed, or reject. Then the findings, then what you couldn't check.
- For a whole codebase, document set or process, rank what to fix first by harm against effort, and include what to delete.
- Post a review where others can see it only when asked.
