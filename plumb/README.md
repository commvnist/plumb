# plumb

**Plumb gives you software you can build on.**

- **It does the job.** It achieves what you actually needed, for the people who'll use it, with nothing missing and nothing extra.
- **It's right.** What it claims is true, and it's done the way the principal engineer who maintains the code would want.
- **It holds.** It works in real use for as long as you need it, and leaves everything else unharmed.
- **It's yours.** You can see why it is the way it is, overturn any choice in it, and know what couldn't be settled.

Experts set the bar; you make the calls. The cost of being wrong decides how hard the work is checked, never whether it's finished. And plumb would sooner tell you something unwelcome than hand you something false or harmful.

## Install

In Claude Code:

```
/plugin marketplace add commvnist/plumb
/plugin install plumb@plumb-marketplace
```

## Use

There is no command to learn. Ask for what you want in plain words. Plumb loads for software engineering work, or when you say "plumb" about it. It stays out of other work, apart from the no-credit rule below.

What you'll notice:

- **It may question the request.** If a premise is false, or what you asked for won't get you what you're after, it shows you why and what would.
- **It rarely asks questions.** It finds the answer or takes the best-supported reading, and tells you which.
- **It checks harder when being wrong would cost more.** A quick script gets a quick test. A costly or risky change also gets an independent critic that never sees the reasoning behind the work. After two rounds you get the work with what is left named, unless it would do harm, and more rounds are yours to ask for.
- **It tells you why.** The reply gives the result, the reasons you'd need if someone challenged it, what couldn't be settled, and what waits for your yes.
- **It keeps you posted on long work without a running commentary.** It writes when something is finished, a decision is needed or the plan changes.
- **It offers extras instead of adding them.**

## What's in it

| Part | For |
|---|---|
| [`plumb`](skills/plumb/SKILL.md) | The method, from first reading to pull request |
| [Field guides](skills/plumb/references) | Review, live systems, splitting work between agents, and setting up the tools below, each loaded only when needed |
| [`plumb-critic`](agents/plumb-critic.md) | The independent check |
| [Credit guard](hooks/credit_guard.py) | A hook that refuses to publish an AI credit |

## Works with

Plumb uses three other tools when you have them, and works without them when you don't. Where one is missing and would have helped, it offers once to install it, with the exact commands and what they change. It installs nothing, and sets nothing up in a project, without your yes.

| Tool | What plumb uses it for | Before you add it |
|---|---|---|
| [Serena](https://github.com/oraios/serena) | Finding a function or type, everything that uses it, and renaming it | It runs on your machine, can change files and run commands, and reports usage to its makers unless you turn that off |
| [Beads](https://github.com/gastownhall/beads) | The task list for long work, in a project that already tracks its work there | Items can be read by everyone who can read where they're stored, and it reports usage to its makers unless you turn that off |
| [Context7](https://github.com/upstash/context7) | A library's docs, for your version or the nearest it has | Each question goes to its servers |

## No AI credit

Nothing plumb produces says or hints that AI was involved. The rule covers all output, and a hook backs it on the ordinary routes out of your machine. It refuses:

- a push of commits, or of a named tag, whose message, author or committer credits an AI tool;
- a commit made with such a message, or while git is configured with an AI tool's identity;
- a pull request, issue or comment with a credit, posted with `gh`, `glab`, `jira`, `acli`, `curl` or a connector.

A commit and its push must be two separate commands, so the commit can be read before it leaves.

It doesn't catch text posted by a script, encoded text, a credit inside a committed file, a looser mention such as "I used Claude for this", the tags sent by `git push --tags`, a post made with PowerShell's `Invoke-RestMethod`, a push after `Set-Location` to a quoted path ending in a backslash, or a push from a folder named by a shell variable. There, only the written rule applies. In work that is about AI, a line that reads exactly like a credit is refused too; quote it inside a sentence. The hook needs Python 3, as `python3`, `python` or `py`. Without it, commands run unchecked.

To stop Claude Code adding its own credit in the first place, set this in `settings.json`:

```json
{ "attribution": { "commit": "", "pr": "" } }
```

Plumb stays silent about AI; it doesn't lie about it. If a place you're submitting to requires disclosure, plumb tells you, and you add the disclosure yourself, since the hook would refuse it.

## What it won't do without asking

It asks before anything that reaches other people, spends money, changes a live system or can't be undone, unless you asked for that exact step. These are instructions to the agent, not locks. Use your tool's permission settings to put something truly out of reach.

## Hosts

The hooks were run in Claude Code 2.1.354 at version 9.1.0. The guard's command has changed since, and was run on its own in Git Bash and Windows PowerShell 5.1. Codex reads the same skill and guides, but the hooks haven't been run there.
