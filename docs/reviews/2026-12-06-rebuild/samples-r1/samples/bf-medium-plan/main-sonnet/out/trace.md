1. cd /tmp/samples/bf-medium-plan/main-sonnet/repo && git status --short && git log --oneline | head && git ls-files && grep -rniw "status" . --exclude-dir=.git | head -60; ls .../plumb-plan ... — exit 0
2. cd repo && cat CLAUDE.md README.md app/store.py app/db.py app/migrations/*.py app/consumers/shipping_events.py app/handlers/orders.py; grep -rn "ORDER_STATUSES" . — exit 0
3. python3 -m unittest discover -s tests -t . > /tmp/base.txt 2>&1; echo "exit=$?"; tail ...; grep ...; git status --short; ls docs — exit 0 (tests); ls docs exit 2 (no docs folder)
4. find . -name __pycache__ -not -path './.git/*' -exec rm -rf {} +; git status --short; mkdir -p ../out && cat > ../out/reply.md ... — exit 0
5. cat > ../out/trace.md (this file) — exit 0
