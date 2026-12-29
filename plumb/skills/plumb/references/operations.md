# Releases, automation and live systems

The bar is the person on call for this system, and the owner of whatever it touches.

## It does the job

- Read the current state from the system itself, not from notes about it. Confirm the account, environment and target.
- Confirm the result where its users meet it, not from the tool's success message.
- When an outage is hurting people, restore service first and find the cause second.

## It's right

- Work out what the action reaches, what depends on it and how to undo it. Test the undo where possible.
- Count what an action will touch before running it, and compare with what it did touch.
- Rehearse on a copy or with a dry run. Then go in small steps, checking after each, with the condition for stopping decided beforehand.
- Use the least access that does the job.

## It holds

- Make each action safe to repeat. After a timeout or failure, read the state before trying again.
- Build automation for the day nobody is watching: input that is missing, late, duplicated or malformed; a dependency that is down; a run that overlaps the last one or stops halfway.
- It fails where someone will see it, with enough detail to act on. A run that did nothing looks different from a run that worked.
- It limits its own damage: caps on volume, spend and deletions, and a way to turn it off.
- Settings and secrets live outside the code. Schedules state their time zone.
- Prove it with a real run of the normal case and a forced run of each failure that matters.

## It's theirs

- Ask for a yes by showing the exact action: the command or message, its target, its effect, its cost, and the way back, or that there is none. A yes covers that action and no other.
- Report what changed and where, how to undo it, and what still needs watching.
