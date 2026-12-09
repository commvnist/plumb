#!/bin/sh
# The session's menus, read by check-reply.sh (a later reply keeps each earlier item's number and title) and
# user-prompt.sh (the agent is told them before it writes): one reading, so the two can't differ. Sourced, never
# run: `. "$(dirname "$0")/menu.sh"` defines unfenced, items_of and menus_read.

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

# items_of prints each menu item as its number (- for a line holding unnumbered items), a tab, its title, a tab,
# the title as written, a tab and its line's label. The title is the text up to its first colon, full stop or
# dash between spaces, without markup or the JSON string's closing quote; the first copy is lowercased, so a
# check compares titles whatever their case, and the second keeps the case the operator read, so a title given
# back to the agent comes back as it was written. A Closed line's items are menu items too: an item closes under
# its own number and title.
items_of() {
  printf '%s\n' "$1" | awk '
    function close_line() { if (in_menu && body && !count) print "-\t\t\t" cur }
    function item(num, text) { t = text; sub(/"$/, "", t); sub(/(: |\. | — | - |:$|\.$).*/, "", t)
                                 # Markup goes; an underscore inside a name (parse_price) stays.
                                 while (match(t, /[[:alnum:]]_[[:alnum:]]/)) t = substr(t, 1, RSTART) "\001" substr(t, RSTART + 2)
                                 gsub(/[*`_]/, "", t); gsub(/\001/, "_", t)
                               gsub(/[[:space:]]+/, " ", t); sub(/^ /, "", t); sub(/ $/, "", t); print num "\t" tolower(t) "\t" t "\t" cur; count++ }
    /^- \*\*[^*]+:\*\*/ { close_line()
                            cur = $0; sub(/^- \*\*/, "", cur); sub(/:\*\*.*/, "", cur)
                            in_menu = (cur ~ /^(Blocking|Should fix|Waiting on|Suggestions|Closed)$/); count = 0; body = 0; none = 0; ind = -1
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

# menus_read prints, for each menu the operator read in the transcript $1, its items as items_of does, then a line
# holding only `=`. A menu the end-of-turn check sent back stays in the transcript, followed by its resend before
# any prompt of the operator's: only the last menu before each prompt (an entry of the user's that is neither a
# tool's result nor that check's note, nor text the host adds, such as a loaded skill) was the reply the operator
# read. Prints nothing where the transcript holds no assistant entry in Claude Code's layout (Codex).
menus_read() {
  [ -r "$1" ] && grep -q '"type":"assistant"' "$1" || return 0
  menu_kept=$({ grep -n '"type":"assistant"' "$1" | grep '"type":"text"' \
             | grep -E '\*\*(Blocking|Should fix|Waiting on|Suggestions|Closed):\*\*' | sed 's/:.*/ M/'
           grep -n '"type":"user"' "$1" | grep -v '"tool_result"' | grep -v '"isMeta":true' \
             | grep -Ev 'plumb: (this reply|quoted text)' | sed 's/:.*/ U/'; } | sort -n \
         | awk '$2 == "M" { if (m) drop[m] = 1; m = $1; all[++n] = $1; next } { m = "" }
                END { for (i = 1; i <= n; i++) if (!(all[i] in drop)) print all[i] }')
  # The kept line numbers go in on stdin: macOS's awk refuses a -v value holding a newline.
  ( [ -n "$menu_kept" ] && printf '%s\n' "$menu_kept" | awk 'NR == FNR { w[$1] = 1; next } FNR in w' - "$1" \
    | while IFS= read -r line; do
        printf '%s\n' "$line" | grep -Eo '"text" *: *"([^"\\]|\\.)*"' \
          | grep -E '\*\*(Blocking|Should fix|Waiting on|Suggestions|Closed):\*\*' | while IFS= read -r entry; do
              items_of "$(unfenced "$entry")"; done
        echo "="
      done)
}
