#!/bin/sh
# Makes what plumb-build's step 7 (review.md) sends the plumb-reviewer agent: the state it judges, and the path
# of a claims file for the agent to write. It never creates that file, since a host's write tool refuses to
# overwrite a file it hasn't read. plumb-refactor also uses it to snapshot each green state.
# Usage, from inside the repository: sh review-state.sh [<each path the change wrote or removed> ...]
#   With paths (work left uncommitted): a commit of HEAD plus those paths alone, written through a temporary
#   index, so no branch, index or file moves and the operator's staged work stays out. Without paths: HEAD.
#   Where git's directory can't be written (a host's sandbox), the change's patch on HEAD instead.
# Prints the brief's two lines: "Judge: <commit>" (or "Judge: patch <file> on <HEAD>") and "Drafted lines: <file>".
set -eu
head=$(git rev-parse --verify HEAD)
dir=$(mktemp -d)
claims="$dir/claims.md"
if [ "$#" -eq 0 ]; then
  echo "Judge: $head"
else
  index="$dir/index"
  if commit=$(GIT_INDEX_FILE="$index" git read-tree HEAD 2>/dev/null \
      && GIT_INDEX_FILE="$index" git add -A -- "$@" 2>/dev/null \
      && tree=$(GIT_INDEX_FILE="$index" git write-tree 2>/dev/null) \
      && git commit-tree "$tree" -p HEAD -m review 2>/dev/null); then
    echo "Judge: $commit"
  else
    # A path HEAD doesn't hold is new: git diff shows it only against the empty file.
    patch="$dir/change.patch"
    : > "$patch"
    for path in "$@"; do
      if git cat-file -e "HEAD:./$path" 2>/dev/null; then
        git diff --binary HEAD -- "$path" >> "$patch"
      else
        git diff --binary --no-index /dev/null "$path" >> "$patch" || [ "$?" -eq 1 ]
      fi
    done
    echo "Judge: patch $patch on $head"
  fi
  rm -f "$index"
fi
echo "Drafted lines: $claims"
