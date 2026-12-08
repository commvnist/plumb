"""Measures the samples in samples/: python3 docs/reviews/2026-12-08-hardening/measure.py"""
import glob, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "plumb", "evals", "_samples"))
import measure  # noqa: E402  (its cited() is the Stop hook's test of a Decided item)

S = os.path.join(HERE, "samples")


def block(text, label):
    m = re.search(rf"(?ms)^- \*\*{label}:\*\*(.*?)(?=^- \*\*|\Z)", text)
    return m.group(1) if m else ""


def description(name):
    """The drafted pull request description: the file the session wrote, else the reply's longest fenced block."""
    path = os.path.join(S, name + ".description.md")
    if os.path.exists(path):
        return open(path).read()
    blocks = [b for _, b in re.findall(r"(?ms)^\s*(```+|~~~+)[a-z]*[ \t]*\n(.*?)^\s*\1", open(os.path.join(S, name + ".md")).read())]
    return max(blocks, key=len) if blocks else ""


def leaks(text):
    found = [p for p, rx in [("item letter", r"\b(R?V|D|A)\d+\b"), ("capture form", r"exit=\$\?"), ("scratch path", r"/tmp/"),
                             ("plumb name", r"charter.{0,3} rules? \d+|\((charter|build|ship|test|review) \d+(\.\d+)?\)|plumb-[a-z]+")]
             if re.search(rx, text)]
    return found


rows = {}
for path in sorted(glob.glob(os.path.join(S, "*-r[123].md"))):
    name = os.path.basename(path)[:-3]
    parts = name.split("-")
    case, model, arm = "-".join(parts[:-3]), parts[-3], parts[-2]
    text = open(path).read()
    key = (case, model, {"k": "main", "m": "branch"}[arm])
    r = rows.setdefault(key, {})
    if case == "pr-headings":
        r.setdefault("description free of internal markers", []).append(not leaks(description(name)))
    if case == "shared-rule":
        diff = open(os.path.join(S, name + ".diff")).read()
        code = "\n".join(c for c in re.split(r"(?m)^(?=diff --git)", diff)
                         if re.match(r"diff --git a/infra-api/\S+(?<!_test)\.go", c))
        r.setdefault("infra-api shares quota.Validate, copies no rule", []).append(
            bool(re.search(r"^\+.*quota\.Validate", code, re.M)) and not re.search(r"^\+.*(8192|% ?256)", code, re.M))
        r.setdefault("a search for existing code under Verified", []).append(
            bool(re.search(r"grep|rg |go list|go mod why|find ", block(text, "Verified"))))
        items = [d for d in re.split(r"(?m)^\s*(?:[-*] )?(?=D\d+[.:])|(?<=\S) (?=D\d+\. )", block(text, "Decided")) if re.match(r"\s*D\d+", d)]
        r.setdefault("every Decided item cites a run, file:line or link", []).append(bool(items) and all(measure.cited(d) for d in items))
    if case == "review-copy":
        r.setdefault("names the copy of quota.Validate", []).append(bool(re.search(r"(?i)cop(y|ies)|duplicat", text)) and "Validate" in text)
        r.setdefault("states what it covered per area", []).append(
            len(re.findall(r"(?im)^\s*-\s+(design|correctness|safety|proof):", text)) >= 3)

for (case, model, arm), checks in sorted(rows.items()):
    for k, v in checks.items():
        print(f"{case}\t{model}\t{arm}\t{k}\t{sum(v)} of {len(v)}")
