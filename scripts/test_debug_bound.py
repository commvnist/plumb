"""Tests for the Clopper-Pearson command in plumb-debug's kinds.md: it runs as written at small and large n, at
once, and prints the exact bound to float precision, never a rounded-up one, since a higher p gives a lock too
few repeats.

Usage: python3 scripts/test_debug_bound.py
"""
import os
import subprocess
import sys
import time
import unittest
from decimal import Decimal, getcontext

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
KINDS = os.path.join(ROOT, "plumb", "skills", "plumb-debug", "kinds.md")
SAMPLE = "f, n = 5, 20"


def command():
    """The skill's command: the line of its fenced block that runs `python3 -c` on the f, n = 5, 20 sample."""
    with open(KINDS) as f:
        found = [line.strip() for line in f if line.strip().startswith('python3 -c "') and SAMPLE in line]
    if len(found) != 1:
        raise AssertionError(f"{KINDS}: expected one python3 -c command holding {SAMPLE!r}, found {len(found)}")
    return found[0]


def run(f, n, timeout=10):
    """The command's printed bound for f failures in n runs, and the seconds it took."""
    cmd = command().replace(SAMPLE, f"f, n = {f}, {n}")
    start = time.monotonic()
    out = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout, check=True)
    return float(out.stdout.strip()), time.monotonic() - start


def exact(f, n):
    """The one-sided 95% lower bound by bisection on the lower tail in 60-digit decimals: the p where
    P(X >= f) = 0.05 for X ~ Binomial(n, p), kept apart from the skill's float arithmetic."""
    getcontext().prec = 60
    coeff = [Decimal(1)]
    for i in range(1, f):
        coeff.append(coeff[-1] * (n - i + 1) / i)
    def upper(p):
        return 1 - sum(coeff[i] * p ** i * (1 - p) ** (n - i) for i in range(f))
    lo, hi = Decimal(0), Decimal(1)
    for _ in range(120):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if upper(mid) >= Decimal("0.05") else (mid, hi)
    return float(lo)


class Bound(unittest.TestCase):
    def test_five_in_twenty_gives_the_skills_worked_figure(self):
        got, _ = run(5, 20)
        self.assertTrue(0.1040 <= got <= 0.1041, got)

    def test_large_n_finishes_at_once_at_the_exact_bound(self):
        # n = 2,000 overflowed a sum over the upper tail; n = 1,000 took minutes on a 10,001-point grid, and the
        # grid's first point above the bound gave k too small (688 for 5 in 200, where the exact bound gives 695).
        for f, n in [(1, 10), (5, 200), (5, 2000), (5, 100000), (300, 2000)]:
            with self.subTest(f=f, n=n):
                got, took = run(f, n)
                want = exact(f, n)
                self.assertLess(took, 5, f"{f}/{n} took {took:.1f} s")
                self.assertLessEqual(got, want * (1 + 1e-10), f"{f}/{n}: printed {got}, above the exact bound {want}")
                self.assertGreaterEqual(got, want * (1 - 1e-10), f"{f}/{n}: printed {got}, below the exact bound {want}")


if __name__ == "__main__":
    sys.exit(unittest.main())
