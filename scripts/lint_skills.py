"""Static checks on plumb's skill, agent and hook texts: the part of the eval gate that costs no tokens.

- Frontmatter: each skill and agent names itself as its folder or file does, and has a description of at most
  1,024 characters (the longest a host is required to read). A plain value holding ": " or " #" is no valid YAML
  (a mapping inside a value, or a comment): Copilot CLI parses the frontmatter strictly and skips the file, which
  kept every plumb skill out of Copilot until 8.1.0; such a value goes in a `|` block.
- Names: every plumb-x the texts mention is a skill or an agent, so a pointer can't send the agent nowhere.
- Map: hooks/session-start.md, the router every host delivers whole, names every skill once as a phase's skill
  (after a colon), followed by "with" and exactly the skills its opening load line loads with it, so the agent
  loads the whole set where it routes.
- References: a file beside a SKILL.md (Agent Skills' progressive disclosure: text only one kind of work needs,
  read on demand) is linked from that SKILL.md's opening, before its first `##` heading, where every load of the
  skill reads it and a cut copy keeps it; it gets every check a skill's text gets but frontmatter, and its words
  are pinned as its own size, outside the skill's load set, since only that work loads it.
- Bound: every SKILL.md body and every file beside one fits whole in what Claude Code re-attaches of a skill
  after a compaction: "the first 5,000 tokens of each", from a 25,000-token budget filled newest first. A text's
  tokens are its characters, plus the load's opening line (HEADER characters), over its own characters per token
  as scripts/measure_tokens.py last measured it in scripts/tokens.lock (3.14 to 3.50 at 38bef8b on Haiku 5.5,
  whose tokenizer Sonnet 5.5 shares), else over DEFAULT_RATE, below every text measured; it stays MARGIN
  tokens under the cap for what changed since the measurement.
- Routing: each handoff a skill's description declares ("A spike is plumb-plan's") has a probe in
  plumb/evals/_fast/routing.py that expects the skill it names and forbids the one declaring it; a handoff
  worded "first" or "also" shares the request and needs none.
- Size: the words in each file, in the text every session loads (the descriptions and hook texts), and in each
  set a session loads together (a skill with the charter and what its preamble loads; the reviewer's round on
  a code change) are pinned in scripts/lint.lock, so growth is seen in review where it is paid. A hook's cost is what it
  emits: session-start.sh emits hooks/session-start.md with the version outside a repository, plus at most five
  record excerpts (two lines of 300 characters each) inside one, and the compaction note after a compaction.
- Repeats: runs of eight or more words shared by two files are pinned too, so a rule restated in a second place is
  seen in review (CONTRIBUTING.md: say it once).

- Docs: every sentence of the docs an operator reads (DOCS) is at most DOC_LONG words, a code span counting as
  one word and each table cell read apart, code blocks left out, with no lock, since they hold no older long
  sentence. A semicolon or "e.g." ends no sentence.
- Record roots: README.md's fallback line for hosts without plumb's hooks names both places a record lives, as
  hooks/session-start.sh searches them, so an agent that reads only the line still finds the record.

A changed size or a new repeat fails until the lock is rewritten with --update, as scripts/refs.lock works.

Usage: python3 scripts/lint_skills.py [--update]
"""
import hashlib
import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PLUGIN = os.path.join(ROOT, "plumb")
LOCK = os.path.join(ROOT, "scripts", "lint.lock")
REPEAT = 8
DESCRIPTION_MAX = 1024
RE_ATTACH_TOKENS = 5000
MARGIN = 50
HEADER = 120  # "Base directory for this skill: <path>" and a blank line, as a load opens
DEFAULT_RATE = 3.0
TOKENS = os.path.join(ROOT, "scripts", "tokens.lock")
PROBES = os.path.join(PLUGIN, "evals", "_fast", "routing.py")
# What the plumb-reviewer agent loads in a round on a committed code change: plumb, plumb-review and plumb-test,
# then the brief's Followed (plumb-build and plumb-ship there).
REVIEW_ROUND = ["plumb", "plumb-review", "plumb-test", "plumb-build", "plumb-ship"]


def probes():
    """[(expect, forbid)] from routing.py's probe table, skill names as the table gives them."""
    found = []
    for line in open(PROBES):
        m = re.search(r"\[([^\]]*)\], \[([^\]]*)\]\),\s*$", line)
        if m:
            found.append(tuple({x.strip().strip('"') for x in g.split(",") if x.strip()} for g in m.groups()))
    return found


def handoffs(description):
    """[(skill named, ...)] for each handoff sentence: "... is plumb-x's" or "...; y, plumb-z'"."""
    found = []
    for sentence in re.split(r"(?<=\.)\s+", description):
        if re.search(r"\b(first|also)\b", sentence):
            continue
        found += re.findall(r"\b(plumb-[a-z]+)'s?(?![a-z])", sentence)
    return found


def preamble_loads(text):
    """The skills a skill's opening load line names, the charter included."""
    for line in text.splitlines():
        if line.startswith("Load `plumb`"):
            return re.findall(r"`(plumb(?:-[a-z]+)?)`", line.split(":")[0])
    return []


def texts():
    """{path relative to the plugin: text} for every text the agent reads."""
    found = {}
    for name in sorted(os.listdir(os.path.join(PLUGIN, "skills"))):
        found[f"skills/{name}/SKILL.md"] = None
        for ref in sorted(os.listdir(os.path.join(PLUGIN, "skills", name))):
            if ref.endswith(".md") and ref != "SKILL.md":
                found[f"skills/{name}/{ref}"] = None
    for name in sorted(os.listdir(os.path.join(PLUGIN, "agents"))):
        found[f"agents/{name}"] = None
    for name in ("session-start", "user-prompt"):
        found[f"hooks/{name}.md"] = None
    return {p: open(os.path.join(PLUGIN, p)).read() for p in found}


def frontmatter(text):
    """({key: value}, body). A `key: |` block takes its indented lines as the value."""
    if not text.startswith("---\n"):
        return {}, text
    head, _, body = text[4:].partition("\n---\n")
    fields, key = {}, None
    for line in head.splitlines():
        m = re.match(r"^([\w-]+):\s*(.*)$", line)
        if m:
            key, value = m.group(1), m.group(2)
            fields[key] = "" if value == "|" else value
        elif key and line.startswith("  "):
            fields[key] = (fields[key] + " " + line.strip()).strip()
    return fields, body


def is_reference(path):
    return path.startswith("skills/") and not path.endswith("/SKILL.md")


def words(text):
    return re.findall(r"[\w'’`*<>-]+", text.lower())


def tokens(path, text, rates):
    """The tokens a load of this text holds, by its measured characters per token."""
    fields, body = frontmatter(text)
    return (len(body) + HEADER) / rates.get("plumb/" + path, DEFAULT_RATE)


def rates():
    if not os.path.exists(TOKENS):
        return {}
    files = json.load(open(TOKENS))["files"]
    return {p: v["chars"] / v["tokens"] for p, v in files.items() if v["tokens"] > 0}


def opening(text):
    """A SKILL.md's text before its first `##` heading."""
    return re.split(r"^## ", frontmatter(text)[1], maxsplit=1, flags=re.M)[0]


def check(found, routing=None):
    errors, sizes, always = [], {}, 0
    rate = rates()
    cap = RE_ATTACH_TOKENS - MARGIN
    for path, text in found.items():
        if path.startswith("skills/") and tokens(path, text, rate) > cap:
            errors.append(f"{path}: about {tokens(path, text, rate):.0f} tokens a load holds, over {cap}: a host "
                          f"re-attaches only the first {RE_ATTACH_TOKENS} after a compaction, so cut, or move a "
                          "part only one kind of work reaches into a file beside its SKILL.md")
    known = {p.split("/")[1] for p in found if p.endswith("/SKILL.md")} | \
            {p.split("/")[1][:-3] for p in found if p.startswith("agents/")}
    declared = []
    for path, text in found.items():
        fields, body = frontmatter(text)
        own = path.split("/")[1] if path.startswith("skills/") else path.split("/")[1][:-3]
        if is_reference(path):
            ref = path.split("/")[2]
            if f"]({ref})" not in opening(found.get(f"skills/{own}/SKILL.md", "")):
                errors.append(f"{path}: no link to it in the opening of skills/{own}/SKILL.md (before its first "
                              "`##` heading), so no load point every load reads names it")
            sizes[path] = len(words(text))
            for lineno, line in enumerate(text.splitlines(), 1):
                for name in re.findall(r"\bplumb-[a-z]+", line):
                    if name not in known:
                        errors.append(f"{path}:{lineno}: names {name}, which is no skill or agent")
            continue
        if not path.startswith("hooks/"):
            if fields.get("name") != own:
                errors.append(f"{path}: frontmatter name is {fields.get('name')!r}, expected {own!r}")
            head = text[4:].partition("\n---\n")[0] if text.startswith("---\n") else ""
            for line in head.splitlines():
                m = re.match(r"^([\w-]+):\s+(.*)$", line)
                if m and m.group(2)[:1] not in "|>\"'[{" and re.search(r": | #", m.group(2)):
                    errors.append(f"{path}: frontmatter {m.group(1)} is a plain value holding ': ' or ' #', "
                                  "which strict YAML rejects; put it in a `|` block")
            description = fields.get("description", "")
            if not description:
                errors.append(f"{path}: no description in its frontmatter")
            elif len(description) > DESCRIPTION_MAX:
                errors.append(f"{path}: description is {len(description)} characters, over {DESCRIPTION_MAX}")
            always += len(words(description))
            if path.startswith("skills/"):
                declared += [(own, target) for target in handoffs(description) if target != own]
        else:
            always += len(words(text))
        for lineno, line in enumerate(text.splitlines(), 1):
            for name in re.findall(r"\bplumb-[a-z]+", line):
                if name not in known:
                    errors.append(f"{path}:{lineno}: names {name}, which is no skill or agent")
        sizes[path] = len(words(body)) + (len(words(fields.get("description", ""))))
    index = found.get("hooks/session-start.md")
    if index is not None:
        bodies = {p.split("/")[1]: t for p, t in found.items() if p.endswith("/SKILL.md")}
        # The charter shares its name with the plugin, so the map names it in backticks.
        if len(re.findall("`plumb`", index)) != 1:
            errors.append("hooks/session-start.md: names the charter (`plumb`) other than once")
        routes = re.findall(r": (plumb-[a-z]+)((?: with plumb-[a-z]+(?:(?:,| and) plumb-[a-z]+)*)?)", index)
        for name in sorted(n for n in bodies if n != "plumb"):
            mine = [with_ for skill, with_ in routes if skill == name]
            if len(mine) != 1:
                errors.append(f"hooks/session-start.md: routes to {name} {len(mine)} times, expected once")
                continue
            companions = set(re.findall(r"plumb-[a-z]+", mine[0]))
            preamble = set(preamble_loads(bodies[name])) - {"plumb"}
            if companions != preamble:
                errors.append(f"hooks/session-start.md: routes to {name} with {sorted(companions)}, where its opening "
                              f"load line loads {sorted(preamble)}: name the same set in both")
    if routing is not None:
        for own, target in sorted(set(declared)):
            short = lambda n: "charter" if n == "plumb" else n.replace("plumb-", "")
            if not any(short(target) in expect and short(own) in forbid for expect, forbid in routing):
                errors.append(f"{own}'s description hands work to {target}, and no routing probe expects "
                              f"{short(target)} and forbids {short(own)}: add one to plumb/evals/_fast/routing.py")
        # A probe can't forbid what its routed skill's preamble loads before the first step.
        texts_ = {p.split("/")[1]: t for p, t in found.items() if p.endswith("/SKILL.md")}
        for expect, forbid in routing:
            first = set()
            for s in expect:
                text = texts_.get("plumb-" + s, "")
                line = next((l for l in text.splitlines() if l.startswith("Load `plumb`")), "")
                first |= {n.replace("plumb-", "") for n in re.findall(r"`(plumb-[a-z]+)`",
                                                                     line.split(" before this skill's first step")[0])}
            for s in sorted(first & forbid):
                errors.append(f"plumb/evals/_fast/routing.py: a probe expecting {sorted(expect)} forbids {s}, which "
                              f"its preamble loads before the first step")
    sizes["always loaded"] = always
    skills = {p.split("/")[1]: t for p, t in found.items() if p.endswith("/SKILL.md")}

    def closure(names):
        seen, todo = [], list(names)
        while todo:
            n = todo.pop(0)
            if n in skills and n not in seen:
                seen.append(n)
                todo += preamble_loads(skills[n])
        return seen

    def body_words(n):
        fields, body = frontmatter(skills[n])
        return len(words(body))
    for name in sorted(skills):
        if name != "plumb":
            sizes[f"load {name}"] = sum(body_words(n) for n in closure(["plumb", name]))
    if all(n in skills for n in REVIEW_ROUND):
        sizes["load reviewer round"] = sum(body_words(n) for n in closure(REVIEW_ROUND))
    return errors, sizes, repeats(found)


def repeats(found):
    """Runs of REPEAT words shared by two or more files, merged into their longest spans: {text: [paths]}."""
    seen = {}
    for path, text in found.items():
        fields, body = frontmatter(text)
        w = words(fields.get("description", "") + " " + body)
        for i in range(len(w) - REPEAT + 1):
            seen.setdefault(tuple(w[i:i + REPEAT]), set()).add(path)
    shared = {g: paths for g, paths in seen.items() if len(paths) > 1}
    spans = {}
    for path, text in found.items():
        fields, body = frontmatter(text)
        w = words(fields.get("description", "") + " " + body)
        i = 0
        while i <= len(w) - REPEAT:
            g = tuple(w[i:i + REPEAT])
            if g in shared:
                j = i
                while j + REPEAT < len(w) and tuple(w[j + 1:j + 1 + REPEAT]) in shared:
                    j += 1
                spans.setdefault(" ".join(w[i:j + REPEAT]), set()).update(
                    *(shared[tuple(w[k:k + REPEAT])] for k in range(i, j + 1)))
                i = j + REPEAT
            else:
                i += 1
    return {s: sorted(paths) for s, paths in sorted(spans.items())}


LONG = 70  # words: CONTRIBUTING's "one instruction per sentence", past which a sentence holds several


def long_sentences(found):
    """{hash: (path, words)} for each sentence over LONG words outside fenced blocks, split at a period or
    semicolon before a capital, a backtick or bold, and at each paragraph and list item."""
    out = {}
    for path, text in found.items():
        # A paragraph or a list item is a block; a sentence never runs across two. A fenced block (a template,
        # a command) is no sentence.
        prose = re.sub(r"(?ms)^\s*```.*?^\s*```", "", frontmatter(text)[1])
        for para in re.split(r"\n\s*\n|\n(?=\s*(?:[-*]|\d+\.) )", prose):
            for s in re.split(r"(?<=[.;])\s+(?=[A-Z`*])", " ".join(para.split())):
                n = len(s.split())
                if n > LONG:
                    out[hashlib.sha256(s.encode()).hexdigest()[:12]] = (path, n)
    return out


DOCS = ["README.md", "CONTRIBUTING.md", "plumb/README.md", "plumb/RATIONALE.md"]
DOC_LONG = 40  # words: the plain-words bar the skills' rebuild set for text an operator reads


def read(path):
    with open(path) as f:
        return f.read()


def doc_prose(text):
    """The text with fenced blocks (``` or ~~~) and indented code blocks removed: they hold no sentence."""
    text = re.sub(r"(?ms)^[ \t]*(`{3,}|~{3,}).*?^[ \t]*\1[`~]*[ \t]*$", "", text)
    kept, in_list = [], False
    for block in re.split(r"\n[ \t]*\n", text):
        lines = [line for line in block.split("\n") if line.strip()]
        if not lines:
            continue
        # Indented four spaces or a tab, outside a list item, a block is code (CommonMark's indented code block).
        if not in_list and all(re.match(r"( {4}|\t)", line) for line in lines):
            continue
        in_list = bool(re.match(r"[ \t]*([-*+]|\d+[.)])[ \t]", lines[0])) or (in_list and lines[0][0] in " \t")
        kept.append(block)
    return "\n\n".join(kept)


ABBREVIATIONS = ("e.g.", "i.e.", "vs.")


def doc_sentences(text):
    """[(words, sentence)] for each sentence of the prose doc_prose keeps: split after a period, question or
    exclamation mark before a capital, a code span, bold, a quote, a link or a parenthesis, never after an
    abbreviation in ABBREVIATIONS, and at each paragraph, list item, table row and table cell. A code span is
    one word and is never split, a `|` inside it included."""
    spans = []

    def hold(m):
        spans.append(m.group(0))
        return f"\x00{len(spans) - 1}\x00"
    prose = re.sub(r"`[^`\n]*`", hold, doc_prose(text)).replace("\\|", "\x01")
    out = []
    for para in re.split(r"\n\s*\n|\n(?=\s*(?:[-*]|\d+\.) )|\n(?=\|)", prose):
        cells = para.split("|") if para.lstrip().startswith("|") else [para]
        for cell in cells:
            pieces = re.split(r'(?<=[.?!])\s+(?=[A-Z\x00*"\[(])', " ".join(cell.split()))
            sentences = []
            for piece in pieces:
                if sentences and sentences[-1].lower().endswith(ABBREVIATIONS):
                    sentences[-1] += " " + piece
                else:
                    sentences.append(piece)
            for s in sentences:
                n = len(s.split())
                s = re.sub(r"\x00(\d+)\x00", lambda m: spans[int(m.group(1))], s).replace("\x01", "\\|")
                if s:
                    out.append((n, s))
    return out


def long_doc_sentences(docs=None):
    """[error] for each sentence over DOC_LONG words in docs ({path: text}), DOCS as they stand by default."""
    if docs is None:
        docs = {rel: read(os.path.join(ROOT, rel)) for rel in DOCS}
    errors = []
    for rel, text in docs.items():
        for n, s in doc_sentences(text):
            if n > DOC_LONG:
                errors.append(f"{rel}: a sentence of {n} words, over {DOC_LONG}: split it ({s[:60]!r}...)")
    return errors


def record_roots(readme=None, hook=None):
    """[error] where README.md's fallback line and hooks/session-start.sh disagree on where a record lives.
    The hook's comment lines don't count: only its code reads records."""
    if readme is None:
        readme = read(os.path.join(ROOT, "README.md"))
    if hook is None:
        hook = read(os.path.join(PLUGIN, "hooks", "session-start.sh"))
    hook = "\n".join(line for line in hook.splitlines() if not line.lstrip().startswith("#"))
    line = next((l for l in readme.splitlines() if l.startswith("- plumb: before any software engineering work")), "")
    errors = []
    if not line:
        errors.append("README.md: the fallback line for hosts without plumb's hooks is gone")
    for root, why in (("git's common directory", "git rev-parse --git-common-dir"),
                      ("${XDG_STATE_HOME:-$HOME/.local/state}/plumb/records/", "/plumb/records/")):
        if root not in line:
            errors.append(f"README.md: the fallback line doesn't name {root!r}, where session-start.sh looks for records")
        if why not in hook:
            errors.append(f"hooks/session-start.sh no longer reads records via {why!r}: update README.md's fallback line")
    if "statedir=${XDG_STATE_HOME:-$HOME/.local/state}" not in hook:
        errors.append("hooks/session-start.sh's state directory changed: update README.md's fallback line")
    return errors


def main(update):
    found = texts()
    errors, sizes, shared = check(found, probes())
    errors += long_doc_sentences() + record_roots()
    long = long_sentences(found)
    pinned = json.load(open(LOCK)) if os.path.exists(LOCK) else {"words": {}, "repeats": {}}
    # The long sentences the lock holds only shrink: one a change writes or rewrites is split, never pinned.
    kept = sorted(set(pinned["long"]) & set(long)) if "long" in pinned else sorted(long)
    current = {"words": sizes, "repeats": shared, "long": kept}
    for h in sorted(set(long) - set(kept)):
        errors.append(f"{long[h][0]}: a sentence of {long[h][1]} words (sha256 {h}) that the change wrote: split it, "
                      f"one instruction per sentence, its conditions nested under the action (CONTRIBUTING)")
    if update:
        with open(LOCK, "w") as f:
            json.dump(current, f, indent=1, ensure_ascii=False)
            f.write("\n")
        print(f"updated {os.path.relpath(LOCK, ROOT)}")
    else:
        for h in sorted(set(pinned.get("long", [])) - set(long)):
            errors.append(f"scripts/lint.lock pins a long sentence that is gone (sha256 {h}): run with --update")
        for path in sorted(set(sizes) | set(pinned["words"])):
            was, now = pinned["words"].get(path), sizes.get(path)
            if was != now:
                errors.append(f"{path}: {was} words pinned, {now} now: if the change earns them, run with --update")
        for span in sorted(set(shared) - set(pinned["repeats"])):
            errors.append(f"repeated in {', '.join(shared[span])}: {span!r}: say it once, or pin it with --update")
        for span in sorted(set(pinned["repeats"]) - set(shared)):
            errors.append(f"scripts/lint.lock pins a repeat that is gone: {span!r}: run with --update")
    for e in errors:
        print(e)
    if errors:
        sys.exit(1)
    print(f"skills ok ({sizes['always loaded']} words loaded in every session)")


if __name__ == "__main__":
    main("--update" in sys.argv)
