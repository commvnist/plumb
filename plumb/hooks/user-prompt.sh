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
# The menu items the session has given that are still open, each with its title as the operator read it, and the
# next new number. A prompt such as "do 3" names an item by its number, which only the earlier reply holds: after
# a compaction the agent no longer has it, and a later reply that restarts at 1 gives a number a second item,
# which check-reply.sh then sends back whole. Sonnet 5.5 restarted at 1 in 10 of 12 later replies under the
# charter's wording alone (docs/reviews/2026-12-05-ux). An item listed under Closed is left out from then on, so
# the line, like the menu, holds only what is still open; field sessions reached item 35 with most of them long
# done (2026-12-09). Read from the transcript as check-reply.sh reads it, so nothing is said on Codex, whose
# transcript holds no assistant entry in Claude Code's layout. Each title is given whole, in the case it was
# written, its JSON escapes undone (the end-of-turn check compares titles whatever their case); the line is paid
# for on every prompt, so it names at most the 20 highest open numbers and says how many lower ones it leaves out.
. "$here/menu.sh"
[ -r "$transcript" ] || exit 0
menus_read "$transcript" | awk -F '\t' '
  $1 ~ /^[0-9]+$/ { k = $1 + 0; t = $3; gsub(/\\"/, "\"", t); gsub(/\\\\/, "\\", t); title[k] = t; shut[k] = ($4 == "Closed")
                    if (k > high) high = k }
  END { if (!high) exit
        for (k = high; k >= 1; k--) if ((k in title) && !shut[k]) { if (++open <= 20) list = k " " title[k] (list ? "; " list : ""); else left++ }
        for (k = 1; k <= high; k++) if (shut[k]) closed++
        printf "plumb: this session'\''s open menu items: %s%s%s. A number the operator sends names that item; a closed item stays closed unless the operator reopens it. In the next reply'\''s menu an item listed keeps its number and title, and the first new item is %d, not 1.\n", \
          (left ? left " lower ones not listed; " : ""), (list ? list : "none"), (closed ? " (" closed " closed)" : ""), high + 1 }'
