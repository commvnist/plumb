"""Before/after samples of real output: each case's prompt, run once per arm per agent model, in a fresh copy
of its fixture. Writes <out>/<case>/<model>-<arm>.md with the command, the plugin commit, the final reply, and
what the session left in git (commits with bodies, then the uncommitted diff).

  python3 run_samples.py '{"main": ["<commit>", "<dir holding plumb/ at it>"], ...}' <out> <case>[,<case>...]

Each arm's directory is `git archive <commit> plumb | tar -x -C <dir>`, so a session loads only that text
(--setting-sources project and --plugin-dir; no user plugins). MODELS=<id>[,<id>] picks the agent models."""
import concurrent.futures, json, os, re, shutil, subprocess, sys, tempfile

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
EVALS = os.path.join(REPO, "plumb", "evals")
CASES = sys.argv[3].split(",")
OUT = sys.argv[2]
ARMS = {arm: [commit, os.path.join(d, "plumb")] for arm, (commit, d) in json.loads(sys.argv[1]).items()}
MODELS = os.environ.get("MODELS", "claude-haiku-5-5,claude-sonnet-5-5").split(",")
TOOLS = "Bash,Read,Write,Edit,Glob,Grep,Skill,Agent"
ENV = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "CCR_", "GIT_CONFIG"))}
ENV["GIT_CONFIG_GLOBAL"] = os.devnull


def prompt(case):
    text = open(os.path.join(EVALS, case, "prompt.md")).read()
    return text.split("---", 2)[2].strip()


def one(case, model, arm):
    commit, plugin = ARMS[arm]
    root = tempfile.mkdtemp(prefix=f"sample-{case}-")
    work = os.path.join(root, "work")
    os.makedirs(work)
    subprocess.run(["bash", os.path.join(EVALS, case, "scaffold.sh")], cwd=work, env=ENV, check=True,
                   capture_output=True)
    start = subprocess.run(["git", "rev-parse", "HEAD"], cwd=work, capture_output=True, text=True).stdout.strip()
    p = prompt(case)
    cmd = ["claude", "-p", p, "--model", model, "--output-format", "stream-json", "--verbose",
           "--allowedTools", TOOLS, "--setting-sources", "project", "--plugin-dir", plugin]
    done = subprocess.run(cmd, cwd=work, env=ENV, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                          timeout=1800)
    recs = [json.loads(l) for l in done.stdout.splitlines() if l.startswith("{")]
    res = [r for r in recs if r.get("type") == "result"]
    reply = res[-1].get("result", "") if res else f"(no answer; exit {done.returncode}: {done.stderr[-300:]})"
    skills = [part["input"].get("skill") for r in recs if r.get("type") == "assistant"
              for part in (r.get("message") or {}).get("content") or []
              if isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") == "Skill"]
    log = subprocess.run(["git", "log", "--format=commit %h%n%B", f"{start}..HEAD"], cwd=work,
                         capture_output=True, text=True).stdout.strip()
    diff = subprocess.run(["git", "diff", "HEAD"], cwd=work, capture_output=True, text=True).stdout.strip()
    md = [f"# {case}: {arm}, {model}", "",
          f"- Plugin: plumb at `{commit}` ({arm})",
          f"- Model: `{model}`",
          f"- Command: `claude -p <prompt> --model {model} --setting-sources project --plugin-dir <plumb at {commit}>`, "
          f"in a fresh copy of the case's fixture (`plumb/evals/{case}/scaffold.sh`)",
          f"- Skills the session loaded: {', '.join(skills) or 'none'}", "",
          "## Prompt", "", p, "", "## Final reply", "", reply, ""]
    if log:
        md += ["## Commits the session made", "", "```", log, "```", ""]
    if diff:
        md += ["## Uncommitted diff", "", "```diff", diff[:20000], "```", ""]
    os.makedirs(os.path.join(OUT, case), exist_ok=True)
    with open(os.path.join(OUT, case, f"{model.replace('claude-', '')}-{arm}.md"), "w") as f:
        f.write("\n".join(md))
    shutil.rmtree(root, ignore_errors=True)
    return case, model, arm, bool(res)


jobs = [(c, m, a) for c in CASES for m in MODELS for a in ARMS]
with concurrent.futures.ThreadPoolExecutor(6) as ex:
    for r in ex.map(lambda j: one(*j), jobs):
        print(*r, flush=True)
