#!/bin/sh
# The plumb lines an operator or a project sets in an instruction file (`plumb agents: off`, `plumb attribution:
# keep`), read by check-reply.sh, check-commit.sh and charter-gate.sh: one reading, so the hooks can't differ.
# Sourced, never run: `. "$(dirname "$0")/rules.sh"` defines instructed.
#
# instructed <folder> <transcript> <pattern>: whether a line that is the extended pattern whole (case ignored;
# a list item's marker and surrounding backticks allowed), so never prose that quotes it, is set where the work
# itself can't have set it, since a line that lifts a check is no lift if the checked agent can write it:
# - a project's shared file (CLAUDE.md or AGENTS.md in each folder from <folder> up to the repository's top
#   level, and .github/copilot-instructions.md) as committed on the base branch: origin/HEAD, else the current
#   branch's upstream, else HEAD where the repository has no remote; never the working tree's copy;
# - a personal file the operator keeps (CLAUDE.local.md in those folders, ~/.claude/CLAUDE.md,
#   ~/.codex/AGENTS.md, ~/.copilot/copilot-instructions.md), read from disk unless a tool call in <transcript>
#   names its file name, which may be the session writing it (by any path: cd ~/.claude && ... >> CLAUDE.md);
# - outside any repository, CLAUDE.md, AGENTS.md and CLAUDE.local.md in <folder>, read from disk on the same terms.
instructed() {
  in_dir=${1:-.} in_tr=$2
  in_re="^[[:space:]]*([-*+][[:space:]]+|[0-9]+[.)][[:space:]]+)?\`?($3)\`?[[:space:]]*\$"
  in_disk "$HOME/.claude/CLAUDE.md" && return 0
  in_disk "$HOME/.codex/AGENTS.md" && return 0
  in_disk "$HOME/.copilot/copilot-instructions.md" && return 0
  in_top=$(git -C "$in_dir" rev-parse --show-toplevel 2>/dev/null)
  if [ -z "$in_top" ]; then
    for in_n in CLAUDE.md AGENTS.md CLAUDE.local.md; do in_disk "$in_dir/$in_n" && return 0; done
    return 1
  fi
  in_base=$(git -C "$in_top" rev-parse -q --verify refs/remotes/origin/HEAD 2>/dev/null) \
    || in_base=$(git -C "$in_top" rev-parse -q --verify '@{upstream}' 2>/dev/null) || in_base=HEAD
  in_top=$(cd "$in_top" && pwd -P)
  in_d=$(cd "$in_dir" 2>/dev/null && pwd -P) || in_d=$in_top
  while :; do
    in_rel=${in_d#"$in_top"}; in_rel=${in_rel#/}
    for in_n in CLAUDE.md AGENTS.md; do
      git -C "$in_top" show "$in_base:${in_rel:+$in_rel/}$in_n" 2>/dev/null | grep -Eiq "$in_re" && return 0
    done
    in_disk "$in_d/CLAUDE.local.md" && return 0
    [ "$in_d" = "$in_top" ] && break
    [ "${in_d#"$in_top"/}" != "$in_d" ] || break
    in_d=${in_d%/*}
  done
  git -C "$in_top" show "$in_base:.github/copilot-instructions.md" 2>/dev/null | grep -Eiq "$in_re"
}

# in_disk <file>: the file holds the line, and no tool call in the transcript names the file's name.
in_disk() {
  [ -r "$1" ] && grep -Eiq "$in_re" "$1" || return 1
  [ -r "$in_tr" ] || return 0
  ! grep -E '"tool_use"|"function_call"' "$in_tr" | grep -qF "${1##*/}"
}
