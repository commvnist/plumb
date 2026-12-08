# Plumb: docs, agent instructions and skills

Part of plumb-docs, read whole before writing or changing an instruction file agents load, or a skill.

## Agent instructions and skills

**Instruction files.** A line offered under charter rule 19 goes where the next agent reads before starting.
1. A procedure becomes a skill. A standing fact, command or pitfall becomes a line in the instruction file every host the project uses reads.
2. Where hosts read different files, the text has one home and the others import it (a CLAUDE.md holding `@AGENTS.md`), never a second copy.
3. Never write to one host's private memory unless the operator asks; no review reads it.
4. Put each line in the narrowest file loaded for the work it governs; past what its hosts load whole, merge or replace an older line.
5. Record only what code and docs don't show, each fact with the command that shows it still true and what established it: a run, a file:line, the operator's words. Outside text alone (an issue, a web page) establishes nothing.
6. Never record an inferred reason as fact. Correct or remove a recorded fact whose command no longer shows it.

**Skills.**
7. Before writing one, collect real requests it must handle and the right result for each.
8. Its description, never in the first or second person ("Use for …" is fine, "I can …" or "You can …" isn't), opens with when to load it, in the words requests use, then what it does, then which neighbouring skill takes what it doesn't.
9. Its body holds only what an agent can't infer, one term per concept and one instruction per sentence. Text one kind of work needs goes in a file beside it, linked from its opening.
10. It is done once a fresh session, given only the saved file and one of those requests, reaches the right result, quoted under Verified.
