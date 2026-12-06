# How plumb's skill text is written (rebuild of 2026-12-06)

The rewritten charter is plumb/skills/plumb/SKILL.md in /home/user/plumb (read it whole first: it is the model for tone and the source of every shared rule). The old text of any file is `git -C /home/user/plumb show origin/main:<path>`.

## The bar
Each skill is judged by two readers. A principal engineer reading what an agent produces with it finds nothing to correct. An operator reading the skill understands every sentence on first reading and can tell what each step protects.

## Form
- Frontmatter: keep `name` exactly. Keep the `description` (it is the routing surface; it may be tightened, never broadened into another skill's work, and must stay under 1,024 characters).
- Opening, before the first `##`: one sentence saying what the skill produces. Then the load line, which must start exactly ``Load `plumb` `` and name every plumb skill this one always needs, each in backticks, with no colon before the end of the list, e.g. ``Load `plumb`, the charter, and `plumb-test` before the first step if they aren't loaded.`` (a hook parses this line). Then, if the skill has files beside it, a list naming each with the kind of work that needs it, linked as `[name.md](name.md)`.
- `## Steps`: numbered `1. **Title.** text` (the bold title ends with a period or colon inside the bold). Keep the old step titles and their order where the step survives, because users cite steps by number and title; a new step goes after the last one; a removed step is reported to the coordinator in your summary. Each step is a short paragraph or a few bullets.
- Then any sections the skill needs (a format, a template, an example), each with `##`.
- The skill's reply template comes last, in the charter's label order, using only the charter's labels: Done, Verdict, Why, Decided, Assumed, Risk and way back, Verified, Reviewed, Unchecked, Blocking, Should fix, Waiting on, Suggestions. The labels Read first, Goal, Steps, Intent, Tests, Unknowns, Fix first and Delete no longer exist: map their content onto the remaining labels or into the artifact the skill writes (a plan document, a PR description, an audit's findings), and say in your summary how you mapped them.

## Sentences
- One instruction per sentence, the actor implied (imperative) or named. Target 12–25 words; never over 40.
- Plain words. Define a term the first time it carries a rule, then use only that term.
- Say why in a short clause only where the reason changes what the agent does. Reasons and authorities otherwise go in your summary (they will go to RATIONALE.md).
- Don't restate a charter rule. Point at it by name or number ("charter rule 12") only where the step applies it in a specific way.
- No named products or technologies in a rule unless the rule is about that thing (Conventional Commits, Keep a Changelog and the like are fine as defaults; host tool names belong only where a host difference changes the step, and then as an example).
- Examples illustrate; they never define the rule.

## Content
- Judge every existing clause on its merits against the goal, not its history. Keep what changes outcomes. Cut what only restates, hedges, patches one case or polices form. Add what the ideal (/mnt/project-files/reviews/irrefutable-2026-12-06/ideal.md) shows missing for this phase, citing the authority.
- Proportion: the depth of a step scales with the risk of the change. A one-line fix does not need the same ceremony as a schema migration; say where the line is.
- Completeness beats brevity, but every sentence must change what an agent does. Aim for roughly half the old word count or less; a skill above 1,500 words must justify each section.
- Text that only one kind of work needs goes in a file beside the skill (progressive disclosure), named in the opening.
- Each file beside a skill opens with: `# Plumb: <skill short name>, <topic>` and one line saying it is part of that skill and when it is read.
- Never mention AI, agents writing commits, or the operator's name in artifacts; plumb's own text may talk about "the agent" and "the operator".
- Keep every format a user's tools parse: Conventional Commits, Keep a Changelog, SemVer, MADR, Diátaxis, the postmortem template, the issue formats.

## Your summary back (at most 600 words)
Files written, words before → after per file, step titles removed/renamed/added (old number → new), label mapping, each material content change with its authority, anything you were unsure of.
