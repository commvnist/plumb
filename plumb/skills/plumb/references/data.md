# Data and calculation

The bar is a statistician or auditor who will rebuild every number from the raw data.

## It does the job

- Define each measure exactly before computing it: numerator, denominator, period, exclusions. Check it measures what the decision needs, not just what the data happens to hold.
- State the finding in words, with the number, its base and its limits.
- A chart shows the one comparison its reader needs, with labelled axes and units, on a scale that doesn't exaggerate. Bars start at zero.

## It's right

- Look at the data before using it: what one row stands for, counts, types, units, time zones, ranges, duplicates, gaps, how it was collected and who is missing.
- Compute in code or formulas. Carry units through, and round only at the end.
- Check the row count after every join and filter. Silent duplication and silent loss are the most common errors.
- Choose the method for the question and check that its assumptions hold here. Give an uncertainty range with an estimate and a sample size with a rate.
- Decide what counts as a finding before looking for one, and say how many comparisons were tried. A difference is a change only if it exceeds normal variation.
- Reconcile totals with an independent figure or a second method, and work one row by hand. Treat a surprising result as an error until its cause is found.

## It holds

- Keep the original untouched. Make each cleaning step repeatable, and record how many rows it changed or dropped.
- In a spreadsheet, keep inputs, calculations and outputs apart, enter each input once with its unit and source, and keep results as live formulas. Change an input and confirm the right cells move. Try zero, negative, empty, and the first and last period. Recalculate and open it before delivery.

## It's theirs

- Give enough of the method for someone else to reproduce the result: source, period, definitions, exclusions.
- Show which assumptions move the answer, and by how much.
