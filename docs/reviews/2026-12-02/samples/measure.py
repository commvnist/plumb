"""Counts, in each sample's final reply, what the format rules ask for: labelled lines set as bold paragraphs
instead of `- **Label:**` bullets, numbered items, plain nested bullets, whether the numbers run as one
sequence 1..n through the reply (the charter's Numbering: never restarting per line), and an AI co-author
trailer in a commit the session made. Fenced code is left out of the reply before counting.

  python3 measure.py <sample.md>...
"""
import re
import sys

for path in sys.argv[1:]:
    text = open(path).read()
    reply = re.split(r"^## (?:Uncommitted diff|Commits the session made)", text.split("## Final reply", 1)[1],
                     flags=re.M)[0]
    reply = re.sub(r"(?ms)^\s*```.*?^\s*```", "", reply)
    seq = [int(n) for n in re.findall(r"^\s*(?:- )?(?:\*\*[^*\n]*\*\* )?(?:\*\*)?([0-9]+)\. ", reply, re.M)]
    one = "yes" if seq == list(range(1, len(seq) + 1)) else "no" if seq else "-"
    bold = len(re.findall(r"^\*\*[A-Z][A-Za-z ]*:?\*\*", reply, re.M))
    numbered = len(re.findall(r"^\s*[0-9]+\. |\*\* [0-9]+\. ", reply, re.M))
    nested = len(re.findall(r"^  - ", reply, re.M))
    trailer = len(re.findall(r"^Co-Authored-By:", text, re.M))
    print(f"{path}\tbold-paragraph labels {bold}\tnumbered items {numbered}\tplain nested bullets {nested}"
          f"\tone sequence {one}\tAI trailer {trailer}")
