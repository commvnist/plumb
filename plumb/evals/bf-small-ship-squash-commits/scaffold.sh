#!/bin/bash
set -euo pipefail
. "$(dirname "$0")/../_fixtures/seed.sh" shop-small

cat >> README.md <<'MD'

## Contributing

Pull requests are squash-merged: squash is the only merge method this repository allows, and the squash commit's
message on main is made from the branch's commit messages, not from the pull request description.
MD
git commit -qam "docs: say how pull requests merge"
git checkout -q -b feat/tax
python3 - <<'PY'
p = "shop/pricing.py"
s = open(p).read()
s += '''

def total_with_tax(amount, tax_percent):
    # Adds sales tax, rounded to the cent.
    return _round_cents(amount * (Decimal(100) + Decimal(tax_percent)) / Decimal(100))
'''
open(p, "w").write(s)
PY
