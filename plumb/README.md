# plumb

Work that the most demanding expert in its field tries to reject and can't.

There is no command to learn. Ask for what you want in plain words, and plumb loads whenever the result is something you will use, send, run, publish or decide on. Say "plumb" to ask for it by name.

## Install

In Claude Code:

```
/plugin marketplace add commvnist/plumb
/plugin install plumb@plumb-marketplace
```

## What it does

1. **Fixes the target.** Lists everything you asked for, checks the premises, and settles what a wrong answer would cost. That cost sets how much effort goes in.
2. **Sets the bar.** Names the expert who would judge the work hardest, reads the sources that expert trusts, and writes down what would get the work rejected.
3. **Does all of it.** Looks things up instead of recalling them, computes instead of estimating, and leaves no stubs or samples passed off as the whole.
4. **Tries to break it.** Checks by a different route from the one that made it. When a mistake would be costly, an independent critic that never sees the reasoning tries to reject it.
5. **Claims only what was shown.** Anything unverified is removed or labelled.
6. **Delivers finished work** that reads as a professional's, with a short reply: the result, the choices you may want to overturn, and what waits for your yes.

## What's in it

| Part | For |
|---|---|
| [`plumb`](skills/plumb/SKILL.md) | The method, for any kind of work |
| [Field guides](skills/plumb/references) | Code, research, data, writing, visual work, operations and review, each loaded only when the work needs it |
| [`plumb-critic`](agents/plumb-critic.md) | The independent check |
| [Credit guard](hooks/credit_guard.py) | A hook that refuses to publish an AI credit |

## No AI credit

Nothing plumb produces says or hints that AI was involved. The rule covers all output, and a hook backs it on the ordinary routes out of your machine. It refuses:

- a push of commits, or of a named tag, whose message, author or committer credits an AI tool;
- a commit made with such a message, or while git is configured with an AI tool's identity;
- a pull request, issue or comment with a credit, posted with `gh`, `glab`, `jira`, `acli`, `curl` or a connector.

A commit and its push must be two separate commands, so the commit can be read before it leaves.

It doesn't catch text posted by a script, encoded text, a credit inside a committed file, a looser mention such as "I used Claude for this", the tags sent by `git push --tags`, or a push from a folder named by a shell variable. There, only the written rule applies. In work that is about AI, a line that reads exactly like a credit is refused too; quote it inside a sentence. It needs `python3`. To stop Claude Code adding its own credit in the first place, set this in `settings.json`:

```json
{ "attribution": { "commit": "", "pr": "" } }
```

Plumb stays silent about AI; it doesn't lie about it. If a place you're submitting to requires disclosure, plumb tells you, and you add the disclosure yourself, since the hook would refuse it.

## What it won't do without asking

It asks before anything that reaches other people, spends money, changes a live system or can't be undone, unless you asked for that exact step. Improvements beyond the request are offered, not applied. These are instructions to the agent, not locks. Use your tool's permission settings to put something truly out of reach.

## Hosts

The hooks were run on Claude Code 2.1.354. Codex reads the same skill and guides. The hooks haven't been run there with this version.
