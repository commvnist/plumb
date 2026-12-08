# Sourced by check-commit.sh and check-reply.sh. Text that leaves the session (a commit message, a pull request,
# review or issue body, a comment) is read by people who never saw the operator's reply, so it carries none of
# plumb's internal record: plumb's rule, step, skill and agent names and numbers, the report's item letters
# (V1, RV2, D1, A3) and the evidence form's capture of a run's output to a scratch file
# (`> /tmp/out 2>&1; echo "exit=$?"`). Those name things only the session's reply and record hold, so a reader
# of the artifact can't follow them (ADR 31).

# An item letter opening a line or a list item, as the report's lines number them: "- V2. `make test` → …",
# "D1. Share the rule: …", "RV3: …". A letter inside running text ("the V2 API") is no item and passes.
INTERNAL_ITEM='^[[:space:]]*([-*+][[:space:]]+)?(R?V|D|A)[0-9]+[.:)]([[:space:]]|$)'
# plumb's own names: a charter rule or a skill's step by number, an item cited as the report cites it for the
# operator ("(build 4.6)", "(charter 16)"), a skill or agent by name. An artifact in another
# project states the engineering reason itself, with its published source where it has one, since its readers
# have no plumb to look the rule up in. Plumb's own repository writes about these names, so its text is exempt.
INTERNAL_NAME='(charter.{0,3} rules? [0-9]+|\((charter|plan|build|test|review|ship|debug|refactor|docs|explain|jira|operate|audit|auto) [0-9][0-9]?(\.[0-9][0-9]?)?\)|plumb-(plan|build|test|review|ship|debug|refactor|docs|explain|jira|operate|audit|auto)([^[:alnum:]-]|$)|plumb-(reviewer|scout|auditor)([^[:alnum:]-]|$)|plumb.{0,3}s (charter|rules?|skills?)([^[:alnum:]]|$))'
# The evidence form's status capture, `echo "exit=$?"`, in any quoting, escaped as JSON or not.
INTERNAL_CAPTURE='echo[[:space:]]+[\\"'"'"']*exit=\$\?'

# Succeeds, printing what it found, when the text on standard input carries an internal marker. Text that is
# still JSON-escaped has its line breaks (the two characters \n) made real first, so a line's start is a line's.
# $1, where given, is the repository the text goes to: plumb's own (it holds the charter) may name plumb. $2
# `files` judges a file's added lines, where a line opening "A1." or "V2:" is often data (a cell, a key) and
# `echo "exit=$?"` is often a script's own line, so only names count there.
internal() {
  o_text=$(awk '{ gsub(/\\n/, "\n"); print }')
  o_found="" o_hit=""
  [ "${2:-}" = files ] || o_hit=$(printf '%s\n' "$o_text" | grep -Em 1 "$INTERNAL_ITEM" | sed -E 's/^[[:space:]]*([-*+][[:space:]]+)?//; s/^([A-Z]+[0-9]+).*/\1/')
  [ -n "$o_hit" ] && o_found="an item letter ($o_hit)"
  if [ "${2:-}" != files ] && printf '%s\n' "$o_text" | grep -Eq "$INTERNAL_CAPTURE"; then
    o_found="${o_found:+$o_found and }the output-capture form (echo exit=\$?)"
  fi
  o_top=$(git -C "${1:-.}" rev-parse --show-toplevel 2>/dev/null) || o_top=${1:-.}
  if [ ! -f "$o_top/plumb/skills/plumb/SKILL.md" ]; then
    o_name=$(printf '%s\n' "$o_text" | grep -Eio "$INTERNAL_NAME" | head -n 1 | tr -cd '[:alnum:] .-')
    [ -n "$o_name" ] && o_found="${o_found:+$o_found and }plumb's own name for a rule or skill ($o_name)"
  fi
  [ -n "$o_found" ] || return 1
  printf '%s' "$o_found"
}
