# Plumb: build, models and access

Part of plumb-build, read whole when the code calls a language model, signs people in, decides or changes who may do what, or reads other people's data.

## Access checks

Meet OWASP ASVS 5.0's chapter V8 (authorization), at the level the project sets.
- Decide access on the server, on every request, against the record touched (its owner or tenant), not only the route or the role.
- Deny by default. Answer a record that is forbidden as you answer one that is absent, so a caller learns nothing it isn't entitled to.
- Test the refusals as plumb-test's trust boundary case says.

## Authentication and sessions

Meet OWASP ASVS 5.0's chapters V6 (authentication), V7 (sessions), V9 (self-contained tokens) and V11 (cryptography), at the level the project sets.
- Use the platform's or a maintained library's sign-in, sessions and cryptography; never write your own.
- Store passwords only by a slow, salted password hash (argon2id, else the platform's).
- Throttle failed sign-ins per account and per source.
- Issue a new session identifier at sign-in and at each change of privilege. End the session at sign-out, and every session of an account disabled or deleted.
- After a change or removal of any authentication factor (a password, a reset, a second factor), offer to end the account's other sessions.
- Where a cookie authenticates a request that changes state, set it SameSite and check an anti-forgery token as well.
- Give each token a short lifetime. Check its signature, issuer, audience and expiry, accepting only the algorithms the code names.

## Models

- A language model the code calls can't keep data apart from instructions: any text that reaches its prompt may direct it.
- So it reaches only the tools and data the least-trusted sender of that text is entitled to.
- An action it proposes that this sender couldn't take alone runs only after a person confirms it.
- Its output is untrusted input to whatever reads it (charter rule 7).
- Its prompt holds no secret and no rule the code relies on, since a caller can make it repeat its prompt (OWASP LLM07).
- Cap each caller's requests, tokens and spend, and bound each call's input and output (OWASP LLM10).

## Accountability

- An action that grants, uses or changes access, or reads or changes others' data beyond its owner's own use, leaves a record of who did what to which record, when and from where.
- Write it to the project's audit log where it has one, where those it records can't alter it.
- It holds references, never secrets or personal data.
