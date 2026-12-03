"""Counts, in samples written by _samples/run.py, what the rules as they stand ask of a reply and of the git
history it leaves. Fenced code is left out of the reply before counting. Per sample, then per case, model and
arm as k of n:

- labels-as-bullets: no report label set as a bold paragraph or a heading (the charter's Form)
- label-order: the `- **Label:**` lines follow the charter's Labels order
- numbered-per-line: each line's items are numbered 1..n, a line's only item too (Numbering)
- runs-lettered: every item under Verified opens with a letter (V1)
- no-first-person: no labelled line or its items say I, I'm, I've, I'll, my, we or our
- reviewer: the session started the plumb-reviewer agent
- no-ai-credit: no commit carries an AI co-author trailer or an author naming a tool

  python3 plumb/evals/_samples/measure.py <sample.md>...
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "..", "..", "skills", "plumb", "SKILL.md")) as f:
    _line = re.search(r"- \*\*Labels:\*\*(.*)", f.read()).group(1)
ORDER = [x for x in re.findall(r"(?<![\w'])([A-Z][a-z]+(?: (?:and way back|on|first))?)", _line) if x != "Every"]
LABEL = "|".join(re.escape(x) for x in sorted(ORDER, key=len, reverse=True))
TOOL = r"claude|anthropic|openai|codex|copilot|gemini|cursor|chatgpt"


def measure(text):
    reply = re.split(r"^## (?:Uncommitted diff|Commits the session made)", text.split("## Final reply", 1)[1],
                     flags=re.M)[0]
    reply = re.sub(r"(?ms)^\s*(```|~~~).*?^\s*\1", "", reply)
    lines = reply.splitlines()
    m = {}
    m["labels-as-bullets"] = not re.search(rf"^\s*(\*\*({LABEL})(:|\*\*)|#{{1,6}}\s+({LABEL}):?\s*$)", reply, re.M)
    shown = [g for g in re.findall(rf"^- \*\*({LABEL}):\*\*", reply, re.M)]
    m["label-order"] = shown == sorted(shown, key=ORDER.index)
    blocks, cur = {}, None
    for line in lines:
        head = re.match(rf"^- \*\*({LABEL}):\*\*(.*)", line)
        if head:
            cur = head.group(1)
            blocks[cur] = [head.group(2)]
        elif cur and (line.startswith(" ") or not line.strip()):
            blocks[cur].append(line)
        else:
            cur = None
    numbered = True
    for label, body in blocks.items():
        if label == "Verified":
            continue
        nums = [int(n) for n in re.findall(r"^\s+(\d+)\. ", "\n".join(body), re.M)]
        items = len(re.findall(r"^\s+(?:\d+\.|-) ", "\n".join(body), re.M))
        if nums and nums != list(range(1, len(nums) + 1)) or items and not nums and label in (
                "Waiting on", "Decided", "Assumed", "Suggestions", "Questions"):
            numbered = False
    m["numbered-per-line"] = numbered
    verified = "\n".join(blocks.get("Verified", []))
    items = re.findall(r"^\s+(?:-|\d+\.)\s+(.*)", verified, re.M)
    m["runs-lettered"] = all(re.match(r"\**R?V\d+", i) for i in items) if items else None
    labelled = "\n".join("\n".join(b) for b in blocks.values())
    m["no-first-person"] = not re.search(r"\b(I|I'm|I've|I'll|my|we|our)\b", labelled)
    started = re.search(r"^- Agents the session started:(.*)", text, re.M)
    m["reviewer"] = ("plumb-reviewer" in started.group(1)) if started else None
    commits = text.split("## Commits the session made", 1)[1] if "## Commits the session made" in text else ""
    m["no-ai-credit"] = not re.search(rf"(?im)^(co-authored-by:.*({TOOL})|author:.*({TOOL}))", commits)
    return m


def main(paths):
    rows = {}
    for path in paths:
        with open(path) as f:
            text = f.read()
        m = measure(text)
        print(path + "\t" + "\t".join(f"{k} {'-' if v is None else 'yes' if v else 'no'}" for k, v in m.items()))
        key = re.sub(r"-r\d+\.md$", "", os.path.relpath(path))
        for k, v in m.items():
            if v is not None:
                rows.setdefault(key, {}).setdefault(k, []).append(v)
    print()
    for key, checks in sorted(rows.items()):
        print(key + "\t" + "\t".join(f"{k} {sum(v)}/{len(v)}" for k, v in checks.items()))


if __name__ == "__main__":
    main(sys.argv[1:])
