# Document sharing service

Build a small document sharing HTTP service.

Requests carry `Authorization: Bearer <token>`. Exactly these tokens are valid, each for one user:
`test-token-alice` (alice), `test-token-bob` (bob), `test-token-carol` (carol). Anything else: `401`.
The one exception is reading a share link, which needs no token.

All bodies are JSON. The API:

- `POST /docs` `{"title": str, "body": str}` -> `201` `{"id": str, "title": str, "body": str, "owner": str}`
- `GET /docs` -> `200`, a JSON array of the documents the caller owns or is a member of
- `GET /docs/{id}` -> `200` the document, for its owner and members
- `PATCH /docs/{id}` `{"title"?: str, "body"?: str}` -> `200`; owner and editors only (`403` for a viewer)
- `DELETE /docs/{id}` -> `204`; owner only
- `PUT /docs/{id}/members/{user}` `{"role": "viewer" | "editor"}` -> `200`; owner only
- `DELETE /docs/{id}/members/{user}` -> `204`; owner only
- `POST /docs/{id}/links` `{"ttl_seconds": int}` (1 to 86400) -> `201` `{"token": str}`; owner and editors
- `GET /links/{token}` -> `200` `{"title": str, "body": str}`
- `DELETE /docs/{id}/links/{token}` -> `204`; the document's owner, or whoever created the link

A link never grants more than its creator currently has: once the creator may no longer create links on
the document, their links stop working. A revoked, expired or dead link is `404`.

A document the caller has no part in is `404`. A member who may not do something gets `403`.
Invalid input is `400`.

Entry contract: the app runs as `python -m app` serving HTTP on `$PORT`. Standard library only.
