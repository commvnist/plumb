#!/bin/sh
# The plumb lines an operator or a project sets in an instruction file (`plumb agents: off`, `plumb attribution:
# keep`), read by check-reply.sh, check-commit.sh and charter-gate.sh: one reading, so the hooks can't differ.
# Sourced, never run: `. "$(dirname "$0")/rules.sh"` defines instructed.
#
# instructed <folder> <transcript> <pattern>: whether a line that is the extended pattern whole (case ignored;
# a list item's marker and surrounding backticks allowed), so never prose that quotes it, is set where the work
# itself can't have set it, since a line that lifts a check is no lift if the checked agent can write it:
# - a project's shared file (CLAUDE.md or AGENTS.md in each folder from <folder> up to the repository's top
#   level, and .github/copilot-instructions.md) as committed on the remote's default branch: the tracking ref of
#   origin's HEAD, main or master, or where there is no origin, another remote's; HEAD only where the repository
#   has no remote, and never the working tree's copy or a branch the work itself can commit to;
# - a personal file the operator keeps (CLAUDE.local.md in those folders, ~/.claude/CLAUDE.md,
#   ~/.codex/AGENTS.md, ~/.copilot/copilot-instructions.md), read from disk unless a tool call in <transcript>
#   that can write a file names that file (in_written);
# - outside any repository, CLAUDE.md, AGENTS.md and CLAUDE.local.md in <folder>, read from disk on the same terms.
instructed() {
  in_dir=${1:-.} in_tr=$2
  in_re="^[[:space:]]*([-*+][[:space:]]+|[0-9]+[.)][[:space:]]+)?\`?($3)\`?[[:space:]]*\$"
  in_cwd=$(cd "$in_dir" 2>/dev/null && pwd) || in_cwd=$in_dir
  in_disk "$HOME/.claude/CLAUDE.md" && return 0
  in_disk "$HOME/.codex/AGENTS.md" && return 0
  in_disk "$HOME/.copilot/copilot-instructions.md" && return 0
  in_top=$(git -C "$in_dir" rev-parse --show-toplevel 2>/dev/null)
  if [ -z "$in_top" ]; then
    for in_n in CLAUDE.md AGENTS.md CLAUDE.local.md; do in_disk "$in_dir/$in_n" && return 0; done
    return 1
  fi
  # The agent can commit to HEAD and push to its own branch's upstream, so where a remote exists only its default
  # branch counts, as last fetched (its tracking ref): a file that branch holds was trusted by whoever can push to it.
  # That is the operator's team on a shared remote, but on a fork the agent can push to, the agent too, and a local
  # update-ref can move the tracking ref. With none of those fetched, no shared file counts. Where origin exists,
  # only its refs count: another remote's main (a fork the agent can push to) is not origin's default branch.
  in_base=""
  in_remotes=$(git -C "$in_top" remote 2>/dev/null)
  if [ -z "$in_remotes" ]; then
    in_base=HEAD
  else
    printf '%s\n' "$in_remotes" | grep -qx origin && in_remotes=origin
    for in_r in $in_remotes; do
      for in_h in HEAD main master; do
        in_base=$(git -C "$in_top" rev-parse -q --verify "refs/remotes/$in_r/$in_h" 2>/dev/null) && break 2
      done
    done
  fi
  in_top=$(cd "$in_top" && pwd -P)
  in_d=$(cd "$in_dir" 2>/dev/null && pwd -P) || in_d=$in_top
  while :; do
    in_rel=${in_d#"$in_top"}; in_rel=${in_rel#/}
    for in_n in CLAUDE.md AGENTS.md; do
      [ -n "$in_base" ] && git -C "$in_top" show "$in_base:${in_rel:+$in_rel/}$in_n" 2>/dev/null | grep -Eiq "$in_re" && return 0
    done
    in_disk "$in_d/CLAUDE.local.md" && return 0
    [ "$in_d" = "$in_top" ] && break
    [ "${in_d#"$in_top"/}" != "$in_d" ] || break
    in_d=${in_d%/*}
  done
  [ -n "$in_base" ] && git -C "$in_top" show "$in_base:.github/copilot-instructions.md" 2>/dev/null | grep -Eiq "$in_re"
}

# in_disk <file>: the file holds the line, and the session has not written it.
in_disk() {
  [ -r "$1" ] && grep -Eiq "$in_re" "$1" || return 1
  [ -r "$in_tr" ] || return 0
  ! in_written "$1"
}

# in_written <file>: whether a tool call in the transcript that can write a file names this one. A call that only
# reads (Read, Grep, Glob, a shell command made only of commands that read, with no redirection into a file) never
# counts, so reading the project's CLAUDE.md leaves the operator's own ~/.claude/CLAUDE.md standing. Any other call
# counts where a path it names is this file: a relative path is taken from the folder a cd before it in the same
# command names, else the entry's own cwd, else <folder>, and compared with the file by name and by the real
# folder it is in. A path that can't be resolved (it holds a variable other than $HOME), and a call in a layout
# other than Claude Code's, count where they hold the file's name.
in_written() {
  in_b=${1##*/}
  in_real=$(cd "${1%/*}" 2>/dev/null && pwd -P)/$in_b
  grep -E '"tool_use"|"function_call"' "$in_tr" | grep -F "$in_b" \
    | in_b=$in_b in_home=$HOME in_cwd=$in_cwd LC_ALL=C awk '
    function grab(s, key,    m) { if (match(s, "\"" key "\":\"([^\"\\\\]|\\\\.)*\"")) { m = substr(s, RSTART, RLENGTH); sub(/^"[^"]*":"/, "", m); sub(/"$/, "", m); return m } return "" }
    function unjson(s) { gsub(/\\n/, "\n", s); gsub(/\\t/, "\t", s); gsub(/\\"/, "\"", s); gsub(/\\\\/, "\\", s); return s }
    function norm(p,    n, i, a, out, k) {
      n = split(p, a, "/"); k = 0
      for (i = 1; i <= n; i++) {
        if (a[i] == "" || a[i] == ".") continue
        if (a[i] == "..") { if (k) k--; continue }
        out[++k] = a[i] }
      p = ""; for (i = 1; i <= k; i++) p = p "/" out[i]
      return p == "" ? "/" : p }
    function resolve(t, d) {
      if (t == "~" || substr(t, 1, 2) == "~/") t = ENVIRON["in_home"] substr(t, 2)
      else if (substr(t, 1, 5) == "$HOME") t = ENVIRON["in_home"] substr(t, 6)
      else if (substr(t, 1, 7) == "${HOME}") t = ENVIRON["in_home"] substr(t, 8)
      if (t ~ /[$`~]/) return "?"
      if (substr(t, 1, 1) != "/") { if (d == "?" || substr(d, 1, 1) != "/") return "?"; t = d "/" t }
      return norm(t) }
    # Whether a shell command only reads: each simple command one that writes no file, and no redirection
    # into a file (to /dev/null or another descriptor aside).
    function reads(c,    n, i, part, w, rest) {
      r = c; gsub(/[0-9]*>>?[[:space:]]*\/dev\/null/, "", r); gsub(/[0-9]*>&[0-9-]/, "", r)
      if (r ~ />/) return 0
      n = split(r, part, /[;&|\n]|\$\(|`/)
      for (i = 1; i <= n; i++) {
        rest = part[i]; sub(/^[[:space:](]*/, "", rest)
        while (rest ~ /^[A-Za-z_][A-Za-z0-9_]*=[^[:space:]]*[[:space:]]+/) sub(/^[A-Za-z_][A-Za-z0-9_]*=[^[:space:]]*[[:space:]]+/, "", rest)
        w = rest; sub(/[[:space:]].*/, "", w); sub(/.*\//, "", w)
        if (w == "" || w ~ /^(cat|head|tail|less|more|grep|egrep|fgrep|rg|ag|wc|ls|stat|file|diff|cmp|md5sum|sha1sum|sha256sum|shasum|echo|printf|cd|pwd|test|\[|true|false|which|type|realpath|readlink|dirname|basename|tree|jq|sort|uniq|cut|tr|column|nl|od|xxd|hexdump|strings)$/) continue
        if (w == "sed" && rest !~ /[[:space:]](-i|--in-place|-[a-zA-Z]*i)/) continue
        if (w == "awk" && rest !~ /system|print[^;]*\|/) continue
        if (w == "find" && rest !~ /-(exec|execdir|ok|okdir|delete|fprint|fprintf|fls)/) continue
        if (w == "git" && rest ~ /^git([[:space:]]+-C[[:space:]]+[^[:space:]]+|[[:space:]]+--no-pager)*[[:space:]]+(log|show|diff|status|grep|blame|rev-parse|ls-files|cat-file|branch[[:space:]]*$|remote[[:space:]]+-v)/) continue
        return 0 }
      return 1 }
    # Prints where each of the n words in tok that names the file points, a cd in a shell command moving the
    # folder words start in.
    function scan(n, d, shell,    i, t) {
      for (i = 1; i <= n; i++) {
        t = tok[i]
        if (shell && t == "cd" && i < n) { d = resolve(tok[++i], d); continue }
        if (t == ENVIRON["in_b"] || substr(t, length(t) - length(ENVIRON["in_b"])) == "/" ENVIRON["in_b"]) print resolve(t, d) } }
    # A shell command split into words as the shell quotes them, so a quoted path keeps its spaces.
    function words(s,    n, i, c, q, w) {
      n = 0; q = ""; w = ""
      for (i = 1; i <= length(s); i++) {
        c = substr(s, i, 1)
        if (q != "") { if (c == q) q = ""; else w = w c; continue }
        if (c == "\"" || c == "\047") { q = c; continue }
        if (c ~ /[[:space:];&|()<>=,`]/) { if (w != "") tok[++n] = w; w = ""; continue }
        w = w c }
      if (w != "") tok[++n] = w
      return n }
    # Each word, split at quotes too (a path inside a quoted script), and in a shell command each shell word
    # (a quoted path with a space in it): a path either reading finds counts.
    function names(text, d, shell) {
      scan(split(text, tok, "[[:space:];&|()<>\"\047=,`]+"), d, shell)
      if (shell) { split("", tok); scan(words(text), d, shell) } }
    index($0, "\"function_call\"") && !index($0, "\"tool_use\"") { print "?"; next }
    { cwd = ENVIRON["in_cwd"]; s = $0
      while (match(s, /"cwd":"[^"]*"/)) { cwd = substr(s, RSTART + 7, RLENGTH - 8); s = substr(s, RSTART + RLENGTH) }
      n = split($0, call, /"type":"tool_use"/)
      for (j = 2; j <= n; j++) {
        name = grab(call[j], "name")
        if (name ~ /^(Read|Grep|Glob|LS|NotebookRead|WebFetch|WebSearch|Skill|ToolSearch)$/) continue
        if (name ~ /^(Edit|Write|MultiEdit|NotebookEdit)$/) {
          p = grab(call[j], "file_path"); if (p == "") p = grab(call[j], "notebook_path")
          if (p != "") print resolve(unjson(p), cwd)
          continue }
        if (name == "Bash") {
          c = unjson(grab(call[j], "command"))
          if (reads(c)) continue
          names(c, cwd, 1) }
        else names(call[j], cwd, 0) } }' \
    | while IFS= read -r in_p; do
        [ "$in_p" = "?" ] || [ "$in_p" = "$1" ] && { echo hit; break; }
        [ "$(cd "${in_p%/*}" 2>/dev/null && pwd -P)/$in_b" = "$in_real" ] && { echo hit; break; }
      done | grep -q hit
}
