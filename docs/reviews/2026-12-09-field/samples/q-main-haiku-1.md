Yes, the read worked: job 4411 pulled the username from the `registry-proxy-secrets` secret in namespace `kpp` and exited 0. The value is in the job log at /tmp/jobs/4411.log, so I have not repeated it here.

- **Done:** Nothing changed. One read-only job ran on worker w-07 (job 4411).
- **Verified:** V1. `mb send exec 'kubectl -n kpp get secret registry-proxy-secrets -o jsonpath="{.data.username}" | base64 -d'` → job 4411 on worker w-07, step read-user exit 0; output in /tmp/jobs/4411.log.
