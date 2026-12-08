# Plumb: build, signals, settings and qualities

Part of plumb-build, read whole when the code runs where no one watches it, a setting is added or removed, or the work claims or aims at speed, capacity or cost.

## Signals

1. What the change adds or alters that runs where no one watches it (a request path, a consumer, a scheduled job, a fallback or retry taken) reports what its users get, through the project's existing instrumentation.
   - Count each outcome and record its latency. Count a fallback or retry as degraded.
   - Scheduled work also records the time of its last success, so a stopped run shows.
2. A metric's labels take a bounded set of values, never an identifier.
3. The event or log line for each unit of work carries what tells one occurrence from another: its request or run id, the record's key, the version serving. It names personal data only by reference (charter rule 10).
4. A test shows the signal moving on the failure it reports.
5. Where the project has no instrumentation, say so under Suggestions; don't build it for this change.

## Configuration

1. Read what differs between deploys (an address, a limit, a credential, a switch) through the project's configuration mechanism, never from code. A value no deploy will change is a constant, not a setting.
2. Give each setting one definition with its type, default and meaning, documented where the project documents settings.
3. Validate settings when the program starts, failing with the setting's name.
4. Make the default the safe value: off, closed, the smaller limit.
5. A credential for anything others can reach has no default and comes from the platform's secret store, never from a file the repository holds. A fixed value for a service that only a developer's machine or a test starts may sit in the repository, marked as such, and no deployed environment accepts it.
6. Remove a setting or flag in reverse.
   - First make the code keep the behaviour each environment, tenant and override holds, read from where its value is set, never from its default in code.
   - Delete its value (plumb-operate) only once no running version reads it.
   - Never give its name another meaning.

## Qualities

1. An optimisation's present need (charter rule 6) is the data sizes the code will meet, or a measurement that names the slow part, then shows the gain.
2. Claim a quality only by a method that could show it false. For speed or capacity, measure before and after, repeatedly, on the same machine, at the data sizes and load the code will meet.
   - Report the spread, and latency at the percentiles users feel, not the mean.
   - Report a difference within the runs' spread as no measured change.
3. A change may move what the system spends per unit of load: calls to a metered service or model, bytes stored, logged or sent, compute per request, metric series. State that cost at the load it will meet, under Risk and way back.
   - Take the price from the provider, cited with its date. Where the load is unmeasured, say so beside the figure.
   - Where an option equally correct costs materially less, name it under Decided.
