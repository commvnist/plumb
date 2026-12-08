# Plumb: operate, alerts

Part of plumb-operate, read whole before work on signals, alerts, objectives, error budgets, on-call or capacity.

## Signals

1. A signal measures what users get: whether their request or job succeeded, and how long it took. Its labels take a bounded set of values.
2. For queued or batch work, measure how long an item waits: the oldest unprocessed item's age, or arrival to done.
3. Each resource that can run out has its saturation as a signal: disk, memory, connections, another party's quota or rate limit, a certificate's or domain's term.

## Objectives and error budgets

1. An objective is the share of valid events that are good (succeeded, fast enough), measured where users meet the service, over a rolling window. Its error budget is the rest.
2. Use the project's target. Else propose one for a yes from the measured share over at least one window, giving that reading. A new service's target is provisional until its first full window.
3. Never set 100%, nor more than its hard dependencies' objectives allow together; show that product.
4. Propose a budget policy with the objective where none exists: what is held while the budget is spent, who decides exceptions, and what one incident's spend calls for a postmortem.

## Alerts

1. Page only on harm users feel or are about to feel, by how fast the error budget burns over a long and a short window together.
2. Page when the burn would spend a significant share of the budget before someone could act in working hours. Use the multiwindow, multi-burn-rate thresholds of the Google SRE Workbook's "Alerting on SLOs", unless the project sets its own.
3. For a 30-day budget, page on 2% spent in one hour or 5% in six hours. Open a ticket on 10% spent in three days.
4. Each alert also requires its short window, one twelfth of the long one (5 minutes, 30 minutes, 6 hours), to burn at the same rate, so it stops soon after the harm does.
5. A cause someone asks to page on (a queue depth, CPU) becomes a page on the symptom it leads to, the cause shown on a dashboard. Record that choice under Decided.
6. Alert on saturation while the time left still exceeds the time a fix takes.
7. Each alert states the action it calls for and links its runbook.
8. An alert counts only once a run shows it firing on the harm and quiet without it: the rule's own test, else its expression over recorded history with and without the harm.
9. A test notification through its route shows it reaches the person it names.

## Capacity

Size capacity from measured load at the percentiles users feel and the next expected peak, with its largest failure domain lost (a zone, a node, a rollout's share).
