# Plumb: build, pipelines, images and infrastructure

Part of plumb-build, read whole when the change touches a pipeline, an image or infrastructure code.

## Prove it where it runs

1. Prove a pipeline by a run of it on the branch, cited by its link.
2. Prove a check the pipeline adds by a run seen failing on a commit that breaks what it checks.
3. Prove an image by building it and starting it.
4. Prove infrastructure code by its dry run against each environment it targets. Applying it is plumb-operate's.
5. Until the change has run in each place the project declares it runs (its CI matrix, its supported browsers or devices, each environment), the result sentence says where it was shown and where not yet.
6. List each run still owed first under Waiting on, with the push or access it needs. List there too the host setting that makes a new check gate merges.

## Keep it safe

1. Run code from outside the project's trust (a fork's pull request, its build scripts) only where it can reach no secret and no write access.
2. A workflow triggered with the base's secrets on outside code (such as `pull_request_target`) never checks out or runs that code.
3. Pass text an outsider controls (a title, a branch name, a comment) into a step's script through an environment variable, never by expression substitution (such as `${{ }}`) into the script itself.
4. Give each pipeline job only the permissions it uses, with short-lived credentials where the platform offers them.
5. A pipeline that publishes an artifact builds it from the repository by a scripted build, with signed provenance where the platform offers it.
6. Run an image as a user other than root. No layer holds a secret, or a file only its build needs.
