# Operations and automation

The judge is the person on call for this system, and the owner of whatever it touches.

## Before acting

- Read the current state from the system itself, not from notes about it. Confirm that this is the right account, environment and target.
- Work out what the action reaches, what depends on it, and how to undo it. Test the undo where that is possible. If there is no undo, say so before asking for a yes.
- Show the exact action when asking for a yes: the command or message, its target, its effect, any cost, and the way back. A yes covers that action and no other.
- Use the least access that does the job.

## Acting

- Rehearse on a copy or with a dry run. Then go in small steps, checking after each one, with the stop condition decided beforehand.
- Count what an action will touch before running it, and compare with what it did touch.
- Make each action safe to repeat. If one times out or fails, read the state before trying again.
- When people are being harmed by an outage, restore service first and find the cause second.

## Automation

- It must handle the day nobody is watching: missing, late, duplicate or malformed input; a dependency that is down; a run that overlaps the last one; a run that stops halfway.
- It fails where someone will see it, with enough detail to act on. A run that did nothing is distinguishable from a run that worked.
- It limits its own damage: caps on volume, spend and deletions, and a way to turn it off.
- Settings and secrets live outside the code. Schedules state their time zone.
- Prove it with a real run of the normal case and a forced run of each failure that matters.

## Afterwards

- Confirm the result where its users meet it, not from the tool's success message.
- Report what changed and where, how to undo it, and what still needs watching.
