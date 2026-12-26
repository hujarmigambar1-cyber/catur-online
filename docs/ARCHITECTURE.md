# System Architecture

## 1. Product shape

Chess Arena Online targets Android, Windows, and Web clients sharing one account system, one backend API, and one authoritative game protocol. The intended product is free to play.

## 2. Logical architecture

```mermaid
flowchart TB
  A[Android - Kotlin] --> API[FastAPI Backend]
  W[Windows - Delphi VCL] --> API
  B[Web - React TypeScript] --> API
  API --> AUTH[Supabase Auth]
  API --> DB[(Supabase PostgreSQL)]
  API --> WS[WebSocket Game Gateway]
  WS --> API
  API --> RULES[python-chess]
  API --> AI[Stockfish]
```

The diagram is the target architecture, not a claim that every component is already implemented.

## 3. Responsibilities

### Clients
- Render the board, legal-move hints, clocks, profiles, and game history.
- Submit user intent (for example a UCI move and expected game version).
- Display server-confirmed state.
- Never decide authoritative FEN, clock balance, result, or rating.

### Backend
- Verify access tokens and derive player identity from trusted claims.
- Authorize access to games and player resources.
- Own game state, validate moves, sequence events, calculate clocks, and finalize results.
- Persist game state and history transactionally.
- Broadcast only committed state changes to connected players.

### Supabase
- Supabase Auth is the planned identity provider.
- PostgreSQL is the planned durable store for profiles, ratings, games, moves, queues, friendships, and rooms.
- Service-role credentials must remain backend-only.
- RLS is defense in depth; backend authorization remains mandatory.

### Chess rules and AI
- python-chess is the backend rules authority.
- Stockfish is the planned computer opponent. Its chosen move must still pass through the same server-side validation and persistence path as a human move.

## 4. Implemented versus planned

Implemented in repository:
- FastAPI application with root and health endpoints.
- Chess rules wrapper using python-chess.
- Game service for two-player game creation, turn checks, version checks, move history, retry idempotency, and automatic terminal-position handling.
- In-memory repository for development and tests.
- GitHub Actions backend test workflow.

Not yet implemented:
- Supabase token verification and account/profile integration.
- Durable PostgreSQL repository and SQL migrations.
- Real REST game endpoints and WebSocket gateway.
- Server clocks, timeout, resign, draw offers/claims, matchmaking, friend rooms.
- Stockfish integration.
- Android, Windows, and Web clients.
- Production hosting, monitoring, backup, and release pipeline.

## 5. State authority and move lifecycle

1. Client submits game ID, UCI move, client move ID, and expected version.
2. Backend authenticates the caller and checks game membership.
3. Backend loads the authoritative game aggregate.
4. Backend checks active status, player turn, expected version, and idempotency key.
5. Rules engine validates the move against the server-held FEN.
6. Backend records the move and increments the version atomically.
7. If the position is terminal, backend records the result exactly once.
8. Backend commits before broadcasting the accepted event.

A production implementation must perform steps 3–7 inside a database transaction or an equivalent concurrency-safe operation.

## 6. Concurrency

The current in-memory repository uses a process-local lock for deterministic development behavior. It is not safe as a multi-worker or multi-instance production store. Production must use database transactions, row locks or compare-and-swap version updates, and a durable idempotency constraint.

## 7. Cross-platform protocol

All clients consume the same versioned REST/WebSocket contract in `API_SPEC.md`. UI implementation may differ by platform, but game rules and authority must not.
