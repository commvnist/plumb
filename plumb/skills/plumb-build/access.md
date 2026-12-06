# Plumb: build, models and access

Part of plumb-build, read whole when the code calls a language model, decides or changes who may do what, or reads other people's data.

## Access checks

- Decide access on the server, on every request, against the record touched (its owner or tenant), not only the route or the role.
- Deny by default. Answer a record that is forbidden as you answer one that is absent, so a caller learns nothing it isn't entitled to.
- Test the refusals as plumb-test's trust boundary case says.

## Models

- A language model the code calls can't keep data apart from instructions: any text that reaches its prompt may direct it.
- So it reaches only the tools and data the least-trusted sender of that text is entitled to.
- An action it proposes that this sender couldn't take alone runs only after a person confirms it.
- Its output is untrusted input to whatever reads it (charter rule 7).

## Accountability

- An action that grants, uses or changes access, or reads or changes others' data beyond its owner's own use, leaves a record of who did what to which record, when and from where.
- Write it to the project's audit log where it has one, where those it records can't alter it.
- It holds references, never secrets or personal data.
