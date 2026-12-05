---
status: proposed
date: 2026-12-05
decision-makers: commvnist
---

# 28. A menu number names one item for the whole session

## Context and problem statement

[ADR 27](0027-the-reply-ends-with-one-numbered-menu.md) ends every reply with one menu numbered in one run from 1, answered by number ("do 1 3"). It decided how one reply numbers its menu, not how a later reply does. Every reply restarting at 1 gives one number several items across a session, and the follow-up to an answer by number is where that bites: the reply reports the items it was ordered by their earlier numbers ("item 3 is not done; say `do 3`") while its own menu gives 3 to a new item. In 12 follow-ups at 3b43640 answering "do 1 3" or "do 4 2", 7 did exactly that (docs/reviews/2026-12-05-ux).

## Decision drivers

- A number the operator sends names one item, whichever reply it was read in and whatever the reply's text says.
- The operator reads the newest reply first, so its menu still holds what can be ordered now, ranked.
- Small and mid-sized models keep the numbering, held by the end-of-turn check where prose alone doesn't hold it.
- The charter's token cap: the rule costs no more than one sentence.

## Considered options

1. Keep ADR 27 as it stands: each reply's menu from 1.
2. Each reply's menu from 1, and its text cites only its own menu's numbers, re-listing an earlier item it names.
3. Each later menu numbered on from the highest number the session has used, an earlier item renumbered.
4. As option 3, but an earlier item keeps its number and title wherever it stands; only new items run on.
5. Each reply's menu from 1, as ADR 27, and the end-of-turn check sends back a reply whose text cites a number its own menu gives an item of another title.

## Pros and cons of the options

### 1. Keep ADR 27

- Good, because nothing changes.
- Bad, because it fails the first driver: 7 of 12 follow-ups read two ways.

### 2. Cite only the reply's own numbers

- Good, because each menu stays 1..n.
- Bad, because it did not hold: 6 of 6 audit follow-ups on this wording still named earlier items by their old numbers (`8cbc3a3`), one beside a new item 1 that said "`do 3` orders it".

### 3. Number on from the session's highest

- Good, because no number repeats in a session, and each menu is one run, as easy to check as ADR 27's.
- Bad, because an item offered again gets a second number, and models keep an item's first one: in 6 report follow-ups none numbered on; 4 kept the offered format hint at 2 (`ef1ed0e`).

### 4. Earlier items keep their numbers, new ones run on

- Good, because it matches what models do unprompted (option 3's samples), and an item's number is its name for the session: "do 3" in any reply orders the same item.
- Good, because no reply's text can cite an earlier number that its own menu gives to another item.
- Good, because stated with its reason (no number names two items), no Haiku 5.5 follow-up's own text named two items by one number (0 of 6 at `376c871` and at `03e5d97`); a wording without the reason (`36b150b`) did so in 3 of 3 audit follow-ups.
- Bad, because a menu may read out of numeric order (Waiting on 4, Suggestions 2), its rank kept by position.
- Bad, because the end-of-turn check must read earlier menus from the transcript and compare titles, which a host whose transcript it can't read (Codex) leaves to prose.
- Bad, because numbers grow all session and leave gaps where items were done, and after a compaction only the end-of-turn check still reads the earlier titles.
- Bad, because by how often a later menu gives an earlier number to another item, it did no better than option 3 in the samples (6 of 12 against 3 of 12, Sonnet 5.5 restarting at 1 in most of them); by how often the reply's own text clashes, the two tie (3 of 12 each).

### 5. Menus from 1, citations checked

- Good, because every menu stays 1..n, short and in rank order, with no state across replies.
- Good, because it holds the failure measured: the reply's text naming an earlier item by a number its menu gives another.
- Bad, because it rests on reading free prose for citations ("item 3", "do 3", "finding 3"), which a regular expression gets wrong both ways ("step 3", "test 3"), where option 4 reads only the menu's own lines.
- Bad, because a number the operator kept from an earlier reply still names another item after the next one; option 4 keeps it.

## Decision outcome

Option 4: a session's first menu numbers its items in one run from 1; a later menu keeps each earlier item's number and title, and numbers each new item on past the highest number the session has used. It meets the first driver where options 1 and 2 failed in samples, fits the numbering models already reach for, where option 3 fought it, and keeps a number valid whichever reply the operator read it in, which option 5 does not. Option 5 stays the fallback if the check's reading of titles proves brittle in use. The end-of-turn check holds a later menu whose number names another title than it did, repeats, or whose new items skip or restart.

### Consequences

- Good: a number names one item all session; the follow-up to "do 4 2" can say "item 3 is still open" and mean it.
- Bad: where the transcript holds no assistant entry in Claude Code's layout (Codex), the check judges only that the numbers run on without a gap or repeat, so a later menu restarting at 1 passes there, and so does a first menu starting past 1, which 5.0.0 sent back; with prose alone Sonnet 5.5's text still clashed in 3 of 6 samples, against 0 of 6 for Haiku 5.5. Copilot CLI gives the check no transcript, so there the rule rests on the charter's text alone.
- Bad: a parser that reads each reply's menu from 1 must read later numbers as session-wide, a breaking change under [ADR 22](0022-plumbs-public-api-for-versioning.md).

### Confirmation

The charter's Numbering bullet holds the rule; `plumb/hooks/check-reply.sh` sends back a later menu that breaks it, and `scripts/test_check_reply.py` holds both a reused number and a lagging transcript; `docs/reviews/2026-12-05-ux/measure_followups.py` counts clashes per arm. As under ADR 27, the same hook sends back a reply whose labelled lines are out of order, the `menu-last` grader on bf-small-report-layout checks that Waiting on follows Unchecked, and `plumb/evals/_samples/measure.py` counts `numbered-menu` and `lettered`.

## More information

This record supersedes [ADR 27](0027-the-reply-ends-with-one-numbered-menu.md) whole, since it changes ADR 27's numbering and what its check confirms; on acceptance ADR 27's status reads `superseded by ADR 28`. What ADR 27 decided and still stands is restated here: one label list, in the charter, in one order, for every reply and pull request description (the format's head lines Done, Read first, Goal, Steps, Verdict, Intent, Tests, then Why, Decided, Assumed, Risk and way back, Verified, Reviewed, Unchecked, a plan's Unknowns in its place, then Blocking, Fix first, Delete, Waiting on, Suggestions); no format adds a label outside it; artifacts an outside standard shapes keep that standard's headings; the menu is the lines from Blocking to Suggestions, last in the reply, numbered in one run, a review's and an audit's findings in it; Decided and Assumed items are lettered (D1, A1), as are other lines' items. It is reopened if replies with the hook active still clash, or if a host that hides the transcript from the check shows clashes often enough to need the rule restated in its instruction file.
