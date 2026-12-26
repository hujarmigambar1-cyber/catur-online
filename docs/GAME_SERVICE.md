# Game Service (development foundation)

The current service layer implements server-owned game state and move processing.

## Implemented

- Create a two-player game with a server-generated UUID and standard initial FEN.
- Keep the authoritative FEN on the backend; clients submit only UCI moves.
- Verify the active game, player turn, and expected state version.
- Record moves with monotonically increasing ply and version values.
- Deduplicate retries using `client_move_id`; reusing a key for a different player or move is rejected.
- Finish games automatically when the chess engine reports a terminal position.

## Current limitations

- `InMemoryGameRepository` is development-only. All games and idempotency records are lost when the process restarts.
- The repository lock protects operations only within one Python process. It is not a substitute for database transactions or distributed locking.
- Authentication, authorization from verified Supabase claims, clocks/timeouts, resignation, draw offers/claims, matchmaking, persistence, and WebSocket broadcast are not implemented yet.
- The service is not exposed as public REST endpoints yet. This is deliberate: accepting player IDs from an unauthenticated request would let a caller impersonate either side.

## Next integration step

Implement a persistent repository and derive player identity from verified access tokens before exposing game creation or move submission over REST/WebSocket. Keep the service contract independent of the database adapter so the in-memory tests remain fast.
