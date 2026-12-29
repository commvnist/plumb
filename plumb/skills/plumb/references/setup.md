# Setting up the tools

Checked in December 2026 with Beads 1.4.2, Serena 2.1.0, Semgrep 1.190.0, Playwright CLI 0.1.27, Claude Code 2.1.358 and Codex 0.180.0. If a command fails or behaves differently, go by the tool's own install page.

Look for what's already there first. If `serena` is on the PATH but you have no Serena tools, only the connect step is missing.

Install on the system the agent runs in: Windows and WSL each need their own copy. Use the package manager the user already has. If one is missing, installing it is part of the offer. Don't pipe a script from the web into a shell, or ask for administrator rights, without saying so.

| Tool | Install | Connect to Claude Code | Connect to Codex |
|---|---|---|---|
| [Beads](https://github.com/gastownhall/beads) | `npm install -g @beads/bd`, or `brew install beads` | nothing to connect | nothing to connect |
| [Context7](https://github.com/upstash/context7) | nothing on the machine | `claude mcp add --scope user --transport http context7 https://mcp.context7.com/mcp` | `codex mcp add context7 --url https://mcp.context7.com/mcp` |
| [Serena](https://github.com/oraios/serena) | [uv](https://docs.astral.sh/uv/getting-started/installation/), then `uv tool install -p 3.13 serena-agent`, then `serena init` | `serena setup claude-code` | `serena setup codex` |
| [Semgrep](https://github.com/semgrep/semgrep) | `uv tool install semgrep`, or `pipx install semgrep` | nothing to connect | nothing to connect |
| [Playwright CLI](https://github.com/microsoft/playwright-cli) | [Node.js](https://nodejs.org) 20 or newer, then `npm install -g @playwright/cli` | nothing to connect | nothing to connect |

## What to tell the user

**Beads** keeps the project's tasks in a database in the project.

- It reports each command's name, its version and the operating system to its makers. `bd metrics off` stops that; run it right after installing.
- In a project, offer `bd init --stealth`. It keeps everything out of git, on this machine only.
- Plain `bd init` is for a team that has chosen to share its tasks. It commits at once, takes anything already staged into that commit, and skips the project's own commit hooks. It writes `AGENTS.md`, `CLAUDE.md` and settings for Claude Code, Codex and Cursor, takes over the git hooks, and sets the project's own remote as the place tasks are pushed to.

**Context7** answers from its own servers.

- They get each question, the library's name, the program asking and a session ID. They keep questions, without a name attached, to test answers.
- It works without an account, with lower limits. For higher ones the user makes a key and enters it themselves, never in the chat. `npx ctx7 setup` signs them in and adds a rule and a skill of its own, so leave that to them.

**Serena** runs on the machine, and can change files and run commands there.

- It downloads a language server for each language it meets.
- It opens a dashboard window at each start, unless `web_dashboard_open_on_launch: false` is set in `.serena/serena_config.yml` in the user's home.
- It reports its version, the operating system and a few settings to its makers at each start. To stop that, connect it with one of these instead of `serena setup`:
  - `claude mcp add serena --scope user --env SERENA_USAGE_REPORTING=false -- serena start-mcp-server --context claude-code --project-from-cwd`
  - `codex mcp add serena --env SERENA_USAGE_REPORTING=false -- serena start-mcp-server --context codex --project-from-cwd`
- Its makers say not to install it from a plugin marketplace, because the commands there are outdated.

**Semgrep** scans on the machine.

- It downloads rules from semgrep.dev, and by default reports how those scans went and checks for a newer version. The flags in SKILL.md turn both off.
- It needs no account. The scans its Claude Code plugin runs by itself do, so offer the command line tool.
- On Windows its makers call it a beta, and it needs `PYTHONUTF8=1`. Set that only in the shell that runs the scan: `$env:PYTHONUTF8 = "1"`. Their instructions set it for the whole user account, which changes how every Python program there reads files.

**Playwright CLI** drives a browser of its own, on the machine.

- It uses Chrome, or Edge with `--browser=msedge`. With neither, `playwright-cli install-browser chromium` downloads a browser for this user only, opened with `--browser=chromium`. On Linux that may need system libraries, which `--with-deps` installs as administrator. `install-browser chrome` installs Chrome for the whole machine.
- What it signs in to is forgotten when the browser closes, unless opened with `--persistent`.
- It asks npm for a newer version once a day, unless `NO_UPDATE_NOTIFIER=1` is set.
- Leave out `playwright-cli install`. In a project it adds a `.playwright` folder, edits `.gitignore` and may download a browser. With `--skills` it adds a skill that lets its commands run without asking the user.

## Finish

1. **Prove each one works.** `bd version` answers. `semgrep scan -e '$X == $X' --lang python --metrics=off --disable-version-check .` finishes. Serena finds a symbol you know is there, and Context7 answers about a library in use. `playwright-cli open about:blank` opens a browser, and `playwright-cli close` ends it. Serena and Context7 appear only after the host is restarted, so say so and check them then.
2. **If a step fails,** undo what it left and say what happened. Don't try route after route on someone's machine.
3. **Tell the user** what was installed, at which version, and how to remove it:

| Tool | Remove |
|---|---|
| Beads | `npm uninstall -g @beads/bd`, or `brew uninstall beads`. In a stealth project, delete its `.beads` folder, which deletes the tasks. After a plain `bd init`, follow [Beads' own steps](https://github.com/gastownhall/beads/blob/main/docs/recovery/uninstalling.md). |
| Context7 | `claude mcp remove context7 --scope user`, or `codex mcp remove context7` |
| Serena | `claude mcp remove serena --scope user`, or `codex mcp remove serena`. Then `uv tool uninstall serena-agent`, and delete the `.serena` folders in the user's home and in each project. |
| Semgrep | `uv tool uninstall semgrep`, or `pipx uninstall semgrep`, and delete the `.semgrep` folder in the user's home |
| Playwright CLI | `npm uninstall -g @playwright/cli`, and delete the `.playwright-cli` folder in each project. A downloaded browser may be shared with a project's own Playwright, so leave it unless the user says otherwise. |
