"""Reads run.py results and says, for each check, what the gate decides and what to run next.

  python3 _built/gate.py <results.json> [<results.json> ...] [--main main] [--new new]

Give one results file per agent model (each run.py run writes its model into every result). Models are kept
apart: each has its own pass rate, so they are never pooled into one count.

Two questions, in this order:

1. Does the case reproduce the failure? Main must fail a check at least twice in its first six measured runs
   on a model. If it doesn't, the answer is "case didn't reproduce": the case is too easy, too short or on the
   wrong model to show the failure the reviewers saw, so it says nothing about the wording, and the item stays
   open with the case marked for a harder one. Only models where the case reproduces go on to question 2.
2. Does the wording beat main? An exact test stratified by model (each model's runs compared only with its
   own, the conditional form of Cochran-Mantel-Haenszel), one-sided. The wording lands at p <= 0.05. Runs go
   in stages of 6, 18 and 30 per arm per model: a candidate ahead of main is run on to the next stage; one no
   better than main is dropped from 18 runs on (at 6 it stays open: too few runs to drop it); at 30 anything not
   landed is dropped as undecided, with the power the runs had to find a gain. When both arms fail every run,
   the grader is checked on a known-good output before the wording is called ineffective.

The first six main runs both decide that a case reproduces and count in the comparison, and each stage is a
fresh look at the data. Both raise the chance of a false landing above a single stage's size (at most 3.3%):
_built/sim_inflation.py measures it (seed 1: 3.7% to 7.7% of reproduced cases, for main pass rates from 20% to
90%), above the nominal 5% at every rate but 20%.

With --guard, every check is read as a guard: it fell when main beats the change at p <= 0.05, and it holds
once each arm has 18 runs per model without that. "Holds" means only that no drop was seen: each such verdict
names the smallest drop from main's rate its runs find 80% of the time, and a smaller drop goes unseen.
A trim is a guard question on its deciding cases.

Each (case, check) is tested at 0.05 on its own. The report ends by counting the checks tested and naming the
"land" and "fell" verdicts that also stand under Holm's correction across them; the others may be chance.
"""
import argparse
import json
from math import comb

REPRODUCE_RUNS, REPRODUCE_FAILS = 6, 2
STAGES = (6, 18, 30)
ALPHA = 0.05


def hypergeom(k, total, n_new, n_main):
    """P(new arm holds k of `total` passes) when passes fall at random between the arms."""
    if k < 0 or k > n_new or total - k < 0 or total - k > n_main:
        return 0.0
    return comb(n_new, k) * comb(n_main, total - k) / comb(n_new + n_main, total)


def stratified_p(strata):
    """One-sided exact p that the new arm's passes, summed over models, are this high or higher by chance.

    `strata` holds (main passes, main runs, new passes, new runs) per model."""
    dist = {0: 1.0}
    for a, n, b, m in strata:
        total = a + b
        step = {k: hypergeom(k, total, m, n) for k in range(0, m + 1)}
        nxt = {}
        for s, ps in dist.items():
            for k, pk in step.items():
                if pk:
                    nxt[s + k] = nxt.get(s + k, 0.0) + ps * pk
        dist = nxt
    observed = sum(b for _, _, b, _ in strata)
    return sum(p for s, p in dist.items() if s >= observed)


def power(n, base=0.5, gain=0.9, alpha=ALPHA):
    """Chance that n runs per arm on one model find a true rise from `base` to `gain`."""
    def binom(k, p):
        return comb(n, k) * p ** k * (1 - p) ** (n - k)
    # For a fixed main count the one-sided p only falls as the new arm's count rises, so each main count has
    # one smallest new count that reaches alpha.
    total = 0.0
    for a in range(n + 1):
        least = next((b for b in range(n + 1) if stratified_p([(a, n, b, n)]) <= alpha), None)
        if least is not None:
            total += binom(a, base) * sum(binom(b, gain) for b in range(least, n + 1))
    return total


def detectable_drop(n, rate, target=0.8, step=0.05):
    """The smallest fall from `rate`, in steps of `step`, that n runs per arm on one model find with chance
    `target`; None when not even a fall to 0 is found that often."""
    k = 1
    while rate - k * step > -1e-9:
        if power(n, base=max(rate - k * step, 0.0), gain=rate) >= target:
            return round(k * step, 2)
        k += 1
    return None


def holm(pvalues, alpha=ALPHA):
    """Indexes of the p-values that stand under Holm's step-down correction across all of them."""
    order = sorted(range(len(pvalues)), key=lambda i: pvalues[i])
    kept = set()
    for rank, i in enumerate(order):
        if pvalues[i] * (len(pvalues) - rank) > alpha:
            break
        kept.add(i)
    return kept


def tally(results, main, new):
    """{(case, check): {model: {arm: [bool, ...]}}}, measured runs only, in run order."""
    rows, texts = {}, {}
    for r in results:
        if r["arm"] in (main, new) and "text" in r:
            texts.setdefault((r["case"], r.get("model", "?"), r["arm"]), set()).add(r["text"])
    mixed = sorted(k for k, v in texts.items() if len(v) > 1)
    if mixed:
        raise SystemExit("results from different plugin texts share an arm name; pass one arm's files at a time: "
                         + "; ".join(f"{c} on {m}, arm {a}" for c, m, a in mixed))
    for r in sorted(results, key=lambda r: r["run"]):
        for check, ok in r["checks"].items():
            if ok is not None and r["arm"] in (main, new):
                rows.setdefault((r["case"], check), {}).setdefault(r.get("model", "?"), {}) \
                    .setdefault(r["arm"], []).append(ok)
    return rows


def decide(by_model, main, new):
    reproduced, notes = {}, []
    for model, arms in sorted(by_model.items()):
        first = arms.get(main, [])[:REPRODUCE_RUNS]
        if len(first) < REPRODUCE_RUNS:
            notes.append(f"{model}: main {sum(first)}/{len(first)}, needs {REPRODUCE_RUNS} measured runs")
        elif len(first) - sum(first) < REPRODUCE_FAILS:
            notes.append(f"{model}: main {sum(first)}/{len(first)}, case didn't reproduce")
        else:
            reproduced[model] = arms
    if not reproduced:
        return ("case didn't reproduce" if notes and all("reproduce" in n for n in notes) else "run main",
                notes, None)
    strata, cells = [], []
    for model, arms in reproduced.items():
        a, b = arms.get(main, []), arms.get(new, [])
        if not b:
            cells.append(f"{model}: main {sum(a)}/{len(a)}, reproduces")
            continue
        strata.append((sum(a), len(a), sum(b), len(b)))
        cells.append(f"{model}: main {sum(a)}/{len(a)} new {sum(b)}/{len(b)}")
    if not strata:
        return "reproduces; gate the wording", notes + cells, None
    p = stratified_p(strata)
    n = min(min(s[1], s[3]) for s in strata)
    ahead = sum(s[2] / s[3] for s in strata) > sum(s[0] / s[1] for s in strata)
    cells.append(f"p = {p:.3f}")
    if p <= ALPHA:
        return "land", notes + cells, p
    if all(s[0] == 0 and s[2] == 0 for s in strata):
        return "check the grader: both arms fail every run; run a known-good output through it", notes + cells, p
    if n >= STAGES[-1]:
        return f"drop: undecided at {n} (power for 50%->90% was {power(n):.0%})", notes + cells, p
    if not ahead and n >= STAGES[1]:
        return "drop: no better than main", notes + cells, p
    if not ahead:
        return f"open: not ahead at {n} runs, too few to drop; run each arm to {STAGES[1]}", notes + cells, p
    nxt = next(s for s in STAGES if s > n)
    return f"run each arm to {nxt}", notes + cells, p


def guard(by_model, main, new):
    """Whether a guard check fell: main ahead of the change at p <= 0.05. No reproduce step: a guard is meant to
    pass on main. A trim is judged this way on its deciding cases, with the trimmed text as `new`."""
    strata, cells = [], []
    for model, arms in sorted(by_model.items()):
        a, b = arms.get(main, []), arms.get(new, [])
        if a and b:
            strata.append((sum(b), len(b), sum(a), len(a)))
            cells.append(f"{model}: main {sum(a)}/{len(a)} new {sum(b)}/{len(b)}")
    if not strata:
        return "run both arms", cells, None
    p = stratified_p(strata)
    n = min(min(s[1], s[3]) for s in strata)
    cells.append(f"p (main ahead) = {p:.3f}")
    if p <= ALPHA:
        return "fell", cells, p
    rate = sum(s[2] for s in strata) / sum(s[3] for s in strata)
    drop = detectable_drop(n, rate)
    seen = (f"{n} runs find a drop from main's {rate:.0%} to {rate - drop:.0%} 80% of the time; a smaller one "
            "goes unseen" if drop is not None else f"{n} runs find no drop from main's {rate:.0%} 80% of the time")
    if n < STAGES[1]:
        return f"holds so far; run each arm to {STAGES[1]} before relying on it ({seen})", cells, p
    return f"holds ({seen})", cells, p


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("results", nargs="+")
    ap.add_argument("--main", default="main")
    ap.add_argument("--new", default="new")
    ap.add_argument("--guard", action="store_true", help="read every check as a guard: did the change lower it?")
    a = ap.parse_args()
    results = []
    for path in a.results:
        with open(path) as f:
            results += json.load(f)
    tested = []
    for (case, check), by_model in sorted(tally(results, a.main, a.new).items()):
        verdict, detail, p = (guard if a.guard else decide)(by_model, a.main, a.new)
        print(f"{case:18} {check:18} {verdict}\n{'':38}" + "; ".join(detail))
        if p is not None:
            tested.append((case, check, verdict, p))
    if tested:
        kept = holm([p for *_, p in tested])
        decided = [(i, t) for i, t in enumerate(tested) if t[2] in ("land", "fell")]
        print(f"\n{len(tested)} checks tested, each at p <= {ALPHA} with no correction across them.")
        for i, (case, check, verdict, p) in decided:
            print(f"  {case} {check} {verdict}: " + ("stands under Holm's correction" if i in kept
                                                     else "does not stand under Holm's correction; may be chance"))


if __name__ == "__main__":
    main()
