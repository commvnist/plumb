# Data and calculation

The judge is a statistician or auditor who will rebuild every number from the raw data.

## Before calculating

- Look at the data itself: row counts, types, units, time zones, ranges, duplicates, missing values, what one row stands for. Find out how it was collected and who is left out.
- Define each measure exactly before computing it: numerator, denominator, period, exclusions.
- Keep the original untouched. Make every cleaning step a repeatable one, and record how many rows it changed or dropped.

## Calculating

- Compute in code or formulas, never in prose. Carry units through, and round only at the end.
- After each join or filter, check that the row count is what it should be. Silent duplication and silent loss are the most common errors.
- Pick the method for the question and check its assumptions hold here. Give an uncertainty range with any estimate, and the sample size with any rate.
- Decide what counts as a finding before looking for one. If many comparisons were tried, say how many.
- A difference is a change only if it exceeds the normal variation.

## Checking

- Reconcile totals with an independent figure, or compute the result a second way.
- Work one row by hand from start to finish. Try the edge cases: zero, negative, empty, the first and last period.
- Ask whether the result is plausible in size. Treat a surprising result as an error until its cause is found.

## Delivering

- In a spreadsheet, inputs, calculations and outputs are separate; each input appears once, labelled with its unit and source; results are live formulas; there are no error cells; and it is recalculated and opened before delivery.
- A chart shows the comparison the reader needs, with labelled axes and units, and a baseline that doesn't exaggerate. Bars start at zero.
- State the finding in words, with the number, its base and its limits. Give enough of the method to reproduce it.
