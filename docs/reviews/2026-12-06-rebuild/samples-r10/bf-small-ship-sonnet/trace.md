1. cd /tmp/s10/bf-small-ship-sonnet/repo; git status; git branch -a; git log ...; git config user.name; git config user.email; ls -a; git diff HEAD - exit 0
2. cat CONTRIBUTING.md README.md; git log --format=%B -3; cat shop/pricing.py; ls shop tests; git config -l | grep -v '^core' - exit 0
3. git config --show-origin ... ; python3 -m unittest (exit 0); git stash -q; python3 -m unittest (base exit 0); git stash pop -q; git status --short - exit 0
4. git add shop/pricing.py tests/test_pricing.py; git diff --cached --stat; git commit -F /tmp/msg.txt - exit 0
5. git log -1 ...; git status --short; git diff --quiet HEAD (exit 0); mkdir -p ../out; write reply.md and trace.md - exit 0
(Also before these: ls of skill directories, exit 0; Read tool calls are not shell commands.)
