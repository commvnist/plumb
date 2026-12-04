#!/bin/sh
# Runs before each edit and shell command; of the shell commands, only a commit or push counts.
# A reminder can fade behind later context, so the first such call in a session (or since
# its last compaction) whose context lacks the charter, or a skill the opening load line of a loaded plumb
# skill names, is refused with a note naming what to load. Each missing set is refused once only: the agent
# then decides, and a repeat goes through, so work
# outside plumb's scope is never trapped. Without a readable transcript (Copilot CLI
# gives none here) the call goes through, since a hook error would refuse it.
input=$(cat)

# A newline inside the JSON command is the two characters \n, so it counts as a boundary too.
case $(printf '%s' "$input" | grep -o '"tool_name" *: *"[^"]*"' | head -n 1) in
  *'"Bash"') printf '%s' "$input" | grep -Eo '"command" *: *"([^"\\]|\\.)*"' | head -n 1 \
      | grep -Eq '(^|[^[:alnum:]_-]|\\n)git([[:space:]][^;&|]*)?[[:space:]](commit|push)([[:space:]]|\\|"|$)' || exit 0 ;;
  *'"Edit"' | *'"Write"' | *'"NotebookEdit"' | *'"apply_patch"') ;;
  *) exit 0 ;;
esac

# A Windows path arrives JSON-escaped (C:\\Users\\...), so undo the escaping before reading it.
transcript=$(printf '%s' "$input" | grep -Eo '"transcript_path" *: *"([^"\\]|\\.)*"' | head -n 1 \
  | sed 's/.*: *"//; s/"$//; s/\\\\/\\/g')
# A subagent's calls arrive with the session's transcript and the agent's id; its own context, refusals
# included, is in the agent's transcript beside it.
agent=$(printf '%s' "$input" | grep -Eo '"agent_id" *: *"[A-Za-z0-9_-]+"' | head -n 1 | sed 's/.*: *"//; s/"$//')
# That layout is Claude Code's. Where the file isn't there, the agent's own context can't be read, so the call
# goes through: the session's transcript wouldn't show this agent's refusals, and it would be held every time.
[ -n "$agent" ] && transcript="${transcript%.jsonl}/subagents/agent-$agent.jsonl"
[ -r "$transcript" ] || exit 0

# A compaction replaces everything before it with a summary, so only what follows the last one is in the
# agent's context; the summary itself is left out, since it may name a skill without holding it. A
# compaction is known by Claude Code's boundary entry or by the line session-start.sh writes after one, where
# the host reports a compaction to SessionStart (Claude Code, Codex), and only in an entry the host wrote: a
# tool call or its result that quotes the line (reading or running the hook) is no compaction.
# A skill is in the context when one transcript entry holds its title line and, after it, its last line (the
# last one long enough to tell it apart): a read that stops part way (a host that reads a skill only as far as
# it needs) hasn't loaded it, and neither has a search, diff or listing that prints one of its lines. Each line
# is matched up to its first character JSON escapes or that isn't ASCII, since the transcript holds it
# JSON-encoded. A read of the whole file (a host that loads skills by reading them) counts.
# The first edit depends on the charter and on each skill that the opening load line of a plumb skill already
# in the context names: a load asked for only in prose is skipped often enough that the proof it carries goes
# with it. Each set of missing skills is held once, so work outside plumb's scope is never trapped.
skills="$(dirname "$0")/../skills"
[ -r "$skills/plumb/SKILL.md" ] || exit 0
marks=$(for f in "$skills"/*/SKILL.md; do
  n=${f%/SKILL.md}; n=${n##*/}
  h=$(grep -m 1 '^# ' "$f")
  m=$(LC_ALL=C awk '{ l[NR] = $0 } END { for (i = NR; i > 0; i--) { t = l[i]
      if (match(t, /["\\]|[^ -~]/)) t = substr(t, 1, RSTART - 1)
      if (length(t) >= 40) { print substr(t, 1, 100); exit } } }' "$f")
  [ -n "$m" ] && [ -n "$h" ] && printf '%s\t%s\v%s\n' "$n" "$h" "$m"
done)
since() {
  want="$1" LC_ALL=C awk '
    index($0, "\"subtype\":\"compact_boundary\"") || (index($0, "The conversation was just " "compacted") && !index($0, "\"tool_use\"") && !index($0, "\"tool_result\"") && !index($0, "function_call")) { delete seen; next }
    index($0, "\"isCompactSummary\":true") { next }
    # A wanted line is one text, or a title and the line that must follow it in the same entry ("\v" between).
    { n = split(ENVIRON["want"], w, "\n")
      for (i = 1; i <= n; i++) {
        if (w[i] == "") continue
        k = index(w[i], "\v")
        if (!k) { if (index($0, w[i])) seen[i] = 1; continue }
        t = index($0, substr(w[i], 1, k - 1))
        if (t && index(substr($0, t), substr(w[i], k + 1))) seen[i] = 1
      } }
    END { n = split(ENVIRON["want"], w, "\n"); for (i = 1; i <= n; i++) if (seen[i]) print w[i] }' "$transcript"
}
present=$(since "$(printf '%s\n' "$marks" | cut -f 2)")
loaded=$(printf '%s\n' "$marks" | while IFS='	' read -r n m; do
  printf '%s\n' "$present" | grep -qxF -- "$m" && printf '%s\n' "$n"
done)
needed=$( { echo plumb; for n in $loaded; do
  grep -m 1 '^Load `plumb`' "$skills/$n/SKILL.md" | sed 's/:.*//' | grep -o '`plumb[a-z-]*`' | tr -d '`'
done; } | awk '!seen[$0]++')
missing=$(for n in $needed; do printf '%s\n' "$loaded" | grep -qxF "$n" || printf '%s\n' "$n"; done)
[ -n "$missing" ] || exit 0

names=$(printf '%s\n' "$missing" | sed 's/^plumb$/the plumb charter/' \
  | awk '{ a[NR] = $0 } END { for (i = 1; i <= NR; i++) printf "%s%s", a[i], (i < NR - 1 ? ", " : i == NR - 1 ? " and " : "") }')
[ "$(printf '%s\n' "$missing" | wc -l)" -gt 1 ] && verb="aren't" || verb="isn't"
reason="plumb held this call: $names $verb loaded in this context."
[ -z "$(since "$reason")" ] || exit 0

reason="$reason After a compaction, read the work's record first. Load each named skill whole (for the charter, also each plumb skill whose description fits the phases this work reaches), then make the call again. If this call is no part of software engineering work, make it again as it is; it won't be held twice."
printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"%s"}}\n' "$reason"
