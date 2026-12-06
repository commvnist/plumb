#!/bin/sh
# Runs on each prompt the session takes (the operator's, and on Claude Code a scheduled task's, an agent's report
# or another session's message too). Its reminder matters only while the charter isn't in the agent's context
# (the session's start, or after a compaction), so it is given only then; without a readable transcript it is
# given every time. Claude Code and Codex take plain output as context; Copilot CLI drops this hook's text.
input=$(cat)
here=$(dirname "$0")
transcript=$(printf '%s' "$input" | grep -Eo '"transcript_path" *: *"([^"\\]|\\.)*"' | head -n 1 \
  | sed 's/.*: *"//; s/"$//; s/\\\\/\\/g')
[ -r "$transcript" ] && sh "$here/loaded.sh" "$transcript" | grep -qx plumb || cat "$here/user-prompt.md"
# The menu numbers the session has given, each with its item's title, and the next new one. A prompt such as
# "do 3" names an item by its number, which only the earlier reply holds: after a compaction the agent no longer
# has it, and a later reply that restarts at 1 gives a number a second item, which check-reply.sh then sends back
# whole. Sonnet 5.5 restarted at 1 in 10 of 12 later replies under the charter's wording alone
# (docs/reviews/2026-12-05-ux). Read from the transcript as check-reply.sh reads it, so nothing is said on Codex,
# whose transcript holds no assistant entry in Claude Code's layout. Each title is given whole, as the check
# compares it, its JSON escapes undone; the line is paid for on every prompt, so it names at most the 20 highest
# numbers and says how many lower ones it leaves out.
. "$here/menu.sh"
[ -r "$transcript" ] || exit 0
menus_read "$transcript" | awk -F '\t' '
  $1 ~ /^[0-9]+$/ { k = $1 + 0; t = $2; gsub(/\\"/, "\"", t); gsub(/\\\\/, "\\", t); title[k] = t; if (k > high) high = k }
  END { if (!high) exit
        for (k = 1; k <= high; k++) if (k in title) { if (k > high - 20) list = list (list ? "; " : "") k " " title[k]; else left++ }
        printf "plumb: this session'\''s menu numbers so far: %s%s. A number the operator sends names that item. In the next reply'\''s menu an earlier item keeps its number and title, and the first new item is %d, not 1.\n", \
          (left ? left " lower ones not listed; " : ""), list, high + 1 }'
