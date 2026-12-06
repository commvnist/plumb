# Plumb: operate, alerts

Part of plumb-operate, read before work on signals, alerts, objectives, error budgets, on-call or capacity.

## Signals

- A signal measures what users get: whether their request or job succeeded, and how long it took. Its labels take a bounded set of values.
- For queued or batch work, measure how long an item waits: the oldest unprocessed item's age, or arrival to done.
- Each resource that can run out has its saturation as a signal: disk, memory, connections, another party's quota or rate limit, a certificate's or domain's term.

## Objectives and error budgets

- An objective is the share of valid events that are good (succeeded, fast enough), measured where users meet the service, over a rolling window. Its error budget is the rest.
- Use the project's target. Else propose one for a yes from the measured share over at least one window, giving that reading. A new service's target is provisional until its first full window.
- Never set 100%, nor more than its hard dependencies' objectives allow together; show that product.
- Propose a budget policy with the objective where none exists: what is held while the budget is spent, who decides exceptions, and what one incident's spend calls for a postmortem.

## Alerts

- Page only on harm users feel or are about to feel, by how fast the error budget burns over a long and a short window together.
- Page when the burn would spend a significant share of the budget before someone could act in working hours. Over 30 days that is 2% in one hour or 5% in six hours. A slower burn opens a ticket.
- A cause someone asks to page on (a queue depth, CPU) becomes a page on the symptom it leads to, the cause shown on a dashboard. Record that choice under Decided.
- Alert on saturation while the time left still exceeds the time a fix takes.
- Each alert states the action it calls for and links its runbook.
- An alert counts only once a run shows it firing on the harm and quiet without it: the rule's own test, else its expression over recorded history with and without the harm.
- A test notification through its route shows it reaches the person it names.

## Capacity

Size capacity from measured load at the percentiles users feel and the next expected peak, with its largest failure domain lost (a zone, a node, a rollout's share).
