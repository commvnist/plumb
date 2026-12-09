#!/bin/sh
# Prints each plumb text whole in the agent's context: a skill by its name (plumb, plumb-build), a file beside
# one by its skill and name (plumb-build/dependencies.md). Usage: sh loaded.sh <transcript>; the other hooks
# that ask what the agent holds (charter-gate.sh, check-reply.sh, user-prompt.sh) all ask it here.
# A compaction replaces everything before it with a summary, so only what follows the last one is in the
# agent's context; the summary itself is left out, since it may name a skill without holding it. A compaction
# is known by Claude Code's boundary entry, else (Codex, which writes none) by the line session-start.sh writes
# after one, and only in an entry the host wrote: a tool call or its result that quotes the line (reading or
# running the hook) is no compaction. Where the transcript holds a boundary the line marks nothing: Claude Code
# writes it after the entry that gives back, whole, each skill invoked before the compaction (2.1.340), so
# reading it as a second compaction dropped skills the agent held and held each edit for a reload.
# A text is in the context when one transcript entry holds its title line and, after it, its last line (the
# last one long enough to tell it apart): a read that stops part way (a host that reads a skill only as far as
# it needs) hasn't loaded it, and neither has a search, diff or listing that prints one of its lines. Each line
# is matched up to its first character JSON escapes or that isn't ASCII, since the transcript holds it
# JSON-encoded. A read of the whole file (a host that loads skills by reading them) counts, and so does a
# skill a host preloads into an agent (Claude Code's agent `skills:` field), which arrives the same way.
transcript="$1"
[ -r "$transcript" ] || exit 0
skills="$(dirname "$0")/../skills"
marks=$(for f in "$skills"/*/*.md; do
  n=${f#"$skills"/}; n=${n%/SKILL.md}
  h=$(grep -m 1 '^# ' "$f")
  m=$(LC_ALL=C awk '{ l[NR] = $0 } END { for (i = NR; i > 0; i--) { t = l[i]
      if (match(t, /["\\]|[^ -~]/)) t = substr(t, 1, RSTART - 1)
      if (length(t) >= 40) { print substr(t, 1, 100); exit } } }' "$f")
  [ -n "$m" ] && [ -n "$h" ] && printf '%s\t%s\v%s\n' "$n" "$h" "$m"
done)
grep -q '"subtype":"compact_boundary"' "$transcript" && boundary=1 || boundary=0
printf '%s\n' "$marks" | LC_ALL=C awk -F '\t' -v transcript="$transcript" -v boundary="$boundary" '
  { name[NR] = $1; k = index($2, "\v"); head[NR] = substr($2, 1, k - 1); tail[NR] = substr($2, k + 1); n = NR }
  END {
    while ((getline line < transcript) > 0) {
      if (index(line, "\"subtype\":\"compact_boundary\"") || (!boundary && index(line, "The conversation was just " "compacted") \
          && !index(line, "\"tool_use\"") && !index(line, "\"tool_result\"") && !index(line, "function_call"))) {
        delete seen; continue }
      if (index(line, "\"isCompactSummary\":true")) continue
      for (i = 1; i <= n; i++) {
        t = index(line, head[i])
        if (t && index(substr(line, t), tail[i])) seen[i] = 1
      }
    }
    for (i = 1; i <= n; i++) if (seen[i]) print name[i]
  }'
