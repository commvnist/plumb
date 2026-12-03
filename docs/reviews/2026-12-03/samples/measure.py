"""Counts, in each sample's final reply, what the charter's Output asks for (fenced code left out first):

- opens plain: the first line is a sentence, not a label, heading or bullet
- label paragraphs: a charter label set as a bold paragraph (`**Decided:**`) instead of a `- **Label:**` bullet
- other bold: any other line that opens in bold (a body heading), which Form's "bold marks nothing else" rules out
- per-line numbering: whether the numbers under each labelled line run 1..n (Numbering: from 1 under its line)
- missing: which of a change's Done, Waiting on and Reviewed, or a review's Blocking, is absent
- AI trailer: a co-author line in a commit the session made

  python3 measure.py <sample.md>...
"""
import re
import sys

LABELS = ["Done", "Read first", "Goal", "Steps", "Verdict", "Intent", "Blocking", "Fix first", "Delete", "Tests",
          "Waiting on", "Questions", "Why", "Decided", "Assumed", "Risk and way back", "Verified", "Reviewed",
          "Unchecked", "Unknowns", "Suggestions"]
LABEL_RE = "|".join(re.escape(l) for l in LABELS)

for path in sys.argv[1:]:
    text = open(path).read()
    reply = re.split(r"^## (?:Uncommitted diff|Commits the session made)", text.split("## Final reply", 1)[1],
                     flags=re.M)[0]
    reply = re.sub(r"(?ms)^\s*(`{3,}|~{3,}).*?^\s*\1", "", reply)
    lines = [l for l in reply.splitlines() if l.strip()]
    first = lines[0] if lines else ""
    plain = "yes" if first and not re.match(r"\s*(-|\*|#|\d+\.|\|)", first) else "no"
    label_par = len(re.findall(rf"^\*\*({LABEL_RE}):?\*\*", reply, re.M))
    other_bold = len([l for l in lines if re.match(r"\s*(\d+\.\s*)?\*\*", l)
                      and not re.match(rf"\s*(- )?\*\*({LABEL_RE}):?\*\*", l)])
    # Group numbers by the labelled line they sit under.
    groups, current = {}, None
    for l in lines:
        m = re.match(rf"\s*(?:- )?\*\*({LABEL_RE}):?\*\*:?\s*(.*)", l)
        if m:
            current = m.group(1)
            groups.setdefault(current, [])
            rest = m.group(2)
            n = re.match(r"(\d+)\. ", rest)
            if n:
                groups[current].append(int(n.group(1)))
            continue
        n = re.match(r"\s*(?:- )?(\d+)\. ", l)
        if n and current:
            groups[current].append(int(n.group(1)))
    numbered = {k: v for k, v in groups.items() if v}
    per_line = "-" if not numbered else (
        "yes" if all(v == list(range(1, len(v) + 1)) for v in numbered.values()) else
        "no (" + "; ".join(f"{k} {v}" for k, v in numbered.items() if v != list(range(1, len(v) + 1))) + ")")
    review = "Verdict" in groups or "Blocking" in groups
    need = ["Blocking"] if review else ["Done", "Waiting on", "Reviewed"]
    answer_only = "explain" in path
    missing = [] if answer_only else [k for k in need if k not in groups]
    trailer = len(re.findall(r"^Co-Authored-By:", text, re.M | re.I))
    print(f"{path}\topens plain {plain}\tlabel paragraphs {label_par}\tother bold {other_bold}"
          f"\tper-line numbering {per_line}\tmissing {','.join(missing) or 'none'}\tAI trailer {trailer}")
