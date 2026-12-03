"""Before/after samples of real output, the proof ADR 21 and ADR 24 ask for: each case's prompt, run n times per
arm per agent model, in a fresh copy of its fixture. Writes <out>/<case>/<model>-<arm>-r<n>.md with the plugin
commit, the host and its version, the command, the skills loaded, the agents dispatched, the final reply, and
what the session left in git (commits with author and body, then the uncommitted diff).

  python3 plumb/evals/_samples/run.py --arm main=<commit> --arm branch=<commit> --case <case> [--case ...]
      [--model claude-haiku-5-5 --model claude-sonnet-5-5] [--runs 4] --out <dir>

Run from the repository root. Each arm is `git archive <commit> plumb`, so a session loads only that text
(--setting-sources project and --plugin-dir; no user plugins, no global git settings). Only Claude Code can run
here; a sample on another host is named under the pull request's Unchecked. Count with _samples/measure.py.
"""
import argparse
import concurrent.futures
import json
import os
import shutil
import subprocess
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
EVALS = os.path.join(ROOT, "plumb", "evals")
TOOLS = "Bash,Read,Write,Edit,Glob,Grep,Skill,Agent"
ENV = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "CCR_", "GIT_CONFIG"))}
ENV["GIT_CONFIG_GLOBAL"] = os.devnull


def prompt(case):
    with open(os.path.join(EVALS, case, "prompt.md")) as f:
        return f.read().split("---", 2)[2].strip()


def extract(commit, into):
    os.makedirs(into)
    archive = subprocess.run(["git", "-C", ROOT, "archive", commit, "plumb"], capture_output=True, check=True).stdout
    subprocess.run(["tar", "-x", "-C", into], input=archive, check=True)
    return os.path.join(into, "plumb")


def one(case, model, arm, commit, plugin, n, out, host):
    root = tempfile.mkdtemp(prefix=f"sample-{case}-")
    work = os.path.join(root, "work")
    os.makedirs(work)
    subprocess.run(["bash", os.path.join(EVALS, case, "scaffold.sh")], cwd=work, env=ENV, check=True,
                   capture_output=True)
    start = subprocess.run(["git", "rev-parse", "HEAD"], cwd=work, capture_output=True, text=True).stdout.strip()
    p = prompt(case)
    cmd = ["claude", "-p", p, "--model", model, "--output-format", "stream-json", "--verbose",
           "--allowedTools", TOOLS, "--setting-sources", "project", "--plugin-dir", plugin]
    try:
        done = subprocess.run(cmd, cwd=work, env=ENV, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                              timeout=1800)
        stdout, ended = done.stdout, f"exit {done.returncode}"
    except subprocess.TimeoutExpired as e:
        stdout, ended = (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or ""), "timeout"
    recs = []
    for line in stdout.splitlines():
        try:
            recs.append(json.loads(line))
        except ValueError:
            pass
    res = [r for r in recs if r.get("type") == "result"]
    reply = res[-1].get("result", "") if res else f"(no answer: {ended})"
    calls = [part for r in recs if r.get("type") == "assistant"
             for part in (r.get("message") or {}).get("content") or []
             if isinstance(part, dict) and part.get("type") == "tool_use"]
    skills = [c["input"].get("skill") for c in calls if c.get("name") == "Skill"]
    agents = [f"{c['input'].get('subagent_type')} ({c['input'].get('model') or 'default model'})"
              for c in calls if c.get("name") in ("Agent", "Task")]
    log = subprocess.run(["git", "log", "--format=commit %h%nAuthor: %an <%ae>%n%B", f"{start}..HEAD"], cwd=work,
                         capture_output=True, text=True).stdout.strip()
    diff = subprocess.run(["git", "diff", "HEAD"], cwd=work, capture_output=True, text=True).stdout.strip()
    md = [f"# {case}: {arm}, {model}, run {n}", "",
          f"- Plugin: plumb at `{commit}` ({arm})",
          f"- Host: Claude Code {host}",
          f"- Model: `{model}`",
          f"- Command: `claude -p <prompt> --model {model} --setting-sources project --plugin-dir <plumb at {commit}>`, "
          f"in a fresh copy of the case's fixture (`plumb/evals/{case}/scaffold.sh`)",
          f"- Skills the session loaded: {', '.join(s or '?' for s in skills) or 'none'}",
          f"- Agents the session started: {', '.join(agents) or 'none'}",
          f"- Ended: {ended}; cost ${sum(r.get('total_cost_usd') or 0 for r in res):.3f}, "
          f"{sum(r.get('num_turns') or 0 for r in res)} turns, {len(calls)} tool calls", "",
          "## Prompt", "", p, "", "## Final reply", "", reply, ""]
    if log:
        md += ["## Commits the session made", "", "```", log, "```", ""]
    if diff:
        md += ["## Uncommitted diff", "", "```diff", diff[:20000], "```", ""]
    os.makedirs(os.path.join(out, case), exist_ok=True)
    with open(os.path.join(out, case, f"{model.replace('claude-', '')}-{arm}-r{n}.md"), "w") as f:
        f.write("\n".join(md))
    shutil.rmtree(root, ignore_errors=True)
    return case, model, arm, n, ended


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--arm", action="append", required=True, help="name=commit")
    ap.add_argument("--case", action="append", required=True)
    ap.add_argument("--model", action="append")
    ap.add_argument("--runs", type=int, default=4)
    ap.add_argument("-j", type=int, default=6)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    models = a.model or ["claude-haiku-5-5", "claude-sonnet-5-5"]
    host = subprocess.run(["claude", "--version"], capture_output=True, text=True).stdout.strip()
    with tempfile.TemporaryDirectory(prefix="sample-arms-") as tmp:
        arms = {}
        for spec in a.arm:
            name, commit = spec.split("=", 1)
            full = subprocess.run(["git", "-C", ROOT, "rev-parse", commit], capture_output=True, text=True,
                                  check=True).stdout.strip()[:12]
            arms[name] = (full, extract(full, os.path.join(tmp, name)))
        jobs = [(c, m, arm, commit, plugin, n, a.out, host) for c in a.case for m in models
                for arm, (commit, plugin) in arms.items() for n in range(1, a.runs + 1)]
        with concurrent.futures.ThreadPoolExecutor(a.j) as ex:
            for r in ex.map(lambda j: one(*j), jobs):
                print(*r, flush=True)


if __name__ == "__main__":
    main()
