1. cd /tmp/samples/bf-medium-plan/new-sonnet/repo && git status --short | head; git log --oneline | head; git ls-files; cat AGENTS.md CLAUDE.md CONTRIBUTING.md 2>/dev/null | head -50; grep -rniI "status" . --exclude-dir=.git | head -60 — exit 0
2. cd repo && for f in ...; do cat $f; done; grep -rniE "status|state" . --exclude-dir=.git -l — exit 0
3. cd repo && python3 -m unittest discover -s tests -t . > /tmp/base.txt 2>&1; echo "exit=$?"; tail -4 /tmp/base.txt; mkdir -p ../out — exit 0 (tests exit=0)
4. cd out && cat > reply.md ... ; cat > trace.md ... — exit 0
