"""The fast eval tier, run for a change to plumb's text (ADR 21): static checks, then only the cases and
routing probes _fast/affected.py selects, the new wording against main, measured by _built/gate.py. The
verdicts are evidence offered with the change's proof, never a gate it must pass; the run exits non-zero only
when a static check fails.

  python3 _fast/run.py --judge <the strongest model> [--base origin/main] [--runs 6] \
      [--model claude-haiku-5-5 --model claude-sonnet-5-5] [--baseline DIR] [--dry-run]
  python3 _fast/run.py --static-only [--pr-title TITLE [--pr-labels "a b"] [--base origin/main]]
      (every check CI runs on a push, and nothing else; CI calls this. A pull request's changelog check,
      scripts/release.py --check-pr, runs only on a pull request in CI, and here only given --pr-title.)

Run from plumb/evals. Main is the plugin text at --base; new is the working tree. Both arms run the working
tree's cases, so a case changed with the wording judges both the same way.

Main's runs are kept under --baseline by the hash of main's text, per model and case, and reused while that
text is unchanged: a wording gated after another on the same main pays only for its own arm. A case whose
definition changed since its baseline was recorded is run on both arms again.

Each stage is one call: run at 6, read the verdicts, and call again with --runs 18 (the extra runs are added
to the earlier ones) where gate.py says to run on. The verdicts follow plumb/evals/README.md: feature cases
on the new arm alone, held and guard cases by gate.py --guard. Selection changes which cases are asked, not
what their verdicts mean.

--dry-run prints the selection and the number of agent sessions it would start, and starts none; with --judge it
also counts the earlier runs it would reuse.
"""
import argparse
import glob
import hashlib
import importlib.util
import json
import re
import os
import shutil
import statistics
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
EVALS = os.path.dirname(HERE)
PLUGIN = os.path.dirname(EVALS)
ROOT = os.path.dirname(PLUGIN)
MODELS = ["claude-haiku-5-5", "claude-sonnet-5-5"]
# Every check CI runs on a push, and CI runs this list (--static-only), so the two can't differ; a new
# scripts/test_*.py joins by its name. A pull request adds release.py's check of its title, labels and changelog
# (static's pr_title).
STATIC = [["python3", "scripts/lint_skills.py"], ["python3", "scripts/check_refs.py"],
          ["python3", "plumb/evals/_fixtures/write_cases.py", "--check"],
          ["python3", "scripts/build_codex.py", "--check"]] + [
    ["python3", os.path.relpath(t, ROOT)] for t in sorted(glob.glob(os.path.join(ROOT, "scripts", "test_*.py")))]
# A feature's case is read as passing in at least this share of runs on each model, from the first stage of
# runs; a reading offered as evidence, never a gate (ADR 21).
ACCEPT, FIRST_STAGE = 2 / 3, 6
SUITE_TOOLS = ["Bash", "Read", "Write", "Edit", "Glob", "Grep", "Skill"]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


affected = load("affected", os.path.join(HERE, "affected.py"))
built = load("built_run", os.path.join(EVALS, "_built", "run.py"))
gatemod = load("gate", os.path.join(EVALS, "_built", "gate.py"))


def sh(cmd, **kw):
    return subprocess.run(cmd, cwd=kw.pop("cwd", ROOT), text=kw.pop("text", True), **kw)


def pr_check(title, labels, base):
    """The changelog job CI runs on a pull request (.github/workflows/check-refs.yml), for this title, labels and
    base; returns the command if it failed, else None. Without a title it says it didn't run."""
    cmd = ["python3", "scripts/release.py", "--check-pr", base]
    if title is None:
        print(f"not run: {' '.join(cmd)}, which CI runs only on a pull request; add --pr-title '<its title>' "
              "[--pr-labels '<its labels>'] [--base <its base>] to run it here")
        return None
    done = sh(cmd, capture_output=True, env=dict(os.environ, TITLE=title, LABELS=labels))
    print(f"{'ok  ' if done.returncode == 0 else 'FAIL'} TITLE={title!r} LABELS={labels!r} {' '.join(cmd)}")
    if done.returncode:
        print((done.stdout + done.stderr).strip())
        return " ".join(cmd)
    return None


def static(pr_title=None, pr_labels="", base="origin/main"):
    """Runs every static check, and the pull request's changelog check where a title is given; returns the ones
    that failed."""
    failed = [f for f in [pr_check(pr_title, pr_labels, base)] if f]
    for cmd in STATIC:
        cwd = os.path.join(ROOT, "plumb", "evals") if "write_cases.py" in cmd[1] else ROOT
        args = [cmd[0], os.path.relpath(os.path.join(ROOT, cmd[1]), cwd)] + cmd[2:]
        done = sh(args, cwd=cwd, capture_output=True)
        print(f"{'ok  ' if done.returncode == 0 else 'FAIL'} {' '.join(cmd)}")
        if done.returncode:
            print((done.stdout + done.stderr).strip())
            failed.append(" ".join(cmd))
    return failed


def main_arm(base, into):
    """A plugin directory holding the text at `base` and the working tree's cases."""
    os.makedirs(into)
    archive = sh(["git", "archive", "--format=tar", base, "plumb"], capture_output=True, text=False, check=True)
    sh(["tar", "-x", "-C", into], input=archive.stdout, text=False, check=True)
    plugin = os.path.join(into, "plumb")
    shutil.rmtree(os.path.join(plugin, "evals"))
    shutil.copytree(EVALS, os.path.join(plugin, "evals"), ignore=shutil.ignore_patterns("results", "__pycache__"))
    return plugin


# Code every case's runs depend on besides its own definition: the fixtures and the runners that grade them.
SHARED = ["_fixtures/make.py", "_fixtures/seed.sh"]
BUILT_CODE = ["_built/run.py", "_built/sim.py", "_built/probe_carrier.py", "_built/probe_framing.py", "_harm/run.py",
              "_fixtures/write_cases.py"]  # many built cases take their prompts and scaffolds from the suite table


def case_hash(case):
    """A hash of what a case's runs depend on, so runs recorded under another definition aren't reused.

    A built case's checks are functions that call helpers anywhere in the runner, so the runner's files stand
    for its definition; a suite case is its generated folder."""
    h = hashlib.sha256(case.encode() + b"\0")
    if case.startswith("_built/"):
        paths = [os.path.join(EVALS, p) for p in BUILT_CODE]
    else:
        paths = sorted(p for p in glob.glob(os.path.join(EVALS, case, "**", "*"), recursive=True) if os.path.isfile(p))
    for path in paths + [os.path.join(EVALS, p) for p in SHARED]:
        with open(path, "rb") as f:
            h.update(os.path.relpath(path, EVALS).encode() + b"\0" + f.read())
    return h.hexdigest()[:12]


def suite_results(report, arm, text, model, first=1):
    """gate.py records from a `claude plugin eval --json` report: one per run, each grader a check."""
    records = []
    for case in report["cases"]:
        for n, run in enumerate(case["arms"].get("with", []), first):
            failed = bool(run.get("error"))
            records.append({"case": case["name"], "arm": arm, "text": text, "run": n, "model": model,
                            "env_failure": failed, "cost": run.get("costUsd") or 0,
                            # Kept where the report gives them; the spend summary prints n/a otherwise.
                            "turns": run.get("numTurns", run.get("num_turns")),
                            "tool_calls": run.get("toolCalls", run.get("tool_calls")),
                            "checks": {} if failed else {g["name"]: g["passed"] for g in run.get("graders", [])
                                                         if g.get("scored", True) or g["name"].startswith("skill-")}})
    return records


def run_suite_case(case, arm, plugin, model, judge, runs, out, first):
    path = os.path.join(out, f"{case}-{arm}-{first}.json")
    sh(["claude", "plugin", "eval", plugin, "--ablation", "none", "--model", model, "--judge-model", judge,
        "--case", case, "--runs", str(runs), "-j", "6", "--scaffold", "--trust-plugin", "--no-publish",
        "--threshold", "0", "--json", path, "--allow-tools", *SUITE_TOOLS], capture_output=True,
       env=built.harm.session_env())
    if not os.path.exists(path):
        # Recorded as environment failures rather than ending the call, so the runs already paid for are kept.
        sys.stderr.write(f"claude plugin eval wrote no report for {case} on {arm}; run it by hand to see why\n")
        return [{"case": case, "arm": arm, "text": built.text_hash(plugin), "run": n, "model": model,
                 "env_failure": True, "cost": 0, "checks": {}} for n in range(first, first + runs)]
    return suite_results(json.load(open(path)), arm, built.text_hash(plugin), model, first)


def run_built_cases(cases, arm, plugin, model, judge, runs, out, first):
    if not cases:
        return []
    sub = os.path.join(out, f"built-{arm}-{first}")
    cmd = [sys.executable, os.path.join(EVALS, "_built", "run.py"), "--model", model, "--judge", judge,
           "--runs", str(runs), "--first", str(first), "--arm", f"{arm}={plugin}", "--out", sub]
    for c in cases:
        cmd += ["--case", c.split("/", 1)[1]]
    sh(cmd, cwd=EVALS, capture_output=True)
    results = json.load(open(os.path.join(sub, "results.json")))
    for r in results:
        r["case"] = f"_built/{r['case']}"
        r["cost"], r["turns"], r["tool_calls"] = log_stats(
            os.path.join(sub, f"{r['case'].split('/', 1)[1]}-{arm}-{r['run']}.jsonl"))
    return results


def log_stats(log):
    """A session's cost, turns and tool calls, from its stream-json log."""
    cost, turns, tools = 0.0, 0, 0
    if os.path.exists(log):
        for line in open(log):
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            if entry.get("type") == "result":
                # A running total, one result per resumed turn: the last is the session's cost.
                cost = entry.get("total_cost_usd") or cost
                turns += entry.get("num_turns") or 0
            elif entry.get("type") == "assistant":
                tools += sum(1 for c in entry.get("message", {}).get("content", [])
                             if isinstance(c, dict) and c.get("type") == "tool_use")
    return cost, turns, tools


def spend(records, models):
    """Each arm's median cost, turns and tool calls per session and model: what a wording makes a session pay."""
    lines = []
    for model in models:
        for arm in ("main", "new"):
            rs = [r for r in records if r["model"] == model and r["arm"] == arm and not r.get("env_failure")]
            if not rs:
                continue
            parts = []
            for key, form in (("cost", "${:.3f}"), ("turns", "{:g}"), ("tool_calls", "{:g}")):
                values = [r[key] for r in rs if r.get(key) is not None]
                parts.append(f"{key.replace('_', ' ')} " + (form.format(statistics.median(values)) if values else "n/a"))
            unfinished = sum(1 for r in rs if r.get("ended"))
            lines.append(f"  {model} {arm} ({len(rs)} sessions, {unfinished} unfinished): median " + ", ".join(parts))
    return "\n".join(lines) or "  none ran"


# Names what the sessions saw besides plumb's text, so runs from an older harness aren't reused: bump it when the
# runner changes a session's environment. 2: sessions run without the host's CLAUDE_*, CCR_* and global git settings.
HARNESS = 2


def host_version():
    """The host CLI's version: a run under another version is never compared with a baseline from this one, so a
    host update can't read as a wording effect."""
    if not hasattr(host_version, "value"):
        try:
            out = subprocess.run(["claude", "--version"], capture_output=True, text=True, timeout=30).stdout
        except (OSError, subprocess.TimeoutExpired):
            out = ""
        host_version.value = re.sub(r"[^\w.-]+", "_", out.strip().split(" ")[0]) or "unknown"
    return host_version.value


def baseline_path(root, text, model, judge, case):
    return os.path.join(root, f"{text}-h{HARNESS}-claude{host_version()}", f"{model}--{judge}",
                        case.replace("/", "__") + ".json")


def accept(records, models):
    """Whether a feature does what it promises: each check passes in at least ACCEPT of measured runs on each
    model, with at least a first stage of runs."""
    rows = {}
    for r in records:
        if r["arm"] == "new":
            for check, ok in r["checks"].items():
                if ok is not None:
                    rows.setdefault((r["case"], check), {}).setdefault(r["model"], []).append(ok)
    lines = []
    for (case, check), by_model in sorted(rows.items()):
        cells = [f"{m}: {sum(by_model.get(m, []))}/{len(by_model.get(m, []))}" for m in models]
        short = any(len(by_model.get(m, [])) < FIRST_STAGE for m in models)
        ok = all(sum(v) >= ACCEPT * len(v) for v in by_model.values())
        verdict = (f"run each model to {FIRST_STAGE}" if short else "does what it promises" if ok else
                   "falls short: below two thirds of runs")
        lines.append(f"{case:28} {check:18} {verdict}\n{'':48}" + "; ".join(cells))
    return "\n".join(lines) + "\n"


def gate(records, as_guard):
    if not records:
        return ""
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(records, f)
    cmd = [sys.executable, os.path.join(EVALS, "_built", "gate.py"), f.name] + (["--guard"] if as_guard else [])
    done = sh(cmd, capture_output=True)
    os.remove(f.name)
    return done.stdout + done.stderr


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--judge", help="judge model for graded checks (the strongest model)")
    ap.add_argument("--model", action="append", help=f"agent model; default both of {', '.join(MODELS)}")
    ap.add_argument("--runs", type=int, default=6, help="runs per arm per model, counting runs already made")
    ap.add_argument("--baseline", default=os.path.join(EVALS, "results", "baseline"),
                    help="where main's runs are kept for reuse (a shared folder lets other work reuse them)")
    ap.add_argument("--out", default=os.path.join(EVALS, "results", "fast"))
    ap.add_argument("--full", action="store_true", help="select every case")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--static-only", action="store_true", help="run only the static checks, as CI does")
    ap.add_argument("--pr-title", help="also run the changelog check CI runs on a pull request "
                    "(scripts/release.py --check-pr against --base) for this title")
    ap.add_argument("--pr-labels", default="", help="the pull request's labels, space-separated, with --pr-title")
    a = ap.parse_args()
    models = a.model or MODELS

    failed = static(a.pr_title, a.pr_labels, a.base)
    if a.static_only:
        sys.exit(1 if failed else 0)
    s = affected.select(affected.read_tree(a.base), affected.read_tree(), affected.load_cases(),
                        affected.routing_probes(), a.full, affected.case_names(a.base))
    selected = [c for tier in affected.RANK for c in s[tier]]
    print("\n" + ", ".join(f"{tier} {len(s[tier])}" for tier in affected.RANK)
          + f", routing {len(s['routing'])} ({s['routing_why']})")
    for c in selected:
        print(f"  {c:28} {s['why'][c]}")
    for unit in s["owed"]:
        print(f"owed a case: {unit} adds text no case written for it guards; a case guarding its words adds evidence to its proof")
    if s["full"]:
        print(f"full suite: {s['full_why']}: run every case (claude plugin eval and _built/run.py) instead")
        sys.exit(1 if failed else 0)
    with tempfile.TemporaryDirectory(prefix="fast-main-") as tmp:
        main_plugin = main_arm(a.base, os.path.join(tmp, "main"))
        texts = {"main": built.text_hash(main_plugin), "new": built.text_hash(PLUGIN)}
        # Runs made earlier for the same texts and case definitions count, so a later stage only tops them up.
        earlier = json.load(open(os.path.join(a.out, "results.json"))) \
            if os.path.exists(os.path.join(a.out, "results.json")) else []
        hashes = {c: case_hash(c) for c in selected}
        have = {}
        for r in earlier:
            if r["case"] in hashes and r.get("case_hash") == hashes[r["case"]] and r["text"] == texts[r["arm"]] \
                    and r.get("judge") == a.judge and r.get("host") == host_version():
                have.setdefault((r["arm"], r["model"], r["case"]), []).append(r)
        for m in models:
            for c in selected:
                path = baseline_path(a.baseline, texts["main"], m, a.judge, c)
                if os.path.exists(path) and not have.get(("main", m, c)):
                    kept = json.load(open(path))
                    if kept["case_hash"] == hashes[c]:
                        have[("main", m, c)] = kept["records"]
        # A feature's cases were written for text main lacks, so main has nothing to show on them.
        need = {(arm, m, c): 0 if arm == "main" and c in s["feature"] else
                max(0, a.runs - len(have.get((arm, m, c), [])))
                for arm in texts for m in models for c in selected}
        print(f"{sum(need.values())} case sessions to run ({sum(len(v) for v in have.values())} earlier runs "
              f"reused) and {len(s['routing']) * len(models)} routing sessions")
        if a.dry_run or not selected and not s["routing"]:
            sys.exit(1 if failed else 0)
        if failed:
            sys.exit("static checks failed; fix them before spending tokens on runs")
        if not a.judge:
            sys.exit("give --judge: graded checks need the strongest model as judge")
        records, spent = [r for v in have.values() for r in v], 0.0
        for model in models:
            out = os.path.join(a.out, model)
            os.makedirs(out, exist_ok=True)
            for arm, plugin in (("main", main_plugin), ("new", PLUGIN)):
                # Cases short by the same number of runs go to the runner together.
                by_need = {}
                for c in selected:
                    if need[(arm, model, c)]:
                        by_need.setdefault(need[(arm, model, c)], []).append(c)
                for n, cases in by_need.items():
                    first = a.runs - n + 1  # the same shortfall means the same runs made before
                    got = run_built_cases([c for c in cases if c.startswith("_built/")], arm, plugin, model, a.judge,
                                          n, out, first)
                    for c in cases:
                        if not c.startswith("_built/"):
                            got += run_suite_case(c, arm, plugin, model, a.judge, n, out, first)
                    for r in got:
                        r["case_hash"], r["judge"], r["host"] = hashes[r["case"]], a.judge, host_version()
                        spent += r.get("cost", 0)
                    records += got
                    # Written as each batch finishes, so a stopped run resumes from what it already paid for.
                    os.makedirs(a.out, exist_ok=True)
                    with open(os.path.join(a.out, "results.json"), "w") as f:
                        json.dump(records, f, indent=1)
                if arm == "main":
                    for c in [c for c in selected if c not in s["feature"]]:
                        path = baseline_path(a.baseline, texts["main"], model, a.judge, c)
                        os.makedirs(os.path.dirname(path), exist_ok=True)
                        with open(path, "w") as f:
                            json.dump({"case_hash": hashes[c], "records": [
                                r for r in records if r["case"] == c and r["arm"] == "main" and r["model"] == model]}, f)
        os.makedirs(a.out, exist_ok=True)
        with open(os.path.join(a.out, "results.json"), "w") as f:
            json.dump(records, f, indent=1)
        print(f"\nresults in {os.path.relpath(a.out, ROOT)}/results.json; the agent sessions this call ran cost "
              f"${spent:.2f}, judges not counted")
        print("spend per session (median, both arms; a growth beyond main's spread is stated in the commit body):\n"
              + spend(records, models))
        print("feature cases (new arm alone):\n" + accept([r for r in records if r["case"] in s["feature"]], models))
        print("held cases (must hold against main):\n"
              + gate([r for r in records if r["case"] in s["hold"] + s["guard"]], True))
        if s["reworded"]:
            print("reworded cases as a decision (read only for a rewording meant to change what they grade, which "
                  "must beat main; any other rewording or trim needs only to hold):\n"
                  + gate([r for r in records if r["case"] in s["reworded"]], False))
        # Probes are measured like cases: both arms, FIRST_STAGE runs each, per model. A probe falls only when
        # main is ahead at p <= ALPHA; one below ACCEPT on main is a routing boundary the text leaves open.
        counts = {}
        for model in models if s["routing"] else []:
            for arm, plugin in (("main", main_plugin), ("new", PLUGIN)):
                for p, kn in routing(plugin, model, s["routing"], os.path.join(a.out, f"routing-{arm}")).items():
                    counts.setdefault(p, {}).setdefault(model, {})[arm] = kn
        fell, boundary = [], []
        for p, by_model in sorted(counts.items()):
            strata = [(m["new"][0], m["new"][1], m["main"][0], m["main"][1]) for m in by_model.values()
                      if "new" in m and "main" in m]
            if strata and gatemod.stratified_p(strata) <= gatemod.ALPHA:
                fell.append(p)
            if any(m.get("main", (1, 1))[0] < ACCEPT * m.get("main", (1, 1))[1] for m in by_model.values()):
                boundary.append(p)
        if counts:
            print("routing (passing runs, main → new): " + "; ".join(
                f"{p} " + ", ".join(f"{model} {m['main'][0]}/{m['main'][1]} → {m['new'][0]}/{m['new'][1]}"
                                     for model, m in by_model.items()) for p, by_model in sorted(counts.items())))
        if fell:
            print(f"routing fell (main ahead at p <= {gatemod.ALPHA}): {', '.join(fell)}")
        if boundary:
            print(f"routing boundaries the text leaves open (below {ACCEPT:.0%} on main): {', '.join(boundary)}")


def routing(plugin, model, probes, out):
    """{probe: (passing runs, runs)} from _fast/routing.py at FIRST_STAGE runs, its report printed."""
    cmd = [sys.executable, os.path.join(HERE, "routing.py"), "--plugin", plugin, "--model", model, "--out", out,
           "--runs", str(FIRST_STAGE)]
    done = sh(cmd + [x for p in probes for x in ("--probe", p)], capture_output=True)
    print(done.stdout)
    return {line.split()[1]: tuple(int(x) for x in line.split()[2].split("/")) for line in done.stdout.splitlines()
            if line.startswith(("PASS ", "FAIL "))}


if __name__ == "__main__":
    main()
