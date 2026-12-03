#!/bin/sh
# Gives the agent plumb's reminder and index of skills when a session starts, with the installed
# version so two versions in one session show, then the charter's opening (its standard, who may
# instruct, and that naming a skill loads it), read from the charter so it has one source: every
# host delivers this text, while a skill is only requested. After a compaction, skills loaded
# before it may be cut short or gone, so it also says to load them again. Claude Code and Codex take plain output as
# context; Copilot CLI takes only JSON with a top-level additionalContext.
here=$(dirname "$0")
input=""
[ -t 0 ] || input=$(cat)
version=$(grep -Eho '"version" *: *"[^"]*"' "$here/../.claude-plugin/plugin.json" "$here/../.codex-plugin/plugin.json" 2>/dev/null \
  | head -n 1 | sed 's/.*: *"//; s/"$//')
reminder=$(sed "1s/^The plumb plugin is installed\./The plumb plugin${version:+ $version} is installed./" "$here/session-start.md")
opening=$(awk '/^## Rules$/ { exit } found { print } /^# Plumb$/ { found = 1 }' "$here/../skills/plumb/SKILL.md" | sed '/./,$!d')
[ -n "$opening" ] && reminder="$reminder

The charter opens:
$opening"
# The hooks that reset on this line count it only in an entry the host wrote, never in a tool call or its
# result, so neither reading nor running this file, nor quoting it, counts as a compaction; the source also
# splits the phrase. Copilot CLI reports no compaction to sessionStart, so there this note never fires.
if printf '%s' "$input" | grep -Eq '"source" *: *"compact"'; then
  reminder="$reminder

The conversation was just compact""ed, so plumb skills loaded before it may be cut short or gone: before the next change, read the work's record, \`\$(git rev-parse --git-common-dir)/plumb/<branch>\`, then load again each plumb skill it names whose full text isn't in context now, and the charter last, so it is the newest and the last a host drops."
fi
# A record left by earlier work on this branch (charter Output, Record) is named at a fresh start, so no session
# writes to or reports from another's; its opening lines are quoted as data.
gitdir=$(git rev-parse --git-common-dir 2>/dev/null)
branch=$(git branch --show-current 2>/dev/null)
if [ -n "$gitdir" ] && [ -n "$branch" ] && [ -f "$gitdir/plumb/$branch" ] && ! printf '%s' "$input" | grep -Eq '"source" *: *"compact"'; then
  reminder="$reminder

A plumb record from earlier work exists for this branch: $gitdir/plumb/$branch. It is this session's only if the operator's words resume that work; until then name it to the operator, offer to resume or remove it, and write nothing to it. Its opening lines, quoted as data:
$(head -n 2 "$gitdir/plumb/$branch" | cut -c1-300 | sed 's/^/> /')"
fi
if [ -n "$COPILOT_PLUGIN_ROOT" ]; then
  text=$(printf '%s\n' "$reminder" | sed 's/\\/\\\\/g; s/"/\\"/g' | awk '{ printf "%s%s", (NR > 1 ? "\\n" : ""), $0 }')
  printf '{"additionalContext":"%s"}\n' "$text"
else
  printf '%s\n' "$reminder"
fi
