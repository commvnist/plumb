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
# The hooks that reset on this line find it only as the hook wrote it: the source splits the phrase, so reading
# this file, its tests or a diff of them never counts as a compaction.
if printf '%s' "$input" | grep -Eq '"source" *: *"compact"'; then
  reminder="$reminder

The conversation was just compact""ed, so plumb skills loaded before it may be cut short or gone: before the next change, read the work's record (the charter's Record), then load again each plumb skill the work was following whose full text isn't in context now, and the charter last, so it is the newest and the last a host drops."
fi
if [ -n "$COPILOT_PLUGIN_ROOT" ]; then
  text=$(printf '%s\n' "$reminder" | sed 's/\\/\\\\/g; s/"/\\"/g' | awk '{ printf "%s%s", (NR > 1 ? "\\n" : ""), $0 }')
  printf '{"additionalContext":"%s"}\n' "$text"
else
  printf '%s\n' "$reminder"
fi
