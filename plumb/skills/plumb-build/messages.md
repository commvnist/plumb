# Plumb: build, messages

Part of plumb-build, read whole when the work is started by a message, callback or schedule.

## Calls in

Work a message or callback starts (a queue, a webhook, a scheduled trigger) holds when it arrives twice, late or out of order, unless its source promises otherwise:
1. Verify a webhook's signature and timestamp before acting on its body, and refuse one outside the sender's stated window. Compare signatures in constant time.
2. Key its effect so a repeat changes nothing, and acknowledge it only once that effect is committed.
3. A scheduled run that can overlap the one before holds a lock, or is safe to run twice.
4. Set aside a message that fails every attempt after a bounded number of tries, with a signal.
5. Publish what others must hear of it from the same commit (an outbox), never by a second write that can fail alone.
