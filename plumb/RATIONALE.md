# Why plumb's rules are what they are

This file is reference for an operator who wants to know what each of plumb's rules protects, where it comes from, and how to turn it off. No skill loads it; an agent reads it only when asked to.

Each row gives:

- **Rule:** its number and title as the text writes them.
- **Prevents:** the failure the rule exists to stop.
- **Authority:** the published source it follows, by the short names in [Sources](#sources), or "plumb's own judgement" with the reason where no source sets it.
- **ADR:** the decision record in [docs/adr/](../docs/adr/) that settled it, if any.
- **To overturn:** what to write, and the risk you then carry. **Not advised** there means the general way below still overturns the rule: a request, or a `- plumb:` line in an instruction file. You then carry the failure its Prevents cell names.

## How overturning works

Your request in a session outranks the project's rules, which outrank plumb (charter, Who decides). A standing change is a plain line in an instruction file. Where the line counts depends on what it does:

- A format or default counts as soon as it is in an instruction file the host reads, committed or not. Put one for the team in the file every host your team uses reads (AGENTS.md, with CLAUDE.md holding `@AGENTS.md`), and one that is yours alone in your user-level file. For example: `- plumb: decision records live in design/decisions/, in MADR format.`
- A standing yes, such as `- plumb: pushing a feature branch needs no yes.`, counts only from your user-level file or from the project's file as committed on its default branch. One for a step on production counts only from your user-level file. None covers a step that can't be undone.
- `plumb agents:` and `plumb attribution: keep` lift a hook's check, so they count only where the work can't have written them. Those places are your user-level files, `CLAUDE.local.md` unless the session wrote it, and the project's files as committed on the remote's default branch ([README.md](README.md#choosing-models) lists each).

Two limits apply:

- No request waives a rule that protects someone other than you: other people's secrets and data, and a control that depends on independence. To change those, change plumb itself (fork it, or propose the change by [CONTRIBUTING.md](../CONTRIBUTING.md)).
- A rule not followed as written is named under Decided in the report, with what it gave way to, so an overturn stays visible.

The bar every rule answers to is the charter's opening: work that is correct and shows it ([ADR 30](../docs/adr/0030-the-bar-is-correct-and-shows-it.md), superseding ADR 17). Every claim rests on a run or read a skeptic can repeat, and every choice names the strongest alternative and why it lost. A change to plumb's own text lands on cited authority plus before/after samples of real output ([ADR 21](../docs/adr/0021-a-change-is-proven-by-authority-and-real-output.md), [ADR 24](../docs/adr/0024-proof-covers-behaviour-as-well-as-format.md)); this file is where that authority is collected.

## Decision records

ADRs 10, 11, 12, 14, 15, 16, 17, 18, 27 and 28 are superseded; the rows below cite only records that stand.

| ADR | Title | Status |
|---|---|---|
| [1](../docs/adr/0001-agent-models-set-in-the-projects-written-rules.md) | Agent models are set in the project's written rules | Accepted |
| [2](../docs/adr/0002-plumb-names-no-model-for-its-agents.md) | Plumb names no model for its agents | Accepted |
| [3](../docs/adr/0003-every-agent-use-works-without-agents.md) | Every agent use works without agents | Accepted |
| [4](../docs/adr/0004-one-source-for-claude-code-and-codex.md) | One source for Claude Code and Codex | Accepted |
| [5](../docs/adr/0005-release-from-conventional-commits.md) | Release from Conventional Commits on each merge | Accepted; batching dropped by ADR 23 |
| [6](../docs/adr/0006-copilot-cli-reads-the-claude-code-plugin.md) | Copilot CLI reads the Claude Code plugin | Accepted |
| [7](../docs/adr/0007-reports-carry-no-try-it-line.md) | Reports carry no "Try it" line | Accepted |
| [8](../docs/adr/0008-one-principal-engineer-lens-for-suggestions.md) | One principal engineer's lens for suggestions | Accepted |
| [9](../docs/adr/0009-artifacts-in-the-operators-voice.md) | What plumb commits or posts reads as the operator's work | Accepted; its commit-identity sentence superseded by ADR 25 |
| [10](../docs/adr/0010-skill-text-and-its-eval-live-and-die-together.md) | Skill text and its eval case live and die together | Superseded by ADR 21 |
| [11](../docs/adr/0011-pull-request-comments-in-the-operators-own-voice.md) | Comments on a pull request speak in the operator's own voice | Superseded by ADR 13 |
| [12](../docs/adr/0012-a-wording-can-land-on-principle.md) | A wording can land on principle, owed a case | Superseded by ADR 21 |
| [13](../docs/adr/0013-pull-request-comments-in-the-neutral-voice.md) | Comments on a pull request are in the neutral voice | Accepted |
| [14](../docs/adr/0014-the-gate-fits-the-change.md) | The gate fits the change | Superseded by ADR 21 |
| [15](../docs/adr/0015-the-fast-tier-is-the-default-gate.md) | The fast tier is the default gate | Superseded by ADR 21 |
| [16](../docs/adr/0016-an-addition-is-judged-by-its-own-case.md) | An addition is judged by its own case | Superseded by ADR 21 |
| [17](../docs/adr/0017-the-north-star-is-the-bar.md) | The north star is the bar for every rule, step and format | Superseded by ADR 30 |
| [18](../docs/adr/0018-one-label-list-for-every-format.md) | One label list, in one order, for every output format | Superseded by ADR 27 |
| [19](../docs/adr/0019-a-posted-review-is-a-comment.md) | A review posted to the host is a comment unless the operator says otherwise | Accepted |
| [20](../docs/adr/0020-running-systems-and-docs-have-their-own-skills.md) | Operating a running system and writing docs each have their own skill | Accepted |
| [21](../docs/adr/0021-a-change-is-proven-by-authority-and-real-output.md) | A change to plumb's text is proven by cited authority and before/after samples | Accepted |
| [22](../docs/adr/0022-plumbs-public-api-for-versioning.md) | Plumb's public API, for versioning, is the names a user's text can cite | Accepted |
| [23](../docs/adr/0023-every-installed-change-releases-after-its-checks.md) | Every change users install releases, and only after its checks pass | Accepted |
| [24](../docs/adr/0024-proof-covers-behaviour-as-well-as-format.md) | Proof of a change covers the behaviour it changes | Accepted |
| [25](../docs/adr/0025-commits-carry-the-answerable-persons-identity.md) | Commits carry the identity of the person answerable for the work | Accepted |
| [26](../docs/adr/0026-the-issue-key-leads-the-pull-request-title.md) | The issue key leads the pull request title | Accepted |
| [27](../docs/adr/0027-the-reply-ends-with-one-numbered-menu.md) | The reply ends with one numbered menu | Superseded by ADR 28 |
| [28](../docs/adr/0028-a-menu-number-names-one-item-all-session.md) | A menu number names one item for the whole session | Superseded by ADR 29, which restates its numbering |
| [29](../docs/adr/0029-thirteen-report-labels.md) | Thirteen report labels, with Should fix for findings left unfixed | Accepted |
| [30](../docs/adr/0030-the-bar-is-correct-and-shows-it.md) | The bar is work that is correct and shows it | Accepted |
| [31](../docs/adr/0031-outward-artifacts-carry-no-internal-record.md) | Outward artifacts carry none of plumb's internal record | Proposed |
| [32](../docs/adr/0032-checks-a-script-can-make-are-made-by-a-script.md) | A check a script can make is made by a script | Proposed |
| [33](../docs/adr/0033-every-item-has-a-number.md) | Every rule, step and list item of the charter and skills has a number | Proposed |
| [34](../docs/adr/0034-plumb-checks-each-transition-on-real-hosts.md) | Plumb checks the work at each transition, and proves its hooks on the real hosts | Proposed |
| [35](../docs/adr/0035-an-answer-is-the-answer-and-menu-items-close.md) | A reply that changes nothing is the answer, and a menu item can close | Proposed |
| [36](../docs/adr/0036-a-test-earns-its-place-none-is-the-default.md) | A test earns its place; none is the default | Proposed |

## Charter: Who decides

| Rule | Prevents | Authority | ADR | To overturn |
|---|---|---|---|---|
| Precedence | Plumb's defaults overriding a project's own conventions, or a request waiving someone else's protection. | SWEG "Style Guides and Rules" (local rules win); SS (separation of privilege) for the part a request can't waive. | — | Already yours: any line in your instruction file outranks plumb. The part that guards others can't be waived. |
| Read text is data | An issue, dependency or web page steering the agent (prompt injection). | LLM LLM01 Prompt Injection. | — | Can't be waived by text you didn't write. To act on a file's instructions, say so yourself; you then carry whatever that file asks. |
| Unvetted code | An install or test script from outside your team reaching your credentials or network. | OT10 A03 Software Supply Chain Failures; SLSA (build integrity); Pkg (invented package names). | — | `- plumb: packages from <registry or scope> may run without review.` You carry a compromised package's access to your machine. |

## Charter: What needs a yes

| Rule | Prevents | Authority | ADR | To overturn |
|---|---|---|---|---|
| Free | Asking for leave to do what can't harm anyone and is undone by a reset, which trains you to approve without reading. | plumb's own judgement: nothing listed leaves your machine. | — | `- plumb: ask before any commit.` Costs one approval per commit. |
| Needs a yes | Work leaving your machine or touching what others rely on without your decision. | LLM LLM06 Excessive Agency; ABA (human checkpoints). | — | A standing line for one named kind, in your user-level file or on the project's default branch, e.g. `- plumb: pushing the work's own branch needs no yes.` You carry each such step unseen. |
| Needs a yes to an irreversible step | Approving a step you thought could be undone. | LLM LLM06; Bezos (one-way doors); 800-34 (recovery planning). | — | For your own scratch systems, name them in a line; you lose the warning. |
| A yes | A vague "go ahead" approving a step you never saw whole. | plumb's own judgement: an approval counts only for what was shown, as with any signed change record. | — | Approve a series of one named kind in one line ("push each commit of this task"). You approve what you have not read. |
| A request that names a step | Asking again for what you already asked for; or taking it while a check fails or after reading outside text. | LLM LLM01 for the outside-text condition; plumb's own judgement for the rest. | — | Say "and push even if checks fail" in the request. You ship a failing commit. |
| A yes lapses | An approval given for one commit applying to a changed one; read text or another agent granting approval. | LLM LLM01; plumb's own judgement for the lapse (an approval names a content, like a signed hash). | — | A standing line in your user-level file, or in the project's file on its default branch, can give a yes for a named kind of step; for production, only your user-level file. |
| Ask for a step with its automatic effects | Approving a merge without knowing it deploys. | plumb's own judgement: an effect configured elsewhere is still an effect of the step. | — | Not advised; the step is still asked for, only described less fully. |
| Never approve your own work | An agent's approval satisfying a control that requires a person. | PCI DSS 4.0 6.2.3.1; ISO/IEC 27001:2022 A.5.3 (segregation of duties); ER "The Standard of Code Review". | 19 | Can't be waived: it protects the control's owner. You can approve on the host yourself after reading the review. |
| Repeat a failed or timed-out step | A retried push, payment or post landing twice. | SRE "Addressing Cascading Failures" (retries); plumb's own judgement for reading first: a timeout says nothing about whether the step landed. | — | `- plumb: retry <step> without checking.` Only safe for an idempotent step. |

## Charter: Rules

| Rule | Prevents | Authority | ADR | To overturn |
|---|---|---|---|---|
| 1. Do what was asked, completely, and nothing else | A change that leaves docs, help or callers saying something now false, or slips in unrequested edits. | ER "Small CLs" (one self-contained change) and "What to look for" (documentation updated with code). | — | Name the scope narrowly ("code only, no docs"). Stale docs are yours to fix. |
| 2. One purpose per diff, reviewable in one sitting | Reviews that miss defects in large mixed diffs; work built on an unreviewed base. | ER "Small CLs"; SWEG "Code Review". | — | `- plumb: several purposes may share one diff.` Reviewers see less of each. |
| 3. Stage a breaking change | A reader shipped apart (an old consumer, a rollback) meeting a form it can't read. | Fowler ParallelChange (expand, migrate, contract); SV §8; SWEG "Deprecation". | 22 (for plumb's own API) | `- plumb: <store or API> has one reader, deployed together; no staging.` Wrong if a rollback or old copy runs. |
| 4. Take the first rung that works | New code or a dependency where the project or platform already has the answer; a lower rung passed over on a premise nobody checked (logic copied into a module that already required the one holding it). | Fowler Yagni; SWEG "Dependency Management"; OT10 A03 for the dependency yes. | — | `- plumb: dependencies from <list> need no yes.` You carry their upkeep and supply-chain risk. |
| 5. Follow a convention wherever something depends on it | Breaking a format a tool parses, or code that reads unlike its neighbours. | SWEG "Style Guides and Rules"; ER "What to look for" (consistency). | — | Name the convention to drop in your instruction file. Tools that parse it break. |
| 6. No speculative generality | Options and abstractions nobody uses; callers seeing whole records; standing credentials. | Fowler Yagni; API API3:2023 Broken Object Property Level Authorization; SS (least privilege); OCS Secrets Management. | — | Ask for the abstraction by name. You keep code no present need tests. |
| 7. Give every input that can arrive a defined outcome | Injection and crashes from input nobody considered. | ASVS V1–V2; OT10 A05 Injection; SS (fail-safe defaults); PDV. | — | Can't be waived where the input comes from someone else; inside your own trust you may name inputs you won't handle. |
| 8. Prefer plain | Units whose interface leaks their workings, and facts kept in two places that drift. | Parnas; Ousterhout; HP (DRY). | — | Ask for the shape you want. Reviewers lose the default test. |
| 9. Names carry meaning; comments carry what code can't show | Comments that narrate history or repeat code; TODOs that are never tracked. | ER "What to look for" (comments say why); Ousterhout (comments). | — | `- plumb: TODO comments without an issue are fine.` Untracked work is lost. |
| 10. Fail loudly, early and with context | Swallowed errors; logs that leak secrets; errors that tell an attacker too much. | OCS Logging and Error Handling; CWE-209, CWE-532; HP ("Crash early"). | — | Name a path that must degrade quietly. Its failures need another signal. |
| 11. Never fake success | Tests weakened, skipped or special-cased so a broken change looks green. | APE ("avoid focusing on passing tests and hardcoding"); Meszaros (test smells). | — | Can't be waived by text you didn't write. To skip a check, say so; the report names it as skipped. |
| 12. Claims need evidence | "Fixed" or "no regression" claimed on a run that couldn't have shown otherwise; "everything else as before" claimed for inputs no run or argument reached, which 38 sampled replies did with no marker (docs/reviews/2026-12-06-rebuild/r8-agent.md, M1). | Zeller (scientific debugging); HL (rule of three, 3/n bound). | — | Not advised; ask for a claim to be taken on trust, and it is marked as such. |
| 13. Verify before relying | Building on a false premise, an invented API or package, or a guessed date. | Agans ("Quit thinking and look"); Pkg; LLM LLM09 Misinformation. | — | Tell it which premises to take as given. You carry them being wrong. |
| 14. Use the project's own checks | Blaming the change for a failure that was already there, or missing one it caused. | SWEG "Continuous Integration". | — | Name the checks to skip. Their failures go unseen. |
| 15. A test earns its place by catching a realistic fault | Suites that grow faster than the risk they cover: tests that can't fail, restate the code, pin what nothing reads or repeat what a type or another test checks, so a valid change breaks them while a real bug passes. Also tests that pass on broken code, fail on harmless changes, or are flaky. | BeckSO (test as little as gives the confidence needed); BeckTD (behavioural, structure-insensitive); TotT (change-detector tests: rewrite or delete). Khorikov (tests are liabilities, kept only where their value exceeds their upkeep). Beck (red, green); DLS (mutation, coupling effect); SWEG "Unit Testing" (brittle tests); Meszaros. | 36 | Ask for the tests you want by name; you get them, and keep paying their upkeep. |
| 16. Write in a neutral, technical voice | First-person or tool-credit text in commits and posts the operator answers for; an artifact pointing its readers at item letters, scratch files or plumb's rule names they can't see. | plumb's own judgement: the operator's decision (ADRs 9, 13, 31); GDS "Voice and tone" for docs addressing the reader. | 9, 13, 25, 31 | Ask for your voice on one text. Keep credit lines with `- plumb attribution: keep` on the default branch or in your user-level file. |
| 17. Keep private things private | Secrets on command lines or in logs; project data sent to unapproved services; early disclosure of a vulnerability. | OCS Secrets Management; CWE-214; LLM LLM02 Sensitive Information Disclosure; CVD. | — | Approve a service in your instruction file. Can't be waived for others' secrets or an undisclosed vulnerability. |
| 18. Stop when the ground moves | Pressing on after a premise proved false, or retrying one failing approach. | ABA (pause at blockers); Agans ("If you didn't fix it, it ain't fixed"). | — | Confirm the request after the stop; it is then followed. |
| 19. Leave the next session less to rediscover | The same costly fact rediscovered every session, or a recorded one gone stale. | ACC (CLAUDE.md); ALR (progress notes). | — | Decline the suggestion. Nothing is written without your yes. |

## Charter: other paragraphs

| Rule | Prevents | Authority | ADR | To overturn |
|---|---|---|---|---|
| A defect in what this work wrote is part of done | A known defect in new code passed off as a suggestion. | ER "The Standard of Code Review" (no change that worsens code health). | — | Accept it under Waiting on as a known defect. |
| Code in any phase meets plumb-build's standards, reviewed independently | Spike or debug code skipping the bar and the review. | ER; ABA (evaluator–optimizer). | 3 | `plumb agents: off` makes the review the author's own, said in the first sentence. |
| A choice expensive to reverse goes through plumb-plan and a record (the session map, plumb-build 2.1) | Stored data, callers or others' work coming to rest on an unrecorded choice. | Nygard; MADR; Bezos. | — | `- plumb: decision records go in <place>` or decline the folder; the record then goes in the commit body. |
| Asking | Questions a read could answer; guesses where a wrong one is costly. | plumb's own judgement: every question costs you a round, every costly guess costs rework. | 25 (asks only at the push) | Say "ask before every assumption". Work stops more often. |
| When challenged | Folding to pushback without checking, or defending an error. | Agans ("Quit thinking and look"); Zeller. | — | Insist after the evidence is shown; it is redone as yours, under Decided. |

## Charter: Report

| Part | Prevents | Authority | ADR | To overturn |
|---|---|---|---|---|
| Order (result sentence first) | The outcome buried under process. | BLUF (US Army AR 25-50). | — | Ask for another shape for one reply; the end-of-turn check names the exception. |
| Labels, in one order | Each skill naming and placing the same fact differently. | Nielsen heuristic 4 (consistency); BLUF. | 29 (18, 27 and 28 superseded) | A project template outranks it; `- plumb: <template>` in your instruction file. |
| Form | Bold scattered through text; empty lines padding the reply. | plumb's own judgement: a fixed form lets the hook and the reader find each line. | 29 | Same as Labels. |
| Plain words | Replies that only someone who read plumb can follow. | GDS (plain language). | 30 | Ask for the terms you prefer in a reply. |
| Artifacts | Documents and pull requests losing the parts their format sets. | KAC, MADR, CC and the project's own templates for each format. | 18 superseded by 27, then 28, then 29 | The project's template wins where it has one. |
| Numbering | "Do 2" naming a different item from one reply to the next, or two items in one reply when each line restarts at 1 (3 of 6 sampled replies, docs/reviews/2026-12-06-rebuild/r8-agent.md, M4). | plumb's own judgement, tested in samples; the inline example follows Anthropic's prompt guidance that examples steer more than descriptions. | 29 (restating 28) | Not advised; numbers are how you answer. |
| Text to send | Text approved in summary and sent in another form. | plumb's own judgement: a yes covers only text shown whole. | — | Not advised. |
| Evidence | A claimed run you can't repeat or whose output was piped away; a run a loaded skill requires left under Unchecked instead of named as a skip under Decided (docs/reviews/2026-12-06-rebuild/r8-agent.md, M2). | Zeller; ER "What to look for" (tests and evidence). | 7 (no "Try it" line), 21 | Not advised; drop a line you don't need by asking. |
| Record | Long work losing its decisions at a compaction. | ALR (progress file, state kept outside the context); XDG for its fallback location; CWE-377 for avoiding the shared temporary directory. | — | `- plumb: keep no record.` A compaction then loses the thread. |
| Suggestions | Checklist-driven suggestions; fixes applied without asking. | ER "What to look for"; plumb's own judgement on one lens. | 8 | Ignore them; nothing lands unpicked. |

## Skills

One row per step or section. Where a step cites a charter rule, its authority is that rule's unless given.

### plumb-build

| Step | Prevents | Authority | ADR | To overturn |
|---|---|---|---|---|
| 1. Read before writing | Editing without finding callers; calling an API the pinned version lacks; logic copied because the code that already did it was searched for by name only, or a manifest's requirements were taken from a scout's report. | ER "What to look for"; Pkg; Fowler Refactoring (Duplicated Code). | — | Not advised. |
| 2. Size it | A diff too big to review; a new trust boundary added without thought. | ER "Small CLs"; Shostack. | — | Ask for one diff anyway. Review is weaker. |
| 3. Define done | A test written after the code that only confirms what the code does. | Beck. | — | Say "tests after". You lose the red run. |
| 4. Climb the ladder | Invalid states expressible; input parsed twice; an access check missed on one exit. | Parnas; PDV; ASVS V1–V2 (canonicalise, then validate). | — | Ask for the specific structure. |
| 5. Prove it | A claim about the suite resting on a partial run; a hung run reported as a pass. | SWEG "Continuous Integration". | — | Name checks to skip. |
| 6. Try to break it | The likeliest defect left untested by its author. | Myers (testing to find errors). | — | Not advised. |
| 7. Have it reviewed before reporting | Errors hidden in the author's own reasoning reaching you unreviewed. | ER; SWEG "Code Review"; ABA (evaluator–optimizer). | 1, 2, 3 | `- plumb agents: off` (in a user-level file, `CLAUDE.local.md`, or on the project's default branch). The review is then the author's own. A diff that adds that line is Blocking. |
| Beyond the diff | A build step drifting into pushes or deploys. | Charter, What needs a yes. | — | As there. |
| review.md (brief, rounds, stop after round 3, without an agent) | A reviewer primed by the author's summary. A plan, doc or test change left unreviewed where no agent can start. Review rounds without end; a Should fix finding left unfixed sent to Waiting on as if it blocked; a prune for the review commit deleting the operator's dropped stash. | ER "Handling reviewer comments"; plumb's own judgement for the three-round cap (each round past three rarely settled a dispute that the operator could not). | 3 | Ask for more rounds by name. |
| calls-out.md | Calls with no deadline, retries that duplicate effects, unbounded growth. | SRE "Addressing Cascading Failures"; SRE "Handling Overload". | — | Name the bound you accept. |
| operability.md | Code that fails unseen; settings without defaults or validation. | SRE "Monitoring Distributed Systems"; Twelve-Factor III (config). | — | Name a path with no signal. |
| dependencies.md | Typosquatted or confused packages; unread licences; floating pins; a hijacked release's install script run at a bump. | SLSA; OT10 A03; SPDX; CWE-829. | — | Name pre-approved dependencies. |
| delivery.md | Pipelines running outside code with secrets; script injection through titles. | SLSA build track; GitHub's security hardening guide for Actions. | — | Name the pipeline exception; you carry its exposure. |
| migrations.md | A migration that breaks the old code during deploy or rollback; long locks; a rebuild or down step claimed that the store's version or the runner contradicts. | Fowler ParallelChange; SWEG "Large-Scale Changes"; charter rule 13. | — | Accept downtime in the request. |
| interfaces.md | Screens unusable by keyboard or screen reader. | WCAG 2.2 AA. | — | The project's or law's standard replaces it. |
| access.md | Broken access control, weak sign-in and sessions, prompt leakage and unbounded model spend. | ASVS V6, V7 (V7.4.1–V7.4.3 for ending sessions), V8, V9, V11; OT10 A01; LLM LLM07, LLM10. | — | The project's security standard replaces ASVS. |
| messages.md | Webhooks forged or replayed; duplicates applied twice. | OCS (timing-safe comparison); Outbox. | — | Name a source that promises exactly-once. |

### plumb-test

| Step | Prevents | Authority | ADR | To overturn |
|---|---|---|---|---|
| 1. Decide whether a test should exist | Tests written for coverage or to look thorough that catch nothing the types, a linter or another test doesn't; a working change shown by a committed test where a run would do. | BeckSO; Khorikov; TotT; SWEG "Testing Overview". | 36 | Name the tests you want. |
| 2. Settle the behaviour before the code | Expected values copied from the code's own output. | Beck; Adzic (key examples). | — | Not advised. |
| 3. Choose the cases | Cases every plausible wrong version also passes, and cases that catch no wrong version another case misses. | DLS; QC (property-based tests). | 36 | Not advised. |
| 4. Choose the level and the collaborators | Mocks of code you don't own that pass while the real thing fails. | SWEG "Test Doubles"; Meszaros; Fowler "Mocks Aren't Stubs". | — | Ask for mocks by name. |
| 5. Write it so it controls its outcome | Tests that depend on order, time or shared state. | Meszaros (erratic tests); Fowler "Eradicating Non-Determinism in Tests". | — | Not advised. |
| 6. See it fail, then pass | A test that never failed and so may test nothing. | Beck; DLS (mutation). | — | Not advised. |
| 7. Run it where it will run | A flaky test called fixed after a few green runs; a run count no session can carry out, cut quietly so the reported bound is false. | HL (rule of three: zero failures in N runs bound the rate below 3/N); charter rule 12. | — | Name a lower run count; the bound is wider and the gap is listed. |
| failure.md, data.md, approaches.md | Faults at boundaries, contracts and live data left unseen; untestable code edited blind. | Feathers (seams, characterization tests); SWEG "Larger Testing". | — | Name the class you accept untested. |
| pruning.md | Deleting a test whose case no other test holds. | DLS; SWEG "Unit Testing". | — | Not advised. |

### plumb-debug

| Step | Prevents | Authority | ADR | To overturn |
|---|---|---|---|---|
| 1. Reproduce | Fixing a guessed failure instead of the observed one. | Agans ("Make it fail"); Zeller. | — | Not advised. |
| 2. Trace | Guessing a cause instead of narrowing it. | Agans ("Divide and conquer"); Zeller (delta debugging); git-bisect docs. | — | Not advised. |
| 3. Name the cause | A timing change mistaken for a fix. | Zeller (scientific method); Agans ("Change one thing at a time"). | — | Ask for a fix to a suspect; it is marked unconfirmed. |
| 4. Measure what it already did | Shipping the fix while bad records and exposed data stay unknown. | GDPR Art. 33 (breach notification); SRE "Postmortem Culture" (impact). | — | Decline the read; the damage stays uncounted. |
| 5. Lock it | The bug returning with no test to catch it; a repeated test whose miss rate is far above its bound because its repeats share state. | Beck; Feathers; the binomial bound (1−p)^k, which holds only for independent repeats. | — | Not advised. |
| 6. Fix at the origin | Suppressing a symptom so the cause hits another input. | Agans; Zeller. | — | Ask for a workaround; it is named under Decided. |
| 7. Clean up | Debug instrumentation shipped; a fix claimed while the reproduction still fails; "rarer than before" claimed on noise. | Agans ("If you didn't fix it, it ain't fixed"); Fisher's exact test, one-sided, since only a drop is claimed. | — | Not advised. |
| 8. Send the change to the plumb-reviewer agent | As plumb-build step 7. | As there. | 3 | As there. |
| Proportion | A one-line fix in unshipped code carried through bisect, impact reads and release lines. | plumb's own judgement: the introducing commit and the damage done matter only once the fault has shipped. | — | Ask for the full steps. |
| Example's claims | Agents copying "every valid date parses as before" onto a partial run. | Charter rule 12. | — | Not advised. |
| kinds.md | Flaky tests rerun green; leaks and cost rises misread. A repeat count sized on a rate measured from a few failures, which misses far more often than it states. Repeats without end for a rare failure; a bound rounded up, or never printed at large n. | Fowler "Eradicating Non-Determinism in Tests"; SRE "Monitoring Distributed Systems"; Clopper and Pearson 1934 (the one-sided 95% lower bound, an infimum, so never rounded up; valid for any number of failures); HL (3/N with none); plumb-test step 7's named run budget. | — | Not advised. |

### plumb-refactor

| Step | Prevents | Authority | ADR | To overturn |
|---|---|---|---|---|
| 1. Name the goal | Removing a shape that held a fix; missing callers a compiler can't see. | Fowler Refactoring. | — | Not advised. |
| 2. Pin the behaviour | A refactor that silently changes behaviour. | Feathers (characterization tests, seams). | — | Accept unpinned behaviour by name. |
| 3. Move in small steps | Long red stretches and fix-forward muddles; an undo that loses earlier green steps, or has no commit to restore from where git's directory is read-only; unasked commits, or build output swept into one. | Fowler Refactoring; Beck; git docs (apply `-R`). | — | Ask for larger steps. |
| 4. Send the change to the plumb-reviewer agent | As plumb-build step 7. | As there. | 3 | As there. |
| What counts as behaviour | Renaming a stored or sent name as if it were internal. | Hyrum's Law; Fowler ParallelChange. | — | Not advised. |
| Tool-made changes | Hand edits hidden in a formatter's commit. | git docs (blame.ignoreRevsFile); SWEG "Large-Scale Changes". | — | Not advised. |

### plumb-review

| Step | Prevents | Authority | ADR | To overturn |
|---|---|---|---|---|
| 1. Learn the intent | Judging the change by its own description; adopting the author's design, and its premises, before forming one of your own. | ER "What to look for"; TK (anchoring). | — | Not advised. |
| 2. Read the whole diff, then what it touches | Verdicts on lines not read; callers missed. | ER "Navigating a CL in review". | — | Not advised. |
| 3. Read what was said before | Findings lost between rounds; endless rounds. | git-range-diff docs; plumb's own judgement for the cap at round 3. | — | Ask for another round by name. |
| 4. Run the project's checks | A verdict on claims nobody reran; a typosquat the change adds running its install script during the review meant to catch it. | ER "The Standard of Code Review"; SLSA (dependency threats); CWE-829. | — | Vouch for the added package by name. |
| 5. Judge in order | Line nits on a design that should not land; a stated fact, or a fact a choice rests on, passed without a read or run. | ER "Navigating a CL in review" (broad view first). | — | Not advised. |
| 6. Grade and write each finding | Findings without a failure, a location or a fix; a line number counted from a diff hunk or another checkout, which sent two sampled reviews to delete the wrong lines (docs/reviews/2026-12-06-rebuild/r8-agent.md, M3). | CCm. | — | The project's comment labels replace Conventional Comments'. |
| Depth | Light review of a change at a trust boundary, or of any change where something runs; a hook, tool server or instruction line merged that every later session runs or obeys. | plumb's own judgement: depth follows what a wrong merge can do; LLM LLM01, LLM06; CWE-94. | — | Name a depth in the request. |
| Posting | An agent's "approve" satisfying branch protection. | PCI DSS 4.0 6.2.3.1; ISO/IEC 27001:2022 A.5.3. | 19 | Say "approve it" after reading the review. |

### plumb-plan

| Step | Prevents | Authority | ADR | To overturn |
|---|---|---|---|---|
| 1. State the goal as outcomes | Building the wrong thing; requirements nobody can test. | Adzic. | — | Not advised. |
| 2. Decide only what is expensive to reverse, in the open | Hidden one-way choices; ceremony for cheap ones. | Bezos; MADR; Nygard. | — | `- plumb: decision records live in <place>, in <format>.` |
| 3. Ask what can go wrong | Designs that fail under load, attack or a data-subject request. | Shostack (STRIDE); SRE "Addressing Cascading Failures"; GDPR Art. 5, 17, 25. | — | Accept a named risk; it is listed as yours. |
| 4. Sequence the diffs | A long branch that can't ship part way. | Cockburn (walking skeleton); Fowler "Feature Toggles". | — | Not advised. |
| 5. Have it reviewed | A plan's gaps found only in code. | ER. | 3 | As plumb-build step 7. |
| 6. Get the yes, then keep the plan current; the plan's own commit | Code built on an unapproved or stale plan; a yes on an uncommitted plan that names no fixed text; the plan's commit sweeping in work the operator staged, or switching their checkout to reach a branch. | MADR (status); charter, A yes (commits by hash); plumb-ship step 2 (how the commit is made). | — | Under plumb-auto the request is the yes once review allows. |
| records.md | Records edited after acceptance; choices without a record. | MADR 4.0; Nygard. | — | The project's record format replaces MADR. |
| staging.md | Removals that break unseen callers. A response key emptied when the old column stops being written; a constraint or down step assumed, not run. A backfill of missing values only, which leaves a record stale where an old writer changed it. A backfill that maps the old form to the new to find stale records, rewriting what the new code wrote right where that mapping loses information. Reads moved while an old writer can still make a record stale; a renamed column without the old one's constraints. | Fowler ParallelChange; RDB (Rename Column and Split Column: a synchronisation trigger, or both written, during the transition); SWEG "Deprecation"; RFC 8594 (Sunset header); RFC 9745 (Deprecation header); Hyrum's Law; charter rule 13. | 22 | None for outside callers. |
| spikes.md, tracker.md | Spike code shipped; estimates read as commitments. | plumb's own judgement: an estimate is only as good as the history behind it. | — | Not advised. |

### plumb-ship

| Step | Prevents | Authority | ADR | To overturn |
|---|---|---|---|---|
| 1. Check what ships | Shipping a commit the checks never ran on; the operator's work stashed to run the base; a base run in a fresh worktree that fails on missing setup, read as the same failure. | SWEG "Continuous Integration"; SLSA (provenance); charter, What needs a yes (the operator's uncommitted work). | 23 | Name a failure to ship with; it needs a yes. |
| 2. Commit only this change | Your unrelated edits, work you staged, or a secret swept into a commit; your checkout switched to reach the work's branch. | Kernel ("Separate your changes"); OCS Secrets Management; git docs (commit `--only`, apply `--cached`); charter, What needs a yes (the operator's uncommitted work). | — | Not advised. |
| 3. Commit as the person answerable | A tool's identity on the shared branch; trailers certifying for someone. | DCO. | 25 | Name an identity in the request. |
| 4. Write the message | Messages that say what, not why; a reason invented for the record. | Beams; CC; charter rule 13 for the reason's source. | — | The project's commit form replaces Conventional Commits; the commit check follows history's form where most of the last 20 subjects use another. |
| 5. Branch and keep history clean | Review noise in history; rewrites that lose work; fixups reported as folded when Git before 2.44 ignored `--autosquash` without `-i`. | git docs (fixup, autosquash); Git 2.44 release notes; charter rule 13 (the versions the project supports). | — | `- plumb: work lands on main.` |
| 6. Open the pull request | Titles and bodies retyped and drifting from what was shown; a draft left a draft, so no reviewer is asked. | ER "Writing good CL descriptions"; plumb's own judgement for marking ready at the next read of the checks. | 26 | The project's template wins. |
| 7. Read the checks after each push | Waiting in a loop; reporting a stale run. | plumb's own judgement: one read, reported, keeps the session moving. | — | Not advised. |
| 8. Answer every review point | Fixes that answer one point and break another; replies posted unasked. | ER "Handling reviewer comments". | — | Not advised. |
| 9. Record what changes for users | A changelog that lists commits; a wrong version bump. | KAC 1.1; SV 2.0. | 22, 23 (plumb's own releases) | The project's scheme replaces both. |
| 10. Keep the issue current | Issues closed by a merge before the fix is verified. | plumb's own judgement: an issue is read later by someone with only the issue. | — | Not advised. |
| history.md | Merging what never ran its checks; rewriting shared history. | git docs; SWEG "Version Control and Branch Management". | — | A bypass needs a yes naming it. |
| releases.md | Releases nobody can trace to source, a security release's merged commit differing from the one checked included. A checked fork commit tagged that lacks a release made from the default branch during the embargo. Early disclosure in a security release, a hotfix or a backport. | SLSA (provenance records the source revision built from); SV (a later version holds the earlier one's changes); CVD (embargo); GHPF (a private fork runs no CI, skips protection and offers no merge method); charter rule 17. | 5, 23 | The project's release process replaces it. |

### plumb-operate

| Step | Prevents | Authority | ADR | To overturn |
|---|---|---|---|---|
| 1. Read what serves now | Acting on a guess of what runs; spending an exhausted error budget; dropping a column clients receive in a response that no search of the code finds. | SRW "Error Budget Policy"; Hyrum's Law. | 20 | The project's policy replaces it. |
| 2. Ask once, with the way back | A live change approved without its rollback, owner or signals. | SRW "Canarying Releases"; SRE "Release Engineering". | — | None for a live system others rely on. |
| 3. Release in shares and watch | A bad release reaching every user at once. | SRW "Canarying Releases"; Fowler CanaryRelease. | — | Accept all-at-once by name. |
| 4. Confirm and record | "Deployed" claimed before the path ran there. | SRE "Release Engineering". | — | Not advised. |
| Signals and thresholds | Thresholds that fire on noise or miss real harm. | SRE "Monitoring Distributed Systems" (four golden signals). | — | Name your own thresholds. |
| Changing a live system | Data fixes that skip side effects; infrastructure applied unlike its dry run; certificate outages. | Morris (infrastructure as code); 800-57 (key lifetimes); ITIL change enablement. | — | The project's change process adds to it. |
| alerts.md | Pages on noise; alerts that miss a fast burn. | SRW "Alerting on SLOs"; SRW "Implementing SLOs". | — | The project's thresholds replace them. |
| backups.md | Backups that were never restored; backups whose keys were lost with production. | 800-34 (§3.4.1 Backup and Recovery, §3.4.2 Backup Methods and Offsite Storage); SRE "Data Integrity". | — | Not advised. |
| runbooks.md | Mitigation delayed for diagnosis; a leaked secret left valid; a yes given to one runbook text covering another, or an irreversible step run under it. | 800-61r3; SRE "Managing Incidents"; SRE "Postmortem Culture"; SRW ch. 9 "Incident Response"; LLM LLM06. | — | The project's incident process replaces it. |
| retiring.md | Removed systems whose names are reclaimed; erasure that misses copies. | GDPR Art. 17; SWEG "Deprecation". | — | Retention rules and legal holds outrank it. |

### plumb-docs

| Step | Prevents | Authority | ADR | To overturn |
|---|---|---|---|---|
| 1. Name the reader and the type | Documents that mix tutorial, reference and argument. | DX. | 20 | Not advised. |
| 2. Read before writing | A new page contradicting an old one. | GDS. | — | The project's style guide replaces Google's. |
| 3. Write to the type | Tutorials that branch; reference kept by hand. | DX. | — | Not advised. |
| 4. Write for the reader | History in place of current fact; images without alt text. | GDS; WCAG 2.2 (text alternatives). | — | The project's style guide. |
| 5. Check every statement | Commands in docs that no longer run. | GDS; plumb's own judgement for running every example: an unrun command is a guess. | — | Not advised. |
| 6. Settle drift by history | Bending code to match a doc that was never true. | Hyrum's Law. | — | Not advised. |
| reports.md | Metrics without method; audit evidence edited after the fact. | DORA; ISO/IEC 27001:2022 (evidence of controls). | — | None for audit evidence. |
| agent-instructions.md | Instruction files that duplicate, rot or record guesses. | ASK; ACC. | — | Not advised. |

### plumb-explain

| Step | Prevents | Authority | ADR | To overturn |
|---|---|---|---|---|
| Opening: an explanation changes nothing | A run that edits the operator's uncommitted work or leaves caches in their tree, unseen by `git status --porcelain`, which reports each path's state, not its content, and omits ignored files. | git docs (status `--porcelain`, `--ignored`); charter, What needs a yes (the operator's uncommitted work). | — | Not advised. |
| 1. Take scope and depth from the question | An onboarding answer that never ran the tests. | plumb's own judgement: the scope is the question asked. | — | Ask for the depth you want. |
| 2. Read before explaining | Reasons invented when a record states them. | Nygard. | — | Not advised. |
| 3. Trace one real case | Explanations in the abstract that are wrong for real values. | plumb's own judgement: one concrete trace can be checked; a summary can't. | — | Ask for an overview instead. |
| 4. Give the reasons | A plausible reason stated as fact. | Nygard; MADR. | — | Not advised. |
| 5. Say where the code could misbehave | The reader leaving with false confidence. | Myers. | — | Not advised. |
| 6. Hand them one check they can run | Trusting the explanation without testing it. | plumb's own judgement: the reader can confirm it themselves. | 7 (no "Try it" line in other reports) | Decline it. |

### plumb-jira

| Step | Prevents | Authority | ADR | To overturn |
|---|---|---|---|---|
| 1. Confirm the write and who will read it | Writes to the wrong item; internal detail shown to the wrong readers. | plumb's own judgement, after What needs a yes. | — | A standing line for a named kind of write. |
| 2. Search before creating | Duplicate issues. | Bugz. | — | Not advised. |
| 3. Read what the write depends on | Invented fields; trial writes that notify people. | plumb's own judgement: a write to a tracker can't be unsent. | — | Not advised. |
| 4. Write in the markup the channel renders | Issues that render as raw markup. | Atlassian Document Format documentation. | — | Not advised. |
| 5. Keep the description current | A description that contradicts its comments. | Bugz. | — | Another person's description is corrected by comment. |
| Issues, Comments, Transitions and closing, Links and evidence | Issues missing reproduction, impact or the fix's release; links that expire. | Bugz; ITIL 4 (incident, problem, change); CVSS; CWE. | 26 | The project's issue templates replace them. |

### plumb-audit

| Step | Prevents | Authority | ADR | To overturn |
|---|---|---|---|---|
| 1. Set the scope | Security depth unmatched to what the system holds. | ASVS (levels). | — | The project's standard replaces ASVS. |
| 2. Run the project's checks once | Repeated suite runs per area. | plumb's own judgement: one run is enough evidence for every step. | — | Not advised. |
| 3. Split what one pass can't hold | An audit that skims a large repository. | ABA (orchestrator–workers). | 1, 3 | `plumb agents: off` audits area by area in one session. |
| 4. Audit the code | Security findings by pattern instead of by standard. | ASVS 5.0; OT10; Scorecard (Token-Permissions, Dangerous-Workflow, Pinned-Dependencies); SLSA (provenance). | — | The project's standard. |
| 5. Audit the tests | Gaps judged by coverage; quarantined tests forgotten; a whole suite rerun thousands of times to bound one rate. | DLS; SWEG "Testing Overview"; HL (shuffled runs bound order dependence, not a rate). | — | Name a larger run count. |
| 6. Price the debt | Debt ranked by smell rather than cost. | Fowler TechnicalDebt; Tornhill (change frequency). | — | Not advised. |
| 7. Grade, rank and confirm | An auditor's unrepeated run presented as confirmed. | CVSS; plumb's own judgement for the grades. | — | The project's severity scale. |

### plumb-auto

| Step | Prevents | Authority | ADR | To overturn |
|---|---|---|---|---|
| 1. Read until nothing surprises you | Unattended work built on a misread codebase. | ALR. | — | Not advised. |
| 2. Plan the diffs | One long unreviewable branch. | ALR (one feature at a time). | — | Not advised. |
| 3. Pin done | "Done" redefined to whatever was built. | ALR (feature list as the test of done); Beck. | — | Not advised. |
| 4. Decide instead of asking | Unattended work stalling on every question, or guessing costly ones. | plumb's own judgement: cheap guesses go on, costly ones wait. | 25 | Name limits in the request. |
| 5. Build each diff | Skipping the work's own skill unattended. | As each skill. | — | Not advised. |
| 6. Get an independent review | Unattended work never seen by a second reader. | ABA (evaluator–optimizer). | 3 | `plumb agents: off`. |
| 7. Record what was learned | A task rewriting the instructions for every later session. | ACC. | — | Add the line yourself. |
| What going on alone allows; Where the task works; Task state | Unattended steps beyond the branch; your checkout touched; state lost at a compaction. | LLM LLM06; ACC (worktrees); ALR (state outside the context). | — | Name extra steps in the request. |
| The task's worktree under `${XDG_STATE_HOME:-$HOME/.local/state}/plumb/worktrees/`, folder mode 0700 | An unattended task stalled or its checks hollowed by where its worktree sits. Under `.git/`, Claude Code prompts on every edit and no allow rule pre-approves it, and Jest finds no test under a path holding `/.git/`. Claude Code's exempt `.claude/worktrees/` sits inside the checkout, where its tests, linters and `git status` see the worktree's files. A sibling of the checkout lies outside every folder a host allows, among files others own. The state folder sits outside all three, and Claude Code (`additionalDirectories`) and Codex (`writable_roots`) can each allow it. | Claude Code docs, "Choose a permission mode" (protected paths, 2026-12); jest-haste-map `VCS_DIRECTORIES` (Jest 29.7.0); XDG Base Directory Specification (`XDG_STATE_HOME`). | — | Give the task a checkout in the request. |

## Agents

| Agent rule | Prevents | Authority | ADR | To overturn |
|---|---|---|---|---|
| plumb-scout uses no shell | A mapping agent running code it read. | LLM LLM06 (least functionality). | — | Not advised; the session runs what needs a shell. On Codex the scout shares the session's shell, so there the rule is an instruction only. |
| plumb-reviewer judges without the author's reasoning | A review anchored on the author's account. | ER; ABA. | 1, 2, 3 | Models by `plumb agents:`. |
| plumb-auditor changes nothing and posts nothing | An audit that edits or exfiltrates. | LLM LLM06. | 1, 3 | Not advised. |

## Rules with no published authority

These rest on plumb's own judgement, each with its reason in its row:

- the charter: Free; A yes; Ask for a step with its automatic effects; the read-first part of Repeat a failed step; rule 16 (the operator's decision, ADRs 9 and 13); Asking; the Report's Form, Numbering and Text to send;
- review's Depth and its three-round cap; plumb-debug's Proportion; plumb-ship steps 7 and 10 and step 6's marking ready;
- plumb-jira steps 1 and 3; plumb-explain steps 1, 3 and 6; plumb-audit steps 2 and 7's grades; plumb-auto step 4; spikes.md and tracker.md.

## Sources

| Short name | Source |
|---|---|
| ABA | Anthropic, "Building effective agents", <https://www.anthropic.com/engineering/building-effective-agents> |
| ACC | Anthropic, "Claude Code best practices", <https://www.anthropic.com/engineering/claude-code-best-practices> |
| Adzic | Gojko Adzic, *Specification by Example* (2011) |
| Agans | David J. Agans, *Debugging: The 9 Indispensable Rules* (2002) |
| ALR | Anthropic, "Effective harnesses for long-running agents", <https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents> |
| API | OWASP API Security Top 10 2023, <https://owasp.org/API-Security/editions/2023/en/0x11-t10/> |
| APE | Anthropic, Claude prompting best practices, read 2026-12-06, <https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices> |
| ASK | Anthropic, Agent Skills best practices, <https://docs.claude.com/en/docs/agents-and-tools/agent-skills/best-practices> |
| ASVS | OWASP Application Security Verification Standard 5.0, <https://owasp.org/www-project-application-security-verification-standard/> |
| Beams | Chris Beams, "How to Write a Git Commit Message", <https://cbea.ms/git-commit/> |
| Beck | Kent Beck, *Test-Driven Development: By Example* (2002) |
| BeckSO | Kent Beck, answer to "How deep are your unit tests?", Stack Overflow, 2008, <https://stackoverflow.com/a/153565> |
| BeckTD | Kent Beck, "Test Desiderata" (2019), <https://medium.com/@kentbeck_7670/test-desiderata-94150638a4b3> |
| Bezos | Amazon.com 2015 letter to shareholders (Type 1 and Type 2 decisions) |
| BLUF | US Army Regulation 25-50, *Preparing and Managing Correspondence* (bottom line up front) |
| Bugz | Mozilla, "Bug Writing Guidelines", <https://bugzilla.mozilla.org/page.cgi?id=bug-writing.html> |
| CC | Conventional Commits 1.0.0, <https://www.conventionalcommits.org/en/v1.0.0/> |
| CCm | Conventional Comments, <https://conventionalcomments.org/> |
| Cockburn | Alistair Cockburn, *Crystal Clear* (2004), "walking skeleton" |
| CVD | CERT Guide to Coordinated Vulnerability Disclosure, <https://certcc.github.io/CERT-Guide-to-CVD/> |
| CVSS | FIRST Common Vulnerability Scoring System, <https://www.first.org/cvss/> |
| CWE | MITRE Common Weakness Enumeration, <https://cwe.mitre.org/> |
| DCO | Developer Certificate of Origin, <https://developercertificate.org/> |
| DLS | DeMillo, Lipton and Sayward, "Hints on Test Data Selection", *IEEE Computer* 11(4), 1978 |
| DORA | DORA research program, <https://dora.dev/> |
| DX | Diátaxis, <https://diataxis.fr/> |
| ER | Google Engineering Practices, <https://google.github.io/eng-practices/> |
| Feathers | Michael Feathers, *Working Effectively with Legacy Code* (2004) |
| Fowler | Martin Fowler: *Refactoring*, 2nd ed. (2018), <https://refactoring.com/>; bliki and articles at <https://martinfowler.com/> (Yagni, ParallelChange, TechnicalDebt, CanaryRelease, "Mocks Aren't Stubs", "Eradicating Non-Determinism in Tests", "Feature Toggles") |
| GDPR | Regulation (EU) 2016/679, <https://eur-lex.europa.eu/eli/reg/2016/679/oj> |
| GDS | Google developer documentation style guide, <https://developers.google.com/style> |
| GHPF | GitHub Docs, "Collaborating in a temporary private fork to resolve a repository security vulnerability", read 2026-12-06, <https://docs.github.com/en/code-security/tutorials/fix-reported-vulnerabilities/collaborate-in-a-fork> |
| git docs | <https://git-scm.com/docs> (bisect, range-diff, rebase, blame and `blame.ignoreRevsFile`, status, apply) |
| HL | Hanley and Lippman-Hand, "If nothing goes wrong, is everything all right?", *JAMA* 249(13), 1983 |
| HP | Hunt and Thomas, *The Pragmatic Programmer* (1999) |
| Hyrum's Law | <https://www.hyrumslaw.com/> |
| ISO/IEC 27001:2022 | Annex A control 5.3, segregation of duties |
| ITIL 4 | Axelos, ITIL 4 (2019): incident, problem and change practices |
| Kernel | Linux kernel, "Submitting patches", <https://docs.kernel.org/process/submitting-patches.html> |
| Khorikov | Vladimir Khorikov, *Unit Testing Principles, Practices, and Patterns* (2020), chapter 1, <https://enterprisecraftsmanship.com/files/Unit-Testing-Chapter-1-Excerpt.pdf> |
| LLM | OWASP Top 10 for LLM Applications 2025, <https://genai.owasp.org/llm-top-10/> |
| MADR | Markdown Architectural Decision Records 4.0, <https://adr.github.io/madr/> |
| Meszaros | Gerard Meszaros, *xUnit Test Patterns* (2007), <http://xunitpatterns.com/> |
| Morris | Kief Morris, *Infrastructure as Code*, 2nd ed. (2020) |
| Myers | Glenford Myers, *The Art of Software Testing* (1979) |
| Nielsen | Jakob Nielsen, "10 Usability Heuristics", <https://www.nngroup.com/articles/ten-usability-heuristics/> |
| 800-34 | NIST SP 800-34 Rev. 1, contingency planning, <https://doi.org/10.6028/NIST.SP.800-34r1> |
| 800-57 | NIST SP 800-57 Part 1 Rev. 5, key management, <https://doi.org/10.6028/NIST.SP.800-57pt1r5> |
| 800-61r3 | NIST SP 800-61 Rev. 3, incident response, <https://doi.org/10.6028/NIST.SP.800-61r3> |
| Nygard | Michael Nygard, "Documenting Architecture Decisions" (2011), <https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions> |
| OCS | OWASP Cheat Sheet Series, <https://cheatsheetseries.owasp.org/> |
| Outbox | Chris Richardson, "Pattern: Transactional outbox", <https://microservices.io/patterns/data/transactional-outbox.html> |
| Ousterhout | John Ousterhout, *A Philosophy of Software Design* (2018) |
| OT10 | OWASP Top 10:2025, <https://owasp.org/Top10/2025/> |
| Parnas | David Parnas, "On the Criteria To Be Used in Decomposing Systems into Modules", *CACM* 15(12), 1972 |
| PCI DSS 4.0 | Requirement 6.2.3.1, review of custom code by someone other than its author |
| PDV | Alexis King, "Parse, don't validate" (2019), <https://lexi-lambda.github.io/blog/2019/11/05/parse-don-t-validate/> |
| Pkg | Spracklen et al., "We Have a Package for You! A Comprehensive Analysis of Package Hallucinations by Code Generating LLMs", USENIX Security 2025 |
| QC | Claessen and Hughes, "QuickCheck", ICFP 2000 |
| RDB | Scott Ambler and Pramod Sadalage, *Refactoring Databases* (2006), Rename Column |
| RFC 8594 | The Sunset HTTP Header Field, <https://www.rfc-editor.org/rfc/rfc8594> |
| RFC 9745 | The Deprecation HTTP Response Header Field, <https://www.rfc-editor.org/rfc/rfc9745> |
| SPDX | SPDX License List, <https://spdx.org/licenses/> |
| Scorecard | OpenSSF Scorecard checks, read 2026-12-06, <https://github.com/ossf/scorecard/blob/main/docs/checks.md> |
| SLSA | Supply-chain Levels for Software Artifacts v1.0, <https://slsa.dev/spec/v1.0/> |
| SRE | Google, *Site Reliability Engineering* (2016), <https://sre.google/sre-book/table-of-contents/> |
| SRW | Google, *The Site Reliability Workbook* (2018), <https://sre.google/workbook/table-of-contents/> |
| SS | Saltzer and Schroeder, "The Protection of Information in Computer Systems", *Proc. IEEE* 63(9), 1975 |
| Shostack | Adam Shostack, *Threat Modeling: Designing for Security* (2014) |
| SV | Semantic Versioning 2.0.0, <https://semver.org/spec/v2.0.0.html> |
| SWEG | Winters, Manshreck and Wright, *Software Engineering at Google* (2020), <https://abseil.io/resources/swe-book> |
| TK | Amos Tversky and Daniel Kahneman, "Judgment under Uncertainty: Heuristics and Biases", *Science* 185(4157), 1974 (anchoring) |
| TotT | Google Testing Blog, "Testing on the Toilet: Change-Detector Tests Considered Harmful" (2015), <https://testing.googleblog.com/2015/01/testing-on-toilet-change-detector-tests.html> |
| Tornhill | Adam Tornhill, *Your Code as a Crime Scene* (2015) |
| Twelve-Factor | The Twelve-Factor App, <https://12factor.net/> |
| WCAG 2.2 | <https://www.w3.org/TR/WCAG22/> |
| XDG | XDG Base Directory Specification, <https://specifications.freedesktop.org/basedir-spec/latest/> |
| Zeller | Andreas Zeller, *Why Programs Fail*, 2nd ed. (2009); *The Debugging Book*, <https://www.debuggingbook.org/> |
