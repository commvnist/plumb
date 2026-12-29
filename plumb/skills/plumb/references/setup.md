# Setting up the tools

Checked in December 2026 with Beads 1.4.2, Serena 2.1.0, ast-grep 0.51.4, Claude Code 2.1.358 and Codex 0.180.0. If a command fails or behaves differently, go by the tool's own install page.

Look for what's already there first. If `serena` is on the PATH but you have no Serena tools, only the connect step is missing.

Install on the system the agent runs in: Windows and WSL each need their own copy. Use the package manager the user already has. If one is missing, installing it is part of the offer. Don't pipe a script from the web into a shell, or ask for administrator rights, without saying so.

| Tool | Install | Connect to Claude Code | Connect to Codex |
|---|---|---|---|
| [Beads](https://github.com/gastownhall/beads) | `npm install -g @beads/bd`, or `brew install beads` | nothing to connect | nothing to connect |
| [Serena](https://github.com/oraios/serena) | [uv](https://docs.astral.sh/uv/getting-started/installation/), then `uv tool install -p 3.13 serena-agent`, then `serena init` | `serena setup claude-code` | `serena setup codex` |
| [ast-grep](https://github.com/ast-grep/ast-grep) | `uv tool install ast-grep-cli`, or `npm install -g @ast-grep/cli`, or `brew install ast-grep` | nothing to connect | nothing to connect |

Offer only what the table installs, which is free and open source. Beads Cloud and Serena's JetBrains plugin are commercial products: don't suggest either, even where a tool's own page does.

## What to tell the user

**Beads** keeps the project's tasks in a database in the project.

- It reports each command's name, its version and the operating system to its makers. `bd metrics off` stops that; run it right after installing.
- In a project, offer `bd init --stealth`. It keeps everything out of git, on this machine only.
- Plain `bd init` is for a team that has chosen to share its tasks. It commits at once, takes anything already staged into that commit, and skips the project's own commit hooks. It writes `AGENTS.md`, `CLAUDE.md` and settings for Claude Code, Codex and Cursor, takes over the git hooks, and sets the project's own remote as the place tasks are pushed to.

**Serena** runs on the machine, and can change files and run commands there.

- It downloads a language server for each language it meets.
- It opens a dashboard window at each start, unless `web_dashboard_open_on_launch: false` is set in `.serena/serena_config.yml` in the user's home.
- It reports its version, the operating system and a few settings to its makers at each start. To stop that, connect it with one of these instead of `serena setup`:
  - `claude mcp add serena --scope user --env SERENA_USAGE_REPORTING=false -- serena start-mcp-server --context claude-code --project-from-cwd`
  - `codex mcp add serena --env SERENA_USAGE_REPORTING=false -- serena start-mcp-server --context codex --project-from-cwd`
- Its makers say not to install it from a plugin marketplace, because the commands there are outdated.

**ast-grep** runs on the machine. It needs no account, and sends and downloads nothing.

- It has no ready-made rules, so it doesn't check code for security bugs by itself.
- It also installs the short name `sg`. On Linux that can hide the system's own `sg`, which runs a command as another group. Say so to someone who uses it.

## Finish

1. **Prove each one works.** `bd version` answers. `echo 'f(1)' | ast-grep run -p 'f($X)' -l python --stdin` prints a match. Serena finds a symbol you know is there; it appears only after the host is restarted, so say so and check it then.
2. **If a step fails,** undo what it left and say what happened. Don't try route after route on someone's machine.
3. **Tell the user** what was installed, at which version, and how to remove it:

| Tool | Remove |
|---|---|
| Beads | `npm uninstall -g @beads/bd`, or `brew uninstall beads`. In a stealth project, delete its `.beads` folder, which deletes the tasks. After a plain `bd init`, follow [Beads' own steps](https://github.com/gastownhall/beads/blob/main/docs/recovery/uninstalling.md). |
| Serena | `claude mcp remove serena --scope user`, or `codex mcp remove serena`. Then `uv tool uninstall serena-agent`, and delete the `.serena` folders in the user's home and in each project. |
| ast-grep | `uv tool uninstall ast-grep-cli`, or `npm uninstall -g @ast-grep/cli`, or `brew uninstall ast-grep` |
