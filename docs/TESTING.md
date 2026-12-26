# Testing Strategy

## 1. Current automated coverage

Backend CI runs on pushes to `main`, pull requests targeting `main`, and manual dispatch. It installs the backend package on Python 3.12 and runs:

```bash
cd backend
python -m pip install -e ".[dev]"
python -m pytest -q
```

Latest verified run at the time this document was added:
- Workflow: Backend CI, run #7.
- Result: 22 tests passed.
- One non-blocking Starlette/httpx deprecation warning was reported.

## 2. Test layers

### Unit tests
- FEN parsing and board validity.
- Legal and illegal UCI moves.
- Castling, en passant, promotion, checkmate, stalemate.
- Game creation and distinct player validation.
- Turn ownership and active-game checks.
- Stale version rejection.
- Duplicate request idempotency and idempotency-key misuse.
- No state mutation after rejected moves.
- Terminal game finalization.

### API integration tests (planned)
- Authentication and authorization.
- Request/response schema and stable error codes.
- Game creation, snapshot, move submission, move history.
- Unauthorized user cannot inspect or mutate another player's game.
- Reconnect and version recovery.

### Database integration tests (planned)
- Transaction rollback on invalid move.
- Concurrent submissions for the same version.
- Unique game/ply and idempotency constraints.
- Atomic game finalization and rating update.
- RLS behavior using separate player identities.

### WebSocket tests (planned)
- Authentication and game membership.
- Subscribe and snapshot.
- Accepted/rejected moves.
- Duplicate messages and stale versions.
- Disconnect/reconnect and event ordering.
- Clock and timeout behavior.

### Client tests (planned)
- Board orientation and legal-move interaction.
- Promotion selection.
- Server reconciliation after accepted/rejected move.
- Reconnect, loading, and error states.
- Shared protocol conformance across Android, Windows, and Web.

## 3. Required invariants

1. A rejected request does not change game state.
2. At most one accepted move advances a given game version.
3. Ply and version increase monotonically.
4. The same idempotency key and same request returns the original accepted result.
5. Reusing an idempotency key for a different player or move is rejected.
6. A non-active game cannot accept a new move.
7. Only the player whose turn it is can submit a move.
8. The server, not the client, determines terminal outcome.

## 4. Local commands

```bash
cd backend
python -m pip install -e ".[dev]"
python -m pytest -q
```

## 5. CI interpretation

A green CI run proves only that the tests included in that run pass in its runner environment. It does not prove production readiness, database correctness, multiplayer load capacity, or client compatibility.
