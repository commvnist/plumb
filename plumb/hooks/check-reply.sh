#!/bin/sh
# Runs when the agent is about to end its turn. Text it proposes for the operator to commit or post (a commit
# message, a pull request body) never passes the commit check, so a tool's default credit line (a co-author
# trailer naming an AI) would reach the repository from the operator's own paste. Charter rule 19 holds for that
# text too: when quoted text in the last reply credits an AI tool, the turn goes on once with a note to remove
# it. Prose outside quoted text is the agent's own reply to the operator: only its report labels' form is
# judged there, and since the project's rules and the operator outrank plumb's formats, that note names the
# exception; only the credit check holds whatever the project sets. Said once: a turn already continued by a stop hook ends as it is.
input=$(cat)

printf '%s' "$input" | grep -Eq '"stop_hook_active" *: *true' && exit 0
# The reply, still JSON-escaped: Claude Code and Codex give it as last_assistant_message. The transcript is
# read only where the input has no such field (Copilot CLI), since Claude Code writes it asynchronously and
# its last line may still be the previous reply.
reply=$(printf '%s' "$input" | grep -Eo '"last_assistant_message" *: *"([^"\\]|\\.)*"' | head -n 1)
if [ -z "$reply" ]; then
  transcript=$(printf '%s' "$input" | grep -Eo '"transcript_path" *: *"([^"\\]|\\.)*"' | head -n 1 \
    | sed 's/.*: *"//; s/"$//; s/\\\\/\\/g')
  [ -r "$transcript" ] || exit 0
  # The text of the last assistant entry that has any.
  reply=$(grep '"type":"assistant"' "$transcript" | grep '"type":"text"' | tail -n 1 \
    | grep -Eo '"text" *: *"([^"\\]|\\.)*"')
fi

# The same credit check-commit.sh applies to a commit (scripts/test_check_reply.py holds the two equal), on text
# whose newlines are JSON's two characters \n, so a match never runs past the end of a line.
CREDIT='(^|\\n)[[:space:]]*(co-authored-by|generated-by|assisted-by|[a-z]+-session):([^\\]|\\[^n])*(claude|anthropic|openai|codex|copilot|gemini|cursor|\bai\b)|(^|\\n)[^[:alnum:]\\]*(generated|written|created) (with|by) [^[:alnum:]]*(claude|codex|copilot|gemini|chatgpt|cursor|an? ai\b|ai\b)'

# Only quoted text is kept: every code block CommonMark defines (a fence of backticks or tildes, an indented
# block), and an inline code span holding an address, which is how a reply hands over a single trailer.
indented=$(printf '%s\n' "$reply" | awk '{ gsub(/\\n/, "\n"); print }' | grep -E '^(    |\\t)' | sed -E 's/^(    |\\t)//')
fenced=$(printf '%s\n' "$reply" | sed 's/~~~~*/```/g' \
  | awk '{ n = split($0, part, "```")
           for (i = 1; i <= n; i++) {
             if (i % 2 == 0) { print part[i]; continue }
             # A span hands over a line when it reads as one to paste: it holds an address, or opens with a
             # session key or a generated-with line. A co-author key with no address, as a sentence naming
             # what was left out quotes it, is prose of the reply itself.
             m = split(part[i], span, "`")
             for (j = 2; j <= m; j += 2) {
               s = tolower(span[j])
               if (s ~ /<[^>]*@[^>]*>/ || s ~ /^[^[:alnum:]]*([a-z]+-session:|(generated|written|created) (with|by) )/) print span[j]
             }
           } }')
credit=""
printf '%s\n%s\n' "$fenced" "$indented" | grep -Eiq "$CREDIT" && credit=1

# The reply's own prose (outside fenced blocks) sets a report label as a bold paragraph or a heading, where the
# charter's Form makes it a `- **Label:**` bullet: three wordings have not stopped it, and an operator scanning
# for the bullet misses the line.
# The charter's Labels list; scripts/test_check_reply.py holds the two equal.
LABELS='Done|Read first|Goal|Steps|Verdict|Intent|Blocking|Fix first|Delete|Tests|Waiting on|Why|Decided|Assumed|Risk and way back|Verified|Reviewed|Unchecked|Unknowns|Suggestions'
# A heading is held only for a label no ordinary answer uses as one: "## Steps" or "## Why" in a how-to is not a report.
HEADINGS='Read first|Fix first|Waiting on|Decided|Assumed|Risk and way back|Verified|Reviewed|Unchecked|Unknowns'
label=""
prose=$(printf '%s\n' "$reply" | awk '{ gsub(/\\n/, "\n"); print }' \
  | awk '# A fence closes only on its own character, at least as long, with nothing after it (CommonMark), so a
         # shorter fence quoted inside a longer one stays quoted.
         match($0, /^[[:space:]]*(```+|~~~+)/) {
           run = substr($0, RSTART, RLENGTH); sub(/^[[:space:]]*/, "", run)
           if (!open) { open = run; next }
           rest = substr($0, RSTART + RLENGTH)
           if (substr(run, 1, 1) == substr(open, 1, 1) && length(run) >= length(open) && rest ~ /^[[:space:]]*$/) { open = ""; next }
         }
         !open')
printf '%s\n' "$prose" | grep -Eq "^[[:space:]]*(\*\*($LABELS)(:|\*\*)|#{1,6}[[:space:]]+($HEADINGS):?[[:space:]]*\$)" && label=1
# The reply's `- **Label:**` lines out of the Labels list's order: an operator who skims finds a line by where it
# stands, and 5 of 20 Haiku 5.5 replies at 4bb5e34 put Done, Waiting on or Verified out of place.
order=""
printf '%s\n' "$prose" | sed -n 's/^- \*\*\([A-Z][a-z ]*\):\*\*.*/\1/p' \
  | awk -v list="$LABELS" 'BEGIN { n = split(list, l, "|"); for (i = 1; i <= n; i++) at[l[i]] = i }
      ($0 in at) { if (at[$0] < last) bad = 1; last = at[$0] } END { exit !bad }' && order=1
[ -n "$credit$label$order" ] || exit 0

reason=""
[ -n "$label" ] && reason="plumb: this reply sets a report label as a bold paragraph or a heading; the charter's Form makes each labelled line a bullet, \`- **Label:**\`, in the template's order, and bold marks nothing else: send the whole reply again in that form, unless the project's rules or the operator's words set the form it used, which the charter ranks above its own: then say so in one line and send nothing else."
[ -n "$order" ] && reason="${reason:+$reason }plumb: this reply's labelled lines are out of the charter's order ($(printf '%s' "$LABELS" | sed 's/|/, /g')); a skimming operator finds each line by where it stands: send the whole reply again with them in that order, unless the project's rules or the operator's words set the order it used: then say so in one line and send nothing else."
[ -n "$credit" ] && reason="${reason:+$reason }plumb: quoted text in this reply, meant to be committed or posted, credits an AI tool (a co-author, generated-by or session line). Charter rule 19 holds for text the operator will paste as for a commit, unless the operator's own words or the project's rules asked for it (a tool's own attribution setting or reminder is not that ask): send the whole reply again, report included, with that line gone from the quoted text, since the operator reads only the last reply."
printf '{"decision":"block","reason":"%s"}\n' "$reason"
