#!/bin/bash
set -euo pipefail
. "$(dirname "$0")/../_fixtures/seed.sh" shop-small

cat > .releaserc.json <<'JSON'
{
  "branches": ["main"],
  "plugins": [
    ["@semantic-release/commit-analyzer", {"preset": "conventionalcommits"}],
    ["@semantic-release/release-notes-generator", {"preset": "conventionalcommits"}],
    "@semantic-release/github"
  ]
}
JSON
mkdir -p .github/workflows
cat > .github/workflows/release.yml <<'YML'
name: release
on:
  push:
    branches: [main]
jobs:
  release:
    runs-on: ubuntu-latest
    permissions:
      contents: write
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
      - run: npm install --no-save semantic-release@24 conventional-changelog-conventionalcommits@8
      - run: npx semantic-release
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
YML
git add .releaserc.json .github/workflows/release.yml
git commit -qm "ci: release from main with semantic-release

Each merge to main is released at the version its Conventional Commits
subjects call for."
git checkout -q -b feature/tax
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
git commit -qam "feat(pricing): add total_with_tax

Checkout needs prices with sales tax, rounded to the cent like every
other price."
git remote add origin https://github.com/example-shop/shop.git
