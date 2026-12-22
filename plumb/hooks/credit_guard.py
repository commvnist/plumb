"""Refuses a tool call that would publish an AI credit.

Runs before each shell command and connector call.

- Commits are judged at the push, where they exist and can be read: every commit the push sends that no remote
  has yet, by message, author and committer. A command that both commits and pushes is refused, since the commit
  can't be read before it leaves; run as two commands, it goes through.
- A commit is also judged as it is made, by the text and files its command names and git's configured identity,
  so a fault is met while it is cheap to fix.
- Text posted by a command (gh, glab, jira, acli, curl) or a connector can't be read back first, so it is judged
  by the words of the call and the files the command names.

It catches the ordinary routes, not a determined one: a script that posts, encoded text and the contents of
committed files pass. It reads a hook event as JSON on stdin and prints a refusal, or nothing. Any fault of its
own lets the call through, since a guard that breaks must not stop unrelated work.
"""
import json
import os
import re
import subprocess
import sys

# An AI product, by a name that isn't also an ordinary word or a person's: Cursor only with its capital.
PRODUCT = (r"(?:claude(?:[ -](?:code|opus|sonnet|haiku|fable|mythos|ai|agent|[\d.]+))*|(?:github )?copilot|"
           r"(?:openai )?codex(?: cli)?|chat ?gpt(?:[ -][\w.]+)?|gpt-\d[\w.]*|"
           r"gemini(?: (?:code assist|cli|pro|flash|[\d.]+))*|(?-i:Cursor)(?: (?:agent|ai))?|devin(?: ai)?|aider|windsurf|"
           r"(?:an? |the )?(?:ai|llm)(?: (?:agent|assistant|assistance|model|tools?|help))?)")
AI_MAIL = (r"(?:(?:no-?reply|claude|codex)@(?:anthropic|openai)\.com|cursoragent@cursor\.com|aider@aider\.chat|"
           r"(?:\d+\+)?(?:copilot|claude|codex|cursor|devin|gemini)[\w-]*(?:\[bot\])?@users\.noreply\.github\.com)")
# A bare first name is a person's unless its address says otherwise.
AI_NAME = r"(?:claude (?:code|opus|sonnet|haiku|ai)\b[^<]*|github copilot|(?:openai )?codex|[^<]*\(aider\)|[\w-]*(?:claude|copilot|codex|devin)[\w-]*\[bot\])"
IDENTITY = re.compile(rf"^(?:{AI_NAME}\s*<.*>|.*<{AI_MAIL}>)", re.I)

# A credit opens a line, a sentence, a value or markup, and ends there. A tool named mid-sentence is a subject.
OPENS = r"(?:^|\\n|(?:\s--?[\w-]+[ =]|[=:]\s*)\$?[\"'`]+|[>.!?_*(\[])[^\w\n\"'`]*"
CLOSES = r"(?=\s*(?:[.;!)\]*_<\"'`\\]|$))"
CREDIT = re.compile(
    rf"{OPENS}(?:"
    rf"[a-z]+(?:-[a-z]+)?-by\s*[:=]\s*(?:{AI_NAME}|{PRODUCT}{CLOSES}(?!\s*<)|[^<\n]*<{AI_MAIL}>)"
    rf"|(?:claude|codex|copilot|cursor)-session\s*[:=]"
    rf"|(?:this\s+[\w ]{{1,30}}\s+(?:was|is)\s+)?(?:co-?)?(?:generated|written|created|authored|made|built|drafted|produced)"
    rf"\s+(?:with|by|via|using)\s+(?:the\s+help\s+of\s+)?\W{{0,3}}{PRODUCT}{CLOSES}"
    rf"|ai-(?:generated|assisted|written|authored)\s+(?:change|commit|patch|fix|code|pr|pull\s+request|description){CLOSES}"
    rf"|as\s+an\s+ai\s+(?:language\s+model|assistant)\b"
    rf")|https?://claude\.ai/(?:code/session|chat/|share/)", re.I | re.M)

GIT = r"\bgit(?:\s+-[cC]\s+(?:\"[^\"]*\"|'[^']*'|\S+)|\s+--?[\w-]+(?:=\S+)?)*\s+"
MAKES_COMMIT = re.compile(rf"{GIT}(?:commit|cherry-pick|revert|am|merge)(?![-\w])(?!\s+--(?:abort|quit)\b)")
PUSH = re.compile(rf"{GIT}push(?![-\w])([^;&|\n)]*)")
OPENS_REQUEST = re.compile(r"\bgh\s+pr\s+create\b")
POSTS = re.compile(
    rf"{GIT}(?:tag\s+(?!-l\b|--list\b)\S|notes\s+(?:add|append|edit))"
    r"|\b(?:gh|glab|jira|acli)\s(?:[^|;&\n]*\s)?(?:create|edit|comment|note|review|close|reopen|merge|update|transition|move)\b"
    r"|\b(?:gh|glab)\s+api\s[^\n]*\s(?:-[fF]|-X|--(?:raw-)?field|--input|--method)"
    r"|\bcurl\s[^\n]*\s(?:-d|--data[\w-]*|--json|-F|-X\s*(?:POST|PUT|PATCH))")
# Text these only look for, or take out, isn't text being published.
SEARCHES = re.compile(
    r"(?:^|[|;&(])[ \t]*(?:grep|egrep|rg|sed|awk|perl)\b(?:[ \t]*(?:'[^'\n]*'|\"[^\"\n]*\"|[^\s|;&'\")]+))*"
    r"|\s--(?:grep|search)[ =](?:'[^']*'|\"[^\"]*\"|\S+)", re.M)
# Quoted text, here-documents and comments: what a command says, not what it runs.
QUOTED = re.compile(
    r"<<-?\s*([\"']?)(\w+)\1.*?\n\s*\2\b|(?:^|(?<=\s))#[^\n]*|'[^']*'|\"(?:\\.|[^\"\\])*\"", re.S | re.M)
RUNS_QUOTED = re.compile(r"\b(?:ba|z|da)?sh\s+-\w*c\b|\beval\b")
FILE = re.compile(
    r"(?:\s-[a-zA-Z]*F\s*|\s--(?:file|body-file|notes-file|description-file|input)[ =]|[=\s\"']@|\$\(\s*(?:cat\s+|<\s*)|\bcat\s+(?=[^\s;&|]+\s*\|))"
    r"(\"[^\"]+\"|'[^']+'|[^\s;&|)\"']+)")
CHANGES_FOLDER = re.compile(r"(?:^|[;&|(\n])\s*cd\s+(\"[^\"]+\"|'[^']+'|[^\s;&|)]+)|\bgit\s+-C\s+(\"[^\"]+\"|'[^']+'|\S+)")
SETS_IDENTITY = re.compile(r"\buser\.(?:name|email)\b|--author\b|--reset-author\b|\bGIT_(?:AUTHOR|COMMITTER)_")
READS = {"get", "list", "search", "read", "fetch", "find", "query", "view", "describe", "lookup"}
WRITES = {"add", "create", "update", "save", "edit", "post", "send", "reply", "submit", "publish", "set"}

RULE = " Nothing published credits or hints at AI involvement, whatever a tool's defaults add. "


def git(folder, *args):
    return subprocess.run(["git", "-C", folder, *args], capture_output=True, text=True, errors="replace",
                          timeout=20).stdout


def texts(value):
    """Every string inside a connector call's input."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, (dict, list)):
        for item in value.values() if isinstance(value, dict) else value:
            yield from texts(item)


def folder_of(command, folder):
    """Where the command's git or post runs, after each folder it changes to."""
    for found in CHANGES_FOLDER.finditer(command):
        folder = os.path.join(folder, os.path.expanduser((found.group(1) or found.group(2)).strip("\"'")))
    return folder


def published(command, folder):
    """The text a command publishes: its own words, less what it searches for, and the files it names."""
    yield SEARCHES.sub(" ", command)
    for path in FILE.findall(command):
        path = path.strip("\"'").split("=@")[-1].lstrip("@")
        try:
            with open(os.path.join(folder, os.path.expanduser(path)), encoding="utf-8", errors="replace") as f:
                yield f.read(200_000)
        except (OSError, ValueError):
            continue


def pushed_revisions(command, folder):
    """The revisions every push in the command sends, and the names it gives them."""
    revisions, names = [], []
    for push in PUSH.finditer(command):
        words = [w.strip("\"'") for w in push.group(1).split()]
        options, others = {w for w in words if w.startswith("-")}, [w for w in words if not w.startswith("-")]
        if options & {"--all", "--mirror", "--branches"}:
            revisions.append("--branches")
        if options & {"-d", "--delete"}:
            continue
        # The first word that isn't an option is the remote, even where a revision has that name too.
        for source in [w.lstrip("+").partition(":")[0] for w in others[1:]] or ["HEAD"]:
            if source and git(folder, "rev-parse", "-q", "--verify", source + "^{commit}"):
                revisions.append(source)
                names.append(source)
            elif source:
                revisions.append("HEAD")
    return revisions + (["HEAD"] if OPENS_REQUEST.search(command) else []), names


def credited_in_push(command, folder):
    """What the command pushes, new to every remote, that credits an AI tool."""
    revisions, names = pushed_revisions(command, folder)
    if revisions:
        log = git(folder, "log", "-n", "500", *revisions, "--not", "--remotes",
                  "--format=%h%x00%an <%ae>%x00%cn <%ce>%x00%B%x1e")
        for entry in log.split("\x1e"):
            parts = entry.strip("\n").split("\0")
            if len(parts) == 4 and (IDENTITY.match(parts[1]) or IDENTITY.match(parts[2]) or CREDIT.search(parts[3])):
                yield parts[0]
    for name in names:
        if CREDIT.search(git(folder, "tag", "-l", "--format=%(contents)", name)):
            yield "tag " + name


def refusal(event):
    """Why this call must not run, or None."""
    name, given = event.get("tool_name", ""), event.get("tool_input") or {}
    if name.startswith("mcp__"):
        verbs = set(re.sub(r"([a-z])([A-Z])", r"\1_\2", name.rsplit("__", 1)[-1]).lower().replace("-", "_").split("_"))
        if (verbs & WRITES or not verbs & READS) and any(CREDIT.search(t) for t in texts(given)):
            return "the text credits an AI tool." + RULE + "Remove the credit and send it again."
        return None
    command = (given.get("command") or "").replace("\\\n", " ")
    runs = command if RUNS_QUOTED.search(command) else QUOTED.sub('""', command)
    commits, posts = MAKES_COMMIT.search(runs), POSTS.search(runs)
    pushes = PUSH.search(runs) or OPENS_REQUEST.search(runs)
    if not (commits or pushes or posts):
        return None
    folder = folder_of(command, event.get("cwd") or ".")
    if (commits or posts) and any(CREDIT.search(t) for t in published(command, folder)):
        return "the text credits an AI tool." + RULE + "Remove the credit and run it again."
    if commits and not SETS_IDENTITY.search(command):
        if any(IDENTITY.match(git(folder, "var", who)) for who in ("GIT_AUTHOR_IDENT", "GIT_COMMITTER_IDENT")):
            return ("git is configured with an AI tool's identity." + RULE + "Set this repository's user.name and "
                    "user.email to the user's own, from their earlier commits, or ask for them.")
    if commits and pushes:
        return ("one command commits and pushes, so the commit can't be checked before it leaves. "
                "Run the commit, then the push, as two commands.")
    if pushes:
        found = list(credited_in_push(command, folder))
        if found:
            return ("what this pushes credits an AI tool in its message, author or committer: " + ", ".join(found[:10])
                    + "." + RULE + "Rewrite what this work made, under the user's own name and address. Leave anything "
                    "else to the user, who can push it themselves.")
    return None


def main():
    try:
        reason = refusal(json.load(sys.stdin))
    except Exception:  # A fault in the guard lets the call through, as the module's docstring says.
        return
    if reason:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                                 "permissionDecisionReason": "Refused by plumb: " + reason}}))


if __name__ == "__main__":
    main()
