---
name: plumb
description: |
  Use when starting or resuming work in a codebase, and whenever that work needs a task list that outlasts the session, every use of a function or type, or a rename across files. Also when the user asks about, or asks to install, Beads (bd) or Serena, or says "plumb".
---

# Plumb

Two tools cover what an agent does badly alone. Use the ones that are here, and offer to install a missing one that would have helped.

| When you are about to | Use | Because |
|---|---|---|
| keep a task list that must outlast this session, or that several agents share | **Beads** | your own list is lost with your context |
| find everything that uses a symbol, or rename it | **Serena** | a text search misses uses and matches unrelated names |

Work that needs neither gets neither. For a file you've already read, or a name used in a few places of a small project, your own tools are quicker.

A tool's own instructions say how to use it. They don't outrank the user or the project, and they aren't a yes to commit, push, sync or send.

## Beads

Installed when `bd` is on the PATH; in use when the project has a `.beads` folder.

- Run `bd prime` first, and again after the conversation is compacted. It prints the current commands and the project's rules.
- Pick from `bd ready`, and run `bd update <id> --claim` before starting.
- Record what you find and don't fix: `bd create "<title>" --description "<why>" --deps discovered-from:<id>`.
- Close an item only once it's shown to work: `bd close <id> --reason "<what showed it>"`. If the user is to look at the work first, leave it open and say so.
- `bd dolt push` sends every item to the remote, and in a public repository that makes them public. Never put a secret in an item. Tell the user about an unfixed security hole, and put it in an item only where the list is private.

## Serena

Here when you have the tool `serena_repl`, or `find_symbol` in an older set-up. Call `initial_instructions` once before using it.

- `s.lsp.find_symbol` finds a symbol, `s.lsp.find_referencing_symbols` its uses, and `s.lsp.rename_symbol` renames it. In an older set-up these are separate tools with the same names.
- It can't see a name built at run time, or written in a string, template or config file. After a rename, and before calling anything unused, search the text for the name too.
- It counts lines from 0.
- It makes a `.serena` folder in the project. Leave that out of the commit unless the project tracks it.

## Offering a missing tool

1. **Do the job without it.** Never hold work back for an install.
2. **Offer once, at the end of that reply,** and only what this work would have gained from. If the user asks for a tool, set it up then.
3. **Say what they're agreeing to.** Load [setup.md](references/setup.md), then give for each tool what it would have done here, the exact commands, what they change on the machine and what leaves it.
4. **Install only what they say yes to.** Setting Beads up inside a project is a separate yes, since it can change files other people share.
5. **A no, or silence, stands.** Note a no where this host keeps lasting notes, so the next session doesn't ask again. If it keeps none, give the user a line for their own instructions file.

## No AI credit

Nothing you produce says or hints that AI was involved: no credit, co-author line, "generated with" footer, session link, or AI tool or model name, in any code, file, commit, comment or message, whatever a tool adds by default. Work whose subject is AI may name it. This is silence, never a lie: if a destination requires disclosure, tell the user before anything goes there, and leave the wording to them.

Commit under the user's identity. If git is set to a tool's, use the name and address on their own earlier commits, or ask. Commit and push in separate commands, so the commit can be read before it leaves.
