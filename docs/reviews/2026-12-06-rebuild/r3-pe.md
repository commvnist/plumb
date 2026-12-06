# r3: principal-engineer review of plumb HEAD 2bcae00

I read the charter, every skill and each file beside one, the three agents and their Codex copies, the hook `.md` texts, README and RATIONALE's head, and I skimmed every `.sh` hook. Earlier reviews were read only after these findings were drafted, and each finding they had already raised was checked against the current text. I found six material findings. Five are contradictions between files. Two of those (M2, M6) are fixes from earlier rounds that reached one file and missed another.

## Material

**M1. Scratch copies are outside the working tree, which the charter says needs a yes.**
- Where: plumb/SKILL.md:21 ("files outside the working tree" needs a yes), set against plumb-test/SKILL.md:71, plumb-review/SKILL.md:26-27, plumb-build/review-state.sh:23 (`mktemp -d`) and README.md:82-83 (`/tmp` worktrees).
- Failure: an agent that reads the charter literally asks for a yes before each wrong-version run, so every small fix stalls and the operator learns to approve without reading. An agent that skips the ask is taught that the yes list can be ignored.
- Fix: add to Free (:20) "scratch copies the work makes and removes (a temporary directory, a detached worktree, its record)".
- Authority: RATIONALE.md:76 (Free covers what is "undone by a reset"); OWASP LLM06, which is about effects others rely on.

**M2. Debug requires a yes for a live read that operate leaves free.**
- Where: plumb-debug/SKILL.md:41 ("A read on a live store goes under Waiting on … for a yes") against plumb-operate/SKILL.md:19 ("A read-only query that puts no such load is free"). r2 m7 fixed operate only.
- Failure: the same bounded count query needs a yes under one skill and not under the other, and a diagnosis that loads both skills follows whichever it read last.
- Fix: debug :41 should read "A read on a live store that puts load users meet goes under Waiting on…; a bounded or replica read is free, as plumb-operate says."
- Authority: charter :20; the change r2 m7 already made to operate.

**M3. Plumb's own texts disagree on whether a single fix is committed.**
- Where: README.md:115 ("It commits without asking") and :73-75 (a one-diff fix committed on a new branch), set against plumb-build/SKILL.md:70 (a commit is a request that "reaches another skill") and the plumb-debug example at :80 ("(uncommitted)").
- Failure: the operator can't predict the end state of a bug fix, and agents copy whichever example they last read. This is what is left of r1-operator M5.
- Fix: settle one default in plumb-build. Either "commit the reviewed diff on the work's own branch by plumb-ship steps 2-5", or "leave it uncommitted unless asked". Then align the README, the debug example and the plumb-test template (:77).
- Authority: charter Report, "Artifacts keep the parts their skill sets"; rule 5, one convention.

**M4. The README's sample pull request description breaks plumb-ship's format.**
- Where: README.md:90-100 against plumb-ship/SKILL.md:120-139 ("Why and Verified always appear", each under a `##` heading).
- Failure: the canonical sample shows operators a description plumb won't write, or teaches agents to write one without headings and without Verified.
- Fix: add `## Why` and `## Verified`, the latter holding V1 and V2 with their commit.
- Authority: plumb-ship :139.

**M5. An audit grades a revoked secret Blocking.**
- Where: plumb-audit/SKILL.md:24 and :40. "A secret ever pushed" is Blocking, but the grade is defined as "a failure users or data can meet now".
- Failure: a key in history that was revoked years ago gives the verdict "act now", which a principal engineer would refute.
- Fix: grade it Blocking unless the provider's validity check or the operator shows it revoked or expired, and cite that read. Otherwise it is a Suggestion, with a history rewrite as an option.
- Authority: the audit's own Grades definition; OWASP Secrets Management Cheat Sheet (revocation is the remedy); GitHub secret scanning validity checks.

**M6. The charter still calls a failure "rarer" after clean runs.**
- Where: plumb/SKILL.md:44 ("3n clean runs show only that it is rarer") against plumb-debug/SKILL.md:58 (claim "rarer than before" only with at least 5 old failures and Fisher's exact test). r2 T4 fixed debug only.
- Failure: under the charter, which every phase loads, an agent writes "now rarer" on one old failure. The 95% interval for 1 in 20 runs from 0.1% to 25%, so that claim can be refuted.
- Fix: "3n clean runs bound its rate below 1 in n at 95% confidence, which is no claim that it is rarer than before (plumb-debug step 7)".
- Authority: Hanley & Lippman-Hand 1983; Clopper-Pearson.

## Minor

- **m1. The debug example leaves out lines its own change needs.** Where: plumb-debug/SKILL.md:78-92. The fix changes an outcome callers meet: an import that used to store a wrong date now raises. The example has no Risk and way back line, and its Reviewed line doesn't name the state judged (plumb-build :66). Fix: add both. Authority: charter :90 and :92.
- **m2. The README misstates where the `plumb agents:` line is read.** README.md:142 says "Plumb reads the line wherever your tool loads it". plumb-build :63 and hooks/rules.sh:137-142 read the project's files only as committed on the base branch, so an uncommitted AGENTS.md edit is silently ignored. Fix: say so at :142, as :144 already does.
- **m3. A record can outlive its work.** The README example makes a record for one diff that waits only on a push (README.md:75). Only the work that made a record removes it (record.md:52; session-start.sh:73). If the operator pushes and merges by hand, the record stays, and every later session lists it (session-start.sh:58-69). Fix: session-start drops or flags a record whose tree has landed, or the trigger leaves out a wait that is only a yes for the next step (r1 M10's wording). Authority: rule 1, no state left unused.
- **m4. The Codex scout says it has no shell, but nothing in its file stops it having one.** Where: codex/agents/plumb-scout.toml:9 says "You have no shell", but the TOML has no tool or sandbox restriction (inferred: no `sandbox_mode` key). Fix: generate a read-only sandbox setting, or reword the line for each host.
- **m5. A Light review still installs the whole toolchain.** Where: plumb-review/SKILL.md:28 makes the install unconditional, while Light (:45) needs only the checks over the touched files. For a docs typo, the reviewer installs everything. Fix: at Light, install only what those checks use. Authority: Google eng-practices, which scales review to the change.
- **m6. The hotfix order is ambiguous.** releases.md:34-36 says "Start from the tag", then "Land … on the default branch first". Fix: "Reproduce on the tag; land on the default branch; cherry-pick onto the line's branch, made from that tag."

The bracketed issue key in the pull request title (r2 M1) still stands under ADR 26. I don't raise it again.

## Sound

- plumb-test's proof and wrong-version rules.
- The statistics in debug (bisect margin, lock k) and in plumb-test step 7 (N = 3/target). I checked each.
- The operate side files: alert thresholds match the SRE Workbook, plus backups, runbooks and retiring.
- Staging and deprecation.
- The review grades and finding form.
- The credit and secret holds in the hooks.
