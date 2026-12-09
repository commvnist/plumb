#!/bin/sh
# Sourced by check-reply.sh, subagent-stop.sh and charter-gate.sh: what the session did, read from the host's
# transcript, so a claim about a run is judged against the run and not against the reply that reports it.
# Sourced, never run: `. "$(dirname "$0")/evidence.sh"` defines ev_read, ev_judge and ev_since.
#
# A check of the reply alone sees only what the reply says about itself: that a command ran, that it printed
# "40 passed", that the tests ran after the last edit. Each is a claim a skeptic would check against the session
# (charter rule 12: a run on the code as it stands, its result in the run's own words). The transcript holds the
# session's own tool calls and what each printed, so these checks read it, in Claude Code's layout (tool_use and
# tool_result entries), in Codex's (function_call, custom_tool_call and their outputs), which Codex documents as no
# stable interface, and in Copilot CLI's (assistant.message toolRequests and tool.execution_complete events): where
# none of these layouts is found, nothing is judged.

# ev_read <transcript> <folder> <dir>: writes two files in <dir>.
# - calls: one line per tool call the session made, in order: seq, kind, key, exit, path (tab separated).
#   kind is check (a run of a project check: tests, a linter, a build, a type check), write (a file the session
#   wrote in the project that is not prose), docwrite (prose: Markdown, text), review (a plumb-reviewer agent
#   started), message (a message to an agent already started), or run. key is the command or input, lower case,
#   each run of other characters one space. exit is the last exit status its output shows, or -.
# - corpus: each tool result's text, normalised the same way, one per line.
# A call made by text a tool printed is no call: only the assistant entries the host wrote count, so a file the
# session reads that quotes a command can't stand in for running it.
ev_read() {
  LC_ALL=C awk -v folder="$2" -v calls="$3/calls" -v corpus="$3/corpus" '
  function norm(s) { s = tolower(s); gsub(/\\[nrt]/, " ", s); gsub(/\\u[0-9a-f][0-9a-f][0-9a-f][0-9a-f]/, " ", s)
                     gsub(/[^a-z0-9]+/, " ", s); s = " " s " "; gsub(/  +/, " ", s); return s }
  function grab(s, key,    m) { if (match(s, "\"" key "\" *: *\"([^\"\\\\]|\\\\.)*\"")) { m = substr(s, RSTART, RLENGTH)
                                  sub(/^"[^"]*" *: *"/, "", m); sub(/"$/, "", m); return m } return "" }
  # Codex gives the arguments of a call as one JSON string: the command is the cmd or command inside it, unescaped once;
  # a command given as an argument list is its last element (the script after bash -lc).
  function args(a,    m) { gsub(/\\\\/, "\001", a); gsub(/\\"/, "\"", a); gsub("\001", "\\", a)
                           m = grab(a, "cmd"); if (m == "") m = grab(a, "command")
                           if (m == "" && match(a, /"command" *: *\[[^]]*\]/)) { m = substr(a, RSTART, RLENGTH)
                             sub(/" *\]$/, "", m); sub(/.*" *, *"/, "", m) }
                           return m == "" ? a : m }
  # A path in the project: relative, or under the session folder. Without a folder, any path but a scratch one.
  # The git directory holds the work record, which is no change to the project.
  function under(p) { if (p ~ /(^|\/)\.git\//) return 0
                      if (p !~ /^\//) return 1
                      if (folder != "") return index(p, folder "/") == 1
                      return p !~ /^(\/tmp\/|\/var\/tmp\/|\/dev\/|\/private\/tmp\/)/ }
  function prose(p) { return p ~ /\.(md|markdown|txt|rst|adoc)$/ || p ~ /(^|\/)(CHANGELOG|LICENSE|NOTICE|AUTHORS)[^\/]*$/ }
  # A shell command that runs a project check: its first word (past assignments and wrappers) is a runner, and a
  # word of it names a check. A command that only reads a test file (cat, grep, sed) runs none.
  function checks(c,    n, i, part, w, k, j, first) {
    gsub(/\\n/, ";", c); gsub(/&&|\|\|/, ";", c); gsub(/[|&]/, ";", c)
    n = split(c, part, ";")
    for (i = 1; i <= n; i++) {
      k = split(part[i], w, /[[:space:]]+/); first = ""
      for (j = 1; j <= k; j++) {
        if (w[j] == "" || w[j] ~ /^[A-Za-z_][A-Za-z0-9_]*=/ || w[j] ~ /^(timeout|time|nice|env|command|exec|sudo|xargs|[0-9]+[smh]?)$/ || w[j] ~ /^\(/) continue
        first = w[j]; break }
      sub(/^.*\//, "", first)
      if (first ~ /^(pytest|py\.test|jest|vitest|mocha|ava|tap|rspec|phpunit|tox|nox|ctest|mypy|pyright|ruff|flake8|pylint|black|eslint|tsc|prettier|stylelint|shellcheck|golangci-lint|staticcheck|make|gmake|bazel|bazelisk|buck2|gradle|gradlew|mvn|mvnw|ant|cargo|go|dotnet|msbuild|swift|xcodebuild|mix|rebar3|dune|stack|cabal|lein|clj|sbt|deno|bun|just|task|nx|turbo|lerna)$/) return 1
      if (first ~ /^(npm|pnpm|yarn|npx|python|python3|uv|poetry|pipenv|hatch|pdm|bundle|rake|ruby|node|sh|bash|zsh|perl|php|composer|R|Rscript|julia)$/ \
          && tolower(part[i]) ~ /(^|[^[:alnum:]])(tests?|specs?|lint|check|checks|build|verify|ci|typecheck|unittest|pytest|vet|coverage)([^[:alnum:]]|$)/) return 1 }
    return 0 }
  # The files a shell command writes: an in-place edit, a here-document or a redirect from a command that prints
  # text it was given, tee, a patch. A check that saves its own output to a file is a check, not a write.
  function shellwrites(c,    t, out) { out = ""
    t = c; while (match(t, /(sed|perl)[[:space:]]+(-[[:alnum:]]*[[:space:]]+)*-[[:alnum:]]*i[^;&|]*/)) { out = out " ?"; t = substr(t, RSTART + RLENGTH) }
    t = c; while (match(t, /(cat|echo|printf|tee)[^;&|]*[[:space:]]>>?[[:space:]]*[^[:space:];&|<>]+/)) {
      p = substr(t, RSTART, RLENGTH); sub(/.*>>?[[:space:]]*/, "", p); gsub(/["\\]/, "", p); out = out " " p; t = substr(t, RSTART + RLENGTH) }
    t = c; while (match(t, /tee([[:space:]]+-a)?[[:space:]]+[^[:space:];&|<>-][^[:space:];&|<>]*/)) {
      p = substr(t, RSTART, RLENGTH); sub(/^tee([[:space:]]+-a)?[[:space:]]+/, "", p); gsub(/["\\]/, "", p); out = out " " p; t = substr(t, RSTART + RLENGTH) }
    if (c ~ /(^|[;&|(][[:space:]]*|\\n[[:space:]]*)(git[[:space:]]+apply|patch)[[:space:]]/) out = out " ?"
    return out }
  function emit(kind, key, path) { n++; seq[n] = NR * 100 + (++inl); kd[n] = kind; ky[n] = key; pa[n] = path; ex[n] = "-" }
  # A call opens where its layout marks one: Claude Code a tool_use, Codex a function_call, Copilot CLI a
  # toolRequests entry of an assistant.message event.
  index($0, "\"type\":\"assistant\"") || index($0, "\"type\":\"function_call\"") || index($0, "\"type\":\"custom_tool_call\"") \
    || index($0, "\"type\":\"assistant.message\"") {
    s = $0; inl = 0
    if (index($0, "\"type\":\"assistant.message\"")) { k = index(s, "\"toolRequests\""); s = k ? substr(s, k) : "" }
    while (match(s, /"type":"(tool_use|function_call|custom_tool_call)"|"toolCallId":"/)) {
      s = substr(s, RSTART); one = s
      if (match(substr(s, 2), /"type":"(tool_use|function_call|custom_tool_call)"|"toolCallId":"/)) one = substr(s, 1, RSTART)
      s = substr(s, 2)
      name = grab(one, "name"); id = grab(one, "id"); cid = grab(one, "call_id"); if (cid != "") id = cid
      cid = grab(one, "toolCallId"); if (cid != "") id = cid
      cmd = grab(one, "command"); if (cmd == "") cmd = grab(one, "cmd"); if (cmd == "") cmd = args(grab(one, "arguments"))
      if (cmd == "") cmd = grab(one, "input")
      path = grab(one, "file_path"); if (path == "") path = grab(one, "notebook_path")
      if (path == "" && name ~ /^(create|edit)$/) path = grab(one, "path")
      if (name ~ /^(Edit|Write|MultiEdit|NotebookEdit|create|edit)$/) {
        if (under(path)) emit(prose(path) ? "docwrite" : "write", norm(path), path); else emit("run", norm(path), "")
      } else if (name == "apply_patch" || cmd ~ /\*\*\* (Update|Add|Delete) File: /) {
        t = cmd; w = ""
        while (match(t, /\*\*\* (Update|Add|Delete) File: [^\\"]+/)) { p = substr(t, RSTART, RLENGTH); sub(/^\*\*\* [A-Za-z]+ File: /, "", p)
          if (under(p)) w = w (prose(p) ? "" : p); t = substr(t, RSTART + RLENGTH) }
        emit(w != "" ? "write" : "docwrite", norm(cmd), w)
      } else if ((name == "Agent" || name == "Task" || name == "spawn_agent") && one ~ /"(subagent_type|agent_type)" *: *"[a-z:]*plumb-reviewer"/) {
        emit("review", "", "")
      } else if (name == "SendMessage" || name == "send_input") {
        emit("message", "", "")
      } else if (cmd != "") {
        if (checks(cmd)) emit("check", norm(cmd), "")
        else {
          w = shellwrites(cmd); kind = "run"; k = split(w, wp, " ")
          for (j = 1; j <= k; j++) if (wp[j] == "?" || (under(wp[j]) && !prose(wp[j]) && wp[j] !~ /^\$/)) kind = "write"
          emit(kind, norm(cmd), "")
        }
      } else emit("run", norm(one), "")
      if (id != "") at[id] = n
    }
    next }
  index($0, "\"tool_result\"") || index($0, "\"function_call_output\"") || index($0, "\"custom_tool_call_output\"") \
    || index($0, "\"type\":\"tool.execution_complete\"") {
    s = $0; k = index(s, "\"toolUseResult\""); if (k) s = substr(s, 1, k - 1)
    while (match(s, /"(tool_use_id|call_id|toolCallId)" *: *"[^"]*"/)) {
      id = substr(s, RSTART, RLENGTH); sub(/^"[^"]*" *: *"/, "", id); sub(/"$/, "", id)
      s = substr(s, RSTART + RLENGTH); body = s
      if (match(body, /"(tool_use_id|call_id|toolCallId)" *: *"/)) body = substr(body, 1, RSTART - 1)
      t = norm(body); print t > corpus
      if (id in at) { c = at[id]; e = t
        # The last exit status the output prints: the Evidence form ends a run with echo exit=$?, and a host
        # reports a failed command as "Exit code N" (Codex: "exited with code N").
        while (match(e, / exit(ed with)? (code )?[0-9]+ /)) { v = substr(e, RSTART, RLENGTH); sub(/ $/, "", v); sub(/.* /, "", v); ex[c] = v; e = substr(e, RSTART + RLENGTH - 1) } }
    }
    next }
  END { for (i = 1; i <= n; i++) printf "%d\t%s\t%s\t%s\t%s\n", seq[i], kd[i], ky[i], ex[i], pa[i] > calls
        close(calls); printf "" >> corpus; close(corpus) }' "$1"
}

# ev_since <dir>: what the last write is newer than, as "<last write seq> <last check seq> <last review seq>"
# (0 where none), from ev_read's calls: the transitions charter-gate.sh holds at and check-reply.sh judges.
ev_since() {
  awk -F '\t' '$2 == "write" { w = $1 } $2 == "check" { c = $1 } $2 == "review" { r = $1; seen = 1 }
               $2 == "message" && seen { r = $1 } END { printf "%d %d %d\n", w, c, r }' "$1/calls"
}

# ev_judge <dir> <folder>: reads a reply on standard input and prints one line per defect in its evidence:
# - unran <id>: a run quoted under Verified that no tool call of the session made;
# - result <id>: a run made, but the result quoted is in none of the session output's words, or names an exit
#   status its call did not end with;
# - stale <id>: a check run quoted under Verified whose last run came before the session's last write, while the
#   line names no other state it ran on (a wrong version, an earlier commit);
# - dangling <id>: a V-letter cited outside Verified that no Verified line of the reply defines;
# - line <file:line>: a file:line cited that names a line past the end of a file in the project.
# <id> is the V-letter, or a reviewer's RV-letter. A line naming the record or an earlier session cites a run made
# before this one, and a line naming another agent's run is that agent's, so neither is judged against this
# session's calls.
ev_judge() {
  LC_ALL=C awk -v calls="$1/calls" -v corpus="$1/corpus" -v folder="$2" '
  function norm(s) { s = tolower(s); gsub(/\\[nrt]/, " ", s); gsub(/\\u[0-9a-f][0-9a-f][0-9a-f][0-9a-f]/, " ", s)
                     gsub(/[^a-z0-9]+/, " ", s); s = " " s " "; gsub(/  +/, " ", s); return s }
  BEGIN { FS = "\n"
          while ((getline l < calls) > 0) { split(l, f, "\t"); n++; seq[n] = f[1] + 0; kd[n] = f[2]; ky[n] = f[3]; ex[n] = f[4]
                                           if (f[2] == "write") lastw = f[1] + 0 }
          while ((getline l < corpus) > 0) out = out l }
  { line[NR] = $0 }
  /^- \*\*[^*]+:\*\*/ { sect = $0; sub(/^- \*\*/, "", sect); sub(/:\*\*.*/, "", sect) }
  { owner[NR] = sect }
  sect == "Verified" && match($0, /(^|[[:space:]])R?V[0-9]+[.:]/) { id = substr($0, RSTART, RLENGTH); gsub(/[^RV0-9]/, "", id); def[id] = 1 }
  END {
    for (i = 1; i <= NR; i++) {
      t = line[i]
      # Citations outside Verified: each V-letter must be defined, each file:line must exist.
      if (owner[i] != "Verified" && owner[i] != "") {
        s = t; while (match(s, /[^[:alnum:]R]V[0-9]+([^[:alnum:]]|$)/)) { id = substr(s, RSTART + 1, RLENGTH - 1); gsub(/[^V0-9]/, "", id)
          if (!(id in def) && !(id in said)) { said[id] = 1; printf "dangling\t%s\n", id }
          s = substr(s, RSTART + RLENGTH) } }
      if (owner[i] != "") {
        s = t; while (match(s, /[A-Za-z0-9_.\/-]*[A-Za-z0-9_-]\.[A-Za-z0-9]+:[0-9]+/)) { ref = substr(s, RSTART, RLENGTH); s = substr(s, RSTART + RLENGTH)
          file = ref; sub(/:[0-9]+$/, "", file); ln = ref; sub(/^.*:/, "", ln); ln += 0
          if (file ~ /^\// || file ~ /\.\./ || folder == "") continue
          path = folder "/" file; cnt = 0; ok = 0
          while ((getline x < path) > 0) cnt++
          if (cnt > 0 || (getline x < path) >= 0) ok = 1
          close(path)
          if (ok && ln > cnt && !(ref in said)) { said[ref] = 1; printf "line\t%s\n", ref } } }
      # Runs under Verified: made, in their own words, on the tree as it stands.
      if (owner[i] != "Verified" || !match(t, /(^|[[:space:]])R?V[0-9]+[.:]/)) continue
      id = substr(t, RSTART, RLENGTH); gsub(/[^RV0-9]/, "", id)
      if (t ~ /[Rr]ecord|earlier session|previous session|[Aa]uditor|agent.s run|reviewer.s run/) continue
      rest = t; cmd = ""
      while (match(rest, /`[^`]+`/)) { span = substr(rest, RSTART + 1, RLENGTH - 2); rest = substr(rest, RSTART + RLENGTH)
                                        if (span ~ / /) { cmd = span; after = rest; break } }
      if (cmd == "") continue
      sub(/[[:space:]]+(>|2>|>>)[[:space:]].*$/, "", cmd); sub(/;[[:space:]]*echo[[:space:]].*$/, "", cmd)
      key = norm(cmd); if (length(key) < 12) continue
      last = 0; for (j = 1; j <= n; j++) if (index(ky[j], key)) last = j
      if (!last) { printf "unran\t%s\n", id; continue }
      # The result: what follows the arrow, cut at a comma, semicolon, bracket, "and" or "but" into segments.
      # A segment of 10 characters or more that holds a digit (a count, a status, an id, a time: the parts a
      # memory gets wrong) must be in the session output word for word, so a true part beside a made-up count is
      # still held. One long segment at least must be, so a result paraphrased whole is held too. A segment of
      # words alone beside a quoted one is a note on the result ("in a copy of the tree"), which a resend
      # for it cost a whole reply in the field (2026-12-09). A line whose only result is its exit status is
      # judged by that status alone, and a segment that states an absence (no output, nothing found) quotes
      # nothing.
      res = after; k = index(res, "→"); if (!k) k = index(res, "\\u2192"); if (!k) k = index(res, "->"); if (!k) continue
      res = substr(res, k); sub(/^(→|\\u2192|->)/, "", res)
      st = norm(res)
      if (match(st, / exit (code |status )?[0-9]+ /)) { v = substr(st, RSTART, RLENGTH); sub(/ $/, "", v); sub(/.* /, "", v)
        if (ex[last] != "-" && ex[last] != v) { printf "result\t%s\n", id; continue } }
      m = split(res, seg, /[,;()]|→|\\u2192| and | but /); miss = 0; long = 0; found = 0
      for (q = 1; q <= m; q++) { g = norm(seg[q]); gsub(/ exit (code |status )?[0-9]+ /, " ", g)
        if (g ~ /(^| )(no|none|nothing|empty|zero|0 (match|matches|results?|lines?|files?|errors?))( |$)/) { found = 1; continue }
        if (length(g) < 10) continue
        long = 1
        if (index(out, g)) found = 1
        else if (g ~ /[0-9]/) { miss = 1; break } }
      if (long && !found) miss = 1
      if (miss) { printf "result\t%s\n", id; continue }
      if (kd[last] == "check" && seq[last] < lastw \
          && t !~ /wrong version|before (the|this) (fix|change)|without the (fix|change)|unfixed|revert|stash|checkout|worktree|mutant|mutat|on main|at [0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f]|earlier commit|old(er)? commit|(^|[^[:alnum:]])base(line)?([^[:alnum:]]|$)/) \
        printf "stale\t%s\n", id
    } }'
}
