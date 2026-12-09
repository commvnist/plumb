#!/bin/sh
# Runs before the host compacts the conversation. A compaction replaces the conversation with a summary, and the
# summary decides what the rest of the work can still show: the request as written, the skills it ran under, each
# run's result as printed, the numbers the operator orders menu items by. Left to itself a summary paraphrases,
# and a paraphrased result quoted later is a claim no run made (check-reply.sh holds it). Claude Code takes this
# hook's plain output as instructions for the summary; Codex and Copilot CLI process no output from it, so there
# the record (plumb's record.md) and the session hook's note after a compaction carry the work instead.
# Said only in a session the charter governs: anything else is compacted as the host would.
input=$(cat)
transcript=$(printf '%s' "$input" | grep -Eo '"transcript_path" *: *"([^"\\]|\\.)*"' | head -n 1 \
  | sed 's/.*: *"//; s/"$//; s/\\\\/\\/g')
[ -r "$transcript" ] || exit 0
sh "$(dirname "$0")/loaded.sh" "$transcript" | grep -qx plumb || exit 0
cat <<'TEXT'
This session works under the plumb charter, whose report quotes each run in its own words, so the summary keeps these verbatim, not paraphrased:
- the operator's request and each later instruction of theirs, as written, and each yes they gave with the step it approved;
- each plumb skill loaded, and each file beside one, by name;
- each run the work's claims rest on: its command whole, the commit or tree it ran on, and its result as it printed it, never a description of the result;
- each menu item given to the operator (Blocking, Should fix, Waiting on, Suggestions) with its number and title, and each item closed since (listed under Closed) by its number, so none comes back as open;
- the path of the work's record, if one exists, and the step reached with the next action.
Mark what was run before the last change to the code as earlier, since it no longer shows the code as it stands.
TEXT
