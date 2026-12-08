# Plumb: build, calls out and bounds

Part of plumb-build, read whole when the code calls something it doesn't run, holds or returns data that grows, or can stop part way.

## Calls out

Every call to something the code doesn't run (a service, a store, a queue) meets these:

1. **One destination.** It reaches only the destination the code names. Refuse a redirect to another origin unless the code lists it, check a destination taken from input against that list, and verify certificates.
2. **Only what is needed.** It carries only the fields that destination needs.
3. **One deadline.** The whole call (connect, wait, every read) has one deadline, taken from what its caller allows, else from the dependency's measured latency at a high percentile. Note its source where it is set, else put it under Assumed with the run that would measure it.
4. **The project's client.** Set the deadline through the client the project or platform gives. Name a phase that client can't bound under Risk and way back. Never bound it by threads, timers, process-wide state or protocol code the change adds.
5. **Unknown, not failed.** A call whose answer never came (a timeout, a dropped connection) has an unknown outcome. Retry it only where a repeat is safe (idempotent, or made so by a key it keeps), at one layer, with backoff and jitter, every attempt inside the one deadline. Once retries end, tell its users the outcome is pending until a read of the dependency settles it.
6. **Contained.** While the dependency is slow or down, its calls hold a bounded share of the caller's workers or connections. Fail fast past that share, and pause calls once repeated failures show it down (the project's circuit breaker where it has one).
7. **A defined outcome for users.** While it is down, users get a fallback, a queued retry or an error they can act on.

## Bounds

1. Whatever the code accumulates or returns (a result set, a cache, a queue, a buffer, a file, rows it writes) has a limit at the sizes it will meet.
2. Reaching the limit has a defined outcome: paging, eviction, back pressure, refusal or expiry. A test reaches the limit.
3. Work that can stop part way (a batch, a file write) stops only between units that each complete or change nothing, so a rerun finishes it without repeating an effect.
4. Adding a limit to an outward contract that had none is a contract change (charter rule 3). A caller that asks for no page still gets every result, or a refusal it sees, never a part it reads as the whole.
