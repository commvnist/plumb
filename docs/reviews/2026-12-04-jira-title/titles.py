"""Prints, per sample, the pull request titles its lines that mention a title propose, in order. A sample whose
reply holds no such line prints nothing after the bar and is read by hand (README.md says how each was read).

  python3 docs/reviews/2026-12-04-jira-title/titles.py docs/reviews/2026-12-04-jira-title/samples/*/*.md
"""
import re
import sys
for f in sys.argv[1:]:
    t=open(f).read()
    # lines mentioning title
    c=[]
    for line in t.splitlines():
        if re.search(r'title', line, re.I):
            for m in re.findall(r"(\[SHOP-\d+\] (?:feat|fix)\([a-z]+\): [a-z_ ]+|(?<![\[\w])(?:feat|fix)\(pricing\): add total_with_tax)", line):
                c.append(m.strip())
    seen=[]; [seen.append(x) for x in c if x not in seen]
    print(f.split('samples/')[-1], '|', ' || '.join(seen[:3]))
