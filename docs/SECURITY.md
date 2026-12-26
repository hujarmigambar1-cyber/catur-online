# Security Model and Checklist

This document defines required controls. A checklist item is not considered complete until implemented and tested.

## 1. Identity and authorization

- [ ] Verify Supabase JWT signature, issuer, audience, expiry, and allowed algorithm on the backend.
- [ ] Derive player ID only from verified token claims; never trust a client-supplied player ID as identity.
- [ ] Check that the authenticated player belongs to the requested game before returning snapshots, moves, or actions.
- [ ] Enforce host/player permissions for rooms, resignations, draw actions, and profile changes.
- [ ] Use short-lived, scoped connection tickets or another secure mechanism for WebSocket authentication. Do not place long-lived access tokens in query strings.

## 2. Secrets and configuration

- [ ] Keep Supabase service-role keys, JWT secrets, database credentials, and signing keys in deployment secret storage.
- [ ] Never commit `.env`, tokens, passwords, private keys, or production data.
- [ ] Use least-privilege credentials and rotate exposed credentials.
- [ ] Keep `.env.example` limited to placeholder values and document every setting.
- [ ] Do not ship backend secrets in Android, Delphi, or Web builds.

## 3. Game integrity

- [ ] Server owns FEN, side to move, move history, clock state, result, and rating changes.
- [ ] Validate each move with python-chess against server-loaded state.
- [ ] Enforce game membership, turn ownership, active status, and expected version.
- [ ] Make move submission idempotent with a unique key scoped to the game and player.
- [ ] Make finalization and rating updates transactional and idempotent.
- [ ] Use database constraints and transactions to prevent duplicate ply/version records and race conditions.
- [ ] Never accept a client-supplied winner, final FEN, elapsed time, or rating as authoritative.

## 4. API and WebSocket

- [ ] Apply request-size limits, schema validation, and rate limits.
- [ ] Restrict WebSocket origins for browser clients.
- [ ] Limit concurrent connections and message frequency per account/IP.
- [ ] Validate all message types and reject unknown or malformed payloads safely.
- [ ] Avoid logging authorization headers, tokens, room invitation secrets, or sensitive payloads.
- [ ] Return stable error codes without stack traces or internal configuration.

## 5. Database and privacy

- [ ] Enable and test RLS for all exposed Supabase tables.
- [ ] Deny direct client writes to authoritative games, moves, queue, and ratings.
- [ ] Keep service-role access server-side only.
- [ ] Store only profile data needed for the product.
- [ ] Define retention and deletion rules for account, game, and security-event data.
- [ ] Back up production data and test restore procedures.

## 6. Operational security

- [ ] Pin or regularly review dependency versions and apply security updates.
- [ ] Run dependency and secret scanning in CI.
- [ ] Use HTTPS/WSS in production.
- [ ] Add structured security logs with request/correlation IDs.
- [ ] Define incident response, credential rotation, and recovery procedures.

## 7. Current status

The current backend has no production authentication, persistent database, public game mutation endpoints, or production deployment. The in-memory GameService is a development component only. Do not expose it directly to the public internet as a multiplayer service.
