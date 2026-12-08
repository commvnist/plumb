#!/bin/sh
# Runs when an agent is about to return. plumb's reviewer, auditor and scout report to the agent that started
# them, which builds on their report: a reviewer's "repeated V2 → 40 passed", an auditor's finding resting on a run,
# a scout's map citing file:line. No hook judged those reports, so a run the agent never made, or a result it did
# not print, reached the author as evidence (charter rule 12; rule 13 treats an agent's report as a claim). The
# same checks check-reply.sh makes on the session's own reply (evidence.sh) are made here on the agent's, against
# the agent's own transcript: the agent goes on once with a note naming each defect. Said once: an agent already
# continued by a stop hook returns as it is. Other agents are not plumb's, so their reports are left alone.
input=$(cat)
printf '%s' "$input" | grep -Eq '"stop_hook_active" *: *true' && exit 0
type=$(printf '%s' "$input" | grep -Eo '"agent_(type|name)" *: *"[^"]*"' | head -n 1 | sed 's/.*: *"//; s/"$//')
case "$type" in *plumb-reviewer|*plumb-auditor|*plumb-scout) ;; *) exit 0 ;; esac

field() { printf '%s' "$input" | grep -Eo '"'"$1"'" *: *"([^"\\]|\\.)*"' | head -n 1 | sed 's/.*: *"//; s/"$//; s/\\\\/\\/g'; }
# The agent's own transcript: the host names it (Claude Code, Codex: agent_transcript_path), or it sits beside
# the session's, in Claude Code's layout, under the agent's id.
transcript=$(field agent_transcript_path)
if [ -z "$transcript" ]; then
  main=$(field transcript_path) agent=$(field agent_id)
  [ -n "$main" ] && [ -n "$agent" ] && transcript="${main%.jsonl}/subagents/agent-$agent.jsonl"
fi
[ -r "$transcript" ] || exit 0
reply=$(printf '%s' "$input" | grep -Eo '"last_assistant_message" *: *"([^"\\]|\\.)*"' | head -n 1)
if [ -z "$reply" ]; then
  reply=$(grep '"type":"assistant"' "$transcript" | grep '"type":"text"' | tail -n 1 | grep -Eo '"text" *: *"([^"\\]|\\.)*"')
fi
[ -n "$reply" ] || exit 0
cwd=$(field cwd)
here=$(dirname "$0")
. "$here/menu.sh"
. "$here/evidence.sh"
evdir=$(mktemp -d 2>/dev/null) || exit 0
ev_read "$transcript" "$cwd" "$evdir"
judged=""
# A transcript in a layout read here (Claude Code's, Codex's) is judged even where it holds no call: a
# report quoting a run from an agent that ran nothing is the case this check is for.
grep -Eq '"type":"(assistant|function_call)"' "$transcript" && judged=$(unfenced "$reply" | ev_judge "$evdir" "$cwd")
rm -rf "$evdir"
[ -n "$judged" ] || exit 0
list() { printf '%s\n' "$judged" | awk -F '\t' -v k="$1" '$1 == k { printf "%s%s", (n++ ? ", " : ""), $2 }'; }
reason=""
x=$(list unran); [ -n "$x" ] && reason="Verified $x quotes a command you never ran."
x=$(list result); [ -n "$x" ] && reason="${reason:+$reason }Verified $x quotes a result its run did not print, word for word, or an exit status its call did not end with."
x=$(list stale); [ -n "$x" ] && reason="${reason:+$reason }Verified $x is a check run made before the last change to the code you judge."
x=$(list dangling); [ -n "$x" ] && reason="${reason:+$reason }Your report cites $x, which none of your Verified lines defines."
x=$(list line); [ -n "$x" ] && reason="${reason:+$reason }Your report cites $x, a line past the end of that file."
reason="plumb: $reason The agent that started you builds on your report as evidence, so run each claim it rests on now and quote its result in the run's own words, cite only runs and lines that exist, or move the claim under Unchecked; then return the whole report again with only those lines changed."
reason=$(printf '%s' "$reason" | sed 's/\\/\\\\/g; s/"/\\"/g')
printf '{"decision":"block","reason":"%s"}\n' "$reason"
