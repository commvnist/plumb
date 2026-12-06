# Plumb: build, pipelines, images and infrastructure

Part of plumb-build, read whole when the change touches a pipeline, an image or infrastructure code.

## Prove it where it runs

- Prove a pipeline by a run of it on the branch, cited by its link.
- Prove a check the pipeline adds by a run seen failing on a commit that breaks what it checks.
- Prove an image by building it and starting it.
- Prove infrastructure code by its dry run against each environment it targets. Applying it is plumb-operate's.
- Until the change has run in each place the project declares it runs (its CI matrix, its supported browsers or devices, each environment), the result sentence says where it was shown and where not yet.
- List each run still owed first under Waiting on, with the push or access it needs. List there too the host setting that makes a new check gate merges.

## Keep it safe

- Run code from outside the project's trust (a fork's pull request, its build scripts) only where it can reach no secret and no write access.
- A workflow triggered with the base's secrets on outside code (such as `pull_request_target`) never checks out or runs that code.
- Pass text an outsider controls (a title, a branch name, a comment) into a step's script through an environment variable, never by expression substitution (such as `${{ }}`) into the script itself.
- Give each pipeline job only the permissions it uses, with short-lived credentials where the platform offers them.
- A pipeline that publishes an artifact builds it from the repository by a scripted build, with signed provenance where the platform offers it.
- Run an image as a user other than root. No layer holds a secret, or a file only its build needs.
