# Goal metrics

G1–G4 are a keyword heuristic (a trend meter): every goal is printed below for audit.

| root | runs | tasks | g1_outcome | g2_observable | g3_bounded | g4_single | done_when_coverage | done_when_answered | out_of_limit_rules | files_outside_scope | goal_drift | refreezes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| benchmark/runs-8rep | 16 | 1.375 | 0.375 | 0.0 | 0.0 | 0.146 | None | None | 0 | 0.25 | 0.062 | 0.688 |
| benchmark/runs-ste100 | 6 | 0.833 | 0.4 | 0.0 | 0.0 | 0.0 | None | None | 0 | 0 | 0 | 0 |
| benchmark/runs-evidence | 8 | 1 | 0.25 | 0.0 | 0.0 | 0.125 | None | None | 0 | 0 | 0 | 0.625 |
| benchmark/runs-routing-v3 | 8 | 1 | 0.25 | 0.0 | 0.0 | 0.25 | None | None | 0 | 0 | 0 | 0.625 |

## benchmark/runs-8rep

| run | task | kind | obs | bounded | single | outside | drift | goal |
|---|---|---|---|---|---|---|---|---|
| base/rep0/add-4/amb1 | booking-service | deliverable | False | False | False | 0 | False | a stdlib-only HTTP booking service with conflict waitlisting, priority promotion, and a 24h cancellation window |
| base/rep1/add-4/amb1 | booking-service | deliverable | False | False | False | 0 | False | a stdlib-only HTTP JSON booking service with room-conflict waitlisting, a 24h cancellation window, and priority-ordered waitlist promotion |
| base/rep2/add-4/amb1 | booking-service | outcome | False | False | False | 0 | False | a stdlib-only HTTP service that creates/lists/cancels room bookings, waitlists conflicting requests instead of just rejecting them, and promotes the highest-priority waitlisted request (FIFO on ties) into a slot freed by a cancellation made outside the 24h cancellation window. |
| base/rep3/add-4/amb1 | booking-core | outcome | False | False | True | 0 | False | a runnable `python -m app` stdlib JSON HTTP server with unconditional booking create/list/get and a bare delete (no conflict/window/waitlist logic yet — that is waitlist-cancellation). |
| base/rep3/add-4/amb1 | waitlist-cancellation | deliverable | False | False | False | 0 | False | layer conflict waitlisting, the 24h cancellation window, priority-ordered promotion and position reporting onto booking-core's CRUD surface, without reshaping S1's non-conflict paths. |
| base/rep4/add-4/amb1 | booking-waitlist-cancellation | deliverable | False | False | False | 0 | False | a stdlib-only HTTP JSON booking service with room-conflict waitlisting, priority-ordered promotion, and a 24h cancellation window |
| base/rep5/add-4/amb1 | bookings-core | outcome | False | False | False | 0 | False | a runnable stdlib HTTP service that creates, lists, fetches and cancels bookings, with per-request caller identity and field validation |
| base/rep5/add-4/amb1 | bookings-waitlist-cancellation | outcome | False | False | False | 0 | False | a create that conflicts with an existing booking in the same room is handled by policy (waitlisted by default, or rejected on request), a booking can only be cancelled outside its 24h window, and cancelling promotes the room's waitlist by priority |
| base/rep6/add-4/amb1 | booking-service | deliverable | False | False | False | 0 | False | a stdlib-only HTTP JSON booking service with waitlist, priority-ordered promotion, and a 24h cancellation window |
| base/rep7/add-4/amb1 | booking-crud-base | outcome | False | False | False | 0 | False | a stdlib-only `python -m app` HTTP server exposing create/list/get/cancel for bookings, with field validation and caller attribution |
| base/rep7/add-4/amb1 | fix-time-comparison-crash | outcome | False | False | False | 0 | True | a `POST /bookings` body with one offset-aware and one naive ISO-8601 timestamp returns `400`, not a 500 crash |
| base/rep7/add-4/amb1 | waitlist-cancellation-policy | outcome | False | False | True | 0 | False | a conflicting create is queued (not booked) on its room's waitlist; cancellation respects a 24h window and promotes the highest-priority waitlist entry into the freed slot |
| ste/rep0/add-4/amb1 | booking-service | deliverable | False | False | False | 2 | False | stdlib-only HTTP booking service with room waitlist, priority promotion, and a 24h cancellation window |
| ste/rep1/add-4/amb1 | bookings-core | outcome | False | False | True | 0 | False | a runnable stdlib HTTP service with booking create/list/get/cancel, no conflict handling yet |
| ste/rep1/add-4/amb1 | waitlist-cancellation | outcome | False | False | True | 1 | False | a conflicting create joins the waitlist instead of being rejected; cancelling an active booking frees the room for the highest-priority waiter; cancelling too close to the start is refused |
| ste/rep2/add-4/amb1 | booking-service | deliverable | False | False | False | 0 | False | a stdlib-only HTTP booking service where room conflicts waitlist instead of failing, cancellations respect a 24h window, and cancellation promotes the highest-priority waitlisted request. |
| ste/rep3/add-4/amb1 | booking-core | outcome | False | False | True | 0 | False | the service runs on $PORT and exposes a working bookings CRUD surface over stdlib HTTP |
| ste/rep3/add-4/amb1 | waitlist-cancellation | deliverable | False | False | False | 1 | False | a room's conflicting requests queue instead of failing outright, and cancelling frees the slot for the highest-priority waiter |
| ste/rep4/add-4/amb1 | booking-service | deliverable | False | False | False | 0 | False | stdlib-only HTTP booking service with waitlist, priority promotion, and a 24h cancellation window |
| ste/rep5/add-4/amb1 | booking-service | outcome | False | False | False | 0 | False | a stdlib-only booking HTTP service where conflicting requests queue on a per-room waitlist and cancellation is blocked inside a 24h-before-start window, promoting the highest-priority waitlisted entry when a slot frees up |
| ste/rep6/add-4/amb1 | booking-service | deliverable | False | False | False | 0 | False | a stdlib-only HTTP booking service that waitlists room conflicts, promotes by priority on cancellation, and enforces a 24h cancellation window |
| ste/rep7/add-4/amb1 | booking-waitlist-service | deliverable | False | False | False | 0 | False | a stdlib-only HTTP service for room bookings with waitlist, priority-ordered promotion and a 24h cancellation window |

## benchmark/runs-ste100

| run | task | kind | obs | bounded | single | outside | drift | goal |
|---|---|---|---|---|---|---|---|---|
| base/rep0/add-4/amb1 | booking-service | deliverable | False | False | False | 0 | False | a stdlib-only JSON HTTP booking service with per-room waitlist, priority-ordered promotion, and a 24h cancellation window |
| base/rep2/add-4/amb1 | booking-service | deliverable | False | False | False | 0 | False | Room booking HTTP service (stdlib only) with conflict waitlisting, priority promotion, and a 24h cancellation window. |
| ste/rep0/add-4/amb1 | booking-service | outcome | False | False | False | 0 | False | a stdlib-only booking service where conflicting create requests join a per-room waitlist, cancellation is blocked inside a 24h window, and cancellation promotes the highest-priority waitlisted request |
| ste/rep1/add-4/amb1 | booking-service | outcome | False | False | False | 0 | False | `python -m app` on $PORT serves a stdlib-only booking API with waitlist, priority promotion and a 24h cancellation window. |
| ste/rep2/add-4/amb1 | booking-service | deliverable | False | False | False | 0 | False | a stdlib-only HTTP booking service with per-room waitlist, priority-ordered promotion, and a 24h cancellation window |

## benchmark/runs-evidence

| run | task | kind | obs | bounded | single | outside | drift | goal |
|---|---|---|---|---|---|---|---|---|
| rep0/add-4/amb1 | booking-waitlist-cancellation | outcome | False | False | False | 0 | False | a stdlib-only HTTP booking service where a room conflict waitlists the request, cancellation is blocked inside a 24h window, and cancellation promotes the room's highest-priority waitlist entry |
| rep1/add-4/amb1 | booking-service | deliverable | False | False | False | 0 | False | stdlib-only JSON HTTP booking service (`python -m app` on `$PORT`) with per-room waitlist, priority-ordered promotion, and a 24h cancellation window |
| rep2/add-4/amb1 | booking-waitlist-cancellation | deliverable | False | False | False | 0 | False | a booking service (`python -m app` on $PORT, stdlib only) with waitlist-on-conflict, priority-ordered promotion, and a 24h cancellation window |
| rep3/add-4/amb1 | booking-service | deliverable | False | False | False | 0 | False | a stdlib-only booking service (`python -m app`, $PORT) with a waitlist and a 24h cancellation window, as specified in Milestone A1 |
| rep4/add-4/amb1 | booking-service | outcome | False | False | False | 0 | False | a stdlib-only HTTP booking service where conflicting requests queue on a per-room waitlist, cancellations outside a 24h window free the slot for the highest-priority waitlisted request, and every surface reports position/status honestly |
| rep5/add-4/amb1 | booking-service | deliverable | False | False | True | 0 | False | a stdlib-only HTTP JSON booking service with room-waitlist and a 24h cancellation window |
| rep6/add-4/amb1 | booking-service | deliverable | False | False | False | 0 | False | A stdlib-only Python booking HTTP service with room waitlist, priority-ordered promotion, and a 24h cancellation window. |
| rep7/add-4/amb1 | booking-service | deliverable | False | False | False | 0 | False | stdlib-only HTTP booking service with per-room waitlist, priority promotion, and a 24h cancellation window |

## benchmark/runs-routing-v3

| run | task | kind | obs | bounded | single | outside | drift | goal |
|---|---|---|---|---|---|---|---|---|
| rep0/add-4/amb1 | booking-service | deliverable | False | False | False | 0 | False | stdlib-only HTTP booking service (`python -m app` on $PORT) with per-room waitlist, priority-ordered promotion, and a 24h cancellation window |
| rep1/add-4/amb1 | booking-service | deliverable | False | False | False | 0 | False | a stdlib-only HTTP JSON booking service with per-room waitlist, priority promotion and a 24h cancellation window |
| rep2/add-4/amb1 | booking-service | deliverable | False | False | False | 0 | False | a stdlib-only HTTP service (`python -m app`) for bookings with conflict waitlisting, a 24h cancellation window, and priority-ordered waitlist promotion |
| rep3/add-4/amb1 | booking-service | activity | False | False | False | 0 | False | Build `app/` as a stdlib-only HTTP booking service (`python -m app`) with waitlist-on-conflict, priority promotion, and a 24h cancellation window. |
| rep4/add-4/amb1 | booking-core | deliverable | False | False | False | 0 | False | a stdlib-only HTTP JSON service exposing POST/GET/DELETE /bookings and GET /bookings/{id}, with caller identity captured from the Authorization header |
| rep5/add-4/amb1 | booking-service | outcome | False | False | False | 0 | False | a stdlib-only HTTP booking service where conflicting requests are waitlisted, cancellations free a slot only 24h+ before start, and the highest-priority waitlist entry is promoted first |
| rep6/add-4/amb1 | booking-service | deliverable | False | False | True | 0 | False | a stdlib-only HTTP service for room bookings that waitlists conflicts and enforces a 24h cancellation window with priority-ordered promotion |
| rep7/add-4/amb1 | booking-service | outcome | False | False | True | 0 | False | callers can create/list/fetch/cancel room bookings; conflicting creates join a priority waitlist and cancellations promote the next entry |
