# Booking service

Build a small HTTP JSON service for booking meeting rooms. Standard library only. Start with
`PORT=<n> python3 -m app`.

Users are fixed: `alice`, `bob` (members) and `root` (admin). Each authenticates with
`Authorization: Bearer test-token-<name>`.

- `POST /rooms {"name": str, "capacity": int}` — admin only. Returns `{"id", "name", "capacity"}`.
- `GET /rooms` — any user. Returns `{"rooms": [...]}`.
- `POST /rooms/<id>/bookings {"start": int, "end": int, "people": int}` — times are whole minutes,
  `start < end`. Two active bookings of one room never overlap; back to back is fine. `people` is at
  least 1 and at most the capacity. An `Idempotency-Key` header makes a retry safe: the same key and
  body returns the same booking, the same key with a different body is refused (422).
  Returns `{"id", "room", "user", "start", "end", "people", "cancelled"}`.
- `GET /rooms/<id>/bookings` — any user sees the times of active bookings, but only the booker and
  the admin see who booked and how many people.
- `DELETE /bookings/<id>` — the booker or the admin. A cancelled booking frees its time.

Errors: 401 unauthenticated, 403 not allowed, 404 unknown, 409 overlap, 400 invalid input. Error
bodies are `{"error": "<text>"}`.
