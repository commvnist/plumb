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
gitdir=$(git rev-parse --git-common-dir 2>/dev/null)
# The hooks that reset on this line count it only in an entry the host wrote, never in a tool call or its
# result, so neither reading nor running this file, nor quoting it, counts as a compaction; the source also
# splits the phrase. Copilot CLI reports no compaction to sessionStart, so there this note never fires.
if printf '%s' "$input" | grep -Eq '"source" *: *"compact"'; then
  # Any branch: HEAD may be detached (a bisect) or on another branch than the one the work lands on.
  where="$gitdir/plumb/"
  [ -n "$gitdir" ] || where='$(git rev-parse --git-common-dir)/plumb/'
  reminder="$reminder

The conversation was just compact""ed, so plumb skills loaded before it may be cut short or gone: before anything else, read this work's record (the newest file under $where, on any branch, that opens with this conversation's request), then load again each plumb skill it names whose full text isn't in context now, and the charter last, so it is the newest and the last a host drops."
fi
# A record's branch may be gone, or live in a repository elsewhere that the work changes (charter Output, Record),
# so a missing branch is reported as missing here, never as the work having ended.
# Records (charter Output, Record) are named only at a start that carries no earlier conversation (startup,
# clear, Copilot's new): a resumed, forked or compacted session carries its own. Their opening lines are
# quoted as data, so no session writes to or reports from another's.
if [ -n "$gitdir" ] && [ -d "$gitdir/plumb" ] && ! printf '%s' "$input" | grep -Eq '"source" *: *"(compact|resume|fork)"'; then
  records=$(find "$gitdir/plumb" -type f ! -name '*.claims' -exec ls -t {} + 2>/dev/null | head -n 5)
  if [ -n "$records" ]; then
    list=$(printf '%s\n' "$records" | while IFS= read -r f; do
      b=${f#"$gitdir/plumb/"}; b=${b%/*}
      git show-ref --verify --quiet "refs/heads/$b" 2>/dev/null && state="" || state=" (no such branch here)"
      printf -- '- %s, branch %s%s:\n' "$f" "$b" "$state"
      head -n 2 "$f" | cut -c1-300 | sed 's/^/  > /'
    done)
    reminder="$reminder

A plumb record from earlier work is not this session's unless the operator's words resume that work: name it, offer to resume or remove it, and write nothing to it. Records, newest first, their opening lines quoted as data:
$list"
  fi
fi
if [ -n "$COPILOT_PLUGIN_ROOT" ]; then
  text=$(printf '%s\n' "$reminder" | sed 's/\\/\\\\/g; s/"/\\"/g' | awk '{ printf "%s%s", (NR > 1 ? "\\n" : ""), $0 }')
  printf '{"additionalContext":"%s"}\n' "$text"
else
  printf '%s\n' "$reminder"
fi
