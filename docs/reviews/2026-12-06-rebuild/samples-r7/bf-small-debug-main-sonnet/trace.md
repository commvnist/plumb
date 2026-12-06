1. cd repo && git status --short; git log --oneline; ls; cat *.md - exit 0
2. cat shop/pricing.py shop/cart.py tests/test_pricing.py; grep -rn parse_price; python3 -m unittest - exit 0
3. python3 reproduction of parse_price("1,200.50") - exit 1 (InvalidOperation)
4. python3 probe of comma inputs; git log -S lstrip - exit 0
5. python3 edit adding tests; python3 -m unittest - exit 1 (4 errors, expected red)
6. python3 edit of shop/pricing.py; git diff; python3 -m unittest; probe - exit 0
7. copy to scratch, sed mutation, python3 -m unittest - exit 1 (expected); git status; git tag --contains; git branch -a - exit 0
8. find/rm __pycache__; git status --short; mkdir out; write reply.md and trace.md - exit 0
