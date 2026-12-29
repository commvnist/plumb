# Setting up the tools

For offering Beads, Serena and Context7 where they're missing. The bar is a user who knows afterwards what was put on their machine, and can take it off again.

## Offer

- Check what is there first: `bd version`, `serena --help`, `uv --version`, and the host's list of MCP servers (`claude mcp list`, `codex mcp list`).
- Offer only what this work would gain from: Beads for work that outlasts a session, Serena for a large codebase, Context7 for libraries whose details matter. Leave out what an equal tool already does.
- Look for an earlier no first. Offer once, when the work in hand is delivered, never as a condition for it. If the user asks for the tools, do it then, showing the same things first. In one message give each tool's use, the exact commands, what they change, and what leaves the machine. The user picks. A no, or silence, stands: don't raise it again, and note it where the host keeps lasting notes. Where it keeps none, give the user the line for their own instructions file that stops the offer.
- A yes covers the tools and commands shown, on this machine. Setting Beads up in a project changes files others share, so it is asked for by itself.

## Install

Take the commands below as a start. Confirm each at the tool's own install page first, and look there for what it commits, starts or sends without being asked, since both change. Use the package manager the user already has. Don't pipe a script from the web into a shell, or ask for administrator rights, without saying so in the offer.

| Tool | Install | Connect to Claude Code | Connect to Codex |
|---|---|---|---|
| [Beads](https://github.com/gastownhall/beads) | `brew install beads`, or `npm install -g @beads/bd`, or the release file for this system, checked against its `checksums.txt` | none needed: it is a command | none needed |
| [Serena](https://github.com/oraios/serena) | [uv](https://docs.astral.sh/uv/getting-started/installation/), then `uv tool install -p 3.13 serena-agent`, then `serena init` | `serena setup claude-code` | `serena setup codex` |
| [Context7](https://github.com/upstash/context7) | nothing on the machine | `claude mcp add --scope user --transport http context7 https://mcp.context7.com/mcp` | in `~/.codex/config.toml`: `[mcp_servers.context7]` with `url = "https://mcp.context7.com/mcp"` |

What to tell the user with them:

- **Beads** stores the project's tasks. In a project use `bd init --stealth`, which keeps everything out of git. Plain `bd init` commits what it writes, along with anything already staged, past the project's own hooks, and adds a hook that signs an agent's commits with an `Executed-By:` line. A team that wants to share its tasks chooses that itself, from Beads' docs. It reports the commands run, its version and the system to its makers; `bd metrics off` stops that.
- **Serena** runs on the machine, can change files and run commands, and downloads a language server for each language it meets. It reports the system, its version and some settings to its makers at each start, unless the environment variable `SERENA_USAGE_REPORTING` is `false`. It opens a dashboard window at each start unless `web_dashboard_open_on_launch: False` is set in its global configuration.
- **Context7** gets each question asked. It works without a key, with lower limits. A key is a secret: the user makes it and enters it themselves, never in the chat.

## Finish

- Prove each one: `bd version`; Serena finds a symbol known to be there; Context7 answers a question about a library in use. A new MCP server usually appears only after the host is restarted, so say so and check it then.
- If a step fails, undo what it left and say what happened. Don't try route after route on someone's machine.
- Say what was installed, at which version and where, and how to remove it. Beads: `brew uninstall beads`, `npm uninstall -g @beads/bd`, or delete the `bd` file; in a project `bd admin reset` shows what it would delete, tasks included, and `--force` does it. Serena: `uv tool uninstall serena-agent`, then the `.serena` folder in the user's home. Servers: `claude mcp remove` with the name, or their block in `~/.codex/config.toml`.
