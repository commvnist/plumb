# plumb

**Plumb teaches a coding agent to use five tools, and to offer to install the ones you don't have.**

| Tool | What the agent uses it for | Before you add it |
|---|---|---|
| [Beads](https://github.com/gastownhall/beads) | A task list that outlasts the session, and that several agents can share | It keeps the tasks in your project, and reports which commands were run to its makers unless you turn that off |
| [Context7](https://github.com/upstash/context7) | A library's current docs, for your version or the nearest it has | Each question goes to its servers |
| [Serena](https://github.com/oraios/serena) | Finding a function or type and everything that uses it, and renaming it | It can change files and run commands on your machine, and reports usage to its makers unless you turn that off |
| [Semgrep](https://github.com/semgrep/semgrep) | Finding security bugs, and other copies of a bug, by the shape of the code | It scans on your machine and downloads its rules. The commands plumb gives turn its reporting off |
| [Playwright CLI](https://github.com/microsoft/playwright-cli) | Opening a web page in a real browser to see that it works, where your own tests don't show it | It saves what pages showed, which can include sign-in details, in a folder in your project. Plumb has the agent keep it out of commits and delete it |

## Install

In Claude Code:

```
/plugin marketplace add commvnist/plumb
/plugin install plumb@plumb-marketplace
```

## Use

There is no command to learn. Ask for what you want in plain words, and the agent uses the tools that fit the work. Small jobs use none of them.

Where a tool is missing and would have helped, the agent finishes the job without it, then offers once to install it. The offer gives the exact commands, what they change, and what leaves your machine. It installs nothing, and sets nothing up in a project, without your yes. You can also ask: "set up Semgrep".

## What's in it

| Part | For |
|---|---|
| [`plumb`](skills/plumb/SKILL.md) | When to use each tool, how, and how to offer a missing one |
| [Set-up guide](skills/plumb/references/setup.md) | Install, connect and remove commands, and what each tool does on your machine. Loaded only when a tool is being offered or installed |
| [Credit guard](hooks/credit_guard.py) | A hook that refuses to publish an AI credit |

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

## What was tested

The install and connect commands were run on Linux in December 2026, with Claude Code 2.1.358 and Codex 0.180.0. The `brew` and `pipx` forms, the Windows notes, Context7's answers, and what Playwright CLI does once a browser is open come from each tool's own docs or source. The credit guard's hook was run in Claude Code 2.1.354 at version 9.1.0. Its command has changed since, and was run on its own in Git Bash and Windows PowerShell 5.1. It hasn't been run in Codex.
