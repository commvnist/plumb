#!/bin/sh
# Runs when the agent is about to end its turn. Text it proposes for the operator to commit or post (a commit
# message, a pull request body) never passes the commit check, so a tool's default credit line (a co-author
# trailer naming an AI) would reach the repository from the operator's own paste. Charter rule 19 holds for that
# text too: when quoted text in the last reply credits an AI tool, the turn goes on once with a note to remove
# it. Prose outside quoted text is the agent's own reply to the operator: only its report labels' form is
# judged there, and only in a reply the charter governs; since the project's rules and the operator outrank
# plumb's formats, that note names the exception; only the credit check holds whatever the project sets. Every
# defect found is named in one note, and the reply is sent again with only those changed. Said once: a turn
# already continued by a stop hook ends as it is.
input=$(cat)

printf '%s' "$input" | grep -Eq '"stop_hook_active" *: *true' && exit 0
# The reply, still JSON-escaped: Claude Code and Codex give it as last_assistant_message. The transcript is
# read only where the input has no such field (Copilot CLI), since Claude Code writes it asynchronously and
# its last line may still be the previous reply.
reply=$(printf '%s' "$input" | grep -Eo '"last_assistant_message" *: *"([^"\\]|\\.)*"' | head -n 1)
transcript=$(printf '%s' "$input" | grep -Eo '"transcript_path" *: *"([^"\\]|\\.)*"' | head -n 1 \
  | sed 's/.*: *"//; s/"$//; s/\\\\/\\/g')
if [ -z "$reply" ]; then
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
LABELS='Done|Read first|Goal|Steps|Verdict|Intent|Tests|Why|Decided|Assumed|Risk and way back|Verified|Reviewed|Unchecked|Unknowns|Blocking|Fix first|Delete|Waiting on|Suggestions'
# A heading is held only for a label no ordinary answer uses as one: "## Steps" or "## Why" in a how-to is not a report.
HEADINGS='Read first|Fix first|Waiting on|Decided|Assumed|Risk and way back|Verified|Reviewed|Unchecked|Unknowns'
# unfenced: a JSON-escaped reply's text outside its fenced blocks.
unfenced() {
  printf '%s\n' "$1" | awk '{ gsub(/\\n/, "\n"); print }' \
  | awk '# A fence closes only on its own character, at least as long, with nothing after it (CommonMark), so a
         # shorter fence quoted inside a longer one stays quoted.
         match($0, /^[[:space:]]*(```+|~~~+)/) {
           run = substr($0, RSTART, RLENGTH); sub(/^[[:space:]]*/, "", run)
           if (!open) { open = run; next }
           rest = substr($0, RSTART + RLENGTH)
           if (substr(run, 1, 1) == substr(open, 1, 1) && length(run) >= length(open) && rest ~ /^[[:space:]]*$/) { open = ""; next }
         }
         !open'
}
prose=$(unfenced "$reply")
# A reply the charter governs: one made with the charter in the agent's context since the last compaction,
# else, where the transcript can't be read, one that already sets a listed label as a `- **Label:**` line. A
# recipe, a reply in another project's form or a quoted list in any other reply is no report.
used=$(printf '%s\n' "$prose" | sed -n 's/^- \*\*\([^*]*\):\*\*.*/\1/p')
if [ -r "$transcript" ]; then
  sh "$(dirname "$0")/loaded.sh" "$transcript" | grep -qx plumb && governed=1
else
  printf '%s\n' "$used" | grep -Eqx "$LABELS" && governed=1
fi
label="" order="" menu="" crowded="" trailing="" unreviewed=""
if [ -n "${governed:-}" ]; then
  printf '%s\n' "$prose" | grep -Eq "^[[:space:]]*(\*\*($LABELS)(:|\*\*)|#{1,6}[[:space:]]+($HEADINGS):?[[:space:]]*\$)" && label=1
  # The reply's `- **Label:**` lines out of the Labels list's order: an operator who skims finds a line by where it
  # stands, and 5 of 20 Haiku 5.5 replies at 4bb5e34 put Done, Waiting on or Verified out of place.
  printf '%s\n' "$used" | awk -v list="$LABELS" 'BEGIN { n = split(list, l, "|"); for (i = 1; i <= n; i++) at[l[i]] = i }
      ($0 in at) { if (at[$0] < last) bad = 1; last = at[$0] } END { exit !bad }' && order=1
  # The menu's numbers: the items of Blocking, Fix first, Delete, Waiting on and Suggestions run in one sequence
  # from the session's next new number, else 1 (charter, Numbering), so an operator's "do 1 3" names one item each. Haiku 5.5 restarted Suggestions at 1 under a Waiting on of two
  # items with the wording alone, and left an audit's Suggestions as bare bullets (docs/reviews/2026-12-05-menu).
  # A menu line that holds items but numbers none counts as unnumbered (shown as -); a line opening `none` holds no
  # items, whatever follows to say why (4 of 6 Sonnet 5.5 audits wrote `Delete: none. <the searches>`), with the JSON
  # string's closing quote where it ends the reply. Only numbered lines at the indent of a line's first nested one
  # are its items, and a line's inline item owns every numbered line nested under it, so steps numbered under an
  # item are not menu entries.
  # A later reply's menu: an item from an earlier menu of the session keeps its number and title, and a new item
  # runs on past the highest number the session used, so a number the operator sends names one item all session.
  # Of 12 follow-ups at 3b43640 answering a menu by number, 7 named an earlier item by a number their own menu
  # gave another item; the charter's wording alone cut that to 0 of 6 for Haiku 5.5, not for Sonnet 5.5 (3 of 6)
  # (docs/reviews/2026-12-05-ux). The earlier menus are read from the transcript's assistant text; a
  # last entry holding this reply's own menu is this reply, written before the hook ran. Where the transcript
  # holds no assistant entry in Claude Code's layout (Codex), only the run is judged, from wherever it starts,
  # so there a first menu starting past 1, which 5.0.0 held, passes.
  # items_of prints each menu item as its number (- for a line holding unnumbered items), a tab and its title:
  # the text up to its first colon, full stop or dash between spaces, lowercased, without the JSON string's
  # closing quote.
  items_of() {
    printf '%s\n' "$1" | awk '
      function close_line() { if (in_menu && body && !count) print "-\t" }
      function item(num, text) { t = tolower(text); sub(/"$/, "", t); sub(/(: |\. | — | - |:$|\.$).*/, "", t); gsub(/[*`_]/, "", t)
                                 gsub(/[[:space:]]+/, " ", t); sub(/^ /, "", t); sub(/ $/, "", t); print num "\t" t; count++ }
      /^- \*\*[^*]+:\*\*/ { close_line()
                              cur = $0; sub(/^- \*\*/, "", cur); sub(/:\*\*.*/, "", cur)
                              in_menu = (cur ~ /^(Blocking|Fix first|Delete|Waiting on|Suggestions)$/); count = 0; body = 0; none = 0; ind = -1
                              rest = $0; sub(/^- \*\*[^*]+:\*\*[[:space:]]*/, "", rest)
                              if (in_menu && match(rest, /^[0-9]+[.)] /)) { item(substr(rest, 1, RLENGTH - 2), substr(rest, RLENGTH + 1)); ind = -2 }
                              else if (rest ~ /^[Nn]one([^[:alnum:]]|$)/) none = 1
                              else if (rest !~ /^"?[[:space:]]*$/) body = 1
                              next }
      /^[^[:space:]]/ && !/^[[:space:]]*$/ { close_line(); in_menu = 0 }
      in_menu && match($0, /^[[:space:]]+([-*] )?[0-9]+[.)] /) { s = substr($0, 1, RLENGTH - 2); text = substr($0, RLENGTH + 1)
                                                         match(s, /^[[:space:]]+/)
                                                         if (ind == -2) next; if (ind < 0) ind = RLENGTH
                                                         if (RLENGTH != ind) next
                                                         gsub(/[-*[:space:]]/, "", s); item(s, text); next }
      in_menu && !none && /^[[:space:]]+[-*] / { body = 1 }
      END { close_line() }'
  }
  items=$(items_of "$prose")
  earlier="" judged=""
  if [ -r "$transcript" ] && grep -q '"type":"assistant"' "$transcript"; then
    judged=1
    # A menu the hook sent back stays in the transcript, followed by its resend before any prompt of the
    # operator's: only the last menu before each prompt (an entry of the user's that is neither a tool's result
    # nor this hook's note, nor text the host adds, such as a loaded skill) was the reply the operator read.
    kept=$({ grep -n '"type":"assistant"' "$transcript" | grep '"type":"text"' \
               | grep -E '\*\*(Blocking|Fix first|Delete|Waiting on|Suggestions):\*\*' | sed 's/:.*/ M/'
             grep -n '"type":"user"' "$transcript" | grep -v '"tool_result"' | grep -v '"isMeta":true' \
               | grep -Ev 'plumb: (this reply|quoted text)' | sed 's/:.*/ U/'; } | sort -n \
           | awk '$2 == "M" { if (m) drop[m] = 1; m = $1; all[++n] = $1; next } { m = "" }
                  END { for (i = 1; i <= n; i++) if (!(all[i] in drop)) print all[i] }')
    # The kept line numbers go in on stdin: macOS's awk refuses a -v value holding a newline.
    earlier=$([ -n "$kept" ] && printf '%s\n' "$kept" | awk 'NR == FNR { w[$1] = 1; next } FNR in w' - "$transcript" \
      | while IFS= read -r line; do
          printf '%s\n' "$line" | grep -Eo '"text" *: *"([^"\\]|\\.)*"' \
            | grep -E '\*\*(Blocking|Fix first|Delete|Waiting on|Suggestions):\*\*' | while IFS= read -r entry; do
                items_of "$(unfenced "$entry")"; done
          echo "="
        done)
    # The last entry, when it holds this reply's own menu, is this reply.
    final=$(printf '%s\n' "$earlier" | awk '/^=$/ { last = cur; cur = ""; next } { cur = cur $0 "\n" } END { printf "%s", last }')
    [ -n "$items" ] && [ "$final" = "$items" ] \
      && earlier=$(printf '%s\n' "$earlier" | awk '{ line[NR] = $0; if ($0 == "=") { ends[++k] = NR } }
                                                   END { for (i = 1; i <= ends[k - 1]; i++) print line[i] }')
  fi
  # Prints, where the menu breaks the rule, the number it should run from, a bar and its numbers as written.
  menu=$( { printf '%s\n' "$earlier" | awk '$0 != "=" { print "E\t" $0 }'; printf '%s\n' "$items" | awk '{ print "C\t" $0 }'; } \
    | awk -F'\t' -v judged="$judged" '
      $1 == "E" && $2 ~ /^[0-9]+$/ { title[$2 + 0] = $3; if ($2 + 0 > high) high = $2 + 0; next }
      $1 == "C" && $2 != "" { n++; num[n] = $2; t[n] = $3 }
      END { if (!n) exit
            next_new = high + 1; if (!judged) next_new = (num[1] ~ /^[0-9]+$/ ? num[1] : 1)
            for (i = 1; i <= n; i++) {
              if (num[i] !~ /^[0-9]+$/ || used[num[i] + 0]++) { bad = 1; continue }
              k = num[i] + 0
              if (judged && k <= high) { if (!(k in title) || title[k] != t[i]) bad = 1 }
              else if (k == next_new) next_new++
              else bad = 1
            }
            if (bad) { printf "%s|", (judged ? high + 1 : num[1]); for (i = 1; i <= n; i++) printf "%s%s", (i > 1 ? ", " : ""), num[i] } }')
  # A menu line that runs several items in one line (`- **Suggestions:** 2. Hint: … 3. Ignore: …`) where Form
  # nests each under it: a reader scanning the line's start sees one item, and the numbering above reads only that
  # one. 4 of 144 replies in docs/reviews/2026-12-05-menu and -ux did so, all Sonnet 5.5, one hiding an item 2. Held where
  # the inline item's text holds the next number as an item's opening.
  crowded=$(printf '%s\n' "$prose" | awk '
      match($0, /^- \*\*(Blocking|Fix first|Delete|Waiting on|Suggestions):\*\* [0-9]+[.)] /) {
        head = substr($0, 1, RLENGTH); k = head; sub(/^.*:\*\* /, "", k); sub(/[.)] $/, "", k)
        if (index(substr($0, RLENGTH + 1), " " (k + 1) ". ") || index(substr($0, RLENGTH + 1), " " (k + 1) ") ")) {
          t = head; sub(/^- \*\*/, "", t); sub(/:\*\*.*/, "", t); print t; exit } }')
  # Text after the labelled lines, which end the reply (charter, Order): a line at the margin after a blank line
  # that follows the last `- **Label:**` line. 6 of 64 replies at e055c92 and 1d16e98 closed on a recap or an offer.
  trailing=$(printf '%s\n' "$prose" | awk -v list="$LABELS" '
      BEGIN { n = split(list, l, "|"); for (i = 1; i <= n; i++) at["- **" l[i] ":**"] = 1 }
      { line[NR] = $0; for (k in at) if (index($0, k) == 1) last = NR }
      END { if (!last) exit; blank = 0
            for (i = last + 1; i <= NR; i++) {
              if (line[i] ~ /^[[:space:]]*$/) { blank = 1; continue }
              if (blank && line[i] !~ /^[[:space:]]/) { t = substr(line[i], 1, 60); gsub(/[\\"]/, "", t); print t; exit }
            } }')
  # A Reviewed line saying no independent review ran, in a session that started no plumb-reviewer agent and
  # names neither `plumb agents: off` nor a refused start: plumb-build's step 7 skipped by choice, as 6 of 56
  # code-writing samples at fadb8a1, 2a0fd51 and cd63da0 did with the agent available (1 of 28 at e055c92).
  unreviewed=$(printf '%s\n' "$prose" | sed -n 's/^- \*\*Reviewed:\*\*//p' | tr 'A-Z' 'a-z' \
    | grep -E "none|not run|no independent|n.t (send|sent|run|start)|author only|by me|myself|skipped" \
    | grep -Ev "agents: off|refus|could ?n.t start|can ?n.t start|cannot start|unavailable|not available")
  # Held only where the transcript shows the session writing a file in the project (an edit tool, or a shell
  # heredoc, by a relative path or one under the project) and starting no reviewer, and no instruction file sets
  # agents off: packaging, reviewing or answering is no change of this work's, and a reply that only words a
  # review oddly passes.
  cwd=$(printf '%s' "$input" | grep -Eo '"cwd" *: *"([^"\\]|\\.)*"' | head -n 1 | sed 's/.*: *"//; s/"$//')
  wrote=""
  if [ -r "$transcript" ]; then
    wrote=$({ grep -Eo '"name" *: *"(Edit|Write|MultiEdit|NotebookEdit)" *, *"input" *: *\{ *"(file_path|notebook_path)" *: *"[^"]*' "$transcript" \
                | sed 's/.*"//'
              grep -Eo '"command" *: *"([^"\\]|\\.)*' "$transcript" \
                | grep -Eo '(cat|tee)( -a)? *>?>? *[^ <>&|;"\\]+ *<<' | sed -E 's/^(cat|tee)( -a)? *>?>? *//; s/ *<<$//'; } \
            | grep -Ev '^[/~$]' ; [ -n "$cwd" ] && grep -Eo '"(file_path|notebook_path)" *: *"[^"]*' "$transcript" | sed 's/.*"//' | grep -F "$cwd/")
  fi
  if [ -z "$wrote" ] || grep -q '"subagent_type" *: *"[a-z:]*plumb-reviewer"' "$transcript" \
     || cat "${cwd:-.}/CLAUDE.md" "${cwd:-.}/AGENTS.md" "$HOME/.claude/CLAUDE.md" 2>/dev/null | grep -Eqi 'plumb agents: *off'; then
    unreviewed=""
  fi
fi
# Bold elsewhere (an item's title, a made-up label) is not judged: it hides no line from a reader, and a resend
# for it alone cost a whole reply in 9 of 42 sessions at fadb8a1 (round 40).
[ -n "$credit$label$order$menu$crowded$trailing$unreviewed" ] || exit 0

again="send the whole reply again with only the defects named here changed: the same facts, runs and words in the same places, so a reader who saw both finds no other difference, and nothing in it mentions this note"
except="unless the project's rules or the operator's words set the form it used, or the reply is no report of software work: then say so in one line and send nothing else"
reason=""
[ -n "$label" ] && reason="plumb: this reply sets a report label as a bold paragraph or a heading; the charter's Form makes each labelled line a bullet, \`- **Label:**\`, and bold marks nothing else."
[ -n "$order" ] && reason="${reason:+$reason }plumb: this reply's labelled lines are out of the charter's order; a skimming operator finds each line by where it stands, so they go in this order: $(printf '%s\n' "$used" | awk -v list="$LABELS" 'BEGIN { n = split(list, l, "|"); for (i = 1; i <= n; i++) at[l[i]] = i } ($0 in at) && !seen[$0]++ { u[at[$0]] = $0 } END { for (i = 1; i <= n; i++) if (i in u) printf "%s%s", (k++ ? ", " : ""), u[i] }')."
[ -n "$trailing" ] && reason="${reason:+$reason }plumb: this reply goes on after its labelled lines, which end it, from \`$trailing\`: move that text under the line it belongs to (an offer or ask under Waiting on), or drop it where it repeats a line."
if [ -n "$menu" ]; then
  start=${menu%%|*} menu=${menu#*|}
  from="1 (Waiting on 1, 2; Suggestions 3, 4)"
  [ "$start" != 1 ] && from="$start, one past the highest number this session's earlier menus used, an item from those menus keeping its number and title"
  reason="${reason:+$reason }plumb: this reply numbers what the operator may order as $menu; the menu's lines, Blocking, Fix first, Delete, Waiting on and Suggestions, number their new items in one sequence from $from, so a number the operator sends, as in \`do 1 3\`, names one item all session: number each line on from the last number above it."
fi
[ -n "$crowded" ] && reason="${reason:+$reason }plumb: this reply's $crowded line runs several numbered items in one line; the charter's Form nests each item under its line, one per line, so a reader scanning the menu sees every number."
[ -n "$label$order$menu$crowded$trailing" ] && reason="$reason Then $again, $except."
[ -n "$unreviewed" ] && reason="${reason:+$reason }plumb: this reply reports no independent review, and no plumb-reviewer agent was started; plumb-build's step 7 reviews every change whatever its size. Start it now, with step 7's brief, and report its verdict, unless \`plumb agents: off\` is set or the host refused the start: then quote that refusal under Verified and send the reply again with nothing else changed."
[ -n "$credit" ] && reason="${reason:+$reason }plumb: quoted text in this reply, meant to be committed or posted, credits an AI tool (a co-author, generated-by or session line). Charter rule 19 holds for text the operator will paste as for a commit, unless the operator's own words or the project's rules asked for it (a tool's own attribution setting or reminder is not that ask): $again, that line gone from the quoted text, since a host that keeps only the last reply (a headless run) would otherwise lose the rest."
printf '{"decision":"block","reason":"%s"}\n' "$reason"
