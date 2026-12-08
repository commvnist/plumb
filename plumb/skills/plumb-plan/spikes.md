# Plumb: plan, spikes, experiments and estimates

Part of plumb-plan, read whole when a question needs a spike or an experiment to settle it, or when the plan is asked for an estimate.

## Spikes, experiments and estimates

1. **Spike.** A spike answers one open question within the effort the operator allows. State first what result means yes and what means no, at the load the requirements name. Run it on a never-merged branch with the least code that answers; its claims still need evidence (charter rule 12). Rebuild code it proved in a step; never promote it.
2. **Experiment.** Fix an experiment's design before it starts: the hypothesis, the one deciding metric, the guardrail metrics, the unit randomised, and the sample that can detect the effect. Check the split matches the design before reading results. Report the effect with its interval, at the planned end.
3. **Estimate.** An estimate is a range with the chance it holds and what it assumes, never a commitment. Base it on the project's delivery history, else on what the work touches against finished work like it. Name the read or spike that would narrow it; a single date asked for is the range's end at a chance the asker picks.
