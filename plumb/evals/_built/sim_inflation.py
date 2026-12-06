"""How often gate.py's staged procedure lands a wording that changes nothing (the null), measured by simulation.

  python3 _built/sim_inflation.py [--trials N] [--seed S]
  python3 _built/sim_inflation.py --size

For each main pass rate from 20% to 90%, both arms draw passes at that same rate on one model. Each trial is
fed to gate.decide at 6, then 18, then 30 runs per arm, as the gate's stages run it, and stops at the first
verdict that isn't "run on": land, drop, or the case didn't reproduce. The six reproduce runs count in the
comparison and each stage is a fresh look, which is what the printed rate measures. It prints, per rate, the
share of trials whose case reproduced and the share of those that landed. The nominal rate is 5%.

With --size it prints instead, exactly, the one-sided test's real size at each stage (the chance one check with
no real effect lands, at its worst pass rate from 5% to 95%), and the chance that at least one of ten independent
such checks does.
"""
import argparse
import functools
import os
import random
import sys
from math import comb

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gate  # noqa: E402

RATES = (0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9)

# decide's verdicts depend only on the pass counts, so its two costly calls are cached by their arguments.
_exact = gate.stratified_p
_seen = {}


def _cached_p(strata):
    key = tuple(map(tuple, strata))
    if key not in _seen:
        _seen[key] = _exact(strata)
    return _seen[key]


gate.stratified_p = _cached_p
gate.power = functools.lru_cache(None)(gate.power)


def decide(main, new):
    """gate.decide's verdict on one model's runs."""
    return gate.decide({"model": {"main": main, "new": new}}, "main", "new")[0]


def trial(rate, rng):
    """gate.decide's last verdict for one null trial: 'land', "case didn't reproduce" or a drop."""
    runs = gate.STAGES[-1]
    main = [rng.random() < rate for _ in range(runs)]
    new = [rng.random() < rate for _ in range(runs)]
    for n in gate.STAGES:
        verdict = decide(main[:n], new[:n])
        if verdict == "land" or verdict.startswith("drop") or verdict.startswith("case didn't"):
            return verdict
    return verdict


def measure(rate, trials, rng):
    """(share of trials that reproduced, share of reproduced trials that landed)."""
    verdicts = [trial(rate, rng) for _ in range(trials)]
    reproduced = [v for v in verdicts if not v.startswith("case didn't")]
    landed = sum(v == "land" for v in reproduced)
    return len(reproduced) / trials, landed / max(len(reproduced), 1)


def size(n, rate):
    """The chance gate.stratified_p gives p <= ALPHA for one check at n runs a side when both arms pass at rate."""
    binom = [comb(n, k) * rate**k * (1 - rate)**(n - k) for k in range(n + 1)]
    return sum(binom[a] * binom[b] for a in range(n + 1) for b in range(n + 1)
               if gate.stratified_p([(a, n, b, n)]) <= gate.ALPHA)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--trials", type=int, default=20000)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--size", action="store_true")
    args = parser.parse_args()
    if args.size:
        for n in gate.STAGES:
            worst, rate = max((size(n, r / 100), r / 100) for r in range(5, 96, 5))
            print(f"{n} runs a side: size {worst:.1%} (at a pass rate of {rate:.0%}); "
                  f"any of ten checks {1 - (1 - worst) ** 10:.0%}")
        return
    rng = random.Random(args.seed)
    print(f"null, one model, {args.trials} trials per rate, seed {args.seed}")
    for rate in RATES:
        reproduced, landed = measure(rate, args.trials, rng)
        print(f"main pass rate {rate:.0%}: reproduced {reproduced:.1%}, false land given reproduced {landed:.1%}")


if __name__ == "__main__":
    main()
