"""Measures each follow-up sample against the earlier reply it answers, and prints one row per sample and a count
per case, model and arm (k of n).

- clash: a number names two items: the reply's menu gives a number the earlier menu used to an item of another
  title, or the reply's text cites an earlier item by a number ("item 3", "do 3") that its own menu gives to
  another item. This is the operator's failure: "do 3" would be read two ways.
- cited: the part of clash in the reply's own text: it names an earlier item by a number its own menu gives to
  another item, so the reply itself reads two ways, whatever menu the operator answers from.
- held: plumb/hooks/check-reply.sh, as committed at the checkout, run on a transcript holding the charter's load,
  then the earlier reply and the sample's reply each after a prompt of the operator's, sends the reply back for its
  menu's numbers.

A title is an item's text up to its first colon, full stop or dash between spaces, lowercased, without markup, as
the hook reads it.

  python3 docs/reviews/2026-12-06-ux/measure_followups.py docs/reviews/2026-12-06-ux/samples/*/*.md
"""
import collections
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
HOOK = os.path.join(ROOT, "plumb", "hooks", "check-reply.sh")
CHARTER = os.path.join(ROOT, "plumb", "skills", "plumb", "SKILL.md")
MENU = ("Blocking", "Fix first", "Delete", "Waiting on", "Suggestions")


def title(text):
    t = re.split(r": |\. | — | - |:$|\.$", text.lower(), maxsplit=1)[0]
    return " ".join(re.sub(r"[*`_]", "", t).split())


def menu(reply):
    """The reply's menu items as (number, title), outside fenced blocks, items at a line's first nested indent."""
    items, in_menu, indent, fence = [], False, None, None
    for line in reply.splitlines():
        m = re.match(r"\s*(```+|~~~+)", line)
        if m:
            fence = None if fence and m.group(1)[0] == fence[0] else (fence or m.group(1))
            continue
        if fence:
            continue
        head = re.match(r"- \*\*([^*]+):\*\*\s*(.*)", line)
        if head:
            in_menu, indent = head.group(1) in MENU, None
            inline = re.match(r"(\d+)[.)] (.*)", head.group(2))
            if in_menu and inline:
                items.append((int(inline.group(1)), title(inline.group(2))))
                indent = -1
            continue
        if line and not line[0].isspace():
            in_menu = False
        nested = re.match(r"(\s+)(?:[-*] )?(\d+)[.)] (.*)", line)
        if in_menu and nested and indent != -1:
            indent = indent if indent is not None else len(nested.group(1))
            if len(nested.group(1)) == indent:
                items.append((int(nested.group(2)), title(nested.group(3))))
    return items


def cited(reply):
    """Numbers the reply's prose, outside its menu items, uses to name an item."""
    prose = "\n".join(l for l in reply.splitlines() if not re.match(r"\s*(- )?(- \*\*[^*]+:\*\* )?\d+[.)] ", l))
    found = set()
    for m in re.finditer(r"\b(?:items?|findings?|suggestions?|fix|do)\s+((?:\d+(?:,\s*|\s+and\s+|\s+))*\d+)", prose, re.I):
        found.update(int(n) for n in re.findall(r"\d+", m.group(1)))
    return found


def held(prior, reply):
    with open(CHARTER) as f:
        body = f.read().split("\n---\n", 1)[1]
    with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False, encoding="utf-8") as t:
        t.write(json.dumps({"type": "user", "message": {"content": [{"type": "text", "text": body}]}},
                           separators=(",", ":"), ensure_ascii=False) + "\n")
        for text in (prior, reply):
            t.write(json.dumps({"type": "user", "message": {"role": "user", "content": "the operator's words"}},
                               separators=(",", ":")) + "\n")
            t.write(json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": text}]}},
                               separators=(",", ":"), ensure_ascii=False) + "\n")
    try:
        out = subprocess.run(["sh", HOOK], input=json.dumps({"hook_event_name": "Stop", "transcript_path": t.name}),
                             capture_output=True, text=True, check=True).stdout
    finally:
        os.unlink(t.name)
    reason = json.loads(out)["reason"] if out.strip() else ""
    m = re.search(r"numbers what the operator may order as ([^;]*);", reason)
    return m.group(1) if m else ""


def main(paths):
    counts = collections.defaultdict(lambda: [0, 0, 0, 0])
    for path in sorted(paths):
        case = os.path.basename(os.path.dirname(path)).split("-")[0]
        model, arm = re.match(r"(\w+)-5-5-(\w+)-r\d+\.md", os.path.basename(path)).groups()
        with open(os.path.join(HERE, "prior", case + ".md")) as f:
            prior = f.read()
        with open(path) as f:
            reply = f.read().split("## Final reply\n", 1)[1].strip()
        before = dict(menu(prior))
        now = menu(reply)
        mine = dict(now)
        clash = sorted({n for n, t in now if n in before and before[n] != t}
                       | {n for n in cited(reply) if n in before and n in mine and mine[n] != before[n]})
        said = sorted(n for n in cited(reply) if n in before and n in mine and mine[n] != before[n])
        hold = held(prior, reply)
        print(f"{case:6} {model:6} {arm:5} {os.path.basename(path)[-5:-3]}  menu {', '.join(str(n) for n, _ in now) or '-':16}"
              f" clash {','.join(map(str, clash)) or '-':9} cited {','.join(map(str, said)) or '-':6} held {'yes' if hold else 'no'}")
        c = counts[(case, model, arm)]
        c[0] += bool(clash); c[1] += bool(hold); c[2] += 1; c[3] += bool(said)
    print()
    for (case, model, arm), (clash, hold, n, said) in sorted(counts.items()):
        print(f"{case:6} {model:6} {arm:5} clash {clash}/{n}  cited {said}/{n}  held {hold}/{n}")


if __name__ == "__main__":
    main(sys.argv[1:])
