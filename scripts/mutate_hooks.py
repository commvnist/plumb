"""Mutation testing for plumb's hooks: each entry below is a hand-made wrong version of one hook line, and the
hook suites must fail on it.

  python3 scripts/mutate_hooks.py            (every mutant; 29 min 9 s for 90 on a 4-core Linux container, 2026-12-06)
  python3 scripts/mutate_hooks.py G11 U09    (only the named ones; --only G11,U09 says the same)

Each mutant copies plumb/ and scripts/ to a temporary folder, replaces its text once in its hook (an entry whose
text no longer occurs exactly once is reported STALE and fails the run, so the list keeps up with the hooks), and
runs each hook suite (a scripts/test_*.py that calls hooktest.isolate()), stopping at the first failure. A
mutant is killed when any of them fails, and survives when all pass. B0 adds a blank line, a change that is no
fault: every suite must pass on it, so a kill there means a suite fails on its own. plumb-test's Proof asks for a
mutation tool's run on a change's lines: for a hook, add a mutant of each changed line here and run it.

A survivor is a missing test, unless it is in EQUIVALENT (shown to change nothing the hook's output can show)
or ACCEPTED (a difference no realistic input reaches, its reason given and owed in plumb/evals/owed.md). The run
exits 1 on any other survivor, on a listed mutant that is now killed (take it off its list), on a STALE entry, on
an unknown id, and when the control B0 fails a suite.

It is not in the static tier (plumb/evals/_fast/run.py --static-only): one run takes minutes, not seconds.
"""
import concurrent.futures
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G, R, U, K = ("plumb/hooks/charter-gate.sh", "plumb/hooks/check-reply.sh", "plumb/hooks/rules.sh",
              "plumb/hooks/check-commit.sh")
A, S = "plumb/hooks/after-push.sh", "plumb/hooks/session-start.sh"
# Mutants that change nothing the hook's output can show, each with the argument.
EQUIVALENT = {
    "K14": "every value say() is given is fixed text or plain() output, whose characters are [A-Za-z0-9._/:~-] or"
           " the fixed \"a path with other characters\", joined by \", \" with no newline (check-commit.sh: plain,"
           " and each say call), so tr -d '\\000-\\037' has no character to delete",
}
# Mutants that change behaviour only on input no realistic case is known to reach: not taken as a missing test,
# and owed in plumb/evals/owed.md until a case is found or the difference is shown unreachable.
ACCEPTED = {
    "R07": "differs only on a non-assistant transcript line holding an unescaped \"type\":\"tool_use\" object that"
           " starts plumb-reviewer; quoted text in a tool result or prompt is JSON-escaped, and 0 of the 4 Claude Code"
           " transcripts read on 2026-12-06 held such a line",
}
# (id, hook, text, replacement)
MUTANTS = [
    ('G01', G, "grep -Eq '^(commit\tcommit|push\t|\\?\t)' || exit 0",
     "grep -Eq '^(commit\tcommit|push\t)' || exit 0"),
    ('G02', G, 'if (c == "curl" || c == "wget") hit = 1',
     'if (c == "curl") hit = 1'),
    ('G03', G, '" view list ls status diff checks download watch "',
     '" view list ls status diff checks download watch create "'),
    ('G04', G, 'if (W[i] ~ /^-[A-Za-z]*c[A-Za-z]*$/ || W[i] == "--command")',
     'if (W[i] == "-c" || W[i] == "--command")'),
    ('G05', G, 'if (c == "sudo" || c == "doas") {',
     'if (c == "doas") {'),
    ('G07', G, 'if (held != "" && turn != "" && turn != held) read = 1',
     'if (held != "" && turn != "") read = 1'),
    ('G08', G, '[ -n "$agent" ] && transcript="${transcript%.jsonl}/subagents/agent-$agent.jsonl"',
     'false && transcript=""'),
    ('G09', G, '(generated-by|assisted-by|[a-z]+-session)',
     '(generated-by|[a-z]+-session)'),
    ('G10', G, 'if (b ~ /^~$/ || b ~ /^~\\//) b = "$HOME" substr(b, 2)',
     ''),
    ('G12', G, '&& query !~ /mutation/) method = "GET"',
     ') method = "GET"'),
    ('G15', G, 'holds[u] = name == "Edit"',
     'holds[u] = 1 || name == "Edit"'),
    ('G16', G, 'if (nq < 64)',
     'if (nq < 3)'),
    ('G17', G, 'if (c == "eval") {',
     'if (0) {'),
    ('G18', G, 'if (c == "find") for',
     'if (0) for'),
    ('G19', G, '[[:space:]]*(<|\\\\n|$)|[^<\\\\]*<(noreply',
     '|[^<\\\\]*<(noreply'),
    ('G20', G, '<(noreply@(anthropic|openai)\\.com|',
     '<('),
    ('G21', G, '|(AKIA|ASIA)[0-9A-Z]{16}|',
     '|AKIA[0-9A-Z]{16}|'),
    ('G29', G, "|(^|[^[:alnum:]_-]|\\\\n)gh[[:space:]][^;&|]*--push' || exit 0",
     "' || exit 0"),
    ('G30', G, ' || one ~ /gh([^"\\\\]|\\\\.)*--push/',
     ''),
    ('G37', G, '" commit cherry-pick revert am "',
     '" cherry-pick revert am "'),
    ('G50', G, '|--recurse-submodules-default|-s|--strategy|-X|--strategy-option)$/) j++',
     '|--recurse-submodules-default|-s|--strategy|-X|--strategy-option)$/) {}'),
    ('G41', G, 'if (j <= nw && W[j] != ".") print "~\\t" d',
     'if (0) print "~\\t" d'),
    ('G42', G, 'if (j <= nw && W[j] != ".") print "~\\t" d',
     'if (j <= nw) print "~\\t" d'),
    ('G43', G, 'git -C "$r" config --get "remote.$src.url" >/dev/null 2>&1 || printf',
     'false || printf'),
    ('G51', G, 'logs --all "$first" ""',
     'logs "HEAD --branches --tags" "$first" ""'),
    ('G52', G, '"$found" "$command" | cksum',
     '"$found" | cksum'),
    ('G53', G, 'if ($2 != 0 && why != "") print "unread\\tcommits git log could not read"',
     'if (0) print "unread\\tcommits git log could not read"'),
    ('G54', G, 'GIT_NO_LAZY_FETCH=1 git -C "$m" log',
     'git -C "$m" log'),
    ('G55', G, 'if (n > 33554432)',
     'if (n > 335544320)'),
    ('G56', G, 'repos "$r" | while IFS= read -r m; do',
     'printf \'%s\\n\' "$r" | while IFS= read -r m; do'),
    ('G57', G, ' --glob=refs/prefetch/ $2 --',
     ' $2 --'),
    ('G58', G, '[ -f "$f" ] && sed \'s/^/^/\' "$f")',
     'false)'),
    ('G59', G, 'if (why != "") print "unread\\t" why; exit }',
     'if (why != "") print "unread\\t" why }'),
    ('G60', G, 'logs "$first" "" "commits past the newest 32 MB of diff it reads on HEAD or a ref the command names"',
     'logs "$first" "" ""'),
    ('G61', G, '/^--(all|branches|tags)$/ { print; next }',
     '/^--(all|branches|tags)$/ { next }'),
    ('G62', G, '$0 == "--mirror" { print "--all"; next }',
     '$0 == "--mirror" { next }'),
    ('G63', G, "sed 's/^+//; s/:.*//'",
     "sed 's/:.*//'"),
    ('G64', G, "sed 's/^+//; s/:.*//'",
     "sed 's/^+//'"),
    ('G65', G, "{ echo HEAD; printf '%s\\n' \"$words\" | grep -v '^--'; }",
     "{ echo HEAD; }"),
    ('G66', G, "{ echo HEAD; printf '%s\\n' \"$words\" | grep -v '^--'; }",
     "{ printf '%s\\n' \"$words\" | grep -v '^--'; }"),
    ('G67', G, "grep -E '^[0-9a-f]{40,64}$'",
     "grep -E '.'"),
    ('G68', G, "/^[A-Za-z0-9._\\/@{}~^-]+$/ && !/^-/ && !seen[$0]++",
     "/^[A-Za-z0-9._\\/@{}~^-]+$/ && !seen[$0]++"),
    ('G69', G, 'logs --all "$first" ""',
     'logs --all "" ""'),
    ('G47', G, '$1 == "commit" { print "unread\\t" brought; next }',
     ''),
    ('G48', G, 'if [ "$t" = "~" ]; then',
     'if false; then'),
    ('G49', G, 'else if (W[i] ~ /^(--source|-s)=/)',
     'else if (W[i] ~ /^--source=/)'),
    ('R01', R, 'grep -Eq \'"stop_hook_active" *: *true\' && exit 0',
     'grep -Eq \'"stop_hook_active" *: *false\' && exit 0'),
    ('R02', R, 'if (at[$0] < last) bad = 1',
     'if (at[$0] < last - 1) bad = 1'),
    ('R03', R, "HEADINGS='Should fix|Waiting on|Decided|Assumed|Risk and way back|Verified|Reviewed|Unchecked'",
     "HEADINGS='Should fix|Waiting on|Decided|Assumed|Risk and way back|Reviewed|Unchecked'"),
    ('R04', R, 'index(substr($0, RLENGTH + 1), " " (k + 1) ". ")',
     'index(substr($0, RLENGTH + 1), " " (k + 2) ". ")'),
    ('R05', R, 'if (blank && line[i] !~ /^[[:space:]]/)',
     'if (line[i] !~ /^[[:space:]]/)'),
    ('R06', R, 'grep -Ev "agents: off|refus|',
     'grep -Ev "agents: off|'),
    ('R07', R, 'grep \'"type":"assistant"\' "$transcript" | grep \'"type":"tool_use"\' \\',
     'cat "$transcript" | grep \'"type":"tool_use"\' \\'),
    ('R08', R, "grep -E '^(    |\\\\t)'",
     "grep -E '^(     |\\\\t)'"),
    ('R09', R, 'if (s ~ /<[^>]*@[^>]*>/ || s ~',
     'if (s ~'),
    ('R10', R, 'if (!(k in title) || title[k] != t[i]) bad = 1',
     'if (!(k in title)) bad = 1'),
    ('R11', R, '[ -n "$items" ] && [ "$final" = "$items" ] \\',
     'false \\'),
    ('R12', R, 'printf \'%s\\n\' "$used" | grep -Eqx "$LABELS" && governed=1',
     'governed=1'),
    ('R13', R, '|no need (for|to)( run| do)?|without)',
     '|no need (for|to)( run| do)?)'),
    ('R14', R, "| grep -v 'plumb: ' |",
     '|'),
    ('R15', R, 'if (num[i] !~ /^[0-9]+$/ || used[num[i] + 0]++) { bad = 1; continue }',
     'if (num[i] !~ /^[0-9]+$/) { bad = 1; continue }'),
    ('R16', R, "| grep -Ev '^[/~$]' ;",
     '| cat ;'),
    ('U01', U, '  in_disk "$HOME/.claude/CLAUDE.md" && return 0\n',
     ''),
    ('U02', U, '([-*+][[:space:]]+|[0-9]+[.)][[:space:]]+)?',
     ''),
    ('U03', U, '    in_base=HEAD\n',
     '    in_base=""\n'),
    ('U04', U, 'in_base=$(git -C "$in_top" rev-parse -q --verify "refs/remotes/$in_r/$in_h" 2>/dev/null) && break 2',
     'in_base=HEAD; break 2'),
    ('U05', U, '  [ -r "$in_tr" ] || return 0\n  ! in_written "$1"',
     '  return 0'),
    ('U06', U, 'if (r ~ />/) return 0',
     ''),
    ('U07', U, 'if (reads(c)) continue',
     'continue'),
    ('U08', U, '    in_d=${in_d%/*}',
     '    break'),
    ('U09', U, 'in_re="^[[:space:]]*',
     'in_re="[[:space:]]*'),
    ('U10', U, '  [ -n "$in_base" ] && git -C "$in_top" show "$in_base:.github/copilot-instructions.md"',
     '  false && git -C "$in_top" show "$in_base:.github/copilot-instructions.md"'),
    ('U11', U, 'in_disk "$HOME/.codex/AGENTS.md" && return 0',
     'true || return 0'),
    ('U12', U, 'if (substr(t, 1, 1) != "/") { if (d == "?" || substr(d, 1, 1) != "/") return "?"; t = d "/" t }',
     'if (substr(t, 1, 1) != "/") { return "/nowhere/" t }'),
    ('K01', K, '(feat|fix|perf|refactor|test|docs|build|ci|chore|style|revert)(\\([^()]+\\))?!?: [^ ]',
     '(feat|fix|perf|refactor|test|docs|build|ci|chore|style|revert)(\\([^()]+\\))?: [^ ]'),
    ('K02', K, '* 2 )) -gt "$cc_all" ]',
     '* 2 )) -ge "$cc_all" ]'),
    ('K03', K, '[Mm]y|mine|[Ww]e|',
     '[Mm]y|mine|'),
    ('K04', K, '|[0-9]+\\+copilot@users\\.noreply\\.github\\.com)>$)',
     ')>$)'),
    ('K05', K, '-le 120 ] || not_here',
     '-le 999999999 ] || not_here'),
    ('K06', K, '(--no-verify|-[aqsve]*n[aqsve]*m?)',
     '(--no-verify|-n)'),
    ('K07', K, '|| printf \'%s\' "$command" | grep -Eq -- "-c[[:space:]]*(\\\\\\\\\\"|\')?core\\.hooks[Pp]ath=(/dev/null|\\\\\\\\\\"|\'|[[:space:]]|$)"; then',
     '; then'),
    ('K08', K, 'p = substr($0, 1, k); if (p ~ /-/) next',
     'p = substr($0, 1, k)'),
    ('K09', K, 'check-ignore --no-index --stdin',
     'check-ignore --stdin'),
    ('K10', K, "grep -Eq '^(Done|Verdict|Why|Decided|",
     "grep -Eq '^(Done|Verdict|Decided|"),
    ('K11', K, 'if [ -n "$merged" ] && [ -z "$(printf',
     'if false && [ -z "$(printf'),
    ('K12', K, "'fixup! '*|'squash! '*|'amend! '*) joins=1",
     "'fixup! '*) joins=1"),
    ('K13', K, '  mine=""\n',
     '  mine=1\n'),
    ('K14', K, 'said=$(printf \'%s\' "$said" | tr -d \'\\000-\\037\' | sed',
     'said=$(printf \'%s\' "$said" | sed'),
    ('K15', K, 'length($0) > 120',
     'length($0) > 100000'),
    ('K16', K, 'printf \'%s\' "$response" | grep -Eiq \'nothing to commit|nothing added to commit|no changes added|(^|[^[:alnum:]])(error|fatal):\' && exit 0\n  note=""',
     'note=""'),
    ('K17', K, '(\\\\\\\\\\"\\\\\\\\\\"|\'\')([[:space:]]|$)',
     '(\\\\\\\\\\"\\\\\\\\\\")([[:space:]]|$)'),
    ('K18', K, '(create|add|edit|update|comment|transition|reply|write)',
     '(create|add|edit|update|comment|reply|write)'),
    ('K19', K, 'github_pat_[A-Za-z0-9_]{22,}|glpat',
     'github_pat_[A-Za-z0-9_]{82,}|glpat'),
    ('K20', K, 'case $file in -|*=*) continue ;;',
     'case $file in -) continue ;;'),
    ('K21', K, '  [ -n "$handed" ] || exit 0\n',
     ''),
    ('K22', K, "s/`[^`]*`//g; ",
     ''),
    ('K23', K, '((Phase|Part|',
     '((Part|'),
    ('K24', K, 'git -C "${top:-$dir}" check-ignore',
     'git -C "$dir" check-ignore'),
    ('K25', K, '|(AKIA|ASIA)[0-9A-Z]{16}|',
     '|AKIA[0-9A-Z]{16}|'),
    ('B0', G, '#!/bin/sh\n',
     '#!/bin/sh\n\n'),
    ('P1', G, "(commit|push)([^[:alnum:]_-]|$)|(^|",
     '(commit|push)([[:space:]]|\\\\|"|$)|(^|'),
    ('P2', G, 'one ~ /git([^"\\\\]|\\\\.)*(commit|push)/',
     'one ~ /git[^"]*(commit|push)/'),
    ('P3', A, "create)([^[:alnum:]_-]|$)' || exit 0",
     'create)([[:space:]]|\\\\|"|$)\' || exit 0'),
    ('P4', K, "(commit|revert|cherry-pick|merge|pull)([^[:alnum:]_-]|$)' || exit 0",
     '(commit|revert|cherry-pick|merge|pull)([[:space:]]|\\\\|"|$)\' || exit 0'),
    ('P5', U, '      if (shell) { split("", tok); scan(words(text), d, shell) } }',
     '      }'),
    ('P6', S, 'while IFS=$tab read -r r g; do\n    own "$r" || continue',
     'while read -r r g; do\n    own "$r" || continue'),
]


def suites():
    # The hook suites: every scripts/test_*.py that runs in hooktest's environment. A hook is run by its own
    # suite, sourced by others (rules.sh, menu.sh) and held equal to another's text by a third, so each mutant
    # meets them all.
    found = []
    for path in sorted(glob.glob(os.path.join(ROOT, "scripts", "test_*.py"))):
        with open(path) as f:
            if "hooktest.isolate()" in f.read():
                found.append(os.path.basename(path))
    return found


def run(mutant):
    mid, hook, old, new = mutant
    with tempfile.TemporaryDirectory() as work:
        for sub in ("plumb", "scripts"):
            shutil.copytree(os.path.join(ROOT, sub), os.path.join(work, sub),
                            ignore=shutil.ignore_patterns("__pycache__", "_samples"))
        path = os.path.join(work, hook)
        with open(path) as f:
            text = f.read()
        if text.count(old) != 1:
            return mid, "STALE", f"its text occurs {text.count(old)} times in {hook}"
        with open(path, "w") as f:
            f.write(text.replace(old, new))
        for suite in suites():
            out = subprocess.run([sys.executable, os.path.join("scripts", suite), "-f"], cwd=work,
                                 capture_output=True, text=True)
            if out.returncode:
                failed = re.findall(r"^(?:FAIL|ERROR): (\S+)", out.stdout + out.stderr, re.M)
                return mid, "killed", f"{suite} {failed[0] if failed else '(exit ' + str(out.returncode) + ')'}"
        return mid, "survived", ""


def verdict(mid, outcome):
    """The line printed for one mutant, and whether it fails the run."""
    if mid == "B0":
        return ("control: passed every suite", False) if outcome == "survived" else \
            (f"control: {outcome}, so a suite fails on a change that is no fault", True)
    if outcome == "killed":
        listed = "EQUIVALENT" if mid in EQUIVALENT else "ACCEPTED" if mid in ACCEPTED else ""
        return (f"killed, but listed in {listed}: take it off that list", True) if listed else ("killed", False)
    if outcome == "survived":
        if mid in EQUIVALENT:
            return "survived (EQUIVALENT)", False
        if mid in ACCEPTED:
            return "survived (ACCEPTED)", False
        return "SURVIVED: no suite catches this fault; add a test that kills it", True
    return outcome, True


def main(args):
    names = {n for a in args for n in a.split(",") if n and n != "--only"}
    known = {m[0] for m in MUTANTS}
    if names - known:
        print("unknown mutant id: " + ", ".join(sorted(names - known)))
        return 1
    todo = [m for m in MUTANTS if not names or m[0] in names]
    results, failed = [], False
    with concurrent.futures.ThreadPoolExecutor(os.cpu_count() or 2) as pool:
        for mid, outcome, note in pool.map(run, todo):
            line, bad = verdict(mid, outcome)
            failed |= bad
            results.append((mid, outcome))
            print(f"{mid} {line}{': ' + note if note else ''}", flush=True)
    faults = [r for r in results if r[0] != "B0"]
    killed = sum(v == "killed" for _, v in faults)
    unlisted = [m for m, v in faults if v == "survived" and m not in EQUIVALENT and m not in ACCEPTED]
    summary = f"{killed} of {len(faults)} killed; {sum(v == 'survived' for _, v in faults)} survived"
    summary += f" ({len(unlisted)} not in EQUIVALENT or ACCEPTED{': ' + ', '.join(unlisted) if unlisted else ''})"
    if "B0" in dict(results):
        summary += "; B0 " + verdict("B0", dict(results)["B0"])[0]
    print(summary)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
