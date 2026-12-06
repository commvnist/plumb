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
# push, and only commit, merge, cherry-pick, revert or am a commit, so git grep push or git stash push is neither.
# mode=sends exits 0 where a command sends something off the machine: a git push; curl or wget; a gh or glab
# call other than a read (a view, list, status, diff, checks, download or watch verb; search, status, help,
# version, browse), or an api call whose method isn't GET, which gh and glab make POST once a field is given,
# except a GraphQL query that names no mutation.
# mode=targets prints "commit	<subcommand>" for each git commit, "push	" for each push, and one
# "<C|G>	<folder or git directory>	<ref>" line for each ref each push names, relative to the session's folder
# (G where GIT_DIR or --git-dir names the repository, C where a cd, git -C, env -C or sudo -D does), the ref
# being the push's source (a refspec's left side), --branches, --all, --tags, or --default where it names none;
# and, before a push, a "~"-marked ref line for each ref an earlier git call brings in (brings, below); "push	"
# with "<C>	<folder>	--gh" for gh repo create --push; and "?	<why>" where it can't tell which repository a push
# runs in or what it sends: a ref held in a variable or a command's output, HEAD or the default after an earlier
# commit, revert or am, or text that names a git push where the reader found no git call at all.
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
# Whether x is a command substitution that prints the current branch, as a push names it: read as HEAD.
function current(x) { return x ~ /^[[:space:]]*git[[:space:]]+(branch[[:space:]]+--show-current|rev-parse[[:space:]]+--abbrev-ref[[:space:]]+HEAD|symbolic-ref[[:space:]]+--short[[:space:]]+HEAD)[[:space:]]*$/ }
function pushes(x) { return x ~ /(^|[^[:alnum:]_.\/-])git[[:space:]]([^;&|]*[[:space:]])?push([^[:alnum:]_-]|$)/ }
function enqueue(text, d, g) { if (nq < 64) { nq++; QT[nq] = text; QA[nq] = d; QG[nq] = g } else over = 1 }
function shell(x) { return x == "sh" || x == "bash" || x == "zsh" || x == "dash" || x == "ksh" }
function endword() {
  if (inw) {
    if (hdnext) { HD[++nhd] = w; hdnext = 0 }
    else if (redir) redir = 0
    else { W[++nw] = w; if (shell(base(w))) sawshell = 1 } }
  w = ""; inw = 0 }
# sep is the operator that ended the last command read: "&&" where the next runs only if it succeeded.
function endcmd(o) { if (nw) { handle(); sep = o } nw = 0; redir = 0; hdnext = 0 }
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
  at = d; gd = g; sp = 0; nw = 0; w = ""; inw = 0; q = ""; redir = 0; hdnext = 0; nhd = 0; sep = ""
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
    if (c == "&" && substr(s, i + 1, 1) == "&") { i++; endword(); endcmd("&&"); continue }
    if (c == ";" || c == "&" || c == "|") { endword(); endcmd(); continue }
    if (c == "$" && substr(s, i + 1, 1) == "{") { j = index(substr(s, i), "}"); if (j) { w = w substr(s, i, j); inw = 1; i += j - 1; continue } }
    # A command substitution is read as a script of its own, from the folder it starts in, and stays a word of
    # the command it sits in, one whose value the check cannot know.
    if (c == "`" || (c == "$" && substr(s, i + 1, 1) == "(")) {
      j = c == "`" ? index(substr(s, i + 1), "`") : closer(s, i + 1)
      if (j) { v = c == "`" ? substr(s, i + 1, j - 1) : substr(s, i + 2, j - i - 2); i = c == "`" ? i + j : j
               enqueue(v, at, gd); w = w (current(v) ? "HEAD" : "$?"); inw = 1; continue }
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
# Each ref named by a git call that moves HEAD to it or brings its commits in (checkout, switch, reset, rebase,
# merge, cherry-pick, or a pull or fetch from this repository, "."), kept as an extra ref every later push reads,
# marked ~ so the scan passes over a word that names no commit (a path, a branch not made yet); a branch that
# checkout -b or switch -c makes is read as the commit it starts from. A ref the check can'"'"'t read sets exq.
# A checkout or switch to one ref moves HEAD there: kept in HT as what HEAD names, while && joins each later call.
function brings(t, d,    j, v, n, r, R, newb, start, words, paths) {
  words = 0; newb = ""; start = ""; paths = 0
  for (j = gi + 1; j <= nw; j++) { v = W[j]
    if (v == "--") { paths = 1; break }
    if (v ~ /^-[bBcC]$/ || v == "--orphan") { newb = W[++j]; continue }
    if (v == "-") { exq = 1; continue }
    if (v ~ /^-/ || v ~ /[[:space:][:cntrl:]]/) continue
    # A pull or fetch reads its own refs only from ".", this repository; from any other remote they arrive on its
    # remote-tracking branches, which a push scan already counts as sent.
    if (++words == 1 && gitsub ~ /^(pull|fetch)$/) { if (v != ".") return; continue }
    sub(/^\+/, "", v); sub(/:.*/, "", v)
    if (v ~ /[$`]/ || v ~ /@\{-/) { exq = 1; continue }
    n = split(v, R, /\.\.\.?/)
    for (r = 1; r <= n; r++) if (R[r] != "") {
      if (d == "?") exq = 1; else EX[++nex] = t "\t" d "\t~" R[r]
      if (start == "") start = R[r] } }
  if (newb != "") AL[newb] = start != "" ? "~" start : "HEAD"
  if ((gitsub == "checkout" || gitsub == "switch") && !paths && words == 1 && start != "" && d != "?") HT[t "\t" d] = start }
function handle(    k, c, i, j, n, any, del, opts, remote, v, d, t, p, g, x) {
  ldir = at; lgd = ""
  # A call after a ; or || runs whether or not an earlier checkout did, so HEAD may be where it was.
  if (sep != "&&") for (x in HT) delete HT[x]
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
  # gh repo create --push runs its own git push from the folder --source names, which it needs: of HEAD, or of
  # every ref where that repository is bare.
  if (c == "gh" && W[k + 1] == "repo" && W[k + 2] == "create") {
    v = ""; p = 0
    for (i = k + 3; i <= nw; i++) {
      if (W[i] == "--push" || W[i] == "--push=true") p = 1
      else if ((W[i] == "--source" || W[i] == "-s") && i < nw) v = W[++i]
      else if (W[i] ~ /^--source=/) { v = W[i]; sub(/^--source=/, "", v) } }
    if (p && v != "") { found = 1; print "push\t"; d = join(ldir, v)
      if (d == "?") print "?\ta folder or git directory set by a variable, cd - or popd"; else print "C\t" d "\t--gh" } }
  for (i = k; i <= nw; i++) {
    if (base(W[i]) != "git") continue
    gitcall(i, ldir)
    sawgit = 1
    if (index(" commit merge cherry-pick revert am ", " " gitsub " ")) print "commit\t" gitsub
    # A push after a call that writes a new commit sends a HEAD the check, run before the command, cannot see.
    if (index(" commit revert am ", " " gitsub " ")) moved = 1
    if (ggd == "") ggd = g
    if (ggd != "") { t = "G"; d = join(gdir, ggd) } else { t = "C"; d = gdir }
    if (index(" checkout switch reset rebase merge cherry-pick ", " " gitsub " ") || gitsub ~ /^(pull|fetch)$/) brings(t, d)
    if (gitsub != "push") continue
    found = 1; print "push\t"
    if (d == "?") { print "?\ta folder or git directory set by a variable, cd - or popd"; continue }
    for (j = 1; j <= nex; j++) print EX[j]
    if (exq) print "?\ta ref an earlier git call in the command moves HEAD to or brings in, given by a variable, a command'"'"'s output, - or @{-n}"
    n = 0; any = 0; del = 0; opts = 1; remote = ""
    for (j = gi + 1; j <= nw; j++) { v = W[j]
      if (opts && v == "--") { opts = 0; continue }
      if (opts && v ~ /^-/) {
        if (v == "--all" || v == "--branches") { print t "\t" d "\t--branches"; any = 1 }
        else if (v == "--mirror") { print t "\t" d "\t--all"; any = 1 }
        else if (v == "--tags") print t "\t" d "\t--tags"
        else if (v == "-d" || v == "--delete") del = 1
        else if (v ~ /^--repo=/) remote = "x"
        else if ((v == "-o" || v == "--push-option" || v == "--repo" || v == "--receive-pack" || v == "--exec") && j < nw) { if (v == "--repo") remote = "x"; j++ }
        continue }
      if (remote == "") { remote = v; continue }
      if (v == "tag" && j < nw) v = "refs/tags/" W[++j]
      if (del) continue
      sub(/^\+/, "", v)
      if (v ~ /[*]/) { print t "\t" d "\t--all"; any = 1; continue }
      if (v == ":") { print t "\t" d "\t--branches"; any = 1; continue }
      sub(/:.*/, "", v)
      if (v == "") continue
      n++
      if (v ~ /^[-=~]/ || v ~ /[[:cntrl:]]/) { print "?\ta ref named in a form the check cannot read"; continue }
      if (v ~ /^\$\(.*\)$/ && current(substr(v, 3, length(v) - 3)) || v ~ /^`.*`$/ && current(substr(v, 2, length(v) - 2))) v = "HEAD"
      if (v ~ /[$`]/) { print "?\ta ref given by a variable or a command'"'"'s output"; continue }
      if (moved && v ~ /^(HEAD|@)/) { print "?\tHEAD moved by an earlier git call in the command"; continue }
      if (v in AL) v = AL[v]
      if ((v == "HEAD" || v == "@") && (t "\t" d) in HT) v = "=" HT[t "\t" d]
      print t "\t" d "\t" v }
    if (!n && !any && !del) print moved ? "?\tHEAD moved by an earlier git call in the command" : t "\t" d "\t--default" ((t "\t" d) in HT ? "=" HT[t "\t" d] : "") } }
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
    printf '%s' "$command" | grep -Eq '(^|[^[:alnum:]_-]|\\n)git([[:space:]][^;&|]*)?[[:space:]](commit|push)([^[:alnum:]_-]|$)|(^|[^[:alnum:]_-]|\\n)gh[[:space:]][^;&|]*--push' || exit 0
    targets=$(printf '%s\n' "$command" | unescape | LC_ALL=C awk -v mode=targets "$WORDS")
    printf '%s\n' "$targets" | grep -Eq '^(commit	commit|push	|\?	)' || exit 0 ;;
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
        || (name == "Bash" && (one ~ /git([^"\\]|\\.)*(commit|push)/ || one ~ /gh([^"\\]|\\.)*--push/)) }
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

# A push is the point after which a credential in a commit counts as leaked (charter rule 17), so the commits it
# would send are read for one first: those on the refs each push names (every branch for --all, every ref for
# --mirror, tags for --tags, else what the configuration pushes), in the repository it runs in (git -C, a cd before
# it, GIT_DIR or --git-dir, inside a subshell or a script handed to a shell too), that are on no remote-tracking
# branch, the newest 100 a repository (more holds it once as unread), a merge's own lines included. They are
# found locally, since asking the remote is itself a network call. The shapes are check-commit.sh's (scripts/test_charter_gate.py holds the two equal).
# Held once, as a credit is: a match that is no credential (a fixture, an example) goes through when made again.
# The note names commit, file and line in plain characters, never the value.
if [ -n "${command:-}" ] && printf '%s\n' "$targets" | grep -Eq '^(push|\?)	'; then
  # A commit made in the same call as the push doesn't exist yet, so neither this scan nor the commit check
  # after it could see it before it is sent: held once, so the agent commits, lets the check run, then pushes.
  if printf '%s\n' "$targets" | grep -q '^commit	' && printf '%s\n' "$targets" | grep -q '^push	'; then
    first="plumb held this command ($(printf '%s\n' "$command" | cksum | cut -d ' ' -f 1)): it commits and pushes in one call, so what it commits is sent before any check reads it."
    case "$(state "$first")" in read*) ;; *)
      reason="$first Commit in one call, then push in a later one, after the commit check has run. If this call commits nothing new, make it again as it is in your next step."
      printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"%s"}}\n' "$reason"
      exit 0 ;;
    esac
  fi
  SECRET='-----BEGIN ([A-Z]+ )*PRIVATE KEY-----|(AKIA|ASIA)[0-9A-Z]{16}|(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{22,}|glpat-[A-Za-z0-9_-]{20}|xox[abposr]-[A-Za-z0-9-]{10,}|(sk|rk)_live_[A-Za-z0-9]{20,}|(^|[^A-Za-z0-9_-])sk-(ant-|proj-)?[A-Za-z0-9_-]{32,}|AIza[0-9A-Za-z_-]{35}|npm_[A-Za-z0-9]{36}'
  cwd=$(printf '%s' "$input" | grep -Eo '"cwd" *: *"([^"\\]|\\.)*"' | head -n 1 | sed 's/.*: *"//; s/"$//; s/\\\\/\\/g')
  # Each repository's scan, and an "unread	<why>" line where a push's repository or commits can't be read.
  scan=$(printf '%s\n' "$targets" | awk -F '\t' '$1 == "?" { print "unread\t" $2; next } $1 == "C" || $1 == "G" { print $1 "\t" $2 }' \
    | awk '!seen[$0]++' | while IFS="$(printf '\t')" read -r t d; do
    [ "$t" = unread ] && { printf 'unread\t%s\n' "$d"; continue; }
    # A leading $HOME is expanded from the hook's own environment, as check-commit.sh does.
    r=$d
    [ "${r#\$HOME}" != "$r" ] && r="$HOME${r#\$HOME}"
    [ "$r" = . ] && r=${cwd:-.}
    [ "${r#/}" = "$r" ] && r="${cwd:-.}/$r"
    # Where GIT_DIR or --git-dir names the repository, git is pointed at it the same way.
    if [ "$t" = G ]; then set -- --git-dir="$r"; else set -- -C "$r"; fi
    # A push run where no repository is fails without sending anything, unless the folder was misread, so it is
    # held as unread rather than passed.
    git "$@" rev-parse --git-dir >/dev/null 2>&1 || { printf 'unread\ta folder that holds no repository\n'; continue; }
    # Each named ref as the commit it names, so no word of the command reaches git as an option. A push that
    # names none sends what the configuration says: every branch under push.default=matching, what a remote's
    # push refspecs name, read here as every branch and tag, and every ref for a mirror.
    revs=$(printf '%s\n' "$targets" | awk -F '\t' -v t="$t" -v d="$d" '$1 == t && $2 == d { print $3 }' | while IFS= read -r ref; do
      # A ref an earlier git call in the command brings in: read where it names a commit, passed over where not.
      if [ "${ref#\~}" != "$ref" ]; then git "$@" rev-parse -q --verify "${ref#\~}^{commit}" 2>/dev/null; continue; fi
      # gh repo create --push sends HEAD, or mirrors every ref from a bare repository.
      if [ "$ref" = --gh ]; then
        if [ "$(git "$@" rev-parse --is-bare-repository 2>/dev/null)" = true ]; then echo --all; else git "$@" rev-parse -q --verify 'HEAD^{commit}' 2>/dev/null || echo unread; fi
        continue
      fi
      # HEAD after a checkout or switch to X (=X, or --default=X): X where it names a commit, else HEAD as it is.
      if [ "${ref#=}" != "$ref" ]; then
        git "$@" rev-parse -q --verify "${ref#=}^{commit}" 2>/dev/null || git "$@" rev-parse -q --verify 'HEAD^{commit}' 2>/dev/null || echo unread
        continue
      fi
      if [ "${ref%%=*}" = --default ]; then
        # A mirror sends every ref; push refspecs are read as every branch and tag, so refs/stash is left out.
        if git "$@" config --get-regexp '^remote\..*\.mirror$' >/dev/null 2>&1; then echo --all
        elif git "$@" config --get-regexp '^remote\..*\.push$' >/dev/null 2>&1; then echo --branches; echo --tags
        elif [ "$(git "$@" config --get push.default 2>/dev/null)" = matching ]; then echo --branches
        else head=HEAD; [ "$ref" = --default ] || head=${ref#--default=}
          git "$@" rev-parse -q --verify "$head^{commit}" 2>/dev/null || git "$@" rev-parse -q --verify 'HEAD^{commit}' 2>/dev/null; fi
        continue
      fi
      if [ "$ref" = --branches ] || [ "$ref" = --all ] || [ "$ref" = --tags ]; then echo "$ref"; continue; fi
      # A ref that names no commit here fails the push, unless the check misread its name: held as unread.
      git "$@" rev-parse -q --verify "$ref^{commit}" 2>/dev/null || echo unread
    done)
    printf '%s\n' "$revs" | grep -qx unread && { printf 'unread\ta ref it names that the check cannot find\n'; revs=$(printf '%s\n' "$revs" | grep -vx unread); }
    [ -n "$revs" ] || continue
    # $revs is split on purpose: each line is one argument, a hash or an option written above. A merge's diff is
    # read against every parent (--cc), so a line it adds that neither side had is read too.
    # The newest 100 are read; past that, the push is held as unread, naming how many were left.
    count=$(git "$@" rev-list --count $revs --not --remotes 2>/dev/null)
    [ "${count:-0}" -gt 100 ] && printf 'unread\t%s of them past the newest 100 it reads\n' "$((count - 100))"
    git "$@" log --max-count=100 -p --cc --no-textconv --no-ext-diff --no-color -U0 --format='commit %h' $revs --not --remotes 2>/dev/null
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
    first="plumb held this push ($(printf '%s\n' "$found" | cksum | cut -d ' ' -f 1)): a commit it sends adds what looks like a credential, at $found."
    case "$(state "$first")" in read*) ;; *)
      reason="$first Once pushed it counts as leaked, so take it out of the unpushed commits first, and name it in every reply by where it lives, never by its value (charter rule 17). If it is no credential (a test fixture, an example), make the call again as it is in your next step."
      printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"%s"}}\n' "$reason"
      exit 0 ;;
    esac
  fi
  # A push whose repository or commits can't be read is held once rather than let through unread: the operator
  # checks what it sends, or the agent writes it in a form the check reads. A hold for the charter comes first.
  if [ -n "$unread" ]; then
    first="plumb held this push ($(printf '%s\n' "$command" | cksum | cut -d ' ' -f 1)): the check can't tell which repository or commits it sends ($unread), so nothing has read them for a credential."
    case "$(state "$first")" in read*) ;; *)
      unread_hold="$first Make it again as git -C <repository> push <remote> <branch>, which the check reads; or, once you have read what it sends and found no credential, make the call again as it is in your next step." ;;
    esac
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

reason="$first$after Load each one named whole (for the charter, also each plumb skill whose description fits the phases this work reaches), then make the call again in your next step: every call in this step is held. If this call is no part of software engineering work, make it again as it is in your next step."
printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"%s"}}\n' "$reason"
