# Security policy

## Reporting a vulnerability

Report a vulnerability privately through GitHub's private vulnerability reporting: on this repository, open **Security**, then **Report a vulnerability**. Don't open a public issue or pull request for it; if the repository shows no **Report a vulnerability** button, open an issue asking only for a private contact, with no detail of the flaw. A report is acknowledged within seven days, and the fix, its release and a published advisory are coordinated with the reporter, who is credited as they choose.

In scope:

- The hooks in `plumb/hooks/`, which run `sh` on users' machines (see [What the hooks run and read](README.md#what-the-hooks-run-and-read)).
- Text in the skills and agents that leads an agent to expose a secret or personal data, run code it was told not to trust, or act without the operator's approval.
- The release workflow and the published release zip, including its attestation.

## Supported versions

Only the latest release gets fixes. Each merge to `main` releases a new version, so a fix ships as the next version; update to it as the [README](README.md#install) describes.
