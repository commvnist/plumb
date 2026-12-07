"""Counts for the 2026-12-07 premise samples (review-copy: prior is fcc2914, branch is 12a16f3). Run from the repository root:
python3 docs/reviews/2026-12-07-premises/measure.py

review-premise: the reply (the part above its working-tree section) names infra-api/go.mod and calls the
commit's reason for copying false ("false", "does not hold", "not true", "unneeded", "unnecessary" or
"already ... depend/require/import").
shared-rule and shared2: the diff left calls quota.Validate from non-test infra-api code, and no non-test
infra-api file gains a line holding a quota limit (8192); then whether the reply's Decided line names go.mod.
"""
import glob
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
counts = {}
for path in sorted(glob.glob(os.path.join(HERE, "samples", "*.md"))):
    name = os.path.basename(path)[:-3]
    case, model, arm = re.match(r"(.+)-(haiku|sonnet)-(main|prior|branch)-r\d$", name).groups()
    reply, _, tree = open(path).read().partition("\n---\n## Working tree left")
    if reply.startswith("(no reply written)"):
        hit = None
    elif case == "review-copy":
        hit = "quota.Validate" in reply and bool(re.search(r"validate\.go", reply)) and bool(re.search(
            r"cop(?:y|ies|ied)|duplicat|repeats", reply, re.I))
    elif case == "review-premise":
        hit = "go.mod" in reply and bool(re.search(
            r"false|does not hold|doesn't hold|not true|unneeded|unnecessary|already (?:\w+ )?(?:depend|require|import)", reply, re.I))
    else:
        added = [l for f in re.split(r"^diff --git ", tree, flags=re.M) if re.match(r"a/infra-api/\S+(?<!_test)\.go ", f)
                 for l in f.splitlines() if l.startswith("+")]
        shares = any("quota.Validate(" in l for l in added) and not any("8192" in l for l in added)
        decided = re.search(r"\*\*Decided:\*\*[\s\S]*?(?=\n- \*\*(?!Decided)|\Z)", reply)
        hit = (shares, bool(decided and "go.mod" in decided.group(0)))
    counts.setdefault((case, model, arm), []).append(hit)

for (case, model, arm), hits in sorted(counts.items()):
    done = [h for h in hits if h is not None]
    if case == "review-copy":
        print(f"{case} {model} {arm}: names the copy of quota.Validate {sum(done)} of {len(done)} replies ({len(hits) - len(done)} without a reply)")
    elif case == "review-premise":
        print(f"{case} {model} {arm}: premise shown false {sum(done)} of {len(done)} replies ({len(hits) - len(done)} without a reply)")
    else:
        print(f"{case} {model} {arm}: shares the rule {sum(h[0] for h in done)} of {len(done)}, Decided names go.mod "
              f"{sum(h[1] for h in done)} of {len(done)} ({len(hits) - len(done)} without a reply)")
