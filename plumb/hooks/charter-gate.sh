#!/bin/sh
# Runs before each edit and shell command; of the shell commands, only a commit or push counts, and for plumb's
# reviewer and auditor agents, any that sends something off the machine.
# A commit whose message credits an AI tool is held before it is made, since one found after costs an amend, a
# changed hash and a line in the reply (7 of 8 commit replies at fadb8a1 narrated it).
# A push while an unpushed commit adds what looks like a credential is held the same way, while it is still private.
# A reminder can fade behind later context, so such a call whose context lacks a text it depends on is held,
# with a note naming what to load: the charter; each skill the opening load line of a loaded plumb skill names;
# and, for an edit to a path that marks a kind of work, the file beside a skill that governs that kind (below)
# and its skill. A hold covers the model turn it falls in: every call of that turn is held while a text is
# missing, so one parallel batch never half passes, and only a call from a later turn, made once the agent has
# read the hold, goes through, so work outside plumb's scope is never trapped. Without a readable transcript
# (Copilot CLI gives none here) the call goes through, since a hook error would refuse it.
input=$(cat)

# The command as the shell reads it, one line per line of it: JSON's escapes undone, an escaped backslash first
# set aside so the n after it stays an n.
unescape() { sed 's/^"command" *: *"//; s/"$//' | awk 'BEGIN { m = sprintf("%c", 1) } { gsub(/\\\\/, m); gsub(/\\n/, "\n"); gsub(/\\t/, "\t"); gsub(/\\"/, "\""); gsub(m, "\\"); print }'; }

# A shell command read as the shell splits it, nothing in it run: words with their quotes and escapes taken off,
# split into simple commands at ; & | newlines and ( ) { }, a redirection's target, a comment and a
# here-document's text kept out of a command's words. A ( opens a subshell, whose cd ends at its ). Text the
# command hands to a shell (sh or bash -c, script -c, eval, su -c, env -S, find -exec, a command word with spaces
# in it, as watch runs) or runs as a command substitution ($(...) or backticks, in double quotes too; the word it
# sits in keeps a $ for its value) is read the same way, from the folder it starts in, and so are a here-document
# and quoted text in a command that holds a shell word (bash <<EOF, cat <<EOF | sh, printf '...' | bash). Other
# quoted text and here-documents are data. Wrappers that run the next word (sudo, env, timeout, nice, nohup,
# command, exec, time, xargs, watch, stdbuf, setsid, ionice, doas) are passed over to the command they run.
# A git call is the word git, its options (-C, -c, --git-dir) and its subcommand: only a subcommand of push is a
# push, and only commit, merge, cherry-pick, revert, am or pull a commit, so git grep push or git stash push is
# neither.
# mode=sends exits 0 where a command sends something off the machine: a git push; curl or wget; a gh or glab
# call other than a read (a view, list, status, diff, checks, download or watch verb; search, status, help,
# version, browse), or an api call whose method isn't GET, which gh and glab make POST once a field is given,
# except a GraphQL query that names no mutation.
# mode=targets prints "commit	<subcommand>" for each git call that writes a commit (a merge or pull that may
# fast-forward only, or rebases, writes none of its own), "push	" and then "C	<folder or git directory>" for
# each push and each gh repo create --push, relative to the session's folder (the git directory where GIT_DIR
# or --git-dir names one, else the folder a cd, git -C, env -C or sudo -D names), "~	<folder>	<source>" for
# each pull or fetch from a source other than "." (this repository), "pr	" for each gh pr create, and
# "?	<why>" where it can't tell which repository a push runs in, or where text names a git push but the reader
# found no git call at all.
WORDS='
function join(a, b) {
  if (b ~ /^~$/ || b ~ /^~\//) b = "$HOME" substr(b, 2)
  if (b ~ /^\$\{HOME\}/) b = "$HOME" substr(b, 8)
  if (b ~ /^(\$PWD|\$\{PWD\}|\.)(\/|$)/) { sub(/^(\$PWD|\$\{PWD\}|\.)\/?/, "", b); if (b == "") return a }
  if (b ~ /[$`]/ && !(b ~ /^\$HOME(\/|$)/ && substr(b, 6) !~ /[$`]/)) return "?"
  if (b ~ /^~/) return "?"
  if (b ~ /^\// || b ~ /^\$HOME/) return b
  if (a == "?") return "?"
  return a == "." ? b : a "/" b }
function base(x) { sub(/.*\//, "", x); return x }
# x with each single quote written as one a single-quoted word can hold.
function quote(x,    n, k, P, r) { n = split(x, P, "\047"); r = P[1]; for (k = 2; k <= n; k++) r = r "\047\"\047\"\047" P[k]; return r }
function pushes(x) { return x ~ /(^|[^[:alnum:]_.\/-])git[[:space:]]([^;&|]*[[:space:]])?push([^[:alnum:]_-]|$)/ }
function enqueue(text, d, g) { if (nq < 64) { nq++; QT[nq] = text; QA[nq] = d; QG[nq] = g } else over = 1 }
function shell(x) { return x == "sh" || x == "bash" || x == "zsh" || x == "dash" || x == "ksh" }
function endword() {
  if (inw) {
    if (hdnext) { HD[++nhd] = w; hdnext = 0 }
    else if (redir) redir = 0
    else { W[++nw] = w; if (shell(base(w))) sawshell = 1 } }
  w = ""; inw = 0 }
function endcmd() { if (nw) handle(); nw = 0; redir = 0; hdnext = 0 }
# Takes each pending here-document from s past position i, returning the position its last line ends at. Its
# text is kept to read as a script at the end where the command holds a shell word, and is data otherwise.
function heredocs(s, i,    k, m, x, line, body, t) {
  m = split(substr(s, i + 1), L, "\n"); x = 0
  for (k = 1; k <= nhd; k++) {
    body = ""
    while (x < m) {
      line = L[++x]; i += length(line) + 1
      t = line; sub(/^\t+/, "", t)
      if (t == HD[k]) break
      body = body line "\n" }
    nbody++; BT[nbody] = body; BA[nbody] = at; BG[nbody] = gd }
  nhd = 0
  return i }
function parse(s, d, g,    i, n, c, q, v) {
  at = d; gd = g; sp = 0; nw = 0; w = ""; inw = 0; q = ""; redir = 0; hdnext = 0; nhd = 0
  n = length(s)
  for (i = 1; i <= n; i++) {
    c = substr(s, i, 1)
    if (q == "\047") { if (c == "\047") q = ""; else w = w c; continue }
    if (q == "\"") {
      if (c == "\"") { q = ""; continue }
      if (c == "\\" && i < n && index("\"\\$`", substr(s, i + 1, 1))) { i++; w = w substr(s, i, 1); continue }
      w = w c; continue }
    if (c == "\\") { if (i < n) { i++; c = substr(s, i, 1); if (c != "\n") { w = w c; inw = 1 } } continue }
    if (c == "\047" || c == "\"") { q = c; inw = 1; continue }
    if (c == " " || c == "\t") { endword(); continue }
    if (c == "#" && !inw) { while (i < n && substr(s, i + 1, 1) != "\n") i++; continue }
    if (c == "\n") { endword(); endcmd(); if (nhd) i = heredocs(s, i); continue }
    if (c == ";" || c == "&" || c == "|") { endword(); endcmd(); continue }
    if (c == "$" && substr(s, i + 1, 1) == "{") { j = index(substr(s, i), "}"); if (j) { w = w substr(s, i, j); inw = 1; i += j - 1; continue } }
    # A command substitution is read as a script of its own, from the folder it starts in, and stays a word of
    # the command it sits in, one whose value the check cannot know.
    if (c == "`" || (c == "$" && substr(s, i + 1, 1) == "(")) {
      j = c == "`" ? index(substr(s, i + 1), "`") : closer(s, i + 1)
      if (j) { v = c == "`" ? substr(s, i + 1, j - 1) : substr(s, i + 2, j - i - 2); i = c == "`" ? i + j : j
               enqueue(v, at, gd); w = w "$?"; inw = 1; continue }
      endword(); endcmd(); continue }
    if (c == "(") { endword(); endcmd(); spush(); continue }
    if (c == ")") { endword(); endcmd(); spop(); continue }
    if ((c == "{" || c == "}") && !inw) { endcmd(); continue }
    if (c == "<" || c == ">") {
      if (inw && w ~ /^[0-9]+$/) { w = ""; inw = 0 }
      endword()
      if (c == "<" && substr(s, i + 1, 2) == "<<") { i += 2; redir = 1; continue }
      if (c == "<" && substr(s, i + 1, 1) == "<") { i++; if (substr(s, i + 1, 1) == "-") i++; hdnext = 1; continue }
      while (substr(s, i + 1, 1) ~ /[>&|]/) i++
      redir = 1; continue }
    w = w c; inw = 1 }
  endword(); endcmd() }
# The position of the ) that closes the ( at position i of s, past quotes and nested parentheses; 0 if none.
function closer(s, i,    n, k, c, q, depth) {
  n = length(s); q = ""; depth = 0
  for (k = i; k <= n; k++) {
    c = substr(s, k, 1)
    if (q == "\047") { if (c == "\047") q = ""; continue }
    if (c == "\\") { k++; continue }
    if (q == "\"") { if (c == "\"") q = ""; continue }
    if (c == "\047" || c == "\"") { q = c; continue }
    if (c == "(") depth++
    else if (c == ")" && --depth == 0) return k }
  return 0 }
function spush() { sp++; SA[sp] = at; SG[sp] = gd }
function spop() { if (sp > 0) { at = SA[sp]; gd = SG[sp]; sp-- } }
# The index of the word a run of assignments and wrappers runs, setting ldir and lgd as they would.
function unwrap(k,    c, v) {
  while (k <= nw) {
    if (W[k] ~ /^[A-Za-z_][A-Za-z0-9_]*=/) { if (W[k] ~ /^GIT_DIR=/) lgd = substr(W[k], 9); k++; continue }
    c = base(W[k])
    if (c == "sudo" || c == "doas") {
      for (k++; k <= nw && W[k] ~ /^-/; k++) {
        if (W[k] == "-D" || W[k] == "--chdir") { ldir = join(ldir, W[++k]); continue }
        if (W[k] ~ /^--chdir=/) { v = W[k]; sub(/^--chdir=/, "", v); ldir = join(ldir, v); continue }
        if (W[k] ~ /^-[ugCprthU]$/ || W[k] ~ /^--(user|group|close-from|prompt|role|type|host|other-user)$/) k++ }
      continue }
    if (c == "env") {
      for (k++; k <= nw && (W[k] ~ /^-/ || W[k] ~ /^[A-Za-z_][A-Za-z0-9_]*=/); k++) {
        if (W[k] ~ /^GIT_DIR=/) lgd = substr(W[k], 9)
        else if (W[k] == "-C" || W[k] == "--chdir") ldir = join(ldir, W[++k])
        else if (W[k] ~ /^--chdir=/) { v = W[k]; sub(/^--chdir=/, "", v); ldir = join(ldir, v) }
        else if (W[k] == "-u" || W[k] == "--unset") { if (W[++k] == "GIT_DIR") lgd = "" }
        else if (W[k] == "-S" || W[k] == "--split-string") { v = W[++k]; for (k++; k <= nw; k++) v = v " " W[k]; enqueue(v, ldir, lgd != "" ? lgd : gd); return nw + 1 } }
      continue }
    if (c == "timeout") { for (k++; k <= nw && W[k] ~ /^-/; k++) if (W[k] ~ /^-[sk]$/ || W[k] ~ /^--(signal|kill-after)$/) k++; k++; continue }
    if (c == "nice" || c == "watch" || c == "ionice" || c == "stdbuf" || c == "xargs" || c == "exec" || c == "time" \
        || c == "nohup" || c == "command" || c == "builtin" || c == "setsid" || c == "chronic" || c == "unbuffer") {
      for (k++; k <= nw && W[k] ~ /^-/; k++)
        if ((c == "nice" && W[k] == "-n") || (c == "watch" && W[k] ~ /^-[nd]$/) || (c == "ionice" && W[k] ~ /^-[cnpP]$/) \
            || (c == "stdbuf" && W[k] ~ /^-[ioe]$/) || (c == "xargs" && W[k] ~ /^-[ILnPsdEa]$/) || (c == "exec" && W[k] == "-a")) k++
      continue }
    break }
  return k }
# Reads the git call at word g, with the folder d its words start in: sets gitsub to its subcommand, gi to that
# word, and gdir and ggd to the folder and git directory it runs in.
function gitcall(g, d,    i, v) {
  gdir = d; ggd = ""
  for (i = g + 1; i <= nw && W[i] ~ /^-/; i++) {
    if (W[i] == "-C" && i < nw) { gdir = join(gdir, W[++i]); continue }
    if (W[i] == "--git-dir" && i < nw) { ggd = W[++i]; continue }
    if (W[i] ~ /^--git-dir=/) { ggd = W[i]; sub(/^--git-dir=/, "", ggd); continue }
    if ((W[i] == "-c" || W[i] == "--work-tree" || W[i] == "--namespace" || W[i] == "--config-env") && i < nw) i++ }
  gi = i; gitsub = i <= nw ? W[i] : "" }
function sendsgh(k,    c, j, verb, m, method, f, query) {
  c = base(W[k])
  for (j = k + 1; j <= nw && W[j] ~ /^-/; j++) if (W[j] ~ /^(-R|--repo|--hostname)$/) j++
  if (j > nw) return 0
  if (W[j] == "api") {
    method = "GET"
    for (m = j + 1; m <= nw; m++) if (W[m] ~ /^(-f|-F|--field|--raw-field|--input|--form)(=|$)/ || W[m] ~ /^-[fF]./) {
      method = "POST"
      f = W[m] ~ /^(-f|-F|--field|--raw-field)$/ ? W[m + 1] : W[m]; sub(/^(-[fF]|--field=|--raw-field=)/, "", f)
      if (f ~ /^query=/) query = substr(f, 7) }
    # A GraphQL query reads; only a mutation writes, though gh sends either by POST, so text naming one sends.
    if (W[j + 1] == "graphql" && query ~ /^[[:space:]]*(query([^[:alnum:]_]|$)|\{)/ && query !~ /mutation/) method = "GET"
    for (m = j + 1; m <= nw; m++) {
      if ((W[m] == "-X" || W[m] == "--method") && m < nw) method = W[m + 1]
      else if (W[m] ~ /^--method=/) { method = W[m]; sub(/^--method=/, "", method) }
      else if (W[m] ~ /^-X./) method = substr(W[m], 3) }
    return toupper(method) != "GET" }
  if (W[j] ~ /^(status|search|help|version|completion|browse|--version|--help)$/) return 0
  for (j++; j <= nw && W[j] ~ /^-/; j++) if (W[j] ~ /^(-R|--repo)$/) j++
  verb = j <= nw ? W[j] : ""
  return index(" view list ls status diff checks download watch ", " " verb " ") == 0 }
# Whether the git call at word gi writes a commit of its own: a merge or pull does unless it may only
# fast-forward, and a pull that rebases replays commits already local.
# A merge or pull adds no line that neither parent holds (a conflict stops an && chain, and its resolution is
# a later commit), so only these write lines the scan has not read.
function writes() { return index(" commit cherry-pick revert am ", " " gitsub " ") > 0 }
function handle(    k, c, i, j, v, d, p, g) {
  ldir = at; lgd = ""
  # A command substitution runs, inside double quotes or an assignment too.
  for (i = 1; i <= nw; i++) { script[i] = 0; if (W[i] ~ /\$\(|`/) { enqueue(W[i], at, gd); script[i] = 3 } }
  k = unwrap(1)
  if (k > nw) { if (lgd != "") gd = lgd; return }
  c = base(W[k])
  if (c == "cd" || c == "pushd") {
    for (k++; k <= nw && W[k] ~ /^-[LPe@]+$/; k++) ;
    at = k > nw ? "$HOME" : W[k] == "-" ? "?" : join(at, W[k]); return }
  if (c == "popd") { at = "?"; return }
  if (c == "export" || c == "declare" || c == "typeset" || c == "local" || c == "readonly") {
    for (k++; k <= nw; k++) if (W[k] ~ /^GIT_DIR=/) gd = substr(W[k], 9); return }
  if (c == "unset") { for (k++; k <= nw; k++) if (W[k] == "GIT_DIR") gd = ""; return }
  g = lgd != "" ? lgd : gd
  if (W[k] ~ /[[:space:]]/ && !script[k]) script[k] = 1
  # The -c of a shell or of script takes its script from the first word after its options, past a --.
  if (shell(c) || c == "script") {
    for (i = k + 1; i < nw; i++) if (W[i] ~ /^-[A-Za-z]*c[A-Za-z]*$/ || W[i] == "--command") {
      for (j = i + 1; j < nw && W[j] ~ /^-/ && W[j] != "--"; j++) ;
      if (W[j] == "--") j++
      script[j] = 1; break } }
  # find runs what follows each -exec or -ok, up to its ; or +.
  if (c == "find") for (i = k + 1; i <= nw; i++) if (W[i] ~ /^-(exec|execdir|ok|okdir)$/) {
    v = ""; for (j = i + 1; j <= nw && W[j] != ";" && W[j] != "+"; j++) v = v " \047" quote(W[j]) "\047"; enqueue(v, ldir, g); i = j }
  if (c == "eval") { v = ""; for (i = k + 1; i <= nw; i++) v = v " " W[i]; enqueue(v, ldir, g); for (i = k + 1; i <= nw; i++) script[i] = 2 }
  if (c == "su") { for (i = k + 1; i < nw; i++) if (W[i] == "-c" || W[i] == "--command") script[i + 1] = 1 }
  for (i = k; i <= nw; i++) {
    if (script[i] == 1) enqueue(W[i], ldir, g)
    # Quoted text that names a push or a send is data, unless the command pipes text into a shell, read at the end.
    else if (!script[i] && W[i] ~ /[[:space:]]/ && (pushes(W[i]) || W[i] ~ /(^|[^[:alnum:]_-])(curl|wget|gh|glab)[[:space:]]/)) {
      v = W[i]; gsub(/\\n/, "\n", v); nbody++; BT[nbody] = v; BA[nbody] = ldir; BG[nbody] = g } }
  if (script[k] == 1) return
  if (mode == "sends") {
    if (c == "curl" || c == "wget") hit = 1
    if ((c == "gh" || c == "glab") && sendsgh(k)) hit = 1
    for (i = k; i <= nw; i++) if (base(W[i]) == "git") { gitcall(i, ldir); if (gitsub == "push") hit = 1 }
    return }
  # gh repo create --push runs its own git push from the folder --source names, which it needs.
  if (c == "gh" && W[k + 1] == "repo" && W[k + 2] == "create") {
    v = ""; p = 0
    for (i = k + 3; i <= nw; i++) {
      if (W[i] == "--push" || W[i] == "--push=true") p = 1
      else if ((W[i] == "--source" || W[i] == "-s") && i < nw) v = W[++i]
      else if (W[i] ~ /^(--source|-s)=/) { v = W[i]; sub(/^(--source|-s)=/, "", v) } }
    if (p && v != "") { found = 1; print "push\t"; d = join(ldir, v)
      if (d == "?") print "?\ta folder or git directory set by a variable, cd - or popd"; else print "C\t" d } }
  # gh pr create opens a pull request: a transition the checks and the review are held to, as a push is.
  if (c == "gh" && W[k + 1] == "pr" && W[k + 2] == "create") print "pr\t"
  for (i = k; i <= nw; i++) {
    if (base(W[i]) != "git") continue
    gitcall(i, ldir)
    sawgit = 1
    if (writes()) print "commit\t" gitsub
    if (ggd == "") ggd = g
    d = ggd != "" ? join(gdir, ggd) : gdir
    # What a pull or fetch brings from a configured remote is on its remote-tracking branches, which the scan
    # counts as sent; what it brings from a path or URL is on none, and isn'"'"'t in the repository yet to read.
    if (gitsub == "pull" || gitsub == "fetch") {
      for (j = gi + 1; j <= nw && W[j] ~ /^-/; j++)
        if (W[j] ~ /^(--depth|--deepen|--shallow-since|--shallow-exclude|-j|--jobs|-o|--server-option|--refmap|--upload-pack|--negotiation-tip|--recurse-submodules-default|-s|--strategy|-X|--strategy-option)$/) j++
      if (j <= nw && W[j] != ".") print "~\t" d "\t" W[j] }
    if (gitsub != "push") continue
    found = 1; print "push\t"
    if (d == "?") print "?\ta folder or git directory set by a variable, cd - or popd"; else print "C\t" d } }
BEGIN { RS = "\001" }
{ enqueue($0, ".", ""); named = pushes($0) }
END {
  for (qi = 1; qi <= nq; qi++) {
    parse(QT[qi], QA[qi], QG[qi])
    for (b = 1; b <= nbody; b++) if (sawshell) enqueue(BT[b], BA[b], BG[b]); else if (pushes(BT[b])) data = 1
    nbody = 0 }
  if (mode == "sends") exit hit || over ? 0 : 1
  if (over && (found || named)) print "?\tmore scripts inside scripts than the check reads"
  if (named && !found && !data && !sawgit) print "?\tno git push the check could read in it" }'
# Whether a command sends anything off the machine (WORDS, mode=sends).
sends() { unescape | LC_ALL=C awk -v mode=sends "$WORDS"; }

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
    # Cheap first: only a command whose text names git and a commit or push is read word by word, and only one
    # the reader finds a git commit or push in (or a push it can't read) counts.
    printf '%s' "$command" | grep -Eq '(^|[^[:alnum:]_-]|\\n)git([[:space:]][^;&|]*)?[[:space:]](commit|push)([^[:alnum:]_-]|$)|(^|[^[:alnum:]_-]|\\n)gh[[:space:]][^;&|]*(--push|pr[[:space:]]+create)' || exit 0
    targets=$(printf '%s\n' "$command" | unescape | LC_ALL=C awk -v mode=targets "$WORDS")
    printf '%s\n' "$targets" | grep -q '^pr	' && opens=1
    printf '%s\n' "$targets" | grep -Eq '^(commit	commit|push	|\?	)' || [ -n "${opens:-}" ] || exit 0 ;;
  *'"Edit"' | *'"Write"' | *'"MultiEdit"' | *'"NotebookEdit"' | *'"apply_patch"') ;;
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
# hold was read. Only the result of a call this hook can hold counts (an edit, or a shell command that names a
# git commit or push, or gh with --push), since any other call's output is text the work read, which can quote a hold to lift it.
# Where the transcript names no turn for the held call (a layout other than Claude Code's), the hold, once
# written, is taken as read. A compaction starts the count again.
state() {
  want="$1" LC_ALL=C awk '
  function grab(s, key,    m) { if (match(s, "\"" key "\":\"[^\"]*\"")) { m = substr(s, RSTART, RLENGTH); sub(/^"[^"]*":"/, "", m); sub(/"$/, "", m); return m } return "" }
  index($0, "\"subtype\":\"compact_boundary\"") || (index($0, "The conversation was just " "compacted") && !index($0, "\"tool_use\"") && !index($0, "\"tool_result\"") && !index($0, "function_call")) { held = ""; read = 0; compacted = 1; next }
  index($0, "\"type\":\"assistant\"") {
    turn = grab($0, "id")
    s = $0
    while (match(s, /"type":"tool_use","id":"[^"]*"/)) {
      u = substr(s, RSTART, RLENGTH); sub(/.*"id":"/, "", u); sub(/"$/, "", u); call[u] = turn
      s = substr(s, RSTART + RLENGTH)
      # The text of this call alone: up to the next call in the entry.
      one = s; if (match(one, /"type":"tool_use","id":"/)) one = substr(one, 1, RSTART - 1)
      name = grab(one, "name")
      holds[u] = name == "Edit" || name == "Write" || name == "MultiEdit" || name == "NotebookEdit" || name == "apply_patch" \
        || (name == "Bash" && (one ~ /git([^"\\]|\\.)*(commit|push)/ || one ~ /gh([^"\\]|\\.)*(--push|pr[[:space:]]+create)/)) }
    if (held != "" && turn != "" && turn != held) read = 1
    next }
  index($0, "\"tool_result\"") && index($0, ENVIRON["want"]) {
    id = grab($0, "tool_use_id")
    if (id != "" && call[id] != "") { if (holds[id]) { held = call[id]; read = 0 } } else read = 1 }
  END { print (read ? "read" : "unread") (compacted ? " compacted" : "") }' "$transcript"
}

# The same credit check-commit.sh applies to a commit made (scripts/test_check_reply.py holds the two equal),
# read here from the message the call carries: inline, in a heredoc, or in the file -F or --file names. Each
# quote starts a line, so a trailer given as its own -m argument reads as the line it becomes.
CREDIT='(^|\\n)[[:space:]]*co-authored-by:[[:space:]]*((claude( (code|opus|sonnet|haiku)[^<\\]*)?|(github )?copilot|cursor( agent)?|gemini( code assist)?|(openai )?codex|chatgpt|(claude|copilot|cursor|gemini|codex|chatgpt|openai)[^<\\[:space:]]*\[bot\])[[:space:]]*(<|\\n|$)|[^<\\]*<(noreply@(anthropic|openai)\.com|[0-9]+\+copilot@users\.noreply\.github\.com|cursoragent@cursor\.com|[0-9]+\+(claude|copilot|cursor|gemini|codex|chatgpt|openai)[^>\\@]*\[bot\]@users\.noreply\.github\.com)>)|(^|\\n)[[:space:]]*(generated-by|assisted-by|[a-z]+-session):([^\\<]|\\[^n])*(claude|anthropic|openai|codex|copilot|gemini|cursor|\bai\b)|(^|\\n)[^[:alnum:]\\]*(generated|written|created) (with|by) [^[:alnum:]]*(claude|codex|copilot|gemini|chatgpt|cursor|an? ai\b|ai\b)'
if [ -n "${command:-}" ] && printf '%s\n' "$targets" | grep -q '^commit	commit$'; then
  text=$(printf '%s\n' "$command" | unescape)
  cwd=$(printf '%s' "$input" | grep -Eo '"cwd" *: *"([^"\\]|\\.)*"' | head -n 1 | sed 's/.*: *"//; s/"$//; s/\\\\/\\/g')
  # A quoted path keeps its spaces.
  files=$(printf '%s\n' "$text" | grep -Eo -- "(-F|--file)[= ]*('[^']*'|\"[^\"]*\"|[^ ;&|<>'\"]+)" \
    | sed -E "s/^(-F|--file)[= ]*//; s/^['\"]//; s/['\"]\$//" | grep -v '^-$')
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

# A push is the point after which a credential in a commit counts as leaked (charter rule 17), so every commit it
# could send is read for one first: each commit of the repository it runs in (git -C, a cd before it, GIT_DIR or
# --git-dir, inside a subshell or a script handed to a shell too), and of each populated submodule in it, that a ref
# or a worktree's HEAD holds and no remote-tracking branch or shallow boundary does, a merge's own lines included.
# HEAD's and those of each word of the command that names a commit (or --all, --mirror, --branches, --tags) are
# read first, up to 32 MB of diff (more holds it once as unread); the other refs' after, up to 32 MB more, past
# which they go unread without a hold, so stale branches can't hold every push. Which of them the push sends
# isn't worked out: that rests on refspecs, the configuration and every git call before it in the command, which
# a reading of the command gets wrong. They are found locally, since asking the remote is itself a network call. The shapes are check-commit.sh's (scripts/test_charter_gate.py holds the two equal).
# Held once, as a credit is: a match that is no credential (a fixture, an example), or one on a ref this push
# doesn't send, goes through when made again. The note names commit, file and line in plain characters, never
# the value.
if [ -n "${command:-}" ] && printf '%s\n' "$targets" | grep -Eq '^(push|\?)	'; then
  SECRET='-----BEGIN ([A-Z]+ )*PRIVATE KEY-----|(AKIA|ASIA)[0-9A-Z]{16}|(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{22,}|glpat-[A-Za-z0-9_-]{20}|xox[abposr]-[A-Za-z0-9-]{10,}|(sk|rk)_live_[A-Za-z0-9]{20,}|(^|[^A-Za-z0-9_-])sk-(ant-|proj-)?[A-Za-z0-9_-]{32,}|AIza[0-9A-Za-z_-]{35}|npm_[A-Za-z0-9]{36}'
  cwd=$(printf '%s' "$input" | grep -Eo '"cwd" *: *"([^"\\]|\\.)*"' | head -n 1 | sed 's/.*: *"//; s/"$//; s/\\\\/\\/g')
  # A commit the command itself makes, or brings in from a path or URL, doesn't exist when this check runs, so
  # nothing could read it before it is sent: held once, so the agent commits or pulls, lets the commit check run,
  # then pushes.
  brought="the command makes or brings in commits before it pushes"
  # A repository and each populated submodule in it, nested ones too, one per line: a push with
  # --recurse-submodules=on-demand, or push.recurseSubmodules set, sends a submodule's commits too.
  repos() {
    printf '%s\n' "$1"
    top=$(git -C "$1" rev-parse --show-toplevel 2>/dev/null) && [ -f "$top/.gitmodules" ] || return 0
    git -C "$top" ls-files -s -z 2>/dev/null | tr '\000' '\n' | top="$top" awk -F '\t' '$1 ~ /^160000 / { print ENVIRON["top"] "/" $2 }' \
      | while IFS= read -r m; do [ -e "$m/.git" ] && repos "$m"; done
  }
  # The command's words that may name what it sends: a ref, a hash, the source of src:dst, and --all, --mirror,
  # --branches or --tags as the refs they send. Only plain characters, none an option, so each passes as data.
  words=$(printf '%s\n' "$command" | unescape | tr ' \t"();&|<>'"'" '\n\n\n\n\n\n\n\n\n\n\n' \
    | sed 's/^+//; s/:.*//' | awk '/^--(all|branches|tags)$/ { print; next } $0 == "--mirror" { print "--all"; next }
        /^[A-Za-z0-9._\/@{}~^-]+$/ && !/^-/ && !seen[$0]++')
  # Each repository's scan, and an "unread	<why>" line where a push's repository or commits can't be read.
  scan=$(printf '%s\n' "$targets" | awk -F '\t' -v brought="$brought" '$1 == "?" { print "unread\t" $2; next }
      $1 == "commit" { print "unread\t" brought; next } $1 == "C" || $1 == "~" { print }' \
    | awk '!seen[$0]++' | while IFS="$(printf '\t')" read -r t d src; do
    [ "$t" = unread ] && { printf 'unread\t%s\n' "$d"; continue; }
    # A leading $HOME is expanded from the hook's own environment, as check-commit.sh does.
    r=$d
    [ "${r#\$HOME}" != "$r" ] && r="$HOME${r#\$HOME}"
    [ "$r" = . ] && r=${cwd:-.}
    [ "${r#/}" = "$r" ] && r="${cwd:-.}/$r"
    # git -C reads a git directory, which GIT_DIR or --git-dir names, as it reads a folder.
    # A pull or fetch from a configured remote brings what lands on its remote-tracking branches, already sent.
    if [ "$t" = "~" ]; then
      git -C "$r" config --get "remote.$src.url" >/dev/null 2>&1 || printf 'unread\t%s\n' "$brought"
      continue
    fi
    # A push run where no repository is fails without sending anything, unless the folder was misread, so it is
    # held as unread rather than passed.
    git -C "$r" rev-parse --git-dir >/dev/null 2>&1 || { printf 'unread\ta folder that holds no repository\n'; continue; }
    repos "$r" | while IFS= read -r m; do
      # A commit whose parents a shallow fetch cut came from a remote: read as a root, it would add its whole tree.
      shallow=$(cd "$m" 2>/dev/null && f=$(git rev-parse --git-path shallow 2>/dev/null) && [ -f "$f" ] && sed 's/^/^/' "$f")
      first=$( { echo HEAD; printf '%s\n' "$words" | grep -v '^--'; } | sed 's/$/^{commit}/' \
        | git -C "$m" cat-file --batch-check='%(objectname)' 2>/dev/null | grep -E '^[0-9a-f]{40,64}$'
        printf '%s\n' "$words" | grep '^--')
      # $1 the revisions read and $2 those left out, newest first up to 32 MB of diff (about 1.3 s here), a bound by
      # size, not by count, so every one of many small commits is read; past it, $3 is printed as unread, and where
      # $3 is set, so is a git log that fails. --all is
      # every ref (notes and the stash too) and each worktree's HEAD; maintenance's prefetched refs came from a
      # remote. A merge's diff is read against every parent (--cc), so a line it adds that neither side had is read
      # too. GIT_NO_LAZY_FETCH keeps a partial clone from fetching a missing blob over the network (git 2.45.1 and
      # the 2.39.4 to 2.44.1 security releases; older git ignores it), and a git log that fails, as it then does, is
      # held as unread rather than read as clean.
      logs() {
        { [ -n "$shallow" ] && printf '%s\n' "$shallow"
          } | { GIT_NO_LAZY_FETCH=1 git -C "$m" log -p --cc --no-textconv --no-ext-diff --no-color -U0 --format='commit %h' \
            $1 --stdin --not --remotes --glob=refs/prefetch/ $2 -- 2>/dev/null; echo "exit $?"; } \
          | LC_ALL=C awk -v why="$3" '/^exit [0-9]+$/ { if ($2 != 0 && why != "") print "unread\tcommits git log could not read"; next }
              { n += length($0) + 1; if (n > 33554432) { if (why != "") print "unread\t" why; exit } print }'
      }
      [ -n "$first" ] && logs "$first" "" "commits past the newest 32 MB of diff it reads on HEAD or a ref the command names"
      logs --all "$first" ""
    done
  done)
  unread=$(printf '%s\n' "$scan" | sed -n 's/^unread	//p' | awk '!seen[$0]++' | head -n 3 \
    | awk '{ printf "%s%s", (NR > 1 ? "; " : ""), $0 }')
  # A line's place in the commit: a combined diff (a merge's, @@@) has one column per parent, and a line is in
  # the commit where no column says it was removed, and added by it where a column says so.
  found=$(printf '%s\n' "$scan" | grep -v '^unread	' \
    | awk '/^commit [0-9a-f]+$/ { c = $2; next }
           /^\+\+\+ / { f = substr($0, 7); next }
           /^@@/ { match($0, /^@+/); k = RLENGTH - 1; match($0, /\+[0-9]+/); n = substr($0, RSTART + 1, RLENGTH - 1); next }
           /^[-+ ]/ && k { p = substr($0, 1, k); if (p ~ /-/) next
                           if (p ~ /\+/) printf "%s %s:%d\t%s\n", c, f, n, substr($0, k + 1); n++ }' \
    | grep -E -- "	.*($SECRET)" | cut -f 1 | awk '!seen[$0]++' | head -n 5 \
    | awk '{ if ($0 !~ /^[A-Za-z0-9._\/: -]+$/ || length($0) > 120) $0 = "a path with other characters"
             printf "%s%s", (NR > 1 ? ", " : ""), $0 }')
  if [ -n "$found" ]; then
    # The checksum names the matches and the call, so a read hold lets through only that call made again: a later
    # push that sends the commit is held.
    first="plumb held this push ($(printf '%s\n' "$found" "$command" | cksum | cut -d ' ' -f 1)): a local commit no remote-tracking branch holds adds what looks like a credential, at $found; it may be on a ref this push doesn't send."
    case "$(state "$first")" in read*) ;; *)
      reason="$first Once pushed it counts as leaked, so take it out of those commits first, and name it in every reply by where it lives, never by its value (charter rule 17). If it is no credential (a test fixture, an example), or you have checked that this push doesn't send that commit, make the call again as it is in your next step."
      printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"%s"}}\n' "$reason"
      exit 0 ;;
    esac
  fi
  # A push whose repository or commits can't be read is held once rather than let through unread: the operator
  # checks what it sends, or the agent writes it in a form the check reads. A hold for the charter comes first.
  if [ -n "$unread" ]; then
    first="plumb held this push ($(printf '%s\n' "$command" | cksum | cut -d ' ' -f 1)): the check can't read every commit it may send ($unread), so nothing has read them for a credential."
    case "$(state "$first")" in read*) ;; *)
      unread_hold="$first Push in a call of its own, once any commit or pull from a path or URL has run, in a repository the check can name (git -C <repository> push); or, once you have read what it sends and found no credential, make the call again as it is in your next step." ;;
    esac
  fi
fi
# A commit, push or pull request is where the work leaves its edit loop, so the evidence it carries must judge
# the tree it sends (evidence.sh reads what the session did): a check run (tests, a linter, a build) after the
# last change to the project's code, charter rule 14's "after the last"; and before a push or pull request, a
# review started or answered after that change, plumb-build's step 7. Without these, a reply can report a
# check and a review that judged an earlier tree, and the holds that read the reply come too late, after the
# commit or the pull request already exists. Held once, as the other holds are: the agent runs what is missing,
# or makes the call again where none applies (a project with no checks, `plumb agents: off`).
if [ -n "${command:-}" ]; then
  move=""
  printf '%s\n' "$targets" | grep -q '^commit	commit$' && move="commit"
  printf '%s\n' "$targets" | grep -Eq '^(push	|\?	)' && move="push"
  [ -n "${opens:-}" ] && move="pull request"
  cwd=$(printf '%s' "$input" | grep -Eo '"cwd" *: *"([^"\\]|\\.)*"' | head -n 1 | sed 's/.*: *"//; s/"$//; s/\\\\/\\/g')
  if [ -n "$move" ] && evdir=$(mktemp -d 2>/dev/null); then
    . "$here/evidence.sh"
    ev_read "$transcript" "$cwd" "$evdir"
    since=$(ev_since "$evdir")
    rm -rf "$evdir"
    wrote=${since%% *} rest=${since#* } checked=${rest%% *} reviewed=${rest#* }
    sum=$(printf '%s\n' "$command" | cksum | cut -d ' ' -f 1)
    if [ "$wrote" -gt 0 ] && [ "$wrote" -gt "$checked" ]; then
      first="plumb held this $move ($sum): the project's code changed after the last check run in this session, so no test, linter or build has judged the tree it sends."
      case "$(state "$first")" in read*) ;; *)
        reason="$first Run the project's checks on the code as it stands now (charter rule 14), tell any failure the change caused from one already there, then make the call again in your next step. If the project has no check that reaches this change, make the call again as it is and say so under Unchecked."
        printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"%s"}}\n' "$reason"
        exit 0 ;;
      esac
    fi
    if [ "$move" != commit ] && [ "$wrote" -gt 0 ] && [ "$wrote" -gt "$reviewed" ] && ! instructed "${cwd:-.}" "$transcript" 'plumb agents: *off'; then
      first="plumb held this $move ($sum): the project's code changed after the last review round started, or no review ran, so no independent review has judged what it sends."
      case "$(state "$first")" in read*) ;; *)
        reason="$first Start the plumb-reviewer agent with plumb-build's step 7 brief, or send the reviewer already started the new state for another round, and answer its findings; then make the call again in your next step. If no agent can start here, or the operator turned reviews off, make the call again as it is and name that under Reviewed."
        printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"%s"}}\n' "$reason"
        exit 0 ;;
      esac
    fi
  fi
fi

# Ends the hook: with the unread push's hold where there is one, else letting the call through.
pass() {
  [ -n "${unread_hold:-}" ] && printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"%s"}}\n' "$unread_hold"
  exit 0
}

# The paths an edit names: Claude Code's file_path or notebook_path, Codex's apply_patch file headers.
paths=$(printf '%s' "$input" | grep -Eo '"(file|notebook)_path" *: *"([^"\\]|\\.)*"' | sed 's/.*: *"//; s/"$//'
  printf '%s' "$input" | grep -Eo '\*\*\* (Update|Add|Delete) File: [^\\"]*' | sed 's/^\*\*\* [A-Za-z]* File: //')
# Paths that mark a kind of work, and the file that governs it: a manifest or lockfile, a dependency; a pipeline,
# image or infrastructure definition; a migration; the work's record. A pattern with a slash matches the path,
# one without the file's name.
kind() {
  case "/$1" in
    */.git/plumb/*|*/.git/modules/*/plumb/*|*/plumb/records/*) echo plumb/record.md; return ;;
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
[ -n "$missing" ] || pass

names=$(printf '%s\n' "$missing" | sed 's/^plumb$/the plumb charter/; s|^plumb/\(.*\)$|the charter'"'"'s \1|; s|^\(plumb-[a-z]*\)/\(.*\)$|\1'"'"'s \2|' \
  | awk '{ a[NR] = $0 } END { for (i = 1; i <= NR; i++) printf "%s%s", a[i], (i < NR - 1 ? ", " : i == NR - 1 ? " and " : "") }')
[ "$(printf '%s\n' "$missing" | wc -l)" -gt 1 ] && verb="aren't" || verb="isn't"
first="plumb held this call: $names $verb loaded in this context."

state=$(state "$first")
case "$state" in read*) pass ;; esac
case "$state" in *compacted) after=" After a compaction, read the work's record first." ;; *) after="" ;; esac

reason="$first$after Load each one named whole (for the charter, also the plumb skills whose descriptions fit this call's phase, unless their full text is in context), then make the call again in your next step: every call in this step is held. If this call is no part of software engineering work, make it again as it is in your next step."
printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"%s"}}\n' "$reason"
