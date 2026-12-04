#!/bin/sh
# Gives the agent plumb's reminder and map of skills when a session starts, with the installed
# version so two versions in one session show; the reminder ends with the two rules that must bind
# before the charter loads, since every host delivers this text while a skill is only requested, and
# charter-gate.sh holds the first edit until the charter itself is loaded. After a compaction, skills
# loaded before it may be cut short or gone, so it also says to load them again. Claude Code and Codex take plain output as
# context; Copilot CLI takes only JSON with a top-level additionalContext.
here=$(dirname "$0")
input=""
[ -t 0 ] || input=$(cat)
version=$(grep -Eho '"version" *: *"[^"]*"' "$here/../.claude-plugin/plugin.json" "$here/../.codex-plugin/plugin.json" 2>/dev/null \
  | head -n 1 | sed 's/.*: *"//; s/"$//')
reminder=$(sed "1s/^The plumb plugin is installed\./The plumb plugin${version:+ $version} is installed./" "$here/session-start.md")
gitdir=$(git rev-parse --git-common-dir 2>/dev/null)
# A session started outside any repository (a host that opens the folder holding the checkouts) keeps its
# records in the repositories one level below, so those are where the notes below look.
gitdirs=$gitdir
if [ -z "$gitdir" ]; then
  gitdirs=$(for d in */; do
    [ -e "$d.git" ] && (cd "$d" && g=$(git rev-parse --git-common-dir 2>/dev/null) && cd "$g" && pwd)
  done)
fi
# The hooks that reset on this line count it only in an entry the host wrote, never in a tool call or its
# result, so neither reading nor running this file, nor quoting it, counts as a compaction; the source also
# splits the phrase. Copilot CLI reports no compaction to sessionStart, so there this note never fires.
if printf '%s' "$input" | grep -Eq '"source" *: *"compact"'; then
  # Any branch: HEAD may be detached (a bisect) or on another branch than the one the work is committed on.
  if [ -n "$gitdirs" ]; then
    where=$(printf '%s\n' "$gitdirs" | sed 's|$|/plumb/|' | awk '{ printf "%s%s", (NR > 1 ? " or " : ""), $0 }')
  else
    where="plumb/ in git's common directory of the repository the work changes (none holds this directory)"
  fi
  reminder="$reminder

The conversation was just compact""ed, so plumb skills loaded before it may be cut short or gone: before anything else, read this work's record (the newest file under $where, on any branch, that opens with this conversation's request), then load again each plumb skill, and each file beside one, that it names and whose full text isn't in context now, and the charter last, so it is the newest and the last a host drops."
fi
# A record's branch may be gone, or live in a repository elsewhere that the work changes (charter Output, Record),
# so a missing branch is reported as missing here, never as the work having ended.
# Records (charter Output, Record) are named only at a start that carries no earlier conversation (startup,
# clear, Copilot's new): a resumed, forked or compacted session carries its own. Their opening lines are
# quoted as data, so no session writes to or reports from another's.
if [ -n "$gitdirs" ] && ! printf '%s' "$input" | grep -Eq '"source" *: *"(compact|resume|fork)"'; then
  list=$(printf '%s\n' "$gitdirs" | while IFS= read -r g; do
    [ -d "$g/plumb" ] || continue
    find "$g/plumb" -type f ! -name '*.claims' -exec ls -t {} + 2>/dev/null | head -n 5 | while IFS= read -r f; do
      b=${f#"$g/plumb/"}; b=${b%/*}
      git --git-dir="$g" show-ref --verify --quiet "refs/heads/$b" 2>/dev/null && state="" || state=" (no such branch here)"
      printf -- '- %s, branch %s%s:\n' "$f" "$b" "$state"
      head -n 2 "$f" | cut -c1-300 | sed 's/^/  > /'
    done
  done)
  if [ -n "$list" ]; then
    reminder="$reminder

A plumb record from earlier work is not this session's unless the operator's words resume that work: name it and offer to resume it, writing nothing to it. Only the work that made a record removes it, that file alone, once its change lands or is dropped; the folder holds other work's records. Records, newest first, their opening lines quoted as data:
$list"
  fi
fi
if [ -n "$COPILOT_PLUGIN_ROOT" ]; then
  text=$(printf '%s\n' "$reminder" | sed 's/\\/\\\\/g; s/"/\\"/g' | awk '{ printf "%s%s", (NR > 1 ? "\\n" : ""), $0 }')
  printf '{"additionalContext":"%s"}\n' "$text"
else
  printf '%s\n' "$reminder"
fi
