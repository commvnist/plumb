#!/bin/sh
# Makes what plumb-build's step 7 (review.md) sends the plumb-reviewer agent: the state it judges, and the path
# of a claims file for the agent to write. It never creates that file, since a host's write tool refuses to
# overwrite a file it hasn't read. plumb-refactor also uses it to snapshot each green state.
# Usage, from inside the repository: sh review-state.sh [--hunks <patch>] [<each path the change wrote or removed> ...]
#   With paths (work left uncommitted): a commit of HEAD plus those paths alone, written through a temporary
#   index, so no branch, index or file moves and the operator's staged work stays out. Without paths: HEAD.
#   --hunks adds a patch against HEAD (the change's own hunks of a file that also holds the operator's edits),
#   applied to that temporary index only; a patch that doesn't apply to HEAD stops the script.
#   Where git's directory can't be written (a host's sandbox), the change's patch on HEAD instead.
# Prints the brief's two lines: "Judge: <commit>" (or "Judge: patch <file> on <HEAD>") and "Drafted lines: <file>".
set -eu
hunks=
if [ "${1:-}" = --hunks ]; then
  if [ "$#" -lt 2 ] || [ ! -f "$2" ]; then
    echo "review-state.sh: --hunks needs a patch file; usage: sh review-state.sh [--hunks <patch>] [<path> ...]" >&2
    exit 2
  fi
  # Absolute, since git apply runs from the top level: from a subfolder it skips every path outside it unsaid.
  hunks=$(cd "$(dirname "$2")" && pwd)/$(basename "$2")
  shift 2
fi
head=$(git rev-parse --verify HEAD)
dir=$(mktemp -d)
claims="$dir/claims.md"
if [ "$#" -eq 0 ] && [ -z "$hunks" ]; then
  echo "Judge: $head"
else
  index="$dir/index"
  [ -z "$hunks" ] || top=$(git rev-parse --show-toplevel)
  if [ -n "$hunks" ] && ! { GIT_INDEX_FILE="$index" git read-tree HEAD \
      && (cd "$top" && GIT_INDEX_FILE="$index" git apply --cached --check "$hunks"); }; then
    echo "review-state.sh: $hunks does not apply to HEAD ($head); make it with git diff against HEAD" >&2
    exit 1
  fi
  if commit=$(GIT_INDEX_FILE="$index" git read-tree HEAD 2>/dev/null \
      && { [ "$#" -eq 0 ] || GIT_INDEX_FILE="$index" git add -A -- "$@" 2>/dev/null; } \
      && { [ -z "$hunks" ] || (cd "$top" && GIT_INDEX_FILE="$index" git apply --cached "$hunks" 2>/dev/null); } \
      && tree=$(GIT_INDEX_FILE="$index" git write-tree 2>/dev/null) \
      && git commit-tree "$tree" -p HEAD -m review 2>/dev/null); then
    echo "Judge: $commit"
  else
    # A path HEAD doesn't hold is new: git diff shows it only against the empty file, and names it as given, so
    # it is diffed from the top level by its name there, as git diff HEAD names the others, wherever this runs.
    patch="$dir/change.patch"
    : > "$patch"
    top=$(git rev-parse --show-toplevel)
    for path in "$@"; do
      if git cat-file -e "HEAD:./$path" 2>/dev/null; then
        git diff --binary HEAD -- "$path" >> "$patch"
      else
        full=$(git ls-files --others --full-name -- "$path" | head -n 1)
        [ -n "$full" ] || full=$(git rev-parse --show-prefix)$path
        (cd "$top" && git diff --binary --no-index /dev/null "$full") >> "$patch" || [ "$?" -eq 1 ]
      fi
    done
    if [ -n "$hunks" ]; then
      cat "$hunks" >> "$patch"
    fi
    echo "Judge: patch $patch on $head"
  fi
  rm -f "$index"
fi
echo "Drafted lines: $claims"
