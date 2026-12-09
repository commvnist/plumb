#!/bin/sh
# Gives the agent plumb's reminder and map of skills when a session starts, with the installed
# version so two versions in one session show; the reminder ends with the two rules that must bind
# before the charter loads, since every host delivers this text while a skill is only requested, and
# charter-gate.sh holds the first edit until the charter itself is loaded. After a compaction, skills
# loaded before it may be cut short or gone, so it also says to load them again. Claude Code and Codex take plain output as
# context; Copilot CLI takes only JSON with a top-level additionalContext.
here=$(dirname "$0")
input=""
[ -t 0 ] || input=$(cat)
version=$(grep -Eho '"version" *: *"[^"]*"' "$here/../.claude-plugin/plugin.json" "$here/../.codex-plugin/plugin.json" 2>/dev/null \
  | head -n 1 | sed 's/.*: *"//; s/"$//')
reminder=$(sed "1s/^The plumb plugin is installed\./The plumb plugin${version:+ $version} is installed./" "$here/session-start.md")
gitdir=$(git rev-parse --git-common-dir 2>/dev/null)
# A session started outside any repository (a host that opens the folder holding the checkouts) keeps its
# records in the repositories one level below, so those are where the notes below look.
gitdirs=$gitdir
if [ -z "$gitdir" ]; then
  gitdirs=$(for d in */; do
    [ -e "$d.git" ] && (cd "$d" && g=$(git rev-parse --git-common-dir 2>/dev/null) && cd "$g" && pwd)
  done)
fi
# Where a host refuses writes under git's directory, a record goes in the operator's own state directory instead
# (record.md), in a folder named for the repository's folder: each "<root><tab><git dir>" pair to search, split at
# a tab since a folder's name may hold a space.
statedir=${XDG_STATE_HOME:-$HOME/.local/state}
tab=$(printf '\t')
roots=$(printf '%s\n' "$gitdirs" | while IFS= read -r g; do
  [ -n "$g" ] || continue
  printf '%s\t%s\n' "$g/plumb" "$g"
  for n in "$(cd "$g/.." 2>/dev/null && pwd)" "$(cd "$g/.." 2>/dev/null && git rev-parse --show-toplevel 2>/dev/null)"; do
    [ -n "$n" ] && printf '%s\t%s\n' "${statedir%/}/plumb/records/${n##*/}" "$g"
  done
done | awk -F '\t' '!seen[$1]++')
# A record's opening lines reach the agent as context and its log as evidence, so a folder is read only where no
# one else could have written it: a real directory, not a link, owned by the operator, with nothing in it (a branch
# folder, a record) writable by a group or other user. find does not follow links below it, and a file another user
# put there can't be, since none can write. A folder skipped so is named, so a record made under a group-writable
# umask (002, Fedora's and RHEL's default) is never dropped unsaid.
# A record's file and branch name are repeated only in plain characters, so a name can't speak in plumb's voice
# (the same filter as check-commit.sh's; scripts/test_session_start.py holds the two equal); its opening lines
# lose every control character but the line break, so none can end the quote or reach the terminal.
plain() { awk '{ if ($0 !~ /^[A-Za-z0-9._\/:~-]+$/ || length($0) > 120) $0 = "a path with other characters"
    printf "%s%s", (NR > 1 ? ", " : ""), $0 }'; }
own() {
  [ -d "$1" ] && [ ! -L "$1" ] && [ -O "$1" ] && [ -z "$(find "$1" ! -type l \( -perm -0020 -o -perm -0002 \) -print 2>/dev/null | head -n 1)" ]
}
# The hooks that reset on this line count it only in an entry the host wrote, never in a tool call or its
# result, so neither reading nor running this file, nor quoting it, counts as a compaction; the source also
# splits the phrase. Copilot CLI reports no compaction to sessionStart, so there this note never fires.
if printf '%s' "$input" | grep -Eq '"source" *: *"compact"'; then
  # Any branch: HEAD may be detached (a bisect) or on another branch than the one the work is committed on.
  if [ -n "$gitdirs" ]; then
    where=$(printf '%s\n' "$roots" | awk -F '\t' '{ printf "%s%s/", (NR > 1 ? " or " : ""), $1 }')
  else
    where="plumb/ in git's common directory of the repository the work changes (none holds this directory)"
  fi
  reminder="$reminder

The conversation was just compact""ed, so plumb skills loaded before it may be cut short or gone: before anything else, read this work's record, where it keeps one (the newest file under $where, on any branch, that opens with this conversation's request), then load again the charter, unless its full text is in context now (a host may give skills back whole after a compaction), and, as each next step begins, only the plumb skills and files beside them that step's phase needs and whose full text isn't in context: not every skill the work used before. A run counts as evidence now only as that record gives it, on the tree the report will name; any other, the summary's account included, is run again or goes under Unchecked."
fi
# A record's branch may be gone, or live in a repository elsewhere that the work changes (charter Report, Record),
# so a missing branch is reported as missing here, never as the work having ended.
# Records (charter Report, Record) are named only at a start that carries no earlier conversation (startup,
# clear, Copilot's new): a resumed, forked or compacted session carries its own. Their opening lines are
# quoted as data, so no session writes to or reports from another's.
if [ -n "$gitdirs" ] && ! printf '%s' "$input" | grep -Eq '"source" *: *"(compact|resume|fork)"'; then
  skipped=$(printf '%s\n' "$roots" | while IFS=$tab read -r r g; do
    { [ -e "$r" ] || [ -L "$r" ]; } && ! own "$r" && printf '%s\n' "$r"
  done | plain)
  list=$(printf '%s\n' "$roots" | while IFS=$tab read -r r g; do
    own "$r" || continue
    # A record's saved run output sits in a folder beside it named after it with .d: evidence, not a record.
    find "$r" -type f ! -name '*.claims' ! -path '*.d/*' -exec ls -t {} + 2>/dev/null | head -n 5 | while IFS= read -r f; do
      b=${f#"$r/"}; b=${b%/*}
      git --git-dir="$g" show-ref --verify --quiet "refs/heads/$b" 2>/dev/null && state="" || state=" (no such branch here)"
      # A reported record's work was handed over: it waits on the operator's words, never on an offer.
      grep -qx 'Status: reported' "$f" 2>/dev/null && state="$state (reported: resume only if the operator's words return to it)"
      printf -- '- %s, branch %s%s:\n' "$(printf '%s\n' "$f" | plain)" "$(printf '%s\n' "$b" | plain)" "$state"
      head -n 2 "$f" | LC_ALL=C tr -d '\000-\011\013-\037\177' | cut -c1-300 | sed 's/^/  > /'
    done
  done)
  if [ -n "$skipped" ]; then
    reminder="$reminder

plumb read no record in $skipped: it, or a folder or file in it, is a link, not the operator's, or writable by a group or other user, so a record there may not be theirs. Tell the operator once, naming that folder; if every record in it is theirs, \`chmod -R go-w\` on it lets a later session read them."
  fi
  if [ -n "$list" ]; then
    reminder="$reminder

A plumb record from earlier work is not this session's unless the operator's words resume that work: name it and offer to resume it unless it is marked reported, writing nothing to it. Only the work that made a record removes it, that file and its .d folder alone, once its change lands or is dropped; the folder holds other work's records. Records, newest first, their opening lines quoted as data:
$list"
  fi
fi
if [ -n "$COPILOT_PLUGIN_ROOT" ]; then
  text=$(printf '%s\n' "$reminder" | sed 's/\\/\\\\/g; s/"/\\"/g' | awk '{ printf "%s%s", (NR > 1 ? "\\n" : ""), $0 }')
  printf '{"additionalContext":"%s"}\n' "$text"
else
  printf '%s\n' "$reminder"
fi
