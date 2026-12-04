#!/bin/sh
# Runs on each prompt the session takes (the operator's, and on Claude Code a scheduled task's, an agent's report
# or another session's message too). Its line matters only while the charter isn't in the agent's context (the
# session's start, or after a compaction), so it is given only then; without a readable transcript it is given
# every time. Claude Code and Codex take plain output as context; Copilot CLI drops this hook's text.
input=$(cat)
here=$(dirname "$0")
transcript=$(printf '%s' "$input" | grep -Eo '"transcript_path" *: *"([^"\\]|\\.)*"' | head -n 1 \
  | sed 's/.*: *"//; s/"$//; s/\\\\/\\/g')
[ -r "$transcript" ] && sh "$here/loaded.sh" "$transcript" | grep -qx plumb && exit 0
cat "$here/user-prompt.md"
