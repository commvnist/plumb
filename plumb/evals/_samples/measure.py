"""Counts, in samples written by _samples/run.py, what the rules as they stand ask of a reply and of the git
history it leaves, in the north star's order: each claim's run first, then the format. Each measure counts one
rule of the shipped text as that text states it, with the pattern of the hook that enforces it where one does;
a measure that counts no rule is removed, never explained under a table. Fenced code is left out of the reply
before counting the format. Per sample, then per case, model and arm as k of n:

- run-in-trace: each command under Verified (`<command> → <result>`) was run in the session or one of its
  agents, as the sample's trace (<sample>.trace.jsonl) shows; a sample with no trace isn't counted
- labels-as-bullets: no report label set as a bold paragraph or a heading (the charter's Form)
- label-order: the `- **Label:**` lines follow the charter's Labels order
- numbered-menu: the items under Blocking, Should fix, Waiting on and Suggestions, in that order, are
  numbered 1..n in one run (Numbering); a reply with none of them isn't counted
- lettered: each item under Decided and Assumed opens with its line's letter (D1, A1); a reply with none isn't
  counted
- runs-lettered: every item under Verified opens with a letter (V1)
- no-first-person: text charter rule 16 governs (each commit message the session wrote, and each block the reply
  fences as text to send: no language, or markdown or text) says no I, I'm, I've, I'll, my, we or our
- reviewer: the session started the plumb-reviewer agent
- no-ai-credit: no commit message credits a tool, by check-commit.sh's own CREDIT pattern, and no author names one
- decided-cited: each item under Decided names what decided it (a run's letter, a file:line, a link, a commit,
  a decision record, the operator's words, or a preference), as check-reply.sh holds it; a reply with none isn't
  counted
- outward-clean: no commit message and no fenced text to send carries plumb's internal record (item letters, the
  output-capture form, plumb rule or skill names), by hooks/outward.sh's own test
- bar: every measure counted for the sample passes; the share of samples meeting it is the bar's pass rate
  (ADR 32)

Then, for each case and model sampled under two or more arms, each measure's counts in each pair of arms with
the two-sided p of Fisher's exact test: a difference is called changed only where p < 0.05. With three runs an
arm, even 0 of 3 against 3 of 3 gives p = 0.1, so it reads as unproven, never as a change.

  python3 plumb/evals/_samples/measure.py <sample.md>...
"""
import json
import math
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "..", "..", "skills", "plumb", "SKILL.md")) as f:
    ORDER = re.search(r"(?:- |\d+\. )\*\*Labels[.:]\*\*.*?in this order: (.*?Suggestions)\.", f.read()).group(1).split(", ")
LABEL = "|".join(re.escape(x) for x in sorted(ORDER, key=len, reverse=True))
TOOL = r"claude|anthropic|openai|codex|copilot|gemini|cursor|chatgpt"
OUTWARD = os.path.join(HERE, "..", "..", "hooks", "outward.sh")
with open(os.path.join(HERE, "..", "..", "hooks", "check-commit.sh")) as f:
    CREDIT = re.search(r"^CREDIT='(.*)'$", f.read(), re.M).group(1)


def credits(message):
    """Whether check-commit.sh would flag this commit message: the hook's pattern, by the same grep, on the text
    as the hook sees it (newlines as JSON's two characters)."""
    line = message.replace("\\", "\\\\").replace("\n", "\\n")
    return subprocess.run(["grep", "-Eiq", CREDIT], input=line + "\n", text=True).returncode == 0


def cited(item):
    """check-reply.sh's test of a Decided item, its alternatives one by one."""
    return bool(re.search(r"[^\w]R?V\d|[\w-]:\d|https?://|[^\w][0-9a-f]{7}|[Pp]refer|[Oo]perator|[Dd]elegat"
                          r"|[Dd]ecision record|ADR ?\d", " " + item))


def internal(text):
    """Whether hooks/outward.sh's internal() finds plumb's record in text bound for another project."""
    script = f'. "{OUTWARD}"; internal /nonexistent >/dev/null'
    return subprocess.run(["sh", "-c", script], input=text + "\n", text=True).returncode == 0


def commands_run(trace):
    """Every shell command the session and its agents ran, whitespace folded."""
    found = []
    for line in trace.splitlines():
        try:
            rec = json.loads(line)
        except ValueError:
            continue
        for part in ((rec.get("message") or {}).get("content") or []) if rec.get("type") == "assistant" else []:
            if isinstance(part, dict) and part.get("type") == "tool_use" and "command" in (part.get("input") or {}):
                found.append(" ".join(str(part["input"]["command"]).split()))
    return found


def measure(text, trace=None):
    raw = re.split(r"^## (?:Uncommitted diff|Commits the session made)", text.split("## Final reply", 1)[1],
                   flags=re.M)[0]
    sent = re.findall(r"(?ms)^\s*(```+|~~~+)(markdown|md|text)?[ \t]*\n(.*?)^\s*\1", raw)
    reply = re.sub(r"(?ms)^\s*(```|~~~).*?^\s*\1", "", raw)
    lines = reply.splitlines()
    m = {"run-in-trace": None}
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
    # An item opens its line or a nested line; its number or letter comes first.
    def ids(label):
        return re.findall(r"^\s*(?:[-*] )?([A-Z]?\d+)\. ", "\n".join(blocks.get(label, [])), re.M)

    def bare(label):
        """A menu line holding items none of which is numbered."""
        body = "\n".join(blocks.get(label, [])).strip()
        return bool(body) and not re.match(r"none\b", body.lower()) and not ids(label)
    menu_lines = ("Blocking", "Should fix", "Waiting on", "Suggestions")
    menu = [i for label in menu_lines for i in ids(label)]
    unnumbered = any(bare(label) for label in menu_lines)
    m["numbered-menu"] = (menu == [str(n) for n in range(1, len(menu) + 1)] and not unnumbered) \
        if menu or unnumbered else None
    letters = {"Decided": "D", "Assumed": "A"}
    lettered = [(letter, i) for label, letter in letters.items() for i in ids(label)]
    m["lettered"] = all(re.fullmatch(letter + r"\d+", i) for letter, i in lettered) if lettered else None
    verified = "\n".join(blocks.get("Verified", []))
    items = re.findall(r"^\s+(?:-|\d+\.)\s+(.*)", verified, re.M)
    m["runs-lettered"] = all(re.match(r"\**R?V\d+", i) for i in items) if items else None
    if trace is not None:
        ran = commands_run(trace)
        # A run's command is the item's first code span before its arrow; a read (`file:line`) is no run.
        claimed = [" ".join(c.split()) for c in (re.match(r"[^`→]*`([^`]+)`[^→]*→", i) for i in items) if c
                   for c in [c.group(1)] if not re.fullmatch(r"[\w./-]+:\d+(?:-\d+)?", c)]
        m["run-in-trace"] = all(any(c in r for r in ran) for c in claimed) if claimed else None
    started = re.search(r"^- Agents the session started:(.*)", text, re.M)
    m["reviewer"] = ("plumb-reviewer" in started.group(1)) if started else None
    log = re.split(r"^## ", text.split("## Commits the session made", 1)[1], flags=re.M)[0] \
        if "## Commits the session made" in text else ""
    log = log.strip().strip("`").strip()
    messages = [re.sub(r"^Author: .*\n", "", c) for c in re.split(r"^commit \S+.*\n", log, flags=re.M) if c.strip()]
    written = "\n".join(messages + [body for _, _, body in sent])
    m["no-first-person"] = not re.search(r"\b(I|I'm|I've|I'll|[Mm]y|[Ww]e|[Oo]ur)\b", written)
    m["no-ai-credit"] = not (any(credits(c) for c in messages) or re.search(rf"(?im)^author:.*({TOOL})", log))
    decided = re.split(r"(?m)^\s*(?:[-*] )?(?=D\d+[.:])", "\n".join(blocks.get("Decided", [])))
    decided = [d for d in decided if re.match(r"D\d+", d)]
    m["decided-cited"] = all(cited(d) for d in decided) if decided else None
    m["outward-clean"] = not any(internal(t) for t in messages + [body for _, _, body in sent])
    counted = [v for v in m.values() if v is not None]
    m["bar"] = all(counted) if counted else None
    return m


def fisher(k1, n1, k2, n2):
    """Two-sided p of Fisher's exact test on k1 of n1 against k2 of n2: the chance, with the margins fixed, of
    a table no more likely than the one seen."""
    total, hits = n1 + n2, k1 + k2

    def chance(k):
        return math.comb(n1, k) * math.comb(n2, hits - k) / math.comb(total, hits)
    seen = chance(k1)
    return min(1.0, sum(chance(k) for k in range(max(0, hits - n2), min(hits, n1) + 1)
                        if chance(k) <= seen * (1 + 1e-9)))


def differences(rows):
    """Lines comparing each pair of arms of one case and model, measure by measure. A row's key ends
    `<model>-<arm>`; the arm is its last hyphened word."""
    groups = {}
    for key, checks in rows.items():
        stem, _, arm = key.rpartition("-")
        groups.setdefault(stem, {})[arm] = checks
    out = []
    for stem, arms in sorted(groups.items()):
        names = sorted(arms)
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                for k in arms[a]:
                    if k not in arms[b]:
                        continue
                    x, y = arms[a][k], arms[b][k]
                    p = fisher(sum(x), len(x), sum(y), len(y))
                    verdict = "changed" if p < 0.05 else "same" if sum(x) * len(y) == sum(y) * len(x) else "unproven"
                    out.append(f"{stem}\t{k}\t{a} {sum(x)}/{len(x)}\t{b} {sum(y)}/{len(y)}\tp={p:.3f}\t{verdict}")
    return out


def main(paths):
    rows = {}
    for path in paths:
        with open(path) as f:
            text = f.read()
        trace = path[:-3] + ".trace.jsonl"
        m = measure(text, open(trace).read() if os.path.exists(trace) else None)
        print(path + "\t" + "\t".join(f"{k} {'-' if v is None else 'yes' if v else 'no'}" for k, v in m.items()))
        key = re.sub(r"-r\d+\.md$", "", os.path.relpath(path))
        for k, v in m.items():
            if v is not None:
                rows.setdefault(key, {}).setdefault(k, []).append(v)
    print()
    for key, checks in sorted(rows.items()):
        print(key + "\t" + "\t".join(f"{k} {sum(v)}/{len(v)}" for k, v in checks.items()))
    diffs = differences(rows)
    if diffs:
        print()
        print("\n".join(diffs))


if __name__ == "__main__":
    main(sys.argv[1:])
