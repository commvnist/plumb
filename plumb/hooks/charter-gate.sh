#!/bin/sh
# Runs before each edit and shell command; of the shell commands, only a commit or push counts.
# A reminder can fade behind later context, so such a call whose context lacks a text it depends on is held,
# with a note naming what to load: the charter; each skill the opening load line of a loaded plumb skill names;
# and, for an edit to a path that marks a kind of work, the file beside a skill that governs that kind (below)
# and its skill. A hold covers the model turn it falls in: every call of that turn is held while a text is
# missing, so one parallel batch never half passes, and only a call from a later turn, made once the agent has
# read the hold, goes through, so work outside plumb's scope is never trapped. Without a readable transcript
# (Copilot CLI gives none here) the call goes through, since a hook error would refuse it.
input=$(cat)

# A newline inside the JSON command is the two characters \n, so it counts as a boundary too.
case $(printf '%s' "$input" | grep -o '"tool_name" *: *"[^"]*"' | head -n 1) in
  *'"Bash"') printf '%s' "$input" | grep -Eo '"command" *: *"([^"\\]|\\.)*"' | head -n 1 \
      | grep -Eq '(^|[^[:alnum:]_-]|\\n)git([[:space:]][^;&|]*)?[[:space:]](commit|push)([[:space:]]|\\|"|$)' || exit 0 ;;
  *'"Edit"' | *'"Write"' | *'"NotebookEdit"' | *'"apply_patch"') ;;
  *) exit 0 ;;
esac

# A Windows path arrives JSON-escaped (C:\\Users\\...), so undo the escaping before reading it.
transcript=$(printf '%s' "$input" | grep -Eo '"transcript_path" *: *"([^"\\]|\\.)*"' | head -n 1 \
  | sed 's/.*: *"//; s/"$//; s/\\\\/\\/g')
# A subagent's calls arrive with the session's transcript and the agent's id; its own context, holds
# included, is in the agent's transcript beside it.
agent=$(printf '%s' "$input" | grep -Eo '"agent_id" *: *"[A-Za-z0-9_-]+"' | head -n 1 | sed 's/.*: *"//; s/"$//')
# That layout is Claude Code's. Where the file isn't there, the agent's own context can't be read, so the call
# goes through: the session's transcript wouldn't show this agent's holds, and it would be held every time.
[ -n "$agent" ] && transcript="${transcript%.jsonl}/subagents/agent-$agent.jsonl"
[ -r "$transcript" ] || exit 0
here=$(dirname "$0")
skills="$here/../skills"
[ -r "$skills/plumb/SKILL.md" ] || exit 0

# The paths an edit names: Claude Code's file_path or notebook_path, Codex's apply_patch file headers.
paths=$(printf '%s' "$input" | grep -Eo '"(file|notebook)_path" *: *"([^"\\]|\\.)*"' | sed 's/.*: *"//; s/"$//'
  printf '%s' "$input" | grep -Eo '\*\*\* (Update|Add|Delete) File: [^\\"]*' | sed 's/^\*\*\* [A-Za-z]* File: //')
# Paths that mark a kind of work, and the file that governs it: a manifest or lockfile, a dependency; a pipeline,
# image or infrastructure definition; a migration; the work's record. A pattern with a slash matches the path,
# one without the file's name.
kind() {
  case "/$1" in
    */.git/plumb/*|*/plumb_records/*) echo plumb/record.md; return ;;
    */migrations/*|*/migrate/*|*/alembic/*|*/flyway/*|*/liquibase/*) echo plumb-build/migrations.md; return ;;
    */.github/workflows/*|*/.circleci/*|*/.buildkite/*) echo plumb-build/delivery.md; return ;;
  esac
  case "${1##*/}" in
    package.json|package-lock.json|npm-shrinkwrap.json|yarn.lock|pnpm-lock.yaml|requirements*.txt|constraints*.txt|\
    pyproject.toml|poetry.lock|uv.lock|Pipfile|Pipfile.lock|setup.py|setup.cfg|go.mod|go.sum|Cargo.toml|Cargo.lock|\
    Gemfile|Gemfile.lock|*.gemspec|pom.xml|build.gradle|build.gradle.kts|gradle.lockfile|composer.json|composer.lock|\
    *.csproj|packages.lock.json|mix.exs|mix.lock|pubspec.yaml|pubspec.lock|Package.swift|Package.resolved)
      echo plumb-build/dependencies.md ;;
    Dockerfile|*.Dockerfile|Dockerfile.*|Containerfile|docker-compose*.yml|docker-compose*.yaml|compose.yml|\
    compose.yaml|.gitlab-ci.yml|Jenkinsfile|azure-pipelines.yml|*.tf|*.tfvars|*.bicep|Chart.yaml)
      echo plumb-build/delivery.md ;;
  esac
}

loaded=$(sh "$here/loaded.sh" "$transcript")
# Each skill loaded or held for brings what its opening load line names.
wanted=$( { echo plumb
printf '%s\n' "$paths" | while IFS= read -r p; do
  [ -n "$p" ] || continue
  f=$(kind "$p")
  [ -n "$f" ] && [ -r "$skills/$f" ] && { echo "${f%%/*}"; echo "$f"; }
done; } | awk '!seen[$0]++')
needed=$( { printf '%s\n' "$wanted"; for n in $loaded $wanted; do
  [ -r "$skills/$n/SKILL.md" ] || continue
  grep -m 1 '^Load `plumb`' "$skills/$n/SKILL.md" | sed 's/:.*//' | grep -o '`plumb[a-z-]*`' | tr -d '`'
done; } | awk '!seen[$0]++')
missing=$(for n in $needed; do printf '%s\n' "$loaded" | grep -qxF "$n" || printf '%s\n' "$n"; done)
[ -n "$missing" ] || exit 0

names=$(printf '%s\n' "$missing" | sed 's/^plumb$/the plumb charter/; s|^plumb/\(.*\)$|the charter'"'"'s \1|; s|^\(plumb-[a-z]*\)/\(.*\)$|\1'"'"'s \2|' \
  | awk '{ a[NR] = $0 } END { for (i = 1; i <= NR; i++) printf "%s%s", a[i], (i < NR - 1 ? ", " : i == NR - 1 ? " and " : "") }')
[ "$(printf '%s\n' "$missing" | wc -l)" -gt 1 ] && verb="aren't" || verb="isn't"
first="plumb held this call: $names $verb loaded in this context."

# Whether the agent has read this hold in an earlier turn: a hold's result names the call it held, the call's
# entry names its model turn (the message id), and a later entry from another turn shows the hold was read.
# Where the transcript names no turn for the held call (a layout other than Claude Code's), the hold, once
# written, is taken as read, as before. A compaction starts the count again.
state=$(want="$first" LC_ALL=C awk '
  function grab(s, key,    m) { if (match(s, "\"" key "\":\"[^\"]*\"")) { m = substr(s, RSTART, RLENGTH); sub(/^"[^"]*":"/, "", m); sub(/"$/, "", m); return m } return "" }
  index($0, "\"subtype\":\"compact_boundary\"") || (index($0, "The conversation was just " "compacted") && !index($0, "\"tool_use\"") && !index($0, "\"tool_result\"") && !index($0, "function_call")) { held = ""; read = 0; compacted = 1; next }
  index($0, "\"type\":\"assistant\"") {
    turn = grab($0, "id")
    s = $0
    while (match(s, /"type":"tool_use","id":"[^"]*"/)) { u = substr(s, RSTART, RLENGTH); sub(/.*"id":"/, "", u); sub(/"$/, "", u); call[u] = turn; s = substr(s, RSTART + RLENGTH) }
    if (held != "" && turn != "" && turn != held) read = 1
    next }
  index($0, "\"tool_result\"") && index($0, ENVIRON["want"]) {
    id = grab($0, "tool_use_id")
    if (id != "" && call[id] != "") { held = call[id]; read = 0 } else read = 1 }
  END { print (read ? "read" : "unread") (compacted ? " compacted" : "") }' "$transcript")
case "$state" in read*) exit 0 ;; esac
case "$state" in *compacted) after=" After a compaction, read the work's record first." ;; *) after="" ;; esac

reason="$first$after Load each one named whole (for the charter, also each plumb skill whose description fits the phases this work reaches), then make the call again in your next step: every call in this step is held. If this call is no part of software engineering work, make it again as it is in your next step."
printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"%s"}}\n' "$reason"
