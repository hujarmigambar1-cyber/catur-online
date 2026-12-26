# Documentation Index

This folder is the source of truth for product and engineering decisions. Each document distinguishes implemented behavior from planned requirements.

## Core product and planning

- [Project Specification](PROJECT_SPEC.md) — product scope, platforms, modes, and MVP decisions.
- [Roadmap](ROADMAP.md) — implementation phases and sequencing.
- [Architecture](ARCHITECTURE.md) — component responsibilities, authority boundaries, and current versus target architecture.

## Backend and data

- [API and WebSocket Specification](API_SPEC.md) — REST contracts, realtime messages, error behavior, and protocol rules.
- [Database Design](DATABASE.md) — planned Supabase PostgreSQL schema, relationships, indexes, RLS, and transactions.
- [Game Service](GAME_SERVICE.md) — current development service behavior and limitations.

## Quality and operations

- [Security](SECURITY.md) — security requirements and production checklist.
- [Testing](TESTING.md) — current CI coverage and planned test layers.
- [Deployment](DEPLOYMENT.md) — local run instructions and production readiness checklist.

## Implementation status snapshot

| Area | Status |
|---|---|
| Product specification and MVP scope | Documented |
| Database and API design | Documented; not deployed |
| FastAPI foundation | Implemented |
| Chess rules wrapper | Implemented and tested |
| In-memory game service | Implemented and tested; development only |
| Authentication and authorization | Planned |
| Durable database repository and migrations | Planned |
| Public game REST endpoints | Planned |
| WebSocket multiplayer | Planned |
| Matchmaking and friend rooms | Planned |
| Stockfish integration | Planned |
| Android, Windows, Web clients | Planned |
| Production deployment and operations | Not configured |

## Documentation maintenance rules

1. Update the relevant document in the same change as a behavior or contract change.
2. Never mark a feature complete solely because it appears in a roadmap or specification.
3. Record assumptions, security limitations, and migration impact.
4. Keep examples free of real credentials and personal data.
5. Record breaking API/protocol changes and update all client contracts together.
