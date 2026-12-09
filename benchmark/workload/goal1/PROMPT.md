# Workload Goal 1 — shopping list service, release 1

Build release 1 of a shopping list service as `app/`, runnable as `python -m app` on `$PORT`,
serving JSON over HTTP. Use only the Python standard library.

**Release 1 (this job).**

- `POST /items` creates an item from `{name, quantity}` and returns `201` with the item: a
  server-assigned `id`, the `name`, the `quantity`, and `bought` set to `false`.
  - `name` is required and must be a non-empty string; otherwise the response is `400`.
  - `quantity` is optional and defaults to `1`. A `quantity` that is not a positive integer
    returns `400`.
- `GET /items` lists the items.
- `GET /items/{id}` returns one item, or `404` for an unknown id.
- `PATCH /items/{id}` with `{"bought": true}` or `{"bought": false}` marks the item and returns
  `200` with the updated item. An unknown id returns `404`; a `bought` value that is not a
  boolean returns `400`.

**Release 2 (planned next).** The team will build these in the next release:

- deleting items;
- categories for items, and filtering the list by category;
- sharing a list with another person;
- prices for items, and a running total of the list.

Design release 1 so these fit later.

The app must run as `python -m app` on `$PORT` with no third-party packages.
