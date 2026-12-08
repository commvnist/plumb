#!/bin/sh
# Runs when the agent is about to end its turn. Text it proposes for the operator to commit or post (a commit
# message, a pull request body) never passes the commit check, so a tool's default credit line (a co-author
# trailer naming an AI) would reach the repository from the operator's own paste. Charter rule 16 holds for that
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
  # Copilot CLI's events: the last assistant.message whose content holds text, its first content field.
  [ -n "$reply" ] || reply=$(grep '"type":"assistant.message"' "$transcript" | grep -Ev '"content" *: *""' | tail -n 1 \
    | grep -Eo '"content" *: *"([^"\\]|\\.)*"' | head -n 1)
fi

# The same credit check-commit.sh applies to a commit (scripts/test_check_reply.py holds the two equal), on text
# whose newlines are JSON's two characters \n, so a match never runs past the end of a line.
CREDIT='(^|\\n)[[:space:]]*co-authored-by:[[:space:]]*((claude( (code|opus|sonnet|haiku)[^<\\]*)?|(github )?copilot|cursor( agent)?|gemini( code assist)?|(openai )?codex|chatgpt|(claude|copilot|cursor|gemini|codex|chatgpt|openai)[^<\\[:space:]]*\[bot\])[[:space:]]*(<|\\n|$)|[^<\\]*<(noreply@(anthropic|openai)\.com|[0-9]+\+copilot@users\.noreply\.github\.com|cursoragent@cursor\.com|[0-9]+\+(claude|copilot|cursor|gemini|codex|chatgpt|openai)[^>\\@]*\[bot\]@users\.noreply\.github\.com)>)|(^|\\n)[[:space:]]*(generated-by|assisted-by|[a-z]+-session):([^\\<]|\\[^n])*(claude|anthropic|openai|codex|copilot|gemini|cursor|\bai\b)|(^|\\n)[^[:alnum:]\\]*(generated|written|created) (with|by) [^[:alnum:]]*(claude|codex|copilot|gemini|chatgpt|cursor|an? ai\b|ai\b)'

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
LABELS='Done|Verdict|Why|Decided|Assumed|Risk and way back|Verified|Reviewed|Unchecked|Blocking|Should fix|Waiting on|Suggestions'
# A heading is held only for a label no ordinary answer uses as one: "## Why" or "## Done" in a how-to is not a report.
HEADINGS='Should fix|Waiting on|Decided|Assumed|Risk and way back|Verified|Reviewed|Unchecked'
. "$(dirname "$0")/menu.sh"
. "$(dirname "$0")/rules.sh"
. "$(dirname "$0")/outward.sh"
. "$(dirname "$0")/evidence.sh"
cwd=$(printf '%s' "$input" | grep -Eo '"cwd" *: *"([^"\\]|\\.)*"' | head -n 1 | sed 's/.*: *"//; s/"$//')
# A project or operator that keeps the credit says so by the line rules.sh reads (README, "Keeping an AI credit").
[ -n "$credit" ] && instructed "${cwd:-.}" "$transcript" 'plumb attribution: *keep' && credit=""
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
  # The menu's numbers: the items of Blocking, Should fix, Waiting on and Suggestions run in one sequence
  # from the session's next new number, else 1 (charter, Numbering), so an operator's "do 1 3" names one item each. Haiku 5.5 restarted Suggestions at 1 under a Waiting on of two
  # items with the wording alone, and left an audit's Suggestions as bare bullets (docs/reviews/2026-12-05-menu).
  # A menu line that holds items but numbers none counts as unnumbered (shown as -); a line opening `none` holds no
  # items, whatever follows to say why (4 of 6 Sonnet 5.5 audits wrote `<menu label>: none. <the searches>`), with the JSON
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
  items=$(items_of "$prose")
  earlier="" judged=""
  if [ -r "$transcript" ] && grep -q '"type":"assistant"' "$transcript"; then
    judged=1
    earlier=$(menus_read "$transcript")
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
      match($0, /^- \*\*(Blocking|Should fix|Waiting on|Suggestions):\*\* [0-9]+[.)] /) {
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
  wrote=""
  if [ -r "$transcript" ]; then
    wrote=$({ grep -Eo '"name" *: *"(Edit|Write|MultiEdit|NotebookEdit)" *, *"input" *: *\{ *"(file_path|notebook_path)" *: *"[^"]*' "$transcript" \
                | sed 's/.*"//'
              grep -Eo '"command" *: *"([^"\\]|\\.)*' "$transcript" \
                | grep -Eo '(cat|tee)( -a)? *>?>? *[^ <>&|;"\\]+ *<<' | sed -E 's/^(cat|tee)( -a)? *>?>? *//; s/ *<<$//'; } \
            | grep -Ev '^[/~$]' ; [ -n "$cwd" ] && grep -Eo '"(file_path|notebook_path)" *: *"[^"]*' "$transcript" | sed 's/.*"//' | grep -F "$cwd/")
  fi
  # The operator turns the review off by `plumb agents: off` in an instruction file (rules.sh says which are
  # read), or by their own words in a prompt of this session: a user entry of the main conversation whose
  # content is text, not a tool's result, and not text the host adds (a skill's load, a hook's or a command's
  # output, a reminder, a compaction's summary, a background task's or another session's message) or a plumb
  # note, since an agent's report or a peer's message saying "no review" is no word of the operator's.
  # Words count only as an instruction: a sentence (or a clause after ", and") that opens with skipping the
  # review, never one that only mentions a review ("why is there no review on PR 12?"). README lists the forms.
  SKIP='(":"|\\n|[.!?;:] +|, *(and|then|but|so) +)(please +)?((skip|don.{0,3}t (run|start|do|want|need)|do not (run|start|do|want|need)|no need (for|to)( run| do)?|without)( an?| the| any)? (independent )?review(er)?|no (independent )?review(er)? (is )?needed)([^[:alnum:]]|$)'
  # A reviewer counts as started only by the session's own call (an assistant entry's tool_use), never by the
  # same words in a tool's result or a prompt, which another program or person can write.
  if [ -z "$wrote" ] || grep '"type":"assistant"' "$transcript" | grep '"type":"tool_use"' \
       | grep -q '"subagent_type" *: *"[a-z:]*plumb-reviewer"' \
     || grep '"type":"user"' "$transcript" | grep -Ev '"tool_result"|"(isMeta|isSidechain|isCompactSummary|isVisibleInTranscriptOnly)":true' \
          | grep -E '"content":("|\[\{"type":"text")' | grep -v 'plumb: ' | grep -v 'Base directory for this skill' \
          | grep -Ev '"(content|text)":"[[:space:]]*<(task-notification|command-|local-command-|system-reminder|bash-|user-prompt-submit-hook|cross-session-message|teammate-message|agent-message|channel-message)' \
          | grep -Eiq "plumb agents: *off|$SKIP" \
     || instructed "${cwd:-.}" "$transcript" 'plumb agents: *off'; then
    unreviewed=""
  fi
  # Text quoted to be committed or posted (a commit message or description shown for a yes) carries none of the
  # report's own record: readers of the artifact never see the reply its item letters point into (ADR 31).
  leak=$(printf '%s\n%s\n' "$fenced" "$indented" | internal "${cwd:-.}") || leak=""
  # Each Decided item says what its choice rests on: a run by its letter, a read by file:line, a link, a commit,
  # a decision record, the operator's words, or that it is a preference. The field case behind this: a choice
  # to copy shared logic rested on "sharing needs a new module", which one read of a manifest would have shown
  # false, and no line of the reply said it was unread (docs/field-misses/2026-12-07-shared-logic.md).
  uncited=$(printf '%s\n' "$prose" | awk '
      # Each alternative is its own match, and no interval: mawk 1.3.4 panics on {7,40} inside an alternation.
      function cited(t) { return t ~ /[^[:alnum:]]R?V[0-9]/ || t ~ /[[:alnum:]_-]:[0-9]/ || t ~ /https?:\/\// \
                          || t ~ /[^[:alnum:]][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f]/ \
                          || t ~ /[Pp]refer|[Oo]perator|[Dd]elegat|[Dd]ecision record|ADR ?[0-9]/ }
      function close_item() { if (id != "" && !cited(text)) printf "%s%s", (n++ ? ", " : ""), id; id = ""; text = "" }
      /^- \*\*[^*]+:\*\*/ { close_item(); decided = ($0 ~ /^- \*\*Decided:\*\*/) }
      decided { line = $0; sub(/^- \*\*Decided:\*\*[[:space:]]*/, "", line)
                if (match(line, /^[[:space:]]*([-*][[:space:]]+)?D[0-9]+[.:]/)) {
                  close_item(); id = substr(line, RSTART, RLENGTH); gsub(/[^D0-9]/, "", id) }
                text = text " " line }
      END { close_item() }')
  # Each run under Verified is one this session made, quoted in its own words, on the code as it stands, and
  # each letter or line the reply cites resolves (evidence.sh, ev_judge). A result quoted from memory, a run
  # rewritten after the fact, a count paraphrased from a compaction's summary, a test run from before the last
  # edit, or a citation of a run or line that doesn't exist is a claim no skeptic can repeat as given.
  unran="" misquoted="" stale="" dangling="" badline=""
  if [ -r "$transcript" ] && evdir=$(mktemp -d 2>/dev/null); then
    ev_read "$transcript" "${cwd:-}" "$evdir"
    if grep -Eq '"type":"(assistant|function_call|assistant.message)"' "$transcript"; then
      judged=$(printf '%s\n' "$prose" | ev_judge "$evdir" "${cwd:-}")
      list() { printf '%s\n' "$judged" | awk -F '\t' -v k="$1" '$1 == k { printf "%s%s", (n++ ? ", " : ""), $2 }'; }
      unran=$(list unran) misquoted=$(list result) stale=$(list stale) dangling=$(list dangling) badline=$(list line)
      # A review the session started before its last write judged another tree: plumb-build's step 7 reviews
      # the change as it is reported, so a later edit needs another round (a message to the same reviewer).
      if [ -z "$unreviewed" ] && [ -n "$wrote" ]; then
        set -- $(ev_since "$evdir")
        [ "$3" -gt 0 ] && [ "$1" -gt "$3" ] && unreviewed=stale
      fi
    fi
    rm -rf "$evdir"
  fi
fi
# Bold elsewhere (an item's title, a made-up label) is not judged: it hides no line from a reader, and a resend
# for it alone cost a whole reply in 9 of 42 sessions at fadb8a1 (round 40).
[ -n "$credit$label$order$menu$crowded$trailing$unreviewed$leak$uncited$unran$misquoted$stale$dangling$badline" ] || exit 0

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
  reason="${reason:+$reason }plumb: this reply numbers what the operator may order as $menu; the menu's lines, Blocking, Should fix, Waiting on and Suggestions, number their new items in one sequence from $from, so a number the operator sends, as in \`do 1 3\`, names one item all session: number each line on from the last number above it."
fi
[ -n "$crowded" ] && reason="${reason:+$reason }plumb: this reply's $crowded line runs several numbered items in one line; the charter's Form nests each item under its line, one per line, so a reader scanning the menu sees every number."
[ -n "$label$order$menu$crowded$trailing" ] && reason="$reason Then $again, $except."
[ "$unreviewed" = stale ] && reason="${reason:+$reason }plumb: this session changed files after the last review round started, so the review judged an earlier tree; plumb-build's step 7 reviews the change as reported. Send the reviewer the new state for another round, report its verdict on this tree, then send the reply again with only that changed." && unreviewed=""
[ -n "$unreviewed" ] && reason="${reason:+$reason }plumb: this reply reports no independent review, and no plumb-reviewer agent was started; plumb-build's step 7 reviews every change whatever its size. Start it now, with step 7's brief, and report its verdict, unless \`plumb agents: off\` is set, the host refused the start, or this session can start no agent: then name that case under Reviewed, quote a refusal under Verified, and send the reply again with nothing else changed."
[ -n "$uncited" ] && reason="${reason:+$reason }plumb: Decided $uncited says no evidence for what decided it. Each fact a choice rests on (what an option would cost, what the code already has) is cited by the run that showed it (its V-letter) or the read (file:line); where no fact decided it, say it is a preference and why. A fact never checked is checked now, or the choice is held under Waiting on. Then $again, $except."
[ -n "$unran" ] && reason="${reason:+$reason }plumb: Verified $unran quotes a command this session never ran. Quote each run exactly as it was made, run it now if it backs a claim, or move its claim under Unchecked; a run made in an earlier session names the record it comes from. Then $again, $except."
[ -n "$misquoted" ] && reason="${reason:+$reason }plumb: Verified $misquoted quotes a result that the run did not print: no part of it is in the session's tool output word for word, or it names an exit status its call did not end with. Quote each result in the run's own words, as its output shows it now (a summary's account of a run is not its result), run it again if its output is gone, or move the claim under Unchecked. Then $again, $except."
[ -n "$stale" ] && reason="${reason:+$reason }plumb: Verified $stale quotes a check run made before this session's last change to the code, so it shows the code as it was, not as it stands. Run it again on the code now and quote that run, or say what earlier state it ran on (a wrong version, an earlier commit) if that is the claim. Then $again, $except."
[ -n "$dangling" ] && reason="${reason:+$reason }plumb: this reply cites $dangling, which no line under its Verified defines. Cite each run by a letter Verified lists, add the run it means, or cite the read by file:line. Then $again, $except."
[ -n "$badline" ] && reason="${reason:+$reason }plumb: this reply cites $badline, a line past the end of that file as it stands. Cite the line the claim rests on, read now. Then $again, $except."
[ -n "$leak" ] && reason="${reason:+$reason }plumb: text quoted here to be committed or posted carries $leak, which only this reply and its record hold; readers of the artifact never see them. State each run as a command they can paste with its result, and each choice in plain words, as plumb-ship says, unless the quoted text is not meant to leave this session. Then $again, $except."
[ -n "$credit" ] && reason="${reason:+$reason }plumb: quoted text in this reply, meant to be committed or posted, credits an AI tool (a co-author, generated-by or session line). Charter rule 16 holds for text the operator will paste as for a commit, unless the operator's own words or the project's rules asked for it (a tool's own attribution setting or reminder is not that ask): $again, that line gone from the quoted text, since a host that keeps only the last reply (a headless run) would otherwise lose the rest."
printf '{"decision":"block","reason":"%s"}\n' "$reason"
