# Plumb: operate, backups

Part of plumb-operate, read whole before planning or changing backups, restores, recovery targets, failover or a drill.

## Backups

1. Each store holding users' data has a recovery point (how much recent data a loss may cost) and a recovery time (how long users may wait). Use the project's, else propose them for a yes.
2. Take backups often enough to meet the recovery point.
3. Alert when the newest verified backup is older than the recovery point, since a backup job that stops is otherwise found only at the restore.
4. Keep at least one copy in another failure domain, such as another region or account.
5. Keep at least one copy that no credential able to delete the store can delete or change.
6. Encrypt backups, with keys and access credentials held apart from production's.
7. Keep those keys themselves recoverable, by a copy in another failure domain, so losing production's keys loses no backup.
8. A backup scheme counts once a restore from it has run at full size within the recovery time, using the keys held apart. Record that run's date as the restore runbook's Last verified.
9. Run that restore as an automated test at the project's stated cadence, else propose one for a yes. Record each result.

## Restores

1. Never restore over the only copy of the current state. Restore beside the live store and check it there: counts, the records the loss concerns, the application reading it.
2. The ask to put a restore in service states what it loses: everything written since the backup, with its count.
3. Re-apply every erasure made since the backup before a restore is read or served.
4. A restore made only to answer a question goes where access matches the live store's, is read only for the records it needs, and is destroyed once answered, its removal recorded.

## Failover

Moving to a standby site or region is a change like any other, run from a runbook. Its drill measures the data lost and the time to serve again, against the recovery point and time, at the load the standby must carry. A drill counts only once it has failed back the same way.
