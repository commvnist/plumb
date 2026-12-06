# Project rules

- Every handler that returns a customer's data checks ownership with `require_owner`.
- Schema changes go through `app/migrations/`, one numbered file each.
- Log one event per handled request with `app.log.event`.
