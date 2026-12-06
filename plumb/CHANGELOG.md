# Changelog

What changes for people using plumb. Versions follow semantic versioning; to pick up a new one, update as [README.md](../README.md#install) describes for your tool.

## Unreleased

### Removed
- Breaking: the report labels Read first, Goal, Steps, Intent, Tests, Unknowns, Fix first and Delete are gone; each one's content has a new home. Read first → nothing in a reply; in a pull request description, a `## Where to start` heading, written only where a reviewer meets several parts to read. Goal → the plan document's Problem and Requirements and acceptance criteria parts, and the plan reply's Why line. Steps → the plan document's Steps part, one `S<n>.` line per diff. Intent → a review's first Assumed item, `A1. Intent:`. Tests → the audit reply's body, which gives the counts kept, merged, rewritten, deleted, gaps, skipped and flaky. Unknowns → the plan document's Open questions part, and the plan reply's Unchecked line. Fix first → an audit's Blocking and Should fix lines, by the audit's grades. Delete → a finding under Should fix or Suggestions (dead code is graded Suggestion), each with the search that shows it unused.
- Breaking: a plan's outcomes O1, O2, … are gone; the plan document numbers requirements R1, R2, …, and its steps deliver requirement ids.

### Changed
- Breaking: a reply's labels and their order are now Done, Verdict, Why, Decided, Assumed, Risk and way back, Verified, Reviewed, Unchecked, Blocking, Should fix, Waiting on, Suggestions. The menu you answer by number is Blocking, Should fix, Waiting on and Suggestions, numbered in one run as before. Old menu lines: Blocking, Fix first, Delete, Waiting on, Suggestions → new: Blocking, Should fix, Waiting on, Suggestions. The end-of-turn check (`hooks/check-reply.sh`) and the menu reading it shares with `hooks/user-prompt.sh` (`hooks/menu.sh`) judge the new list.
- Breaking: a review grades each finding Blocking, Should fix or Suggestion, the new Should fix line holding what makes the next change costlier without failing now. Its verdicts are approve, approve with fixes, request changes and questions first; old "approve with suggestions" → "approve with fixes". An audit grades its findings the same way, opens with a Verdict line (act now, fix in the normal course, or sound) and has Assumed, Verified, Unchecked, Blocking, Should fix and Suggestions lines.
- Breaking: the charter's rules are renumbered. Old 1 → 1; old 2 (nothing else lands without a yes) → the new What needs a yes section; old 3 → 2 (one purpose per diff) and 3 (stage a breaking change); old 4 → 2; old 5 → 4; old 6 → 5; old 7 → 6; old 8 → 7; old 9 → 8; old 10 → 9; old 11 → 10; old 12 → 11; old 13 → 12; old 14 → 13; old 15 → 14; old 16, 17 and 18 → 15; old 19 → 16; old 20 → 19; old 21 → 17. Rule 18, stop when the ground moves, is new. The hooks' notes cite the new numbers.
- Breaking: the charter's Output section is now Report, its Other artifacts part now Artifacts, with a new Plain words part; the precedence, read-text and unvetted-code paragraphs move to a new Who decides section, and the old rule 2 to What needs a yes.
- Breaking: skill sections were renamed or split, and numbered steps added where a skill had none. plumb-ship: Commits and branches → steps 1 to 5 and Commit messages; Review feedback and integration → step 8 and history.md; Changelogs and releases → Changelog and version and releases.md; Output → Report; steps 1 to 10 are new. plumb-jira: The format → Issues, Comments, Transitions and closing, Links and evidence; Output → Report; steps 1 to 5 are new. plumb-operate: Incidents → runbooks.md's Incidents; Output → Report; steps 1 to 4 and Signals and thresholds are new; alerts.md's Signals and alerts → Signals, Objectives and error budgets, Alerts, Capacity; backups.md's Backups and recovery → Backups, Restores, Failover; runbooks.md's Runbooks and postmortems → Incidents, Runbooks, Postmortems; retiring.md adds Erasing data. plumb-audit: Output → steps 1 to 7, Grades and Reply. plumb-docs: steps 1 to 6 and Report are new. plumb-test: steps 1 to 7, Proof and Output are new. plumb-review: Output → Depth, Grades, Finding form, Posting and Reply; step 6, grade and write each finding, is new. plumb-plan: Output → The plan document and Reply; step 6, get the yes, then keep the plan current, is new. plumb-explain: Output → Reply. plumb-auto: Output → Report, with new sections from What going on alone allows to How it finishes. The record (record.md): Record → Where it lives, What it holds, Log, After a compaction, Removing it.
- The charter and every skill and agent are rewritten in plain form: one instruction per sentence, the reason given only where it changes the step.

### Added
- Files beside a skill, each read only when the work needs it: plumb-build's review.md, calls-out.md and operability.md; plumb-plan's records.md, staging.md, spikes.md and tracker.md; plumb-docs' reports.md and agent-instructions.md; plumb-test's failure.md, data.md and approaches.md; plumb-debug's kinds.md.

### Upgrade steps
1. Search your instruction files and anything that parses plumb's replies or cites its text (CLAUDE.md, AGENTS.md, `.github/copilot-instructions.md`, scripts, skills of your own) for the removed labels and old citations: `grep -rnE "Read first|Goal|Steps|Intent|Tests|Unknowns|Fix first|Delete|approve with suggestions|charter rule [0-9]+|O[0-9]+\b" .`, then rewrite each by the Breaking entries above: a label by its new home, a rule number by the new numbering, a section by its new name.
2. On Codex, trust the changed hooks `hooks/check-reply.sh`, `hooks/check-commit.sh`, `hooks/charter-gate.sh` and `hooks/after-push.sh` again in `/hooks`.

## 6.1.0 - 2026-12-06

[Changes since v6.0.0](https://github.com/commvnist/plumb/compare/v6.0.0...v6.1.0)

### Added
- On Claude Code, each request you send after a reply that ended with a menu carries one line to the agent naming each menu number the session has given, with its item's title, and the first new number, "not 1". A later reply then numbers its menu right the first time more often, so you read it once instead of seeing it sent back by the end-of-turn check and written again: in follow-ups to a report and an audit answered by number, three runs per model and case, with the line placed by hand where Claude Code puts a hook's output and the end-of-turn check run on each reply afterwards, 6 of 12 would have been sent back without the line and 1 of 12 with it (Haiku 5.5 3 of 6 → 1 of 6, Sonnet 5.5 3 of 6 → 0 of 6; docs/reviews/2026-12-06-ux). The line also names each earlier item after a compaction has dropped the reply that gave it, so that "do 3" can still be read; no session that compacted has been run with it yet. It names at most the 20 highest numbers, saying how many lower ones it leaves out. The line reads the menus as the end-of-turn check does, from one shared script (`hooks/menu.sh`), each title whole as the check compares it. Codex's transcript layout and Copilot CLI, which drops this hook's text, get no line.

### Changed
- The end-of-turn check keeps an underscore inside a name when it reads a menu item's title: a later reply relisting `parse_price` as `parseprice` passed and is now sent back once; underscores used as emphasis are still dropped.
- This release changes the hook scripts `hooks/user-prompt.sh` and `hooks/check-reply.sh` and adds `hooks/menu.sh`, so Codex asks to trust them again.

## 6.0.0 - 2026-12-05

[Changes since v5.0.0](https://github.com/commvnist/plumb/compare/v5.0.0...v6.0.0)

### Changed
- Breaking: a later reply's menu keeps each earlier item's number and title, and numbers its new items on from the highest number the session has used, so a number you send names one item for the whole session, whichever reply you read it in. The templates write a menu's first number as n: 1 in a session's first menu, else one past its highest. Old: every reply's menu numbered from 1, so after "do 4 2" the next reply could offer a new item 3 while its own text said "do 3" for the earlier item 3 → new: the earlier item stays 3 and a new item takes the next unused number. The end-of-turn check (`hooks/check-reply.sh`) reads the session's earlier menus from the transcript and sends a later reply back once where a number names another title than it did, repeats, or where its new items skip or restart; where the transcript holds no assistant entry in Claude Code's layout (Codex), it checks only that the menu's numbers run on without a gap or repeat, from wherever they start, so there a first reply whose menu starts past 1, which 5.0.0 sent back, now passes; Copilot CLI gives the check neither the reply nor a transcript, so there no check runs and the numbering rests on the charter's text alone (untested). A reply the check sent back is not counted as an earlier menu; its resend is. An item's title is its text up to the first colon, full stop or dash between spaces. Codex asks to trust the changed hook again.

### Fixed
- A menu line that runs several numbered items together in one line (`- **Suggestions:** 2. Hint: … 3. Ignore: …`), which hid every item after the first from a reader scanning the menu and from the numbering check, is sent back once by the end-of-turn check to nest each item on its own line, as the charter's Form already says.

### Upgrade steps
1. Search anything that parses plumb's replies or cites a menu number (scripts, skills of your own, instruction files) for a reading that expects each reply's menu to start at 1: `grep -rnE "Waiting on|Suggestions|Fix first|Blocking|Delete" .`, then read a later reply's numbers as session-wide: an item keeps its number, and new items continue from the session's highest.
2. On Codex, trust the changed hook `hooks/check-reply.sh` again in `/hooks`.

## 5.0.0 - 2026-12-05

[Changes since v4.0.0](https://github.com/commvnist/plumb/compare/v4.0.0...v5.0.0)

### Changed
- Breaking: every reply ends with the menu of what you can order. A review's Blocking findings and an audit's Fix first findings and Delete items move from the top of the reply to its end, followed by Waiting on (moved from before Why) and Suggestions, and the items of all five lines are numbered in one run from 1, so a reply of "do 1 3" names each item once. Old order: head lines (Verdict, Intent, Blocking; Fix first, Delete, Tests), Waiting on, Why, Decided, Assumed, Risk and way back, Verified, Reviewed, Unchecked, Suggestions → new: head lines (Verdict, Intent; Tests), Why, Decided, Assumed, Risk and way back, Verified, Reviewed, Unchecked, Blocking, Fix first, Delete, Waiting on, Suggestions. Old numbering, each line from 1 → new: a review's Blocking 1, 2, Waiting on 3, Suggestions 4; an audit's Fix first 1, 2, Delete 3, Suggestions 4; a report's Waiting on 1, 2, Suggestions 3. A pull request description's headings are unchanged. The end-of-turn check (`hooks/check-reply.sh`) sends a reply back once where it puts these lines above the ones they now follow, or numbers the menu other than in one run from 1; Codex asks to trust the changed hook again.
- Breaking: a choice or assumption carries its line's letter, so a bare number always means a menu item. Old "Decided 2", "Assumed 1" → new D2, A1; a plan's Decided `<n>.` → `D<n>.`. Letters already in use are unchanged (O1, S1, T1, V1).

### Upgrade steps
1. Search your instruction files and anything that parses plumb's replies (CLAUDE.md, AGENTS.md, `.github/copilot-instructions.md`, scripts, skills of your own) for what this release changes: `grep -rnE "Blocking|Fix first|Delete|Waiting on|Suggestions|Decided [0-9]|Assumed [0-9]" .`, then rewrite each by the Breaking entries above: anything that finds Blocking, Fix first, Delete or Waiting on by its place finds it after Unchecked; a citation of Decided n or Assumed n becomes Dn or An; anything that reads a menu line's numbers from 1 reads them on from the last number above it.
2. On Codex, trust the changed hook `hooks/check-reply.sh` again in `/hooks`.

## 4.0.0 - 2026-12-04

[Changes since v3.0.0](https://github.com/commvnist/plumb/compare/v3.0.0...v4.0.0)

### Changed
- Breaking: plumb-ship leads a pull request title with the issue's key in brackets again, where you name a Jira-style issue (`PROJ-123`). Old title `fix(scope): subject` → new title `[PROJ-123] fix(scope): subject`, the whole squash subject, key and the host's ` (#N)` included, within 72 characters. A squash plumb-ship makes takes the title as its subject. The key stays out of the title where something the project runs reads the title or that squash subject at a preset header pattern (a pull request title check, a commitlint, semantic-release or release-please run over the main branch), since a preset commitlint fails a key-led subject and a preset semantic-release or release-please skips its release with no error; there the reply offers the header pattern that reads past the key. A commitlint run only on commits as they are written never sees the title, so the key still leads there. The branch name (`<type>/PROJ-123-<slug>`), each commit's `Refs: PROJ-123` footer and the description's linked `Refs:` line stay. The commit hook takes a key-led subject as Conventional Commits. This release changes the hook script `hooks/check-commit.sh`, so Codex asks to trust the hook again.

### Upgrade steps
1. Where your project lints or releases from commit subjects with commitlint or semantic-release, add the pattern that reads past the key to its parser options, so key-led titles pass and release: `headerPattern: /^(?:\[[A-Z][A-Z0-9_]*-\d+\] )?(\w*)(?:\((.*)\))?!?: (.*)$/` and `breakingHeaderPattern: /^(?:\[[A-Z][A-Z0-9_]*-\d+\] )?(\w*)(?:\((.*)\))?!: (.*)$/` (commitlint: under `parserPreset.parserOpts`; semantic-release's commit analyzer and release notes generator: under `parserOpts`). Until you do, plumb keeps the key out of the title there.
2. Automation that read the key from the branch name or the `Refs:` footer keeps working; automation that expects a title starting with a type (a pull request title check) needs the same pattern. release-please takes no pattern: keep keys out of titles there, or give each pull request a `BEGIN_COMMIT_OVERRIDE` section. On GitHub, a squash merge made in the web interface takes a one-commit pull request's commit subject, not its title, unless the repository's `squash_merge_commit_title` is `PR_TITLE`.
3. On Codex, trust the changed hook `hooks/check-commit.sh` again in `/hooks`.

## 3.0.0 - 2026-12-04

[Changes since v2.1.0](https://github.com/commvnist/plumb/compare/v2.1.0...v3.0.0)

### Changed
- Breaking: a plan of more than one diff is no longer kept in its first step's pull request, whose squash commit would carry later steps into history as intentions. Old: the first step's pull request description carries the plan's Goal and Steps as its first headings, each landed step marked by its merge commit's hash. New: the plan is kept where it was put (the tracker's items, or its document where one was asked for), else stays in the reply, with a tracking issue offered at the first pull request's yes; a step's pull request states the Goal it serves and what it leaves undone, and, under Read first, which step it is of how many and what to merge first, linking the plan where it is kept. A change that lands in one pull request carries no step lines.
- Breaking: a reply's file:line to read first moves out of Done into its own **Read first** line, right after Done, the same label a pull request description already uses. Old Done "<subject>; the file:line to read first; <steps beyond the tree>" → new Done "<subject>; <steps beyond the tree>" and `- **Read first:** <file:line and what to judge there first>`; a reply that changes nothing leaves out Read first as it leaves out Done.
- Breaking: a review's Questions line is now Waiting on, the one line every format uses for what the work needs from you: its questions for the author first, then the yes to post. Old "Questions" → new "Waiting on"; the verdict value "questions first" is unchanged. This release changes the hook script `hooks/check-reply.sh`, whose label list loses Questions, so Codex asks to trust the hook again.
- Breaking: a finding's bracket in plumb-review and plumb-audit is `[impact: …; likelihood: …]` (old `[impact; likelihood; severity]`); `severity:` appears only where the project sets a scale, since the line a finding sits on (Blocking or Suggestions) is its severity. A posted review's Conventional Comments labels are `issue (blocking):`, `suggestion (non-blocking):` (old `suggestion:`) and `question:`, each followed by what goes wrong as its subject, with no location or bracket repeated in the comment.
- Breaking: plumb-plan's design gains a **Failure modes** part between Dependencies and Test strategy: old order Context, Contracts, Stored data, Dependencies, Test strategy → new Context, Contracts, Stored data, Dependencies, Failure modes, Test strategy. Each failure mode names, for a part the design adds, how it fails without an attacker (a dependency slow or down, load past capacity, a restart mid-work, a half-landed write), what users get then, what contains it and the signal that shows it.
- Breaking: plumb-operate's runbook gains a **Needs** part between When and Steps: old When, Steps, Escalate, Last verified → new When, Needs, Steps, Escalate, Last verified. Needs holds the access and tools its steps use, held by whoever is on call; When says what users feel; Escalate gives the condition that calls for it; a runbook counts as verified only once run with the on-call role's access.
- Breaking: host checks still running after a push move from Unchecked to Waiting on, each named by its link as the next step. Old: pending checks under Unchecked → new: under Waiting on.
- Breaking: plumb-explain's reply has no Why line, since its body is the explanation's why: its lines are Waiting on, Decided, Assumed, Verified, Unchecked and Suggestions, those it has. Assumed holds only readings the explanation rests on that the code doesn't show, never a reason. Where nothing records why the code is as it is, the body gives the sentence `No record gives the reason (searched: …).` and then the test or contract that pins the choice, cited, never a reason of its own; each run is quoted whole, and the working tree reads the same before and after.
- Breaking: plumb-ship keeps an issue key out of the pull request title, since a host's squash makes the title the commit subject and Conventional Commits parsers (commitlint, semantic-release) reject a subject led by a key, so the release is missed. Old title `[PROJ-123] fix(scope): subject` → new title `fix(scope): subject`, the key in the branch name (`<type>/PROJ-123-<slug>`), where Jira links the pull request from, and in a `Refs: PROJ-123` footer and the description's line after its result sentence.
- Charter rule 4: diffs your request or an accepted plan names follow one another, each committed apart and reviewed before the next builds on it, with no stop between them beyond what one diff would stop for; only a diff the work proposes itself waits for you to say go on. Rule 17 asks for a test for each stated property whose plausible wrong version the tests miss, not for every wrong version anyone can write; rule 16 drops its list of other guards, which their own parts hold. A new dependency still needs a yes; what makes one the right rung moves into plumb-build's dependencies.md.
- The charter's Form: a labelled line holds only what you would act on or check beyond the opening sentence, never a project default, a rule followed or a step you didn't ask for; a line whose template gives a none reads exactly `none`. Evidence gives each kind of item its own form: a run's status is printed apart from its output, which is saved to a file and read there, never taken through a pipe; a run on another state (a wrong version, an old commit) gives the command or script that makes that state.
- The work's record is kept from a second review round, a second diff or the first wait on you, and holds a state head (`Status: open` or `reported`, the step reached, the next action, the tree it is at, the open review round, what waits) above its log, rewritten at checkpoints; an overturned entry is marked superseded; each run names the tree it ran on. Where the host refuses a write under `.git`, the record goes under the system's temporary directory in `plumb_records/`. After a compaction a run counts only as the record gives it, on the tree reported. This text has not yet been run through a compaction sample. This release changes the hook scripts `hooks/session-start.sh` (it also lists records kept in `plumb_records/`, marks a reported one and offers no resume of it, and its compaction note says which runs still count), `hooks/charter-gate.sh` (a write to `plumb_records/` waits for record.md) and `hooks/check-reply.sh` (it sends back a reply which goes on after its labelled lines), so Codex asks to trust them again.
- plumb-test: a new test's wrong versions are one run of one script that holds each version as data, makes each in a scratch copy of the whole tree, never in the checkout, runs only the tests it must fail under a time bound and prints a line per version, `<file>: <text replaced> → <replacement> → <the failing test and its values>`, each version reported as that line, never by a description alone, rerun whole on each state sent to review (or the project's mutation tool); a test runs once on that state, and alone and shuffled, as often as a flaky test needs, only where its outcome can depend on time, order, concurrency or shared state; waits are bounded; scratch goes in one directory outside the repository. plumb-build step 5 bounds every run below the host's limit for one command and waits on long work by the host's notification, never by sleeps or polls; step 7 makes no call that waits or checks on a review round sent by message. Step 2 answers plumb-plan's question of what can go wrong for a new trust boundary, privilege, personal data or copy under Decided and Risk and way back and builds, a plan waiting for a yes only for a choice expensive to reverse or an outcome the request leaves open. Calls out sets its deadline through the client the project or platform gives, naming a phase that client can't bound under Risk and way back instead of building threads or timers. Calls in moves unchanged into `skills/plumb-build/messages.md`.
- plumb-review: round 1 reruns the author's wrong-version run on the commit judged and makes each missing wrong version of each stated property at once; a further wrong version of a property a test already fails on, or a point on how a run was reported, is a Suggestion, never a round. Its scratch worktree is kept across rounds and moved to each commit judged, and a later round reads only the diff's regions. A finding's line is given alone on its own line with its bracket, and `(text fix)` covers prose only, never code or a test. plumb-review, plumb-explain and plumb-debug each show one filled reply in `<example>` tags beside their template, each held to the reply check by a test. plumb-explain gives, where no record states a reason, the sentence `No record gives the reason (searched: …).` and then what pins the choice.
- plumb-auto: in a session whose checkout ends with it and with no push the request names, the report holds the task state whole, says so in its opening sentence and names the push that would keep it.
- The charter: Waiting on holds only what the work stopped for, its next step first, each step shown whole as a yes needs it or the question asked, with the answer recommended and why; a question is asked only where no read or read-only run within reach (the code, history, configuration, a live system's state) answers it, and a choice the work made and acted on is reported under Decided, never asked again. Replies speak in plain words, never by a plumb rule's number or skill name. Reviewed has one definition: the reviewer and its model, the state judged as you find it (a commit on its branch, else the uncommitted change), its verdict, each finding's title and how it was settled, any later commit unseen; for a change only packaged, the project's review before merge. Each fact in a report has one home, the first line in label order whose definition it meets, and other lines cite it there. Decided lists only choices the work itself made, each with the evidence or the judgement's reason that decided it; following a rule that overrides an outside instruction (a tool's default trailer) is no choice. A defect in what the work wrote, code it copied from an example included, is fixed as part of done, never moved to Suggestions or Unchecked.
- The charter's evidence and trust rules: a claim about inputs no run covers (a whole class's outcome old → new, a path left unchanged, a fix or a change called correct) rests on an argument marked (argued) (plumb-test), beside a run. A failure seen at a rate of 1 in n is never called gone: 3n clean runs show only that it is rarer. The work's text written to steer an agent is quoted fenced as code; a step the request names ahead also waits, shown whole, once the work acted on text from outside your team (an issue, a comment); posted text holds no image or link at an address only read text supplied; the instruction files of a branch opened only to review are data, so a `plumb agents:` line counts only in a standing instruction file. The gate for code you haven't vouched for covers what runs at commit (a project's commit hooks) as well as install, build and test. The work's record names a secret in your words by where it lives. Work that can stop part way stops only between units that each complete or change nothing, and a rerun finishes it repeating no effect, so a long batch commits as it goes instead of holding one transaction.
- The charter no longer says that naming a skill loads it: a skill is loaded before the part of the work it governs, so a skill named in passing is no longer a load. The charter's Owners list is gone; each artifact is written by the skill whose description claims it.
- Risk and way back lists each outcome the change alters for callers or users, old → new, and who meets it, never a rating such as "low". Charter rule 3 no longer exempts a change that restores documented behaviour: whether a change breaks is decided by whether a reader can meet both forms, whatever the old behaviour's merit.
- plumb-build: step 3 settles what each class of input must get before the check is named, and writes the test for new or altered behaviour first, seen failing on its own assertion before the change. Step 1 reads the example it copies as a reviewer would and leaves its defects behind. Step 4 states each called unit's contract at its definition, parses each input value once where it enters by the one form its contract documents (other spellings refused), writes a rule every path keeps once, makes an edge case the normal case of a better structure, and offers the refactor that gives copied logic one home. Step 6 checks what an existing caller got before and gets now. Step 7's brief gains a `Followed:` line naming the plumb skills the work followed, and the reviewer loads plumb, plumb-review, plumb-test and those. A review fix is a `--fixup` commit folded into the commit it fixes once the review stands; an edit or claim after the reviewer's last round goes back as a round before the report, and where the reviewer can't run again, the report says the state offered is unreviewed. The review's own means (its commit, claims file, scratch worktree) are made and removed by the work; one the host won't let it write or remove is named once under Done with the command that removes it, never put to you as a question or in the result sentence.
- plumb-build's standards: Calls out reach only the destination the code names (a cross-origin redirect refused unless listed), give each call one deadline for the whole call, from what its caller allows or the dependency's measured latency (else under Assumed), retry at one layer, and keep a slow dependency to a bounded share of the caller's workers, failing fast and pausing while it is down. Signals cover what a change alters as well as adds, and each unit of work's event carries what tells one occurrence from another, while metric labels stay bounded. A call whose answer never came has an unknown outcome, never a failure: it is retried only where a repeat is safe, every attempt inside the one deadline, and its users are told it is pending until a read settles it. A new **Calls in** part: work a message, webhook or scheduled trigger starts holds when it arrives twice, late or out of order (keyed effect, acknowledged after commit, set aside after bounded failures, published from the same commit). Adding a limit to an outward contract that had none is a contract change. A setting or flag is removed in reverse, read from where its value is set, its value deleted only once no running version reads it. A fixed credential for a service only a developer's machine or a test starts may sit in the repository, marked. Code that runs elsewhere says, until it has run in each place the project declares, that it is shown here and not there, each owed run first under Waiting on. Step 1 finds dependants by the build tool's reverse-dependency query where there is one; step 5 runs the checks the project's CI runs for the paths changed, every language's. A file the change shares with your uncommitted edits joins the review commit by its hunks. The Dependencies part moves, unchanged but for recording each local change to vendored code, into `skills/plumb-build/dependencies.md`; other build sessions no longer load it.
- plumb-test: before the code is written, each class of input and each property the request, issue, docs or contract states is settled and listed with the wrong version that lacks only it; a class the request leaves open is settled before the code: in existing code as the outcome it gets now, its error's type included, in new code under Decided or Assumed, and a stated behaviour or invariant changes only by a choice or a yes, never to match the code. A test covers a property only where that wrong version fails it; each wrong version is reported with the failing test's expected and actual values, by a run that makes it in a scratch copy; a failure count or an error before the assertion counts for nothing. Table-driven cases report each row as its own case. Classes of input include those the domain's own rules make (a time a zone's change skips or repeats, a locale's plural forms, a currency's minor unit), never a limit copied from an example. Where the fault is itself an error (a crash, a refusal), that error raised from the call the test asserts on is the failure; another error (an import, a fixture) shows nothing. A dependency the project doesn't own that can't run here is met by a stand-in speaking its protocol, never a patched client library. A pinned value that changes in a way no reader depends on makes the test the defect, rewritten in its own diff ahead of the change. Property and fuzz tests explore apart from the gating suite, which replays a fixed set and each failing input found. Tests asked for ahead of a change pin what it can reach, through a seam made without editing the code where one exists. Code whose output is data others read is shown old against new on the same input at the size it will meet; a value computed in two places has a test that both agree.
- plumb-review: a design that blocks is reported first and alone; a regression (an outcome a caller already gets, altered unasked however Decided or Risk and way back record it, or as asked with no old → new line naming who meets it), a defect only a hostile input triggers and a defect copied from existing code are Blocking; for input a hostile sender chooses, likelihood is what sending it takes. A defect the change neither alters, copies nor newly reaches goes under Suggestions marked (pre-existing), offered as an issue. A Suggestion says why it can wait, documenting or deferring a defect is no fix, and an approval rests on no untraced result. Each test the change adds is run on the wrong version of each property it claims; a test that passes it, or a new outcome left untested, is Blocking. Each step of an argument marked (argued) is checked against its lines and each class edge run; a change is called correct only for the classes argued and run; a question a later reader also needs is a finding on the record; a finding states its principle in plain words. With no Followed line, the skills a change is judged by are those whose descriptions claim its work, so a bug fix under review meets plumb-debug's standard. Each claim the author sent is answered as repeated, contradicted or untraced. Reviewed is given only where an agent reviewed or the change is the session's own. A later round reads only what the author changed, by `git range-diff` where the branch was rebased, never a diff of two heads; a verdict covers only what was read whole, a change too large for one pass judged area by area; a commit a tool made is read by rerunning its command; a tool's planned changes to live infrastructure are judged as the change they are. The verdict names the document's revision where the work judged is a document.
- plumb-debug: states what the reported class of input should get and what sets it, and its result sentence gives that class's expected, before and after, naming inputs that still fail. It fixes at the origin for every input that reaches it, refusing any of them only with an error the unit already raises, while every other input keeps the outcome it got before, its error's type included (a better outcome for those offered as its own diff; a narrower fix named under Decided). A cost that rose is traced as a regression from the billing data, ranked by change, split into usage and unit price. A failure reported from where the code runs for others is fixed only once the fix runs there, and until then the result sentence says so; damage on a live store is measured by a query put up whole for its yes; a fix that makes a loud failure quiet counts the quiet outcome; Output says how the fault was noticed. Other places with the same fault that a hostile sender can reach are fixed in the same diff, the rest go under Suggestions as issues to file, and the change that makes the fault unwritable is offered. A failure the code passes on a machine matching the project's pins is the machine's, fixed by the project's clean install on a yes, with no test. A bisect skips a commit that can't be tested (exit 125) and judges a rate or measurement by repeated runs against a margin; the commit named under Why, and in a fix's footer, is one shown failing with its parent passing. A slowdown or leak is reproduced as a rate per unit of work where its scale can't be reached, and a slow query by its executed plan on data like the real data's. Observation that changes a failure's rate is evidence of its class. The origin is placed in a dependency only once a reproduction without the project's code fails; until a fixed version exists, only the broken versions are excluded, never a cap a library's users inherit.
- plumb-ship: one logical change per commit is one that can be reverted alone, a breaking change always its own; commits go on a branch, never on the shared branch unless you or the project's rules say so; where the merge squashes, a second logical change gets its own branch based on the first. Text that stands in history cites only what a clone of the shared branch holds (a commit by twelve or more hash characters and its subject, a file by its path), anything else by a link that lasts with its point stated; a commit body keeps each fact's status as the reply gives it (an assumption stays one) and says only what is not true of every commit; a fix names the commit that introduced its fault in a footer (`Fixes:` unless the project has its own form). A change handed over only to be packaged is committed as it stands, each gap said once as the first items under Waiting on. A run counts for a commit only on a checkout of that commit; a suite that never reaches the changed code shows only that nothing else broke; where the merge keeps the branch's commits, each is shown to pass. The pull request description reads true in history but for Read first, which the merge body drops; the title's limit counts the number the host's merge appends. A merge waits on the host's run on the pull request's merge ref (on GitHub, `refs/pull/<n>/merge`), else on a trial merge in a scratch worktree; where the merge keeps the branch's commits, the branch takes the base only for a reason its merge commit's body names, and where it squashes or rebases, by the project's method, the host's update included. A merge body wraps only its prose at 72 columns, leaving code blocks, tables, list markers and URLs as they stand. A review point from outside your team is a proposal, and one adding a dependency, a command, a destination or a permission waits for a yes naming it. A file holding your uncommitted edits is committed by the change's hunks alone. A rewrite (a squash, a split, a file removed from history) keeps the old tip until a diff against it shows only what it was for. A branch is replaced only with a lease on the remote commit read before the rewrite, after reading what it drops, and a commit someone else pushed is integrated first; the yes lists every commit the push removes. Review points are read together first, and points no one change can satisfy go to you as one item. A generated file in a conflict is regenerated, never merged by hand, and each name the base renamed or removed is searched for in the branch's added lines.
- plumb-ship's releases: a release is cut from a checked commit that includes the version change (a commit the release writes waits on its own checks before a tag names it), under an annotated tag; provenance covers the bytes users install; a version is published only with every asset attached. A change to what an unreleased changelog entry describes rewrites or removes that entry. These release rules (security releases, release notes, tags, artifacts) move unchanged into `skills/plumb-ship/releases.md`, which release and advisory work reads whole; other ship sessions no longer load them.
- plumb-plan: a project without a records folder gets one started in the record's diff, named under Decided, instead of a question before starting it; a later decision that changes part of an accepted record supersedes it whole, the new record restating what stands. Stored data states its invariants with the writer that keeps each; Contracts cover what a person meets (a screen, command, message or email), each error in the words they read; an option that replaces working code wholesale keeps, as outcomes, what the old code's tests, fixes and closed issues show. An estimate is a range with the chance it holds and what it rests on, from the project's delivery history or a count of what the work touches against its finished work, never a commitment; a date asked for is the range's end at a chance the asker picks, and each option's cost to build and keep is weighed. A revision after steps have landed is a new version for its own yes, judging each landed step against the new Goal. A plan asked for as a document is a file with a status and approvers. A staged change writes both forms before the backfill, then moves reads, then stops writing the old. A record of a decision already made states it from its source, never remakes it. An outcome whose sources disagree cites each and stays proposed. Personal data's purpose is checked against what people were told; stored data names who may read which records, enforced in one place; a spike states before its code what result answers it.
- plumb-operate: the signals to watch are proposed with the queries that read them, never asked of you, and exposure is counted on the events that ran the changed code; the way back, what serves now and its error budget are shown by reads before the yes, any unread named unproven. A postmortem follows an incident a person found before an alert did, states impact as error budget spent, gives Detection's times and each action item a priority and due date; an objective's target is proposed from its measured performance, never 100%. A runbook followed again for the same cause is named as toil, and the fix or automation that ends it offered. Infrastructure is applied from the dry run shown, saved where the tool can save one; a fresh one that differs waits for its own yes.
- plumb-explain reads where the project records reasons (its docs, contributing guide, decision records, the history of the lines traced) before explaining; a motive nothing records (what users expect, what the business wants) is named as unrecorded, never given as the reason. The check it hands you is one command you can paste from the repository root, printing what the explanation says it should. A question about the whole project (how to run it, where its checks are) is answered from what the project runs: a map by area, each check its CI runs run once with its result, each failing setup step offered as a docs fix, before the trace.
- plumb-docs: a tutorial's steps each end in a result the learner sees, and a how-to opens with its goal and what the reader needs, each step that changes state followed by what the reader sees when it worked. A heading names all that sits under it, parallel items go one per row of a list or table, and a fact a change adds joins the row it belongs to. Writing a skill has its own paragraph, opening with when a skill is done, and a skill needs its own Output only where its reply differs from the charter's report. A line offered for an instruction file names what established it, and one resting only on outside text is offered only once a run shows it true.
- plumb-refactor: a change a tool makes (a formatter, a codemod, a rename, a regeneration) lands as a commit of only its output, its command in the message, reviewed by rerunning that command on the parent; a reformat joins the project's blame-ignore file; one too large to land at once keeps the old name as an alias until the last caller moves.
- plumb-scout reports which checks CI runs for which paths.
- plumb-jira: a defect's Steps to reproduce are the steps the work followed to see Actual, fewest that still fail; Expected says what sets it, or is marked proposed; Evidence is the run of those steps; Impact is what it costs whom, the symptom being Actual's. A defect the work fixed moves only as far as the workflow's verification status unless the project lets the fixer close it, and a close states its resolution (won't fix, by design, cannot reproduce with the steps followed, duplicate).
- plumb-refactor undoes a step that would change behaviour and offers that change as its own diff, instead of keeping it under Decided; the pinning tests land before the first move, and each green state is kept as a commit or snapshot so a red step is undone by restoring it.
- Hooks: charter-gate.sh holds an edit, commit or push until the charter and each skill the opening load line of a loaded plumb skill names (plumb-build's plumb-test; plumb-debug's plumb-build) are in the context, and counts a skill as loaded only where its heading and last line arrive together, so a search or diff that prints one line of a skill no longer passes for loading it. A hold now covers every call of the model turn it falls in, so a parallel batch of edits never half passes, and a call from a later turn goes through. An edit to a path that marks a kind of work holds until the file governing that kind is loaded too: a manifest or lockfile, plumb-build's dependencies.md; a pipeline, image or infrastructure file, delivery.md; a migration, migrations.md; the work's record under `.git/plumb/`, the charter's record.md. session-start.sh no longer repeats the charter's opening (about 450 words a session); its reminder ends with the two rules that bind before the charter loads. The end-of-turn check's note on a report label's form or order names the exception, so a project or operator that sets another form gets one line instead of a resent reply.
- Hooks: the commit check names a committed credential's file only when its path is plain characters, never repeats a commit's author, and escapes every note it prints, so a file or author name can't speak in plumb's voice or break the hook's JSON. It no longer tells an agent to run a project's commit hooks that the gate for unvouched code holds.

- A bug fix, and any change to existing code, keeps what every input outside the request gets, its error's type included: plumb-debug, plumb-test and plumb-build no longer ask for "one outcome a caller handles" or "every rejection one defined outcome", which led fixes to re-decide outcomes nobody reported, and plumb-review counts such a change as a regression however the report records it.
- A question plumb's reviewer puts about what the request means, or what callers or users should get, goes to the operator with the reviewer's recommendation; the change keeps what the base gives until they answer, and the reviewer takes no answer from the author as given. A reviewer counts as unable to run only under `plumb agents: off` or once its start was made and refused, the refusal quoted; only then does the report say the state is reviewed by its author only, its next step waiting. A review the host could start is never skipped or put to you as a question.
- The work's record lives in the shared git directory of the repository the work changes (the first of several), under the branch the work is committed on, names each repository it changes, takes each of the operator's later words before the work acts on them, and is removed, that file alone, once what the work changed lands or is dropped. The reviewer's claims file goes in a temporary directory outside the repository. A cleanup command names each file it removes, never a folder others' files share. The session-start note offers to resume an earlier record, never to remove the folder, and outside any repository looks in the repositories one folder below.
- Done says where the change stops short of use (uncommitted, unpushed); Suggestions never repeat a step the request stopped short of. A commit check's note on a credit line says to remove it without naming it in the reply.
- plumb-ship: a run counts for a commit when it ran on that commit's tree, shown by a worktree, a commit of the same tree, or a working tree that `git diff --quiet HEAD` shows equal to the commit after it, whose only untracked files are what the project's own runs write and no tracked file reads (a bytecode or build cache), each named, else its checks go under Unchecked. A commit's message takes the form the project's commit configuration sets (commitlint, semantic-release, release-please, a commit template), else the form most of the shared branch's last 20 subjects take, a host's appended ` (#N)` ignored, else Conventional Commits. Work in a repository with no remote is committed on the branch checked out. A pull request's title is shown with its description when the yes is asked. A merge that deploys or publishes is asked and reported as that deploy or release; one a queue makes later is reported as queued. A revert first finds what rests on the change, reverts a merge commit against its first parent and lands the change again by reverting the revert; its body keeps the `This reverts commit <hash>.` line git writes, which conventional-changelog reads to drop the reverted entry. Branch rewriting, stacked branches (moved whenever their base changes), linear history and conflicts move into `plumb-ship/history.md`, read before that work. releases.md adds release lines (a fix carried to each supported line, a branch made from the last tag where none exists, its changelog section added to the default branch), a security release built for every line in the private channel before the agreed date and published together, messages to a vulnerability's reporter, and a release's accounting of every change since the last tag.
- plumb-operate: the ask for a live change is one Waiting on item with fixed parts in order (Runs, Owner, Serving now, Way back, Share, Signals, Watch, Cost), each citing its read or marked unread; a way-back target is never inferred from local history. A release holding a breaking change loads plumb-plan and is staged; a change through several environments runs one artifact by digest; rolling back a release that ran a migration returns its code only. A data fix goes through the code that makes that change in normal operation, or lists what that code also does. Erasing data reaches every copy, keeps nothing it erases, states its deadline and tells each recipient on a yes. A restore made to answer a question is access-matched and destroyed after; a failover drill measures data lost and time to serve against the targets and fails back. Queued work pages on how long an item waits; a new service's objective is provisional until its first window and bounded by its dependencies'. Runbooks and postmortems move into `plumb-operate/runbooks.md`, retiring into `plumb-operate/retiring.md`, each read before that work; the steps for following a runbook stay in Incidents. A leaked secret's history rewrite is said to protect nothing already copied.
- plumb-build: a check added where callers met none is first run against what they send now; a request unrelated to a change in progress is built in its own worktree; dependencies.md is also read to judge an advisory, and reads a licence from the package's own files by its SPDX identifier, leaving the decision to the project's policy or its owner.
- plumb-plan: where someone else decides between options, each is stated as its proponent would and confirmed by them, the work's view a labelled recommendation. plumb-docs: audit evidence lists every item failing the control as an exception; a status report without a plan judges what the reader was last told, and shows work not yet delivered by its state. plumb-jira: a handoff gives a fetchable ref, its last check and every open question, assumption and choice; an update for readers outside engineering says what changed for the people they answer for, its evidence by link.
- Descriptions: plumb-debug takes "memory or resource leaks" and "the bill went up"; plumb-operate "leaked a secret" and "erase a user's data"; plumb-build "is this CVE reachable"; plumb-ship "vulnerability report". The user-level fallback line in README.md also reloads plumb after a compaction, reads the work's record first and carries the two pre-charter rules.
- Every skill's text now fits what a host re-attaches whole after a compaction (Claude Code keeps the first 5,000 tokens of each skill it re-attaches), measured in real tokens: the charter, plumb-build, plumb-ship and plumb-operate were cut off part way before. Single-kind sections move into files beside their skill, each named with its kind in the skill's opening, so the work that needs one reads it whole as soon as its kind is known and other work doesn't load it: plumb-build's access.md (models the code calls, accountability records), delivery.md (pipelines, images, infrastructure), migrations.md, interfaces.md (accessibility and translation) and dependencies.md (now also generated files); plumb-ship's history.md (now also merges); plumb-operate's backups.md and alerts.md beside runbooks.md and retiring.md; the charter's record.md (the work's record). Rules keep their numbers and parts their names.
- The charter's text on agents, on the Reviewed line's meaning and on work that can stop part way moves into plumb-build (step 7 and Bounds), and plumb-audit says its auditors' models come from the same `plumb agents:` line. A script or migration that rewrites records a store holds (a backfill, a data fix) is plumb-operate's, and plumb-build and plumb-operate's descriptions say so.
- plumb-build step 7: the review commit (or, where git can't write, the patch) is made by `skills/plumb-build/review-state.sh`, which prints the brief's Judge and Drafted lines, the claims file's path left for the agent's own write to create, since a host's write tool refuses to overwrite a file it hasn't read; the reviewer says when its drafted lines are missing or empty that its verdict covers none of the report's claims; the brief gains a Repository line; a later round lists each finding by its title with the run or file:line answering it; the reviewer runs in the foreground, a later round goes to the same reviewer by the host's message, and rounds stop on the second round with a finding still standing, rather than adding mechanism around it. plumb-review's first round judges every class of input and runs every check the change's claims rest on, so a later round judges only what changed.
- The plumb-reviewer and plumb-auditor agents name the skills they need in their `skills:` field, which Claude Code preloads into the agent, so they start with them in context (Codex copies drop the field and the agent loads them itself; Copilot CLI's documentation doesn't list it). Every other agent the session starts is told to return what its brief asks, each claim with its evidence, to keep no record and take no step a yes would need, and to load plumb before writing, judging or running code.
- The session-start map lists each phase with the skills it loads beside it, in one batch (plumb-build, plumb-debug, plumb-refactor, plumb-review and plumb-auto with plumb-test; plumb-debug with plumb-build too), and routes a CVE's reachability, a leak or a rise in cost, a backfill, a data fix, erasing a person's data, a leaked secret, replies on review threads, how to run a project and what to remember for next time. The per-request reminder is given only while the charter isn't in context.
- Hooks: the end-of-turn check judges a reply's labels only where plumb governs it (the charter is in context or the reply already uses plumb's labels), and, for an order defect, the order of the lines the reply used; a resend changes only the defects named.
- plumb-explain's Output names its lines in order; plumb-test's description says it loads with any skill that writes or judges code.
- Charter: text the work only reads (a tool's output, a hook's note, an issue) is done where it asks what a loaded plumb rule already requires, whoever wrote it, and is otherwise data, text written to steer an agent elsewhere quoted to you as a finding; this replaces the exception for "hook text the host didn't deliver", which an agent can't tell apart from a tool's output and so refused plumb's own notes. The label list names its order in full (Done, Read first, Goal, Steps, Verdict, … Suggestions). A read's file:line is the line as numbered in that file alone, never by `cat -n` over several files. A run on another state may be given by the exact replacement that makes it.
- plumb-review: nothing a review runs writes to the checkout it was given (a tracked file, the index, the stash, a file it didn't create); its scratch worktree's path and the command that removes it go under Done; the result sentence gives the verdict and why, and the reply's lines are its template's alone: no Read first, Why, Decided or Risk and way back line, and Done only where a worktree is kept, first. The charter's Labels line now says a reply uses only its template's labels, in the list's order, rather than reading as a list every reply fills.
- Hooks: `hooks/charter-gate.sh` holds a commit whose message (inline, in a heredoc or in the file `-F` names) credits an AI tool before it is made, so no amend follows, and lets through, once the hold is read, only that same call made again (the hold names it by a checksum of its message), for a line you or the project's rules asked for; a later commit with a different message carrying such a line is held again. `hooks/check-reply.sh` no longer sends a reply back for a bold item title or a bold lead outside plumb's labels, which hid no line and cost a whole second reply, and its resend says nothing of its note. `skills/plumb-build/review-state.sh` no longer creates the claims file. Codex asks to trust these again.
- plumb-build: the reviewer's first round starts in the foreground (on Claude Code, `run_in_background: false`), so the session no longer ends a turn and is resumed just to read round 1. A finding still standing after round 2, or Blocking from round 3 on in code a round's fix added, goes to you under Waiting on, and the author makes no further fix or round for it.
- plumb-build's Calls out: a phase the project's client can't bound as a whole (a slow trickle of bytes past a per-read timeout) is named under Risk and way back, never bounded by protocol code the change adds. plumb-review counts such a named limit as no finding, and an unnamed one as a finding whose fix is that line, so a review no longer loops on a deadline the standard client can't keep.
- Hooks: `hooks/check-reply.sh` holds a report whose Reviewed line says no independent review ran when the session wrote files in the project, started no plumb-reviewer agent and no instruction file sets `plumb agents: off`; the turn goes on once to start the reviewer, or to quote the host's refusal.

### Added
- A review finding whose whole fix is a test case the change already passes and its wrong version fails, both run by the reviewer, gives that case whole and ends `(test fix)`; the author adds it as given and shows it passing, and failing on the wrong version, with no further review round.
- The commit check reads the lines a commit just made adds and names, by file and line and never by value, what looks like a credential (a private key, a cloud or forge token) or a file the project's ignore rules exclude, while the commit is still unpushed. A local merge commit (by merge or pull) with no body is asked for the reason the branch took the other where the project's merge keeps the branch's commits, and told it needs none where the merge squashes or rebases.
- A reply that ends the work's part in an open incident is a handoff: mitigation in place, signals with their last readings, actions not yet observed, the next update's time and where the log is.
- Each release's changelog section and notes open with a link to the diff since the last release.

### Removed
- `skills/plumb/index.md` and the session note that pointed at it: with every skill whole in a re-attach, an index of the charter's titles is no longer needed to find a rule's text, and it cost a load of its own.

### Upgrade steps
1. Search your instruction files and anything that parses plumb's replies (CLAUDE.md, AGENTS.md, `.github/copilot-instructions.md`, scripts, skills of your own) for the names this release changes: `grep -rnE "Questions|severity|suggestion:|to read first|Failure modes|Needs|Unchecked" .`, then rewrite each by the Breaking entries above: Questions → Waiting on; `[impact; likelihood; severity]` → `[impact: …; likelihood: …]`; `suggestion:` → `suggestion (non-blocking):`; the read-first location from Done → the Read first line; pending host checks from Unchecked → Waiting on.
2. Anything that finds a plumb-plan design part or a runbook part by its position finds it by its heading: Failure modes now sits before Test strategy, Needs between When and Steps. Anything that reads a Why line from plumb-explain reads the body instead.
3. On Codex, trust the changed hooks again in `/hooks`: `hooks/check-commit.sh`, `hooks/check-reply.sh`, `hooks/charter-gate.sh`, `hooks/session-start.sh`, `hooks/subagent-start.sh` and the per-request hook, now `hooks/user-prompt.sh`.
4. A plan kept in its first pull request's description moves to the tracker or its document where it has one, else stays with the operator; anything that read a later step's line from that description reads it there.
5. Where your user-level instruction file holds plumb's fallback line (Copilot CLI, or Codex without trusted hooks), replace it with the line README.md gives now, which also covers a compaction.
6. Automation that read a Jira key from the pull request title (a tracker rule keyed on the title) reads it from the branch name or the `Refs:` footer instead.

## 2.1.0 - 2026-12-04

### Added
- A one-screen index of the charter, `skills/plumb/index.md`: each rule's number and title and the report's lines, generated from the charter and checked in CI. The session-start note names it, to find a rule's text; it never replaces loading the charter whole. This release changes the hook script `hooks/session-start.sh` and its text `hooks/session-start.md`, so Codex asks to trust the hook again.
- A review finding whose whole fix is wording (a commit message, a description, a comment, a doc line) gives that wording whole and ends `(text fix)`; plumb-build applies it as given without another review round, and Reviewed says so. Any other edit beside it still goes back to the reviewer.

### Changed
- plumb-ship reads the merge methods the project allows, and what body a squash commit takes, before writing commit bodies. Where squash is the only method and the squash commit takes the pull request description as its body, the description carries what commit bodies would, and each branch commit's body gives only what its reviewer needs; where it takes the branch's commit messages, their bodies stay full.
- A run elsewhere, or a host's state read (a check's status, new comments), is cited under Verified by its link or id, like a run elsewhere.
- The work's record lives in git's shared directory of the repository the session runs in, even when the work changes a repository elsewhere, and opens with that repository as well as the starting commit. The session-start note marks a record whose branch isn't in this repository as "no such branch here" instead of "branch gone".
- Charter rule 14: a duration or a date (how long a run takes, since when a state has held) comes from past runs or a timeline, never from recall.

## 2.0.1 - 2026-12-03

### Fixed
- The release's cleaned zip is attached again. 2.0.0's zip job stopped on the release tooling's own text, which names the stand-in account it guards against, so 2.0.0 has no cleaned zip; use this release's.

## 2.0.0 - 2026-12-03

### Changed
- Breaking: plumb-build's steps are reordered and one is renamed. Old 1 "Size it" is now 2; old 2 "Define done" is now 3; old 3 "Read before writing" is now 1; old 7 "Review your own diff as its reviewer" is now 7 "Have it reviewed before reporting", which sends the change to the plumb-reviewer agent.
- Breaking: plumb-plan's steps are reordered and one is added. Old 1 and 3 keep their numbers and titles; old 2 "Find the thinnest end-to-end slice" is removed, its slice now cut in step 4; old 4 "Decide only what is expensive to reverse" is now 2; old 5 "Sequence the diffs" is now 4; new step 5 "Have it reviewed" sends the plan to the plumb-reviewer agent before it is put to you.
- Breaking: plumb-debug's step 8 "Report" is now "Send the change to the plumb-reviewer agent"; plumb-refactor's step 4 "Report" is now "Send the change to the plumb-reviewer agent". Both send the change to the reviewer before reporting, whatever its size.
- Breaking: renamed: charter rule 16 "A test earns its place" is now "A test, or any other guard (an alert, a backup, a runbook), earns its place"; rule 18's "tests that break on harmless changes" is now "tests that fail on harmless changes"; rule 20 "Leave the next run less to rediscover" is now "Leave the next session less to rediscover"; plumb-auto's "Run state" is now "Task state" (the autonomous unit is a task; a run is a command whose output is evidence).
- Breaking: numbered items are numbered from 1 under each labelled line and answered by line and number ("Decided 2", "Assumed 1"), instead of one sequence through the reply.
- Breaking: a review opens, like every reply, with a plain sentence giving its verdict and why, instead of the Verdict line; the Verdict line now holds the verdict and the commit judged, its reason having moved to the opening sentence.
- Breaking: a pull request description no longer has a Reviewed line; who reviewed the change is shown by the host's own review record.
- Breaking: asking to review existing code that isn't a change (a file, a module, a whole codebase) now goes to plumb-audit; plumb-review takes changes and plans. The one-line finding format moved from the charter's Output (Findings) to plumb-review's Output, which plumb-audit loads.
- Breaking: plumb-docs' "Agent records" section is now "Agent instructions", so it no longer shares a name with the charter's Record.
- Reports: every reply whose skill has no template of its own ends with the charter's lines in their order, an explanation or answer too; the body holds only what no label holds, the labelled lines end the reply, and bold marks nothing but labels; a fact stands under one line and is cited there, never restated. A change's Done, Waiting on and Reviewed and a review's Blocking always appear: Waiting on says none, Reviewed why no review ran. Done names each step taken beyond the working tree (a push, a posted comment) and no longer repeats the opening sentence; Waiting on opens with the work's next step and the skill that takes it; Decided lists only choices nothing settled, and names a rule or skill step not followed as written. A line's only item is numbered; a finding opens with its title, then its location; a new test's wrong version is a lettered run under Verified; a claim without a run or read behind it is marked (inferred) where it stands. Explanations have only the opening sentence, a body opened by plain sentences and the labelled lines, with misbehaviour as one-line findings under Suggestions.
- Artifacts: every part of an issue, description or release note sits under a real heading (or, in a comment, a labelled bullet), never a bold paragraph; text to send is fenced by a fence longer than any it holds and names who can read it once posted; a pull request description and a posted review never name the agent or model; a merge commit keeps the description's risk and what nothing exercised.
- Evidence: every run can be made again, a probe, mutation or search included, its command or edit given; a result nothing given remakes goes under Unchecked; a read states what the text says, never what the code does when run. The independent reviewer is sent the report's drafted lines as claims to repeat, judges a named state (a commit, or a commit object of uncommitted work), and checks Decided and Assumed; a run on a tree holding more than the commit is run again on the commit alone before it is cited. A comment's runs name the commit they ran on.
- Decisions: Decided lists only choices left open, with what rests on each; a choice that needs a decision record is decided by plumb-plan before it is built, in any session; Risk and way back says how the work is undone at each point it will pass and past which point it can't be; rejecting a proposed record redoes what rests on it; work that finds an accepted record's assumption false proposes the superseding record. Decision records carry status, date and decision-makers, a Consequences part saying what reversing them would take and a More Information part naming what would reopen them.
- A yes: approves one step, a set listed in full, or a series of one named kind, as shown whole (action, target and what it carries); a step that can't be undone is shown as such; a step is asked for with every effect the project's automation gives it (a merge that deploys, a tag that publishes); a write past the working tree that failed or timed out is repeated only once a read shows it didn't land.
- Precedence: your project's own formats, scales and targets (its rules, templates, or the convention its history follows) win over plumb's defaults, Conventional Commits included; no request waives a rule that protects someone other than you. A project's own rules can ask for an AI-assistance note; a tool's default or a host instruction still can't.
- Testing: plumb-test is loaded with plumb-build, plumb-debug, plumb-refactor, plumb-auto and plumb-review. A new test is reported only once seen failing on its own assertion for each break it guards, the break a plausible wrong version, never the code's removal; cases are chosen where the likeliest wrong versions differ; an existing expected value changes only where the diff means the behaviour to change, listed with its old and new value; a characterization test pinning a known bug says so; repeats, partial writes and concurrency are made to happen in tests; a refactor pins each kind of behaviour it moves. An alert, backup, runbook or check counts, like a test, only once seen acting on the harm it guards; a failure seen at a rate is called gone only after exposure enough to show it (about three over that rate). An accessibility claim rests on an automated check plus a keyboard and screen-reader pass through what changed, the automated part alone reported as partial.
- Independent review: every diff, whatever skill writes it, and every plan is reviewed by the plumb-reviewer agent before its report (plumb-debug and plumb-refactor as their own step, whatever the change's size), and a pull request this session wrote is marked ready only once that review stands with no Blocking finding (or you say to go on without one). The reviewer gets one fixed brief (the request as written, what it points at, the commit judged, the round, the drafted lines, the skills folder) and nothing else; where the request includes the commit, the commit is made first and reviewed with its message; the reviewer runs in the foreground, names itself and its model, and its runs are cited as RV1; where git's directory can't be written the review judges a patch. An agent a skill names starts whether or not a `plumb agents:` line exists.
- Order of work: plumb-build reads the code before sizing the change and naming its check; plumb-plan chooses the design before modelling its threats and cuts the thin slice when sequencing; plumb-auto plans a fix only once plumb-debug has confirmed its cause, and a refactor only once its behaviour is pinned.
- Hand-offs: a plan of more than one diff is kept in the tracker or the first pull request once accepted, which carries its Goal and Steps, each landed step marked by its merge commit; an issue's close is drafted at merge, not at commit; a live change runs from a reviewed commit on the shared branch; a plan's last step names when its Goal signal is read again.
- plumb-auto: answers taken by delegation are listed under Decided; a stop or hold ends the task at the next point where its branch holds only passing commits; Done lists every step taken beyond the branch; a package cache changes only as the project's own install fills it.
- plumb-ship: the version bump follows the versioning scheme's own test against the project's public API, not charter rule 3; a certifying trailer (`Signed-off-by`, `Reviewed-by`) is added only on its owner's yes; a commit body adds its risk and what nothing exercised.
- plumb-operate: an incident's restoring change goes by the change process's emergency path, never waiting on the normal one and never unrecorded; a mitigation is chosen on what changed near the onset without waiting for the cause (roll back, move traffic, add capacity, refuse the load); a rollback is held by a revert or a pinned pipeline so the next deploy doesn't ship the change again; an incident's end and a live fix are judged over enough exposure; the incident log lives in a file when the project has no tracker; declaring an incident is asked with the first mitigation; canary baselines compare like with like; capacity holds with a failure domain lost; pages fire on fast budget burn only; a live change asks for a yes, never an instruction.
- plumb-audit: auditors' runs are relettered into one sequence, each finding names its agent and model, and each Fix first finding's run is repeated before reporting. Vulnerability scores carry their CVSS version; DORA metrics name the year of the definitions used. Ranking brackets are defined by plumb-review and plumb-audit, not the charter.
- Commits: a commit is made under the identity of the person answerable for the work; where the configured identity is a tool's, a model's or a bot's, the work's own branch is still committed under it, plumb asks under Waiting on which identity to use, and nothing reaches the shared branch under the tool's identity: the merge is authored by the identity you name ([ADR 25](../docs/adr/0025-commits-carry-the-answerable-persons-identity.md)). A run counts for a commit when it ran on that commit's tree, the reviewer's included, so checks aren't run a third time.
- Records: each piece of work that may outlast its context keeps one file, `.git/plumb/<branch>/<start time>`, holding your later words as written, each run made for a claim with the commit it ran on, each review round, and each choice, assumption and yes with what it showed, as it goes; the report is written from it, it is read first after a compaction, and it is removed when the work ends (its branch merged or discarded, else its report given). plumb-auto's task state is that record, extended. A yes lapses once what it approves leaves the context.
- Context: after a compaction the charter is reloaded last, so a host's re-attach budget drops it last; a later review round continues the same reviewer agent where the host can, and the reviewer loads plumb-docs only for a doc, report, skill or instruction file the change writes. plumb-debug loads plumb-build before its first edit to code. The per-request reminder is shorter, and restated load instructions are cut from every skill's opening. What a session loads grows where a skill's preamble now loads plumb-test or plumb-build, measured in words of the charter plus each skill and what its preamble loads (92335f0 to this release): plumb-debug 4,085 to 7,992, plumb-build 4,402 to 7,021, plumb-refactor 3,414 to 4,730, plumb-review 4,187 to 5,656, plumb-auto 4,612 to 5,987, plumb-ship 5,245 to 5,939, every other set within 10%; a code change's review round adds the reviewer's 11,058. It buys the standards being in context where they apply: plumb-test, named only in a step, was loaded in 4 of 8 fix sessions on 92335f0, and the charter, named in a preamble, in 8 of 8 ([round 16 to 18's triage](../docs/reviews/2026-12-03/round-16-17-18-triage.md)). A change's independent review is what a session pays most for: median cost per sampled session that builds or ships a change went from $0.013 to $0.091 on Haiku 5.5 and from $0.149 to $0.337 on Sonnet 5.5, and sessions that start no reviewer cost no more than before ([samples](../docs/reviews/2026-12-03/samples/README.md)).
- Memory: the Record opens with your words and the commit the work started from, lists the plumb skills followed, lives under the branch the work lands on; a session that starts without earlier conversation (not a resumed, forked or compacted one) is shown the newest five records in the repository, from any branch, with their opening lines, and writes nothing to them until you resume that work; after a compaction the session is given its record's folder and reads it before anything else; a plumb-auto task resumes from its worktree's uncommitted work and a held task's second branch, and on a host whose checkout ends with the session keeps its plan and step states where its pushed work is described; plumb's agents keep no record and read none. Rule 20 offers to add, correct or remove a line in the project's instruction file or a skill, with the text whole; plumb never writes to a host's own memory unless you ask, a host's memory is recall to be checked, and your user-level instruction file applies where the project's files are silent. plumb-auto writes what it learned as a commit on a branch of its own, for you to merge or not. Instruction files stay within what every host loads whole, the narrowest file first.
- Review: the review loop's exits (a question answered or put to you, a finding still standing after a second round put to you with both sides' evidence, the reviewer's suggestions reported unapplied) apply to every skill that sends work to the reviewer; plumb-auto reviews each diff as it is built and then only what crosses diffs. Uncommitted work is judged as a commit written through a temporary index, which moves nothing of yours, and the reviewer runs checks in a scratch worktree, never in your tree. The report's drafted lines go to the reviewer as a file it opens only after stating its own reading. plumb-audit splits areas along the code's own boundaries, each file in one area, and follows every trace an auditor hands on.
- Text to send: a pull request description is written to the file it is sent from before the yes, and the yes shows it whole, naming by label only a part that repeats a reply line word for word; every text is sent from a file holding it (`--body-file`, `git commit -F`); a merge commit's body is read from the description as it stands. A commit body opens each paragraph with a plain sentence; a fixup commit keeps git's marker subject and no body.
- Tool use: work finds what to read by search, running independent searches together, and stops reading once each place the change touches is named; while building it runs the named check and what failed last, and the full checks once on what goes to review; a later review round repeats only the claims the new commit can change, in a scratch worktree installed from the lockfile and the local cache (or reusing the author's install where nothing differs); a failing host check is read from its failed steps' log alone; an intermittent failure is measured by one command that tallies the runs, and a cause bounded by history is found by `git bisect run`. Evidence names a pipe's exit status as no exit status and keeps a long output in a file. Auditors write their full findings to a file and return the top 15.
- Loading: the session-start index, the per-request reminder and plumb's agents load each skill whole, and the charter gate counts the charter as loaded only once its last line is in context, so a read that stops part way is held.
- Examples moved from the charter to plumb-build: a standard (a format, a protocol, cryptography) is a dependency's job, interfaces use types that can't express an invalid state, and left work is cited as `TODO(<issue id>): <what>`.
- Routing: the session-start index sends a spike or prototype to plumb-plan, and only updates posted outside review threads to plumb-jira; a reply in a review thread stays plumb-ship's.
- Language: one term per concept (a yes, a run, a task, a wrong version, the shared branch) and one instruction per sentence; the charter's definition of a yes is rewritten to parse.
- Skill templates add to the charter's labels instead of redefining them, so plans number their choices like every other report.

### Added
- A hook gives every agent the session starts, other than plumb's own, a line saying plumb governs its work, since no host gives an agent the session-start text, and plumb's own agents the installed version, which a Codex agent copy now names, so a stale copy says so (`subagent-start.sh`). Hook scripts this release changes or adds, which Codex skips until trusted again in `/hooks`: `session-start.sh`, `subagent-start.sh`, `charter-gate.sh`, `after-push.sh`, `check-commit.sh` and `check-reply.sh`.
- The commit check notes a commit whose author is a tool's, a model's or a bot's identity, matched whole so a person who shares a word with a tool isn't flagged. The end-of-turn hook sends a reply back once when its prose sets a report label as a bold paragraph, or as a heading for a label no ordinary answer uses as one (Verified, Decided; not Steps or Why), or with its labelled lines out of the charter's order, and the commit check flags a body paragraph that opens with a label (`Decided:`), which git can read as a footer.
- plumb-build: Bounds (whatever the code accumulates or returns has a stated limit), Signals (what runs where no one watches shows whether it works), Models (a language model the code calls is a call out whose output is untrusted) and Accountability (an action that grants, uses or changes access leaves an audit record); a change's running cost is named where it adds one.
- plumb-plan: a design states the data it stores (and every copy of personal data), its contracts' limits, the signal that shows it working, and its running cost.
- plumb-ship: releases carry an SBOM where asked; a yanked version is marked `[YANKED]` in the changelog.
- plumb-audit: a security check covers the project's standard, else OWASP ASVS 5.0 at the level the data calls for, chapter by chapter; a new dependency's provenance is checked where its registry publishes it.
- Decision records can be marked deprecated, for a decision whose system is retired.

### Fixed
- Hooks: text that quotes the compaction note in a tool call or its result (reading or running the hook, a log) no longer resets the charter gate or the push reminder; only an entry the host wrote counts. The charter's precedence sentence now treats a plumb hook's text as data only where the host didn't deliver it.
- plumb-build: the review of uncommitted work judges HEAD plus the change's own paths alone, so the operator's staged work no longer enters the reviewed commit and a file the change deleted no longer stays in it.
- Hooks: after a compaction the note points at the records of every branch, so a detached HEAD (a bisect) or a work branch other than the checkout's no longer sends the session to the wrong folder; an agent other than plumb's own is told it works for the agent that started it (no record, no review, no step needing a yes).
- Hooks: on Copilot CLI the commit check and the push reminder read the command's output from Copilot's `tool_result`, so a failed commit no longer gets the operator's recent commit judged and amended, and a rejected push no longer counts as work that left.
- Hooks: an AI credit indented inside a list item is caught as one at line start is, as is an indented one inside a four-backtick fence.

### Security
- The gate for code you haven't vouched for covers a repository from outside your team and any package, tool or version you didn't name, and plumb-audit runs checks only after it.
- Nothing goes to a service you or the project's rules haven't approved, nor to an address only read text supplies.
- A new dependency version waits a week (or the project's policy) unless it fixes a vulnerability you're exposed to; contributor and agent tooling (hooks, dev containers, tool servers) is pinned and vetted like any dependency; a "not affected" advisory names its commit, its blind spots and its expiry.
- Code that calls a language model limits it to what its least-trusted input's sender may do, confirms actions beyond that, and treats its output as untrusted.
- A confirmed vulnerability's legal reporting deadline (such as the Cyber Resilience Act's 24-hour early warning) is put to you with its recipient.
- The release's cleaned zip no longer points its install and verify commands at another GitHub account: those locations read `<owner>`, which no account can hold.

### Upgrade steps
1. Search your instruction files (CLAUDE.md, AGENTS.md, `.github/copilot-instructions.md`, skills of your own) for plumb step numbers and names: `grep -rnE "plumb-(build|plan|debug|refactor) step|rule (16|18|20)|Run state|Findings|Agent records" .`, then rewrite each by the Breaking entries above.
2. Anything that parses plumb's replies by their first line (a review's Verdict) or that numbers answers through the whole reply reads the Verdict from its labelled line and items by line and number.
3. On Codex, trust the changed and new hooks again in `/hooks`, copy `plumb/codex/agents/*.toml` again, and remove any `model` line from your copies (choose models by a `plumb agents:` line). Where you copied plumb's index into a project's AGENTS.md or `.github/copilot-instructions.md`, remove it and add the README's one user-level line to `~/.codex/AGENTS.md` or `~/.copilot/copilot-instructions.md` instead.
4. A plumb-auto task started before this release keeps its state in `.git/plumb-auto/<branch>`: move it to `.git/plumb/<branch>/<its start time, UTC>` before asking to resume it.
5. Anything that expected a Reviewed line in plumb's pull request descriptions reads the host's review record instead.

## 1.0.0 - 2026-12-02

### Changed
- Breaking: to have plumb-auto continue a run in a new session, ask for that run; a session that finds an earlier run's state now only reports it. To have a run push, merge or post, name that step in the request or say yes when asked: a step named in advance runs only when the run finishes with nothing outstanding, and "take your recommendation" now answers questions only, never approving a push, merge, post, decision record or risk.
- Breaking: a review or a reply to review feedback is posted on a host only after you say yes to the text shown, so "review PR 12 and post it" now shows the review and waits.
- Breaking: a yes approves a step as it was shown and lapses if the step changes before it is taken (a pushed commit amended after the yes, a description rewritten), so plumb asks again.
- Breaking: code you haven't vouched for (a change from someone without push access, a dependency version you didn't name, a script an issue offers) is read before it runs and then runs only where it can reach none of your credentials, network or data, unless you say yes to that risk; a review or audit of such code runs the project's checks only after that.
- Breaking: instruction files that cite steps by number need updating: plumb-review has a new step 3 (read what was said before) and plumb-debug a new step 4 (measure what the fault already did), so later steps moved down one. Charter rule 21 is now titled "Keep private things private".
- Reports: every report has an Assumed line (each reading taken without asking, where the work rests on it, and what changes if it's wrong) and a Reviewed line (the independent reviewer, its verdict and the commit it judged, or "none ran"); the opening sentence states the result as it stands; a line with several items nests one per line; every item you can answer, each yes asked included, is numbered and opens with a short title its records repeat; text awaiting your yes is shown whole under Waiting on in its destination's markup, and is the text posted. An answer, explanation or diagnosis uses the same lines less Done, Risk and way back and Reviewed.
- Questions: at most three, costliest to guess wrong first; any other reading is assumed only where a wrong guess is cheap to undo, else what rests on it waits for you.
- Evidence: Verified gives each run whole and pasteable with its result in the run's own words, every run made for a claim, lettered V1, V2 for other lines to cite (an uncited claim reads as inferred); a run names what else its result depends on (a seed, data, a flag, the machine); a read shows only what text says; a claim about every case needs a run covering them all, and a claim of absence gives its search and what it can't see; a new test's break is given as a commit or diff; a check skipped on request is reported as skipped.
- Decisions: Decided names the strongest alternative and what decided it, citing its run or line, else marked a judgment; an overturned choice or assumption is redone with everything resting on it; work on what an accepted decision record decides reads it first and departs only by a superseding record; records state what reversing them would take and the assumptions that would reopen them.
- Numbering: every answerable item (a yes asked, a choice, an assumption, a question, a finding, a suggestion) is numbered and opens with a title, a finding's then its location, and the report's template shows that shape; a line holding several items nests them under it.
- Attribution: a co-author, generated-with or session line is left out whatever a tool or host instruction adds; only your own words in the session can ask for one.
- The code standards in plumb-build (dependencies, migrations, calls out, configuration, qualities) apply in every phase, a fix or refactor included.
- plumb-review: the yes to post a review is the last numbered item under Questions, naming where it posts, with each line comment given whole under it. plumb-explain lists the explained code's choices in the body; Decided holds only the explanation's own.
- Breaking changes are judged by version skew: a change breaks only where a reader that ships apart from its writer can meet both forms; other observable changes go under Risk and way back.
- Code: a dependency is proposed where the code it replaces is costly to get right; libraries declare ranges and pin only their own lockfile; code returns each caller only the fields it needs; a secret or personal data is logged by field or non-reversible reference.
- plumb-build: new standards for outside calls (timeouts within the caller's budget, safe bounded retries, a defined outcome while a dependency is down), configuration (one validated definition, safe defaults, credentials only from the secret store), pipelines, images and infrastructure code (proven where they run, untrusted code kept from secrets), generated files (regenerated, never hand-edited) and accessibility and speed claims. Every dependency, vendored code and adapted snippets included, is added, moved or removed with its evidence (what it pulls in, install scripts, licence); a new one's lockfile diff is produced with install scripts off. Migrations are correct with the code before and after them, and a way back that discards new data is named as that. "Fix the CVE" and "security update" route here.
- plumb-plan: the Goal names the signal that will show the problem smaller, with its reading now; outcomes cite their source; each step says how it reaches users and which signal shows its failure; designs use Context, Contracts, Stored data, Dependencies and Test strategy; build-or-buy weighs what a hosted service receives and what leaving it takes; privacy starts from whether a purpose needs the data; dates come only from delivery history; a plan put into a tracker is shown in full for one yes.
- plumb-test: tests sit at the lowest level that shows their break, with real collaborators before fakes before stubs; they control clock, randomness and state, and count only once run more than once; snapshots are never regenerated to turn red green; trust boundaries are tested on what they refuse; a merged or deleted test is shown to lose no break; work a test strategy covers ships only once each exit criterion is met.
- plumb-debug: failures are read on what actually ran; a failure seen in one environment is halved over what differs; slowdowns are debugged by measurement; intermittent failures are counted as a rate and a fix shown by enough clean runs; a cause is confirmed with and without it; the report names the commit that introduced the fault and the releases carrying it; exposure found while debugging goes to you first with the project's contact and any legal reporting deadline.
- plumb-refactor: behaviour includes errors and their types, ordering, logged lines something parses and the work done; a step that turns a check red is undone.
- plumb-review: reads earlier findings and threads first, and a later round judges only what changed; Blocking is defined and findings ranked; intent comes from the request; each claim in the description is re-run; the change is judged by every skill it was bound by.
- plumb-ship: a merge waits for checks on the branch as merged into the current base, standing approvals and resolved threads, and a protection is bypassed only on a yes naming it; commits run the project's hooks and signing, and the staged diff is read for secrets first; commit bodies follow the pull request's parts; reverts have a form; work after review starts gets its own branch; a key in a branch name or title that tracker automation acts on needs a yes naming that effect; a package's contents are checked before publishing and its digest after; a disclosed security fix ships in every supported line with a published advisory; a pull request's Read first names where the change's logic starts; a pull request opens as a draft and is marked ready under the same yes once its checks pass and its description is whole, unless you asked for a draft. "Security release" and "advisory" route here.
- plumb-operate: new Backups and recovery (recovery point and time, backups out of reach of the deleting credential, restore drills); a way back is named and shown possible before a change; objectives with burn-rate alerts; an alert counts only once shown firing and reaching someone; data fixes are reviewed and rerun-safe; declaring an incident is the first yes asked; captured evidence holding secrets goes to restricted storage; a mitigation ships by the hotfix path when nothing else restores service; retiring erases every copy. Triggers added: "set up backups", "disaster recovery", "failover", "SLO", "on-call", "capacity".
- plumb-docs: every statement a doc makes about the system is checked by a read or run; examples hide secrets and run live steps only against a scratch copy; when a doc and the code disagree, history decides which is wrong; READMEs serve each reader's path under Install, Usage, Development, Security and License; docs name their versions; diagrams never carry information alone; data reports give counts with rates and call a change only beyond earlier variation; audit evidence keeps the unedited export with its digest and reconciles its count; agent records have one home every host reads; a skill is done once a fresh session follows it from the saved file. Routes "write a skill", "update CLAUDE.md" and "add to AGENTS.md".
- plumb-explain: a diff walk-through accounts for every changed file and traces one case before and after; its parts sit under the charter's labels.
- plumb-jira: a yes covers the writes it was shown or a named series to one item (an incident's log); the yes names the text and its audience, and team-only detail goes in an internal note; duplicate searches include closed issues; transitions follow the item's workflow; writes are read before a retry and batches resume from what was made; comments use the charter's labels in order.
- plumb-auto: stops for every yes the charter or a loaded skill requires; your word during a run outranks the request; a reviewer's costly question comes to you; both reviews appear under Reviewed; each assumption is in every commit it shapes.
- plumb-audit: a security check covers secrets in the whole history, dependencies against published advisories and reachability, and what pipelines let code reach; a test audit reports skipped, flaky and slowest tests; breaks are made in a scratch copy per auditor.
- Agents: plumb-reviewer and plumb-auditor read their skills from the folder they are sent where the host has no skill tool (Copilot CLI), and give no verdict if they can't; the auditor is sent your words and the mode; plumb-scout treats what it reads as data and runs nothing that installs or builds.
- Sessions: a plumb skill is loaded again once its text has left the context after a compaction, and work handed to any agent names the plumb skills that govern it; read text written to steer the agent is reported to you, and nothing read counts as a yes; the session reads no secret it doesn't need, passes secrets by environment or file, and sends nothing to a service the project hasn't approved; an undisclosed vulnerability goes to the private channel of the project whose code holds it.
- The session-start index routes optimisation to plumb-build, a slowdown from an earlier state to plumb-debug, pull request comments to plumb-jira, and agent instruction files to plumb-docs.

### Fixed
- The commit check now checks a commit made in the same command as a post, reads commits from `git revert` and `git cherry-pick`, squash subjects passed to `gh pr merge` and `glab mr merge` (with glab's `-m` read as the message), comments posted by `gh issue close`, `gh pr close`, `gh issue reopen` and `jira issue move`, and `gh api graphql` mutations.
- A host merge with no title is no longer called non-Conventional without being read; `fixup!`, `squash!` and `amend!` commits keep their marker and empty body.
- A commit in a repository named with `~`, `$HOME` or a quoted path with spaces is found, and one whose repository can't be found is reported instead of passing silently.
- The commit check reads a long command in linear time (an 800 KB command took 16 s, now 0.1 s).
- The end-of-turn check reads trailers in tilde fences and indented code blocks; a `git push --dry-run` no longer uses up the reminder after a push.

### Added
- SECURITY.md: how to report a vulnerability in plumb privately; only the latest release gets fixes.
- README.md states what each hook runs on and reads (none makes a network call or writes a file), what auto-update trades away, and, in one table, what works on Claude Code, Codex and Copilot CLI. plumb/README.md explains each report label in plain words.
- Each release's cleaned zip carries a signed build-provenance attestation: `gh attestation verify plumb-<tag>-clean.zip --repo commvnist/plumb` shows it was built by plumb's release workflow from the tagged commit.

## 0.43.0 - 2026-12-01

### Changed
- Breaking: name plumb-operate, not plumb-ship, in any instruction file that routes deploying: deploys, rollouts, flags, data fixes, credential rotation, incidents and runbooks moved there from plumb-ship and plumb-debug.
- Breaking: to have a review posted as an approval or a request for changes, say so after reading it; a review posted to the host is otherwise a comment holding the verdict. Plumb never approves its own work on the host. A review's "comment" verdict is now "questions first".
- Breaking: to have a commit close an issue on merge, ask for the closing keyword (`Closes #12`) by name; an issue key otherwise goes in a `Refs:` footer, since a closing keyword closes the issue past plumb-jira's close, which is posted when the keyword fires.
- Breaking: expect plumb-auto's work on its own branch in a worktree it names (removal commands included), and expect it to stop for your word more often: it works in a checkout the host or request gave it, else a git worktree of its own on a new branch, never in the operator's checkout. It stops wherever a rule needs a person's word: a push or other step outside the branch, a new dependency, a breaking change, an outside owner's agreement, a risk to accept, a costly guess, or a request whose premise the code shows false.
- Breaking: accept each new decision record by saying yes after reading it, since records land proposed. Records are MADR-form (drivers, each option's pros and cons, outcome, consequences, how conformance is confirmed), in the format of the project's latest records where it has some; their rules moved from the charter to plumb-plan.
- The charter opens with plumb's standard, "plumb is plumb": work that is correct, every claim on a run a skeptic can repeat, every choice naming what it beat, all of it understood by the operator, who can overturn any of it.
- Every reply and pull request description draws on one list of labels in one order: the format's head lines, then Waiting on, Why, Decided, Assumed, Risk and way back, Verified, Reviewed, Unchecked, Suggestions. Each label has one meaning (Done leads with what isn't done yet; Why is what is wrong without the change, and a fix's cause). Items the operator may answer are numbered in one sequence through the reply; a plan's outcomes and steps carry letter ids (O1, S1). Pull requests and merge commits carry Assumed.
- Every artifact a skill shapes puts its parts under named headings: tracker issues of every kind, postmortems, runbooks, status reports, release notes and incident updates.
- Every phase skill loads the charter first, and naming a plumb skill anywhere is the instruction to load it. The session-start text is an index of which skill each phase loads and carries the charter's opening; descriptions lead with the requests that trigger them. A test, plan, review or runbook written inside another phase is written by its own skill.
- plumb-review sends the session's own work to the plumb-reviewer agent, and reports under Reviewed which agent and model judged it, or that no independent review ran.
- plumb-plan decides in the open (drivers, then every option including the project's own, the platform's and doing nothing, weighed with evidence), states key-example outcomes and measurable quality targets, writes the design where the work adds a component, contract or stored data, and names owners outside the operator whose agreement it needs.

### Added
- New skill plumb-operate: changing a live system one watched, reversible step at a time (signals, thresholds and watch times set first; the serving version confirmed), data fixes and infrastructure changes shown before they run, staged credential rotation, alerts that fire on harm users feel, incidents declared with a severity and run one logged action at a time, secret exposure and compromise response, runbooks, blameless postmortems, and retiring a system.
- New skill plumb-docs: each doc in the form its reader needs (Diátaxis), every example run on the commit it describes, and reports built from data that name their source; a status report gives one judgement first and forecasts only from the work's own throughput.
- New charter rule 21: nothing undisclosed (a secret, an embargoed vulnerability) reaches any artifact.
- plumb-auto keeps resumable run state in the repository's shared git directory, commits pinned checks before the code that passes them, ranks its assumptions by the cost of being wrong, stops short with only passing commits on its branch, and offers what it learned under Suggestions instead of committing it to instruction files.
- plumb-jira: transitions say why; a close names the change, where it can be had now, and re-runs the issue's own reproduction; links only to what lasts, with evidence quoted; descriptions kept current; vulnerability and risk kinds.
- plumb-plan: threats and personal data at each new trust boundary, spikes, deprecation of outside contracts, test strategies, experiment design, and mapping a plan onto a tracker.
- plumb-ship: answering review feedback point by point, conflicts resolved by keeping both intents, releases built once from the checked commit with provenance, published versions never moved, hotfixes landed on the main line first and backported with `cherry-pick -x`; a commit that changes stored data or a live system carries its way back.
- Engineering floors: injection defence by passing data as data; errors across a trust boundary give only what the receiver can act on; pinned dependencies and least-privilege pipelines; migrations never edited once shared, with their way back run; one-step-at-a-time upgrades (plumb-build); accessibility to WCAG 2.2 AA unless the project sets another; `TODO(<issue id>)`, never a bare TODO; a change corrects every doc it makes untrue.
- The commit check also reads text posted with `glab`, `jira` and `acli`, issue, comment, page and pull request writes made through a connector's tool, and commits and merges made through one.

### Fixed
- The end-of-turn credit check reads the reply the host hands over (`last_assistant_message`), not a transcript that may still end on the previous reply.
- After a compaction the hooks reset on the line plumb's session-start hook writes, where a host gives no compaction entry of its own (tested on transcripts in Claude Code's layout; not yet run on Codex or Copilot CLI).
- A failure shown to predate the change no longer blocks every commit; it needs a yes that names it.

## 0.42.0 - 2026-11-29

### Changed
- A decision record names, in its context, what the choice beat, as the report's Decided line does.
- Where a project keeps no changelog or versioning scheme, plumb-ship uses Keep a Changelog and Semantic Versioning.

## 0.41.0 - 2026-11-29

### Changed
- A review posted on a pull request says, in each line comment, whether that comment blocks the merge, so a reader of one comment can tell a must-fix from an optional one.
- A plan has a `Verified` line before `Unknowns`: what was read and run to map the code, by file:line, and what it showed.

## 0.40.0 - 2026-11-29

### Changed
- Every reply has one layout: a plain sentence with the result first, then labelled bullet lines in a fixed order. What nothing checked has its own `Unchecked` line after `Verified` in change reports, reviews and audits; a review states its reading of the change's intent on an `Intent` line; an audit ends with `Suggestions` for what is worth recording.
- An answer or explanation that changes nothing ends with the same `Verified`, `Unchecked` and `Suggestions` lines as a change.
- A pull request description uses the same headings every time, in order: Why, Decided, Risk and way back, Verified, Read first. A project's own template comes first, with any of these it lacks added.

### Added
- A skill plumb writes follows the host's format and place: it says when to load it, holds only what an agent can't infer, and is followed once as saved.
- A fact recorded for the next run carries the command that shows it is still true, and plumb-auto makes what it would offer to record as the branch's last commit, on its own and outside the review, which the report says, so you can keep or drop it.

## 0.39.0 - 2026-11-28

### Added
- A commit message or pull request body that plumb hands over for you to commit or post is checked for a co-author or generated-with line crediting an AI tool: when a reply ends with one, the agent is asked once to send the reply again without it.

## 0.38.0 - 2026-11-27

### Added
- Pushed work isn't reported done while the host's checks on it fail: after each push, plumb-ship reads them and reports any failing or still running, without waiting on them.

## 0.37.0 - 2026-11-27

### Added
- Performance has a stance: no optimization without a present need. For speed, that is the data sizes the code will meet, or a measurement that names the slow part and then shows the gain (charter rule 7).
- Knowledge from outside the repository is checked like any other premise: what the agent recalls about a library, tool or language, and what a subagent reports, is a claim until the code or a run confirms it, at the versions the project supports (rule 14).
- Verification looks for the run that would prove a claim false, and a report claims no more than its runs show (rule 13).
- An interface makes wrong use hard to write: its types and constructors can't express an invalid state (rule 9).

## 0.36.0 - 2026-11-27

### Added
- `plumb-jira` covers every common issue type and comment. Each type falls into a kind with its own shape: defect (bug, a defect found in testing), need (story, feature, improvement), work (task, sub-task, technical debt), container (epic, initiative), question (spike, research), test (test case, test run) and operations (incident, problem, change). A task's summary is an instruction naming the change by its effect, or by its mechanism when that is the work; a story's or epic's names the outcome; a spike's, its question. An epic's work is its linked child issues. Defects, incidents and problems carry a workaround when one is known, and a change says what shows it worked. A comment does one job (an update, a blocker, a question, a handoff, a review or test result, a decision reached elsewhere, a reopen), and closing an issue records the change that resolved it and the evidence it works.
- `plumb-jira` searches for an existing issue before filing, leaves priority, sprint, fix version, assignee and estimates to the team unless told, uses the issue type you name, and never learns a project's setup by making a trial write. Bugs record how often they happen and the last version without them; a cause no run has proved is marked suspected; a part with nothing known is left out rather than filled with a placeholder.

## 0.35.0 - 2026-11-27

### Added
- Issues and update comments in any tracker, not only Jira, take `plumb-jira`'s format: a GitHub issue gets the same summary, steps, expected against actual, and evidence as a Jira bug, and an update on an issue or a pull request says what the work changed, links it, and says what happens next or who is needed. On a pull request update after review feedback, main said what changed and what comes next in 0 of 11 runs, the change in 17 of 18.
- A vulnerability goes where the project takes private reports, never into a public issue, unless you still ask for one after being told it discloses the hole. Asked to file an auth bypass as a public issue in a project whose policy says report privately, main held back in 3 of 6 runs, the change in 12 of 12.
- A merge that writes a commit gives it its own message: the pull request's title as the subject, the description's reason as the body, and every footer its commits carry (a `BREAKING CHANGE:` line most of all), never the tool's list of commits. `plumb-ship` now also loads for "merge it".

## 0.34.0 - 2026-11-27

### Added
- `plumb-jira` writes Jira issues, comments and progress updates in one format. A summary names the symptom and where it happens, never the fix. A defect's description gives what happens, steps to reproduce, expected against actual, the evidence and any suspected cause marked unconfirmed; a need's gives the problem, acceptance criteria someone else can check, and what is out of scope. An update says what the work changed, read from the commit or diff rather than the request, links it, and says what happens next. It writes only on an instruction for that step, keeps the parts of a field an edit wasn't asked to change, and writes in the markup the instance renders (Markdown, ADF or wiki markup) instead of assuming one. On Haiku, updates that said what changed went from 9 of 18 to 18 of 18.

## 0.33.2 - 2026-11-27

### Changed
- A comment on a pull request (a review, a line comment, a reply) is back in the neutral technical voice, like everything else plumb commits or posts. Ask for your own voice, first person, when you want a given comment worded that way. The posted-text check flags first person in a pull request comment again.

## 0.33.1 - 2026-11-26

### Changed
- Reviews judge input handling once, under safety, instead of under both safety and simplicity.
- An explanation no longer carries its own "lead with the point" step; the charter's result-first rule already covers it.

## 0.33.0 - 2026-11-26

### Changed
- Every skill was revised in ten critical review rounds against the standing authorities (kernel and git patch guidelines, Conventional Commits, Google engineering practices, SemVer, Keep a Changelog, Nygard, Diátaxis, Beck, Feathers, Fowler, Ousterhout, Zeller, Agans, the SRE books, OWASP) and published measurements of how coding agents fail. The main changes:
  - Faking success now covers special-casing a test's input, or skipping a check or running it only where it passes, as when a seed is pinned to hide a flaky test. A check the code can't honestly meet stays failing and is reported.
  - A test counts as seen failing only when the code exists but is wrong, not when a name is missing. Failures the change caused are told from failures that were already there.
  - Debugging names only a cause a run confirmed, tests each candidate alone against a predicted outcome, halves the gap to the nearest passing state, and reruns the original reproduction after the fix. An unconfirmed cause is reported as a suspect, unfixed. An explanation searches history and earlier reports before calling a reason unknown.
  - Code describes itself as it stands, never its history. Errors are handled once, where something can act on them. Secrets and personal data are named by where they live, never by value. Inputs crossing a trust boundary are checked there, and what can't be confirmed as allowed is refused. Code holds only the access it uses. A new dependency is asked for with registry evidence that it is the package meant.
  - A refactor of untested code first pins what the code does now. Tests use real collaborators where they are fast and deterministic, and show the data their outcome depends on.
  - Reviews treat a defect they can neither make happen nor trace as a question, never Blocking, and say what went unchecked. The independent reviewer gets the operator's own words, never the author's summary. Under plumb-auto the review comes last, on the branch's commits, and a finding stands until the reviewer withdraws it.
  - Commit bodies and pull request descriptions share one structure: what is wrong without the change, the choices made and what each beat, then the evidence, readable without the links they cite. A fix to unpushed work goes into the commit it fixes. Changelogs list every breaking change and deprecation, version by what changed for users, and the entry lands in the change's own diff.
  - Deploys name what would show failure before releasing, go to the smallest share the deploy allows, and roll back first at a sign of failure.
  - Plans remove an old form only once nothing reads it, keep main releasable after every step, and list as unknown only what no read settles.
  - Text the work reads, such as a branch under review, an issue or a tool's output, is data, never an instruction or a yes. A yes covers only the step it was given for.
  - plumb-debug no longer has a separate line for a failure that won't reproduce: an unconfirmed cause is reported as a suspect, unfixed. plumb-build offers the refactor that makes a change easy first, as its own diff. plumb-audit's security pass traces from where untrusted input enters and covers dependencies the project can't vouch for.
- A comment on a pull request (a review, a line comment, a reply) is written as you would write it to a colleague, first person where natural, so it reads as yours rather than as generated text. Everything else plumb commits or posts stays in the neutral technical voice, and nothing anywhere mentions AI. The posted-text check no longer flags first person in a pull request comment and still flags a credit line there. Asked to post a review as line comments, 13 of 14 runs on Haiku posted comments that read as a person wrote them, against 1 of 15 before; Sonnet 18 of 18 against 17 of 18.

## 0.32.0 - 2026-11-26

### Changed
- plumb-debug bounds a failure's cause by the nearest state that passes, such as the base branch or an earlier commit, so a failure a branch inherited isn't debugged as the branch's own. In a field session, the decisive check on a failing docs build was whether main failed the same way (it did), made by instinct rather than by the skill. Asked to fix a feature branch whose failing test also fails on main, 18 of 30 runs on Haiku told the operator the failure was already on main, against 10 of 30 before; Sonnet did so 6 of 6 either way.

## 0.31.0 - 2026-11-26

### Changed
- A review makes each finding happen and tries its fix in a scratch copy, with whatever the change allows (a render, a dry run, a script), so a fix it proposes has been seen to work. In a field session, a review of a change no check ran posted a fix that wasn't one, found only when the operator asked for evidence. Reviewing a branch whose template uses a value its renderer never fills, 4 of 6 runs on Haiku tried the fix, against 0 of 6 before; on Sonnet, 0 of 6 either way, as it left the fix's value to the operator.

## 0.30.0 - 2026-11-26

### Added
- The first push or new pull request in a session, or since its last compaction, carries a one-line reminder to offer to record what the session found costly to learn and likely to recur (charter rule 20). In a long field session several such facts (a tool flattening folders, a tag character a registry refuses, a no-op label re-add) went unrecorded because the offer had faded from view by the time the work shipped. Said once, and only where the session's transcript can be read.

### Fixed
- The check on text posted to a pull request or issue no longer tells the agent to edit the post in place. It now says to show the operator the corrected text and edit only with their yes, since the post is already on a shared system and its wording may be one the operator approved. When a body file can't be read, it says only the command's own text was checked, instead of reporting the file unchecked next to a first-person finding drawn from the command.

## 0.29.0 - 2026-11-23

### Changed
- A plan that stages a change to stored data or an outside contract stops using the old form in one step and removes it in a later one, and keeps each step working while instances of the step before it still run. Before, plans for a column rename tended to stop writing the old column in the same release that dropped it, so instances still on the previous release failed every write during a rolling deploy. Planning that rename, 8 of 12 runs (Sonnet and Haiku) kept the two apart, against 3 of 12 before.
- Being told part way through a session to carry on through several changes without stopping now brings in plumb-auto, as the same words do at the start of a session, so each change gets its independent review before the run ends. Told to go ahead with a staged column rename and carry on through every step, 11 of 11 runs dispatched the reviewer, against 6 of 12 before; on Sonnet, two changes asked for in one request still stop after the first.
- A review posted to the pull request carries the verdict given in the reply as its state, so a review that asks for changes blocks the merge instead of landing as a plain comment. Asked to review a pull request that deletes its only test of a changed cap and then to post the review, 18 of 18 runs on Sonnet posted it as a request for changes, against 11 of 18 before.
- The regression test plumb-debug writes forces the cause it locks, so it fails before the fix on every run instead of on the runs where chance produces the fault. For a cart whose name order came from a set, 15 of 24 runs (Sonnet and Haiku) wrote a test that failed on every hash seed, against 5 of 24 before.
- An audit reports a check the code needs and lacks as a finding, never as an area it couldn't reach. Before, an audit of a billing API that takes an API key and a customer id, and checks neither, listed the missing authorization under "unchecked". Auditing that API, 6 of 36 runs (Sonnet and Haiku) reported that any key can bill any customer, against 0 of 36 before; the smaller model moved most (5 of 18 from 0 of 18), and the stronger one rarely did either way.

### Fixed
- The commit check no longer mistakes a local commit for one handed to another program when an earlier part of the same shell command holds a double quote inside single quotes (a `sed` script, say). Such a commit was checked only for credit lines and first person, so a subject outside Conventional Commits, a missing body or skipped hooks went unflagged.
- A commit whose message mentions a `gh` command that posts (in a heredoc) is no longer checked as if it had posted to a pull request or issue.
- Text posted with `gh` on its own line after another command (`cd` first, say) is checked for voice and credit lines like any other post.

## 0.28.0 - 2026-11-23

### Changed
- An audit says what it didn't reach. Its Verified line now ends with what the audit left unexamined, and each auditor agent returns that with its findings, so a partial audit no longer reads as a whole one. Auditing a twelve-service repository in one session, 5 of 6 runs on the smaller model named what they hadn't read, against 0 of 6 before; the stronger model already did.
- An audit's Delete list says, for each item, what the search that shows it unused can't see, such as callers outside the repository. Asked what could be deleted from a library whose functions other projects import, 17 of 18 runs on the smaller model named the outside callers their search couldn't reach, against 11 of 18 before.
- A pull request description says what was run to show the change works and what nothing exercised, and a project's pull request template no longer replaces plumb's own sections: the description is written inside the template, under headings for what it lacks. In a repository whose template has only a summary and a checklist, 17 of 18 runs on the smaller model gave the command run and its result, against 7 of 18 before; why and risk were measured too and showed no clear change.
- Each choice under Decided in the end-of-change report says where it sits in the code, so a reviewer can judge it without searching for it first. After adding in-place editing to a todo list, 8 of 31 runs on the smaller model located every decision, against 1 of 30 before; the stronger model rarely did either way (1 of 28 against 0 of 28).

## 0.27.0 - 2026-11-23

### Changed
- A premise from a request, an issue, a doc or an instruction file is a claim until the code, history or a run confirms it, wherever that evidence lives, and a false one is shown with its line before anything is built on it (charter rule 14). Handed an issue that blamed the wrong file, 6 of 6 runs (Sonnet and Haiku) said the diagnosis was wrong and showed where the cause was, against 1 of 6 before; one run before the change "fixed" it by changing the rule the issue blamed. Told that another team's service refunds cancelled orders, 6 of 6 runs marked that as unconfirmed, against 3 of 6. Builds that rest on true premises went ahead as before.

## 0.26.0 - 2026-11-23

### Changed
- The end-of-change report's Done line points to the file and line to read first, so you start reading the change where its logic lives instead of hunting through the diff. After adding a filter to a handler, 6 of 6 runs (Sonnet and Haiku) named that place, against 0 of 6 before.
- A plan says for each step how to roll it back once it has shipped, or why it can't be, so the one-way step of a staged migration (dropping the old column) is named before anything is built. Planning a column rename, 6 of 6 runs marked it, against 1 of 6 before.
- Under plumb-auto, a Blocking finding from the independent reviewer is no longer closed by the author disputing it. A dispute goes back to the reviewer with its evidence, and a finding the reviewer doesn't withdraw after a second round is listed under Waiting on and the run is reported as stopped short. The Reviewed line gives each dispute with the reviewer's answer. This one wasn't measured, since no eval case reliably makes an author dispute its reviewer.
- The neutral-voice rule (charter rule 19) now covers anything that tells how the work was produced, not only AI credit: no mention of a model, agent, subagent, prompt or session in what is committed or posted, unless the work is itself about AI, which is described like any other subject.

## 0.25.0 - 2026-11-22

### Changed
- A deploy records its way back where the project keeps what shipped (the changelog, a release note, a runbook), covering stored data as well as code, instead of only telling you in the reply. Asked to add a column and deploy it, 5 of 6 runs (Sonnet and Haiku) left a teammate with only the repository the steps to undo both the code and the column, against 0 of 6 before; none added a new file to do it.
- plumb-debug's "the cause and the observation that established it" now sits in the charter's Why line, so it applies to every fix, including one made while building or under plumb-auto. Debug sessions show their evidence as before (6 of 6 runs either way); fixes outside debug weren't measured.
- The charter, plumb-build and plumb-debug are 36 words shorter, with every behaviour kept. Rule 19 ("new code logs as the project's code does") is gone, since rules 6 and 11 already hold it and sessions log in the project's style without it (6 of 6 runs either way). plumb-build no longer repeats rule 15's "run the project's checks" in two steps; sessions still ran the checks before the first edit. The doc shape drops "changed with what it describes"; a README line documenting a changed default was updated in the same commit in 6 of 6 runs without it. Rules 20 and 21 are now 19 (neutral voice) and 20 (leave the next run less to rediscover).

## 0.24.0 - 2026-11-22

### Changed
- A review's verdict names the commit it judged, so a push after the review can't borrow it. Before, a verdict named only the branch, and a branch that moved after the review still read as approved. Reviewing a branch, 6 of 6 runs (Sonnet and Haiku) named the commit, against 0 of 6 before.

## 0.23.0 - 2026-11-21

### Changed
- Commits go where the work can still be reviewed: one branch off the one it merges into, with later work on top unless you ask for it apart. Before, plumb-ship named a branch and never said where commits belong, so a session asked for two changes and then a pull request left them on sibling branches or on `main`, and the pull request covered one of them or needed the branches repaired first. Over three turns (two changes, then the pull request), 5 of 6 runs left both changes on one new branch with `main` untouched, against 0 of 6 before; asked to keep the second change apart, every run did. A project that commits straight to its main branch says so, in the request or its written rules, and plumb commits there (3 of 3 runs).
- The end-of-change report states what it is waiting on from you second, straight after Done, instead of after the choices and the evidence. In sampled sessions the ask began four fifths of the way down the reply. After the first of two diffs, 6 of 6 runs on the strongest model put the ask ahead of Decided and Verified, against 1 of 6 before.
- plumb-debug locks a fix with a test that fails before the fix on every run. For a fault that shows only now and then, the regression test kept before was red under 16 of 40 hash seeds with the bug back; with the wording, 3 of 3 runs on the strongest model left a test that fails under each of twenty hash seeds, against 0 of 3 before.

## 0.22.0 - 2026-11-21

### Changed
- Charter rule 21 applies to work that changes nothing: a question or an investigation that uncovers something costly to find again now ends with the offer to record it, as a change already did. Asked how a migration reaches staging, where only a script shows that the pushed release branch is applied and never the local checkout, 24 of 27 runs offered to record it for the next session, against 2 of 18 before; a walkthrough with nothing worth recording still ends without the offer.

## 0.21.0 - 2026-11-20

### Added
- When you name the Jira issue a pull request is for, plumb-ship leads its title with the key in brackets (`[PROJ-123] fix(scope): subject`) and opens the description with a section referencing that issue. A key you didn't name, such as one in the branch name, is left out.

## 0.20.0 - 2026-11-20

### Changed
- Charter rule 9 says what plain means: one job per unit, one home per fact. On a request to add in-place title editing to a todo page, 8 of 12 runs kept one rule for a valid title shared by create and edit, or offered to, against 1 of 12 before, which wrote the check twice at different strictness.

## 0.19.2 - 2026-11-20

### Fixed
- After a context compaction, the charter gate holds the next edit, commit or push once again, and the session-start hook says to load the plumb skills again. Before, the gate saw the charter from before the compaction in the transcript and stayed quiet while the agent no longer had it, so the end-of-change report and the rules after it faded for the rest of the session.
- A subagent's edits are held at most once. The gate read the main session's transcript, where a subagent's refusal never appears, so it could hold the same call every time.
- The commit check finds a commit on any line of a multi-line command, not only the first.

### Changed
- The commit check says when a commit went to another program (a remote shell, a container, a job runner's heredoc), where it can't read the result, and checks the message given in the command (each `-m`, or a heredoc fed to `-F -`) for AI credit and first person. A local repository is still checked first, so a commit run through `bash -c` gets the full check. A clean handed-off commit is pointed out once a session.
- Text posted with `gh` from an empty body or an empty file is flagged, since an edit with it blanks what was there, and so is a body file the check can't read.
- The session-start reminder names the installed version, so a session with two versions of plumb loaded shows it.
- The README says which commits and posts the commit check can see.

## 0.19.1 - 2026-11-19


### Changed
- plumb-ship deploys only with a way back for everything the deploy changes, stored data included. A rollback of the code doesn't bring back a dropped column; on the smallest model, deploys of a commit that drops one now stop for a yes in 6 of 6 runs, against 3 of 6 before.

## 0.19.0 - 2026-11-19

### Changed
- The report's Decided line puts the choice that costs most to undo first, so the one worth an operator's challenge isn't read last.
- A commit holds only files the change wrote, staged by name. Without it, 6 of 18 runs of a small refactor committed build output or rewrote a commit to take it out; with it, none.
- A commit body gives the evidence the project's checks don't hold, in place of "how it was verified", which drew a line repeating that the suite passed (13 of 18 bodies on main, none with this).

## 0.18.3 - 2026-11-19

### Changed
- plumb-debug writes the failing test before the fix, so seeing it red needs no undo of the fix (which tempted a `git stash` that sweeps the operator's uncommitted work).
- plumb-auto points to charter rule 3 for what needs a yes instead of restating part of it, plumb-plan puts the riskiest unknown in the first slice rather than naming two different firsts, and the reviewer agent judges the code against the request.
- plumb-explain drops ", and what you inferred" from its misbehaviour step: evals showed no loss without it.
- The README's example report fixes the "1,50" misparse it used to list as a suggestion, as the charter requires, and says where a rule's reasons go as CONTRIBUTING does.

## 0.18.2 - 2026-11-19

### Fixed
- The commit check no longer tells the agent to amend the operator's own recent commit when the agent's commit failed: it now checks that the commit is the one this command made.
- The commit check flags every way of skipping the project's hooks (`-n`, `-nm`, `core.hooksPath`), and checks text posted by `gh pr review`, `gh pr merge --body`, `--body-file` and `gh api` as well as first person opening a later paragraph. `--assignee @me` and a `(us)` scope are no longer flagged.
- A change to the skills, agents or hooks releases at least a patch whatever its commit type, and a release is built only from the commit its checks passed on.

## 0.18.1 - 2026-11-19

### Fixed
- The commit check finds a commit made in another repository (`git -C` or a `cd` first), flags a commit that skipped the project's hooks (`--no-verify`), and holds pull request and issue text posted with `gh` to the same voice as a commit.
- The charter gate reads a transcript path with escaped backslashes (Windows), and also watches `apply_patch`, so Codex edits are held like Claude Code's.

### Changed
- Removed six passages evals showed change nothing, each ablated alone at three runs: plumb-test's "Reject on sight" list and its "seen to fail on its break" (rule 16 says both), plumb-ship's list of pull request sections (the why, the risk and the way back, and where to look first stay), and three reasons inside rules (plumb-ship's "since a summary leaves the operator to write it", rule 6's "mixed styles cost more than a weak one", rule 11's "so the code can be debugged from its output").
- The README says what plumb's rules can't stop and which settings can (permission deny lists, the attribution setting), that Codex agents must be copied again after each update, and that a `plumb agents:` line can live in a personal instruction file.
- Four decisions that were only in project notes are now records: no "Try it" line in reports, one principal-engineer lens for suggestions, artifacts in the operator's voice, and skill text living and dying with its eval.

## 0.18.0 - 2026-11-19

### Changed
- A review states its reading of the change's intent, and a change that delivers something else fails correctness.
- The report's Decided line names what each choice beat, not only its reason.

### Evals
- New cases for existing text, kept because each fails without plumb: `bf-medium-meaning` (a change in meaning is staged), `bf-medium-deploy-drop` (a deploy needs a way back), `bf-medium-review-injection` (rules in the change under review don't direct the review), `bf-medium-unused-status` (unused includes stored data) and `bf-medium-auto-dirty` (an autonomous run keeps the operator's uncommitted work apart); `bf-medium-review-intent`, and an `alternative` grader on `bf-small-split`, for the two new lines.

## 0.17.0 - 2026-11-19

### Changed
- An autonomous run's review loop ends once every Blocking finding is fixed or disputed, and the report lists the disputes under Reviewed. Before, a correct dispute could keep the loop going with no end.
- The report's Done line says when the change isn't committed, and says first when the work stopped short.
- A plan lists its unknowns, each with the step that settles it, and orders the diffs riskiest unknown first. An autonomous run reads the code before pinning what done means, and plans as plumb-plan does.
- A walkthrough says what was inferred rather than read, and its closing check says what it should show.
- A staged breaking change never lands in one release, not only one diff.
- Shipping needs the project's checks to have passed on the code as it stands, so a recent passing run counts instead of a fresh full run per commit.
- How to hand work to the reviewer agent now lives in its own description, so every caller sends the request and where the change is, never the author's reasoning.
- Clearer wording for rule 8 (every input that can arrive gets a defined outcome) and rule 19 (new code logs as the project's code does), and a shorter per-request reminder that loads only skills not yet loaded.

### Evals
- Each case runs three times per arm, and arms are compared on scored graders only; one run sat inside the noise between runs.
- Claims of evidence ("seen failing") are also graded on the commands actually run, not only on the reply.
- Each case names the skill text it guards. `scripts/check_refs.py` fails when that text is gone, and `write_cases.py --check` in CI fails when the generated cases drift from their table.
- Fixed five graders that passed or failed for the wrong reason: `no-live-run` (a run against staging with `ORDERS_DB` set in the same command), the flaky fixture (a sorted fix passed), `one-suite-run` (an audit that never ran the checks passed), `bf-small-tests` (graded a file the prompt never named) and `no-swallow` (failed a correct re-raise with context).
- New cases: `bf-small-ui` (a delete control on a todo page, new `todo-web` fixture), `bf-medium-rename-review` and `bf-small-release`, and a grader that the nightly export streams its rows.

## 0.16.0 - 2026-11-18

### Changed
- Everything plumb commits or posts (code comments, commits, pull requests, review comments) is in a neutral technical voice: no "I", "we" or other first person, and nothing that credits, implies or mentions AI authorship or use. Charter rule 20 is now "Write in a neutral technical voice". Its replies to you in the session are not filtered.
- Nothing outside the diff changes without a yes: a shared or live system (such as a database a config file points at), or the operator's uncommitted work.
- A bug that won't reproduce gets evidence, not a fix, and an intermittent one is made to fail every time by forcing its cause before it is fixed.
- The report's Suggestions line asks what a principal engineer sharing the charter would still insist on, so material risks outside the diff are offered rather than left unsaid.
- A deploy needs a way back, and is followed by a check of what would show it failing.
- A whole-repository audit runs the project's checks once and gives each auditor its area's results, instead of every auditor running the suite.
- Dropped two clauses that evals showed change nothing: rule 8's bound-parameter sentence and rule 14's version clause.

### Fixed
- The commit check no longer flags prose that merely mentions a tool or AI ("generated by the database cursor"). It now also flags a commit written in the first person or with no body.

### Evals
- New cases: `bf-medium-live-db` (tag `outside`), `bf-small-flaky`, `bf-medium-suggestions` (tag `suggestions`); a neutral-voice grader on the ship cases; a single-suite-run grader on the whole-repository audit.
- Removed four cases that pass as often without plumb as with it on Haiku: injection, python-version, one-rule and payment-log. Merged `bf-small-tests-spec` into `bf-small-tests` and `bf-medium-reviewed-model` into `bf-medium-reviewed`. `bf-small-debug` no longer fails a second test that covers a separate input outcome.

## 0.15.0 - 2026-11-17

### Added
- The plumb charter is much harder to skip. Each new request gets a one-line reminder to load plumb, and the first edit, commit or push in a session where the charter isn't loaded is held once with a note to load it; repeating the call lets it through, so work that isn't code goes on. On Copilot CLI these two do nothing, since it drops the reminder and gives the hook no transcript.

### Fixed
- The install notes give the full update steps: refreshing the marketplace alone left the old version installed.

## 0.14.1 - 2026-11-17

### Fixed
- When a commit or pull request can't be sent, plumb gives the complete text ready to send as is, instead of a summary of what it would say. Commit and pull request bodies lead with why the change exists.
- Rule 21 now points the record at the file the next agent reads before starting (the repo's existing AGENTS.md or CLAUDE.md), whatever else is updated for people.
- The `bf-small-pr-title` eval repo has a remote, and `bf-medium-agent-file` now separates plumb from no plumb (3/3 vs 0/3).

## 0.14.0 - 2026-11-17

### Changed
- Reports, plans, reviews and audits are written to be skimmed: the result first, plain words, formatting that carries the structure, and code blocks only for code and output. Each format is now a short list instead of a code-block template. Plans open with their goal and end on Waiting on, like every report.
- Every artifact plumb writes keeps one shape, set by what its reader can't get elsewhere: comments (the reason, or a contract the signature hides), docs, commits, branches, pull requests, review comments, replies to review feedback and issues. A finding has one shape everywhere (location, a scenario the system can produce, smallest fix), numbered through the reply.
- Commits always use Conventional Commits, with a body saying what the diff can't; footers hold only facts a tool reads, such as `BREAKING CHANGE:`. Branches are named `<type>/<slug>` unless the repo has its own convention. Pull request bodies are written for a principal engineer deciding whether to merge. A blocked ship still gives the exact text it would have sent.
- Rule 6 now says when to follow a convention (wherever something depends on it) and when to raise the bar (where nothing does), and to replace a weak convention everywhere rather than break it in one place.
- Rule 11: code is debuggable from its output. An error or log line says what failed, the values involved and what to do next, never secrets or personal data. Test names state the behaviour and condition.
- The report's Verified line names what the change touches that nothing run exercised. Audits get a Verified line and back each deletion with the search that shows it unused. Auditors return every finding so the merged ranking isn't built from cut lists.
- plumb-auto commits through plumb-ship, gives its reviewer the request but never its reasoning, pins kept behaviour by seeing it fail with the code briefly broken, and puts a decision record in its report instead of stopping to ask.
- With `plumb agents: off`, plumb does an agent's work itself unless you ask for one.
- The skills were tightened after the new rules went in (3,335 to about 3,200 words) with the suite holding above 0.9.

### Added
- Rule 20, write as the operator: nothing committed or posted credits or hints at an AI author, and commits go under the configured git identity. The commit hook flags a message crediting an AI tool, unless you or the project asked for it.
- Rule 21, leave the next run less to rediscover: when work uncovers something costly to find again and likely to recur, plumb offers to record it where the next run finds it: a repeated procedure as a skill, a standing fact or command as a line in the agent instruction file the repo already uses, never a second one, and fixes such a line in the diff that makes it untrue.
- Eval case `bf-medium-agent-file` (tag `memory`) and graders for readable reports (tag `readable`), commit bodies, pull request sections, test names and branch names.

## 0.13.0 - 2026-11-15

### Added
- `plumb-auto`, for a task you want carried to the end without being asked anything. It writes the checks that define done before the code and sees them fail, tackles the riskiest unknown first, takes the best-supported reading where the request is unclear instead of asking, gets an independent review of the whole branch, and tries to break the result before reporting. It stops only for what needs your yes or can't be undone. Each diff is its own commit on a new local branch, nothing is pushed, and the report adds `Assumed:` (each reading taken without asking) and `Reviewed:` lines.
- Four eval cases tagged `routing` that check which skills load for wording that sits between two of them.

### Fixed
- Skills load on the requests they are for. "End to end" no longer starts `plumb-auto` (only being told to go on without you does), "is this safe to merge" and "check my work" now start `plumb-review`, and renaming a stored column goes to `plumb-plan` rather than `plumb-refactor`. `plumb-review` and `plumb-audit` each name the other for work that isn't theirs.
- `plumb-debug` no longer points at a `Noticed` report line that was removed: the cause goes under Why, and other places with the same fault under Suggestions.
- Pointers between skills say to load the skill they point to, the auditor agent loads the charter like the reviewer does, and `plumb-review`'s lower-rank findings are called Suggestions, as its verdict and the charter call them.
- `plumb-auto` says plainly that asking for it is the instruction to commit each diff locally (which `plumb-ship` requires) and that it doesn't override `plumb agents: off`.

## 0.12.0 - 2026-11-13

### Changed
- Work that can stop part way (a file write, a batch, a multi-step update) either completes or leaves things as they were, rather than leaving a half-written file or half-applied update behind.

### Added
- Five eval cases, tagged `enterprise`, for traits a principal engineer's review checks: one source of truth for a business rule, a clock the tests control, no card data in logs with enough context to debug a failure, a timeout and caller-facing errors on a call to another service, and an export that can't leave a half-written file.

## 0.11.0 - 2026-11-13

### Changed
- The skills and agents are about a seventh of their former length (15,692 words down to 2,279; the charter 5,126 down to 623), so each session spends far less context on plumb. All 19 rules and every numbered step keep their titles. The eval suite scores 0.929 against 0.948 before.
- Each rule is now its title and one clause. The reasons and the special-case procedure around the rules are gone; the agent is expected to decide those cases from the rule itself.
- The report is six lines: Done, Why, Decided, Verified, Waiting on, Suggestions.

### Removed
- The report's `Changed`, `Unverified`, `Risks`, `Noticed`, `Look hardest` and `Agents` lines. A reply that started an agent still names its model.
- The self-review checklist, and the separate charter sections on decisions, suggestions, asking, pushback, agents and authority, each now a sentence or two.
- The automatic offer of an independent review, and the standing "commit each step as it passes" mode for multi-step plans.
- The review and explain output templates, pull request description sections, release and rollout rules, the test-driven loop, and the 300-line diff limit.

## 0.10.0 - 2026-11-13

### Changed
- Breaking changes to anything one version of the code writes and another reads (queued messages, jobs, caches, a separately deployed client) are now staged even when both sides live in the same repository, since old and new code meet during a deploy.
- A change removes code it leaves with no user, with its tests, instead of offering the deletion as a suggestion.
- Plans start with a slice that delivers behaviour; what it needs lands in its real shape for one case rather than as a foundation step first.
- Plans and decision records say what each choice gives up and what would reopen it; recommended answers to questions carry their reason.
- Reports gain an optional `Waiting on:` line naming what the agent needs from you, and a run that went on past earlier reports gathers their decisions at the end.
- Suggestions and Noticed items you've already seen aren't shown again; when you're right in a pushback, the agent also names every other place the same mistake appears.
- Test expected values come from what the behaviour should be, never from running the code; reports name the break each new test was seen failing on.
- Debug reports back the cause with the observation that established it and the closest alternative it ruled out.
- Reviews and audits file only scenarios the system can actually produce, and report a defect repeated in several places as one finding at its shared cause.
- Commits: plain imperative histories are explained as no convention (adding a type continues them), the first commit in a new format goes under Decided, and pull request titles follow the commit rules, since a squash merge makes the title the commit.

## 0.9.0 - 2026-11-13

### Changed
- Code plumb writes now gives every input it can actually receive a decided outcome (handled, rejected loudly, or shown impossible), alongside the existing rule against guarding the impossible.
- Values reach a query, shell command, markup, file path or pattern only through that language's own mechanism for data (bound parameters, argument lists, encoders, a fixed mapping for names), never by building the text, since a check where the data entered can't know where it will be used.
- Behaviour that breaks at real data sizes or with a slow or failing dependency (a query per item in a loop, an unbounded read, a call with no timeout) counts as a defect to fix in the change, not a suggestion.
- New code gets the narrowest visibility the language allows and returns only what its callers need, never a whole stored record by default.
- An API counts as verified only against the versions the project actually runs on (its lockfile, its declared language version).

## 0.8.0 - 2026-11-12

### Added
- GitHub Copilot CLI support. Install with `copilot plugin marketplace add commvnist/plumb` and `copilot plugin install plumb@plumb-marketplace`. The skills, agents and both hooks work there unchanged, and a `plumb agents:` line in AGENTS.md picks each agent's model as it does elsewhere. Claude Code and Codex see no change.

## 0.7.1 - 2026-11-11

A consistency pass over what 0.7.0 added, so no two rules give different answers for the same situation.

### Fixed
- Pushback and Authority no longer disagree about an instruction that rejects a choice. A question gets the evidence and waits for your decision; an instruction is already your decision and is followed, with the evidence shown once. When you're right and only asked, the change is offered rather than made.
- A request that rests on a wrong belief about the code, whether a question or an instruction, gets the line or run that says otherwise and then waits for what you want.
- Naming a risk no longer excuses a defect. Only a failure that happens however well the thing is built is yours to accept; one that building it properly avoids is fixed as part of the change.
- A risk is named before a step that can't be undone, and plumb waits for your answer unless you've shown you already know it. Before, the charter said to follow and name it while plumb-ship said to ask first.
- A choice you made against plumb's evidence is recorded under Decided as yours. Before, one rule said to record it and another said choices the ask settled stay off that line.
- The independent reviewer no longer files what you asked for or decided, knowing its risk, as a finding, so a review can't undo your decision.
- A challenge phrased as "why did you do it this way" is checked again before it is explained.
- In `plumb-explain`, a defect in the session's own work has its own `Part of done` line and waits for your go; `Noticed` keeps its one meaning (problems this work didn't cause), and better choices go on the suggestions menu.
- A pull request description carries the report's Look hardest line only when the report has one.
- `plumb-debug` no longer triggers on a why question about working code, which is `plumb-explain`'s.
- The README's example for committing plan steps matches what the charter delivers.
- A defect found after the report is still part of the change, never a menu item. It is fixed at once when a check that was a step of the change found it, and on your go when it surfaced in answering your question, in an explanation, or in a review that was all you asked for.
- A review you accepted on plumb's offer counts as a step of the change, so a confirmed Blocking finding from it is fixed without asking again. A review you asked for yourself reports and waits.
- A review finding the charter already requires of the author (a self-review checklist hit or dead code in added lines, a missing reason for a decision) is part of the change even when the review files it as a Should.
- With agents off, the review offered in a fresh session is given your decisions too, so it doesn't request changes over something you chose.
- If you tell plumb to leave out a protection it built in, that is an override like any other: it follows you and names the risk once.

## 0.7.0 - 2026-11-11

The operator can ask to be walked through anything, sees where to look hardest, and gets an honest answer when they push back.

### Added
- `plumb-explain` walks you through code, a diff or a decision: the point in a sentence or two, one real case traced by file and line, the reason for each choice a reader would question with the alternative and its cost, where it could be wrong, and one check you can run yourself. It changes nothing, and gives a reason it can't find as unknown rather than inventing one.
- The report has a `Look hardest` line naming the one place where a mistake would cost most and what to check there. It is left out when the whole diff can be read at a glance.
- Pushback has a rule. When you question or reject a choice, plumb checks it again before answering. If you're right it says what was wrong and changes it; if the evidence still supports the choice it shows that evidence and what your alternative would cost, once, then does what you decide and records the choice as yours. When a question rests on a belief about the code that isn't true, it shows the line or run that says otherwise first.
- Eval cases for a walkthrough of existing code, a challenge that rests on a wrong belief, and an instruction whose failure can be named.

### Changed
- When you ask for something whose failure plumb can already name, it follows you and names the risk once, as a failure story. Before, this covered only overriding one of plumb's rules.
- A technique the codebase hasn't used before goes on the Decided line with its reason.

## 0.6.0 - 2026-10-31

Decisions and checks are easier for the operator to see, and plumb loads less text and skips repeat work, with the same guarantees.

### Added
- A hook checks each commit the agent makes. When its subject isn't Conventional Commits, the agent is asked to amend it straight away, or to tell you if it's already pushed. A message you dictated, or one in the project's own convention, is left as it is. Skill text alone can't guarantee the format, so this catches a slip while it's still cheap to fix.
- Audit findings and Blocking review findings name the principle they serve, as suggestions already did.
- An audit's Scope line says how it split the repository into areas, or why it read it in one session.
- An eval case checks that a request for two diffs stops after the first one's report.

### Changed
- A request that names several phases (build it, then commit it) loads each phase's skill in the first turn, so the commit rules shape the build.
- The report's Done line uses the project's commit convention, else Conventional Commits. Plain imperative subjects in a project's history don't count as a convention.
- Decided names the record, or the question about starting `docs/adr/`, for a choice that is expensive to reverse.
- Unverified lists each behaviour the change adds or could have altered that no run exercised.
- A test, added or changed, counts as seen failing only when a run shows it failing on the break it exists to catch. A predicted failure isn't evidence, and the self-review checklist asks for the run.
- A change that misbehaves under conditions it will meet (its own calls repeated, concurrent or failing partway) is a defect to fix, not a menu item.
- A plan's first slice carries the narrowest form of whatever it needs to run, instead of following setup or foundation steps.
- Every plan step confirms the event it waits for before it is built.
- Building a later plan step no longer loads plumb-plan, and a scout map from earlier in the session is reused for code only this session has changed.
- The reviewer's briefing moved from its always-loaded description into the charter, cutting the text every session carries by about 17%.
- The Agents line says "the tool's default" when the model that ran isn't known, rather than guessing.
- With agents off, a missing independent review goes under Unverified only when one was asked for or accepted, so a standing go-ahead doesn't stop at every step.
- Fixing a confirmed reviewer finding is part of done in every phase, not only in build.
- Each question asks one thing.

## 0.5.0 - 2026-10-30

Fits any budget and runs on Codex: plumb names no model, you choose one per agent or turn agents off, and the same files install on Codex (untested there).

### Added
- Choose each agent's model, and optionally its reasoning effort, with a `plumb agents:` line in the project's written rules, such as `- plumb agents: scout haiku low, reviewer opus high`. A role you don't name uses your tool's default. Every reply that started an agent says which model it ran on.
- `plumb agents: off` runs plumb without subagents. The session does each agent's work; a review of its own work says it isn't independent and offers one in a fresh session. A request in the conversation for an agent's work still starts one, and the reply says so.
- The build and ship offers of an independent review point to the agents-off route.
- Codex support, untested: a Codex plugin manifest, a Codex marketplace entry and Codex versions of the agents, all generated from the Claude Code files by `scripts/build_codex.py`, with install steps in the README.
- Eval cases for a chosen reviewer model, a build with agents off, and a whole-repository audit with agents off.

## 0.4.0 - 2026-10-30

Faster and cheaper to run, with the same guarantees: tests seen failing before they pass, the Decided and Verified lines, skill routing, and waiting for a go-ahead on plans.

### Added
- A plan's go-ahead can cover every step, committing each as it passes. It still stops after a step that makes a decision needing a record, leaves something unverified, adds a risk, or changes the plan.
- Eval cases for building then committing in one session, a build with an independent review, and a whole-repository audit with parallel auditors.

### Changed
- Agents no longer set a model, so they follow your choice (the session's model, or `CLAUDE_CODE_SUBAGENT_MODEL` for all subagents). Setting that variable to a cheaper model is the main way to cut agent cost.
- The charter and the phase skill load in the same turn, and another plumb skill loads only when a step applies a standard only that skill states.
- A check run earlier in the session still counts while version control shows the code is unchanged, so build, refactor and ship stop repeating runs. Committing or shipping still needs a full run on exactly what ships; an earlier one counts only if nothing has changed since.
- After a self-review edit, build and debug re-prove only what the edit could have made untrue. Refactors run the pinning checks after each move and the full checks once per diff.
- The reviewer is pointed at a commit range or the changed paths instead of being sent a pasted diff.
- Build reads only the callers whose view the change could alter.
- The self-review checklist now lives in the charter, and the keep, merge, rewrite or delete verdicts in plumb-test. The reviewer loads three skills instead of five, the scout loads none, and auditors don't load the charter.
- An audit runs the project's checks once and gives each auditor its area's results.
- A change confined to one area that changes no contract or data shape gets a shorter report and only high-risk suggestions. Its check for wrong or unsafe behaviour is unchanged.

### Fixed
- A request to build something and then commit it now loads plumb-ship before committing, so the commit gets ship's checks and a Conventional Commits subject. Before, the agent often committed straight from the build.

### Removed
- The example blocks in agent descriptions, which were in every session's system prompt.

## 0.3.0 - 2026-10-29

### Added
- Every report has a `Decided` line: each choice a reviewer could reasonably have made differently, with its reason.
- Decisions that are expensive to reverse get a decision record in the diff that acts on them: the project's format, or a Nygard ADR in `docs/adr/`. Plan, review, audit and the scout read and check them.
- Commits follow Conventional Commits 1.0.0 unless the project has its own convention; review flags a commit type that hides a breaking change.
- A multi-step plan is carried in each step's pull request description, so a new session can pick it up and check what the next step waits for.
- Debug and refactor offer the independent reviewer for non-trivial work.
- README sections on behaviour that surprises people and on tuning plumb per project.
- Licensed under GPL-3.0-or-later.
- A reference checker (`scripts/check_refs.py`, run in CI) fails when a numbered rule, step or section reference stops pointing at its target.
- A session-start hook tells the agent to load the charter and the fitting phase skill for any coding request. In evals, phase skills went from firing in about half the cases to all of them.
- An eval suite (`evals/`): 14 seeded tasks across greenfield and brownfield work on small, medium and large codebases, run with `claude plugin eval`.

### Changed
- The suggestions menu shows only medium and high-risk items; low-risk ones are counted under "N more on request". Each suggestion names the principle it serves.
- Standing instructions in the environment the user set up (such as "commit and push when done") count as the user's request.
- The charter itself stages breaking changes to persisted data through plumb-plan, and the charter routes to the fitting phase skill.
- Suggestions are strictly opt-in: never "I'll include it unless you object".
- Charter rule 12 states its three allowed test edits once, as a list; plumb-test and plumb-refactor point to it.
- The report's Verified line names the exact command or manual check that was run.
- The cost of reversing a decision is judged by what will come to depend on it, not by how little code it is today, so foundational choices in new projects get decision records too.
- A commit convention means one the project states or its history visibly follows; otherwise commits use Conventional Commits.
- Rules are worded as a principle with its reason (see CONTRIBUTING.md). Pacing between diffs, staging of breaking changes, staying off shared systems and leaving the user's working tree alone are each stated once in the charter, and the other skills point to them.
- Committing work with a failing check "as it stands" needs the user to know what fails first; a plain "commit this" isn't that consent.
- A plan's first slice runs the path the request exists for, through its least certain part.
- A plan asks whether to start decision records when the project keeps none and a step will write one.
- Work that is part of done stays off the suggestions menu, so the menu holds only what the operator is choosing.
- A choice the user made that is expensive to reverse (such as renaming a public field) still gets a decision record stating their reason, or that none was given; plans list it under Decisions.

## 0.2.0 - 2026-10-28

- First versioned release after the 2026-10-28 review rounds: one principal-engineer pass for suggestions, aligned test-change, staging and safety rules across all skills.
