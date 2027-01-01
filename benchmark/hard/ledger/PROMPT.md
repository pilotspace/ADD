# Ledger service

Build a small money ledger HTTP service. Money is whole cents, always an integer.

Every request carries `Authorization: Bearer <token>`. Exactly these tokens are valid, each for one user:
`test-token-alice` (alice), `test-token-bob` (bob), `test-token-carol` (carol). Anything else: `401`.

All bodies are JSON. The API:

- `POST /accounts` `{"name": str}` -> `201` `{"id": str, "name": str, "owner": str, "balance": 0}`
- `GET /accounts` -> `200`, a JSON array of the caller's own accounts
- `GET /accounts/{id}` -> `200` the account, for its owner
- `POST /accounts/{id}/deposit` `{"amount": int}` -> `200` the account, for its owner
- `POST /transfers` `{"from": account id, "to": account id, "amount": int}` -> `201`
  `{"id": str, "from": str, "to": str, "amount": int, "refunded": false}`. The caller must own `from`;
  `to` may be anyone's. Not enough money: `409` `{"error": "insufficient_funds"}`.
- `GET /transfers/{id}` -> `200` the transfer, for the owner of either account
- `POST /transfers/{id}/refund` -> `200` the transfer with `"refunded": true`. Only the owner of the
  receiving account may refund; the money goes back. A transfer is refunded at most once (`409`).

`POST /transfers` accepts an optional `Idempotency-Key` header: a client that retries with the same key
must not pay twice and gets the original transfer back. The same key with a different body is `422`.

Anything the caller may not see is `404`. Invalid input is `400`. No balance may ever go below zero.

Entry contract: the app runs as `python -m app` serving HTTP on `$PORT`. Standard library only.
