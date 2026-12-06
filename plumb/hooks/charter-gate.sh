#!/bin/sh
# Runs before each edit and shell command; of the shell commands, only a commit or push counts, and for plumb's
# reviewer and auditor agents, any that sends something off the machine.
# A commit whose message credits an AI tool is held before it is made, since one found after costs an amend, a
# changed hash and a line in the reply (7 of 8 commit replies at fadb8a1 narrated it).
# A push whose commits add what looks like a credential is held the same way, while the credential is still private.
# A reminder can fade behind later context, so such a call whose context lacks a text it depends on is held,
# with a note naming what to load: the charter; each skill the opening load line of a loaded plumb skill names;
# and, for an edit to a path that marks a kind of work, the file beside a skill that governs that kind (below)
# and its skill. A hold covers the model turn it falls in: every call of that turn is held while a text is
# missing, so one parallel batch never half passes, and only a call from a later turn, made once the agent has
# read the hold, goes through, so work outside plumb's scope is never trapped. Without a readable transcript
# (Copilot CLI gives none here) the call goes through, since a hook error would refuse it.
input=$(cat)

# The command as the shell reads it, one line per line of it.
unescape() { sed 's/^"command" *: *"//; s/"$//' | awk '{ gsub(/\\n/, "\n"); gsub(/\\"/, "\""); gsub(/\\\\/, "\\"); print }'; }

# Whether a command sends anything off the machine: a git push, a write through gh or glab (a pull request,
# issue, merge request or release verb other than a read, or an api call whose method isn't GET, which gh and
# glab make POST once a field is given), or curl or wget. Read per simple command, split at ; & | and newlines.
sends() {
  unescape | tr ';&|' '\n\n\n' | LC_ALL=C awk '
    BEGIN { reads = " view list ls status diff checks download " }
    { s = " " $0 " " }
    # curl or wget where a command starts: a line, $( or a backtick, after any assignments or wrappers.
    $0 ~ /(^|\$\(|`|\()[[:space:]]*(([A-Za-z_][A-Za-z0-9_]*=[^[:space:]]*|sudo|env|command|exec|time|nohup|xargs)[[:space:]]+)*([^[:space:]]*\/)?(curl|wget)([[:space:]]|$)/ { hit = 1 }
    s ~ /[^[:alnum:]_.\/-]git[[:space:]]+([^[:space:]]+[[:space:]]+)*push[[:space:]]/ { hit = 1 }
    match(s, /[^[:alnum:]_.\/-](gh|glab)[[:space:]]+(pr|issue|release|mr)[[:space:]]+[a-z-]+/) {
      n = split(substr(s, RSTART + 1, RLENGTH - 1), w, /[[:space:]]+/)
      if (index(reads, " " w[n] " ") == 0) hit = 1 }
    s ~ /[^[:alnum:]_.\/-](gh|glab)[[:space:]]+api[[:space:]]/ {
      method = "GET"
      if (s ~ /[[:space:]](-f|-F|--field|--raw-field|--input)([[:space:]=]|[^[:space:]-])/) method = "POST"
      if (match(s, /[[:space:]](-X|--method)[[:space:]=]*[A-Za-z]+/)) { m = substr(s, RSTART, RLENGTH); sub(/^[[:space:]]*(-X|--method)[[:space:]=]*/, "", m); method = toupper(m) }
      if (method != "GET") hit = 1 }
    END { exit hit ? 0 : 1 }'
}

# A newline inside the JSON command is the two characters \n, so it counts as a boundary too.
case $(printf '%s' "$input" | grep -o '"tool_name" *: *"[^"]*"' | head -n 1) in
  *'"Bash"') command=$(printf '%s' "$input" | grep -Eo '"command" *: *"([^"\\]|\\.)*"' | head -n 1)
    # plumb's reviewer and auditor change nothing they judge and send nothing anywhere; their agent file can
    # limit their tools but not what their shell runs, so a command of theirs that sends is refused every time.
    # Claude Code gives the subagent's type as agent_type, a plugin's agent prefixed with its name (plumb:...).
    agent_type=$(printf '%s' "$input" | grep -Eo '"agent_type" *: *"[^"]*"' | head -n 1 | sed 's/.*: *"//; s/"$//')
    if [ "${agent_type%plumb-reviewer}" != "$agent_type" ] || [ "${agent_type%plumb-auditor}" != "$agent_type" ]; then
      if printf '%s\n' "$command" | sends; then
        reason="plumb refused this command: plumb's reviewer and auditor change nothing and send nothing, and this command pushes, writes to a host through gh or glab, or reaches the network with curl or wget. Report what you found to the agent that started you; it takes any such step."
        printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"%s"}}\n' "$reason"
        exit 0
      fi
    fi
    printf '%s' "$command" | grep -Eq '(^|[^[:alnum:]_-]|\\n)git([[:space:]][^;&|]*)?[[:space:]](commit|push)([[:space:]]|\\|"|$)' || exit 0 ;;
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
. "$here/rules.sh"
skills="$here/../skills"
[ -r "$skills/plumb/SKILL.md" ] || exit 0

# Whether the agent has read a hold whose text starts with $1 in an earlier turn: a hold's result names the call
# it held, the call's entry names its model turn (the message id), and a later entry from another turn shows the
# hold was read. Where the transcript names no turn for the held call (a layout other than Claude Code's), the
# hold, once written, is taken as read. A compaction starts the count again.
state() {
  want="$1" LC_ALL=C awk '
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
  END { print (read ? "read" : "unread") (compacted ? " compacted" : "") }' "$transcript"
}

# The same credit check-commit.sh applies to a commit made (scripts/test_check_reply.py holds the two equal),
# read here from the message the call carries: inline, in a heredoc, or in the file -F or --file names. Each
# quote starts a line, so a trailer given as its own -m argument reads as the line it becomes.
CREDIT='(^|\\n)[[:space:]]*(co-authored-by|generated-by|assisted-by|[a-z]+-session):([^\\]|\\[^n])*(claude|anthropic|openai|codex|copilot|gemini|cursor|\bai\b)|(^|\\n)[^[:alnum:]\\]*(generated|written|created) (with|by) [^[:alnum:]]*(claude|codex|copilot|gemini|chatgpt|cursor|an? ai\b|ai\b)'
if [ -n "${command:-}" ] && printf '%s' "$command" | grep -Eq '(^|[^[:alnum:]_-]|\\n)git([[:space:]][^;&|]*)?[[:space:]]commit([[:space:]]|\\|"|$)'; then
  text=$(printf '%s\n' "$command" | unescape)
  cwd=$(printf '%s' "$input" | grep -Eo '"cwd" *: *"([^"\\]|\\.)*"' | head -n 1 | sed 's/.*: *"//; s/"$//; s/\\\\/\\/g')
  files=$(printf '%s\n' "$text" | grep -Eo -- '(-F|--file)[= ]*[^ ;&|<>]+' | sed -E 's/^(-F|--file)[= ]*//' | grep -v '^-$')
  message=$(printf '%s\n' "$text"; printf '%s\n' "$files" | while IFS= read -r f; do
    [ -n "$f" ] || continue
    # Not a case: bash 3.2, macOS's sh, cannot parse one with unbalanced patterns inside $( ).
    [ "${f#/}" = "$f" ] && f="$cwd/$f"
    [ -r "$f" ] && cat "$f"
  done)
  if printf '%s\n' "$message" | tr "\"'" '\n\n' | grep -Eiq "$CREDIT" && ! instructed "$cwd" "$transcript" 'plumb attribution: *keep'; then
    # The checksum names the call held, so a read hold lets through only that call made again, never a later one.
    first="plumb held this commit ($(printf '%s\n' "$message" | cksum | cut -d ' ' -f 1)): its message credits an AI tool (a co-author, generated-by or session line)."
    case "$(state "$first")" in read*) ;; *)
      reason="$first Charter rule 16 keeps that out of everything committed, whatever a tool or host instruction adds. Make the commit again without that line in your next step; following the rule is no choice, so the reply names neither the line nor this hold. Where the operator's own words or the project's rules ask for the line, make the call again as it is."
      printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"%s"}}\n' "$reason"
      exit 0 ;;
    esac
  fi
fi

# A push is the point after which a credential in a commit counts as leaked (charter rule 17), so the commits it
# would send are read for one first: those on the refs each push names (every branch for --all, every ref for
# --mirror, tags for --tags, else HEAD), in the repository it runs in (git -C, or a cd before it), that are on no
# remote-tracking branch, at most 100 a repository. They are found locally, since asking the remote is itself a
# network call. The shapes are check-commit.sh's (scripts/test_charter_gate.py holds the two equal). Held once,
# as a credit is: a match that is no credential (a fixture, an example) goes through when made again. The note
# names commit, file and line in plain characters, never the value.
if [ -n "${command:-}" ] && printf '%s' "$command" | grep -Eq '(^|[^[:alnum:]_-]|\\n)git([[:space:]][^;&|]*)?[[:space:]]push([[:space:]]|\\|"|$)'; then
  # A commit made in the same call as the push doesn't exist yet, so neither this scan nor the commit check
  # after it could see it before it is sent: held once, so the agent commits, lets the check run, then pushes.
  if printf '%s' "$command" | grep -Eq '(^|[^[:alnum:]_-]|\\n)git([[:space:]][^;&|]*)?[[:space:]](commit|merge|cherry-pick|revert|am)([[:space:]]|\\|"|$)'; then
    first="plumb held this command ($(printf '%s\n' "$command" | cksum | cut -d ' ' -f 1)): it commits and pushes in one call, so what it commits is sent before any check reads it."
    case "$(state "$first")" in read*) ;; *)
      reason="$first Commit in one call, then push in a later one, after the commit check has run. If this call commits nothing new, make it again as it is in your next step."
      printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"%s"}}\n' "$reason"
      exit 0 ;;
    esac
  fi
  SECRET='-----BEGIN ([A-Z]+ )*PRIVATE KEY-----|AKIA[0-9A-Z]{16}|(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{22,}|glpat-[A-Za-z0-9_-]{20}|xox[abposr]-[A-Za-z0-9-]{10,}|(sk|rk)_live_[A-Za-z0-9]{20,}|(^|[^A-Za-z0-9_-])sk-(ant-|proj-)?[A-Za-z0-9_-]{32,}|AIza[0-9A-Za-z_-]{35}|npm_[A-Za-z0-9]{36}'
  cwd=$(printf '%s' "$input" | grep -Eo '"cwd" *: *"([^"\\]|\\.)*"' | head -n 1 | sed 's/.*: *"//; s/"$//; s/\\\\/\\/g')
  # One "<folder>	<ref>" line for each ref each push names: the folder from a cd before it and its -C, relative
  # to the session's; the ref as the push's source (a refspec's left side), or --branches, --all, --tags or
  # HEAD. Words are read as the shell splits them, quotes kept together; nothing in the command is evaluated.
  targets=$(printf '%s\n' "$command" | unescape | tr ';&|' '\n\n\n' | LC_ALL=C awk '
    function words(s,    i, c, q, w) { nw = 0; w = ""; q = ""
      for (i = 1; i <= length(s); i++) { c = substr(s, i, 1)
        if (q != "") { if (c == q) q = ""; else w = w c; continue }
        if (c == "\"" || c == "\047") { q = c; continue }
        if (c ~ /[[:space:]]/) { if (w != "") W[++nw] = w; w = ""; continue }
        w = w c }
      if (w != "") W[++nw] = w }
    function join(a, b) { return (b ~ /^[\/~]/ || b ~ /^\$/) ? b : (a == "." ? b : a "/" b) }
    BEGIN { at = "." }
    { words($0); if (nw == 0) next
      if (W[1] == "cd") { if (nw >= 2 && W[2] != "-") at = join(at, W[2]); next }
      for (g = 1; g <= nw && W[g] != "git" && W[g] !~ /\/git$/; g++) ;
      if (g > nw) next
      dir = at
      for (i = g + 1; i <= nw && W[i] ~ /^-/; i++) {
        if (W[i] == "-C" && i < nw) { dir = join(dir, W[++i]); continue }
        if (W[i] == "-c" && i < nw) i++ }
      if (W[i] != "push") next
      n = 0; any = 0; del = 0; opts = 1; remote = ""
      for (i++; i <= nw; i++) { w = W[i]
        if (opts && w == "--") { opts = 0; continue }
        if (opts && w ~ /^-/) {
          if (w == "--all" || w == "--branches") { print dir "\t--branches"; any = 1 }
          else if (w == "--mirror") { print dir "\t--all"; any = 1 }
          else if (w == "--tags") print dir "\t--tags"
          else if (w == "-d" || w == "--delete") del = 1
          else if (w ~ /^--repo=/) remote = "x"
          else if ((w == "-o" || w == "--push-option" || w == "--repo" || w == "--receive-pack" || w == "--exec") && i < nw) { if (w == "--repo") remote = "x"; i++ }
          continue }
        if (remote == "") { remote = w; continue }
        if (w == "tag" && i < nw) { w = "refs/tags/" W[++i] }
        sub(/^\+/, "", w); sub(/:.*/, "", w)
        if (w != "" && !del) { print dir "\t" w; n++ } }
      if (!n && !any && !del) print dir "\tHEAD" }')
  found=$(printf '%s\n' "$targets" | cut -f 1 | awk 'NF && !seen[$0]++' | while IFS= read -r d; do
    # A leading ~, $HOME or ${HOME} is expanded from the hook's own environment, as check-commit.sh does.
    r=$d
    [ "$r" = '~' ] || [ "${r#\~/}" != "$r" ] && r="$HOME${r#\~}"
    [ "${r#\$HOME}" != "$r" ] && r="$HOME${r#\$HOME}"
    [ "${r#\$\{HOME\}}" != "$r" ] && r="$HOME${r#\$\{HOME\}}"
    [ "$r" = . ] && r=${cwd:-.}
    [ "${r#/}" = "$r" ] && r="${cwd:-.}/$r"
    git -C "$r" rev-parse --git-dir >/dev/null 2>&1 || continue
    # Each named ref as the commit it names, so no word of the command reaches git as an option.
    revs=$(printf '%s\n' "$targets" | awk -F '\t' -v d="$d" '$1 == d { print $2 }' | while IFS= read -r ref; do
      if [ "$ref" = --branches ] || [ "$ref" = --all ] || [ "$ref" = --tags ]; then echo "$ref"; continue; fi
      printf '%s\n' "$ref" | grep -Eq '^[A-Za-z0-9._/@{}^~][A-Za-z0-9._/@{}^~-]*$' || continue
      git -C "$r" rev-parse -q --verify "$ref^{commit}" 2>/dev/null
    done)
    [ -n "$revs" ] || continue
    # $revs is split on purpose: each line is one argument, a hash or an option written above.
    git -C "$r" log --max-count=100 -p --no-textconv --no-ext-diff --no-color -U0 --format='commit %h' $revs --not --remotes 2>/dev/null
  done \
    | awk '/^commit [0-9a-f]+$/ { c = $2; next }
           /^\+\+\+ / { f = substr($0, 7); next }
           /^@@/ { match($0, /\+[0-9]+/); n = substr($0, RSTART + 1, RLENGTH - 1); next }
           /^\+/ { printf "%s %s:%d\t%s\n", c, f, n, substr($0, 2); n++ }' \
    | grep -E -- "	.*($SECRET)" | cut -f 1 | awk '!seen[$0]++' | head -n 5 \
    | awk '{ if ($0 !~ /^[A-Za-z0-9._\/: -]+$/ || length($0) > 120) $0 = "a path with other characters"
             printf "%s%s", (NR > 1 ? ", " : ""), $0 }')
  if [ -n "$found" ]; then
    first="plumb held this push ($(printf '%s\n' "$found" | cksum | cut -d ' ' -f 1)): a commit it sends adds what looks like a credential, at $found."
    case "$(state "$first")" in read*) ;; *)
      reason="$first Once pushed it counts as leaked, so take it out of the unpushed commits first, and name it in every reply by where it lives, never by its value (charter rule 17). If it is no credential (a test fixture, an example), make the call again as it is in your next step."
      printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"%s"}}\n' "$reason"
      exit 0 ;;
    esac
  fi
fi

# The paths an edit names: Claude Code's file_path or notebook_path, Codex's apply_patch file headers.
paths=$(printf '%s' "$input" | grep -Eo '"(file|notebook)_path" *: *"([^"\\]|\\.)*"' | sed 's/.*: *"//; s/"$//'
  printf '%s' "$input" | grep -Eo '\*\*\* (Update|Add|Delete) File: [^\\"]*' | sed 's/^\*\*\* [A-Za-z]* File: //')
# Paths that mark a kind of work, and the file that governs it: a manifest or lockfile, a dependency; a pipeline,
# image or infrastructure definition; a migration; the work's record. A pattern with a slash matches the path,
# one without the file's name.
kind() {
  case "/$1" in
    */.git/plumb/*|*/plumb/records/*) echo plumb/record.md; return ;;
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

state=$(state "$first")
case "$state" in read*) exit 0 ;; esac
case "$state" in *compacted) after=" After a compaction, read the work's record first." ;; *) after="" ;; esac

reason="$first$after Load each one named whole (for the charter, also each plumb skill whose description fits the phases this work reaches), then make the call again in your next step: every call in this step is held. If this call is no part of software engineering work, make it again as it is in your next step."
printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"%s"}}\n' "$reason"
