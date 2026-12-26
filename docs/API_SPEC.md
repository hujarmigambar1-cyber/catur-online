# API & WebSocket Specification

Spesifikasi awal untuk FastAPI. Semua endpoint memakai HTTPS di produksi dan WebSocket Secure (WSS). Prefix REST: `/api/v1`.

## 1. Konvensi

- JSON UTF-8.
- UUID untuk resource ID.
- Waktu ISO-8601 UTC.
- Access token Supabase dikirim melalui header Authorization: Bearer.
- Server memverifikasi token dan mengambil identitas pengguna dari claim yang tervalidasi.
- Jangan pernah menerima user_id sebagai identitas tepercaya jika bertentangan dengan token.
- Error memakai format konsisten:

```json
{
  "error": {
    "code": "ILLEGAL_MOVE",
    "message": "Langkah tidak sah.",
    "request_id": "uuid"
  }
}
```

## 2. REST endpoints

### Health
- GET `/health`
- Mengembalikan status proses dan dependency minimum tanpa membocorkan konfigurasi atau secret.

### Profile
- GET `/api/v1/me`
- PATCH `/api/v1/me`
- Pemain hanya dapat mengubah display_name, avatar_url, dan country_code; username memakai validasi dan aturan perubahan tersendiri.

### Matchmaking
- POST `/api/v1/matchmaking/queue`
  - Body: `{ "time_control": "blitz", "initial_seconds": 180, "increment_seconds": 2 }`
  - Response: `{ "status": "queued", "queue_id": "..." }`
- DELETE `/api/v1/matchmaking/queue`
  - Membatalkan antrean milik pengguna terautentikasi.
- GET `/api/v1/matchmaking/status`
  - Mengembalikan status antrean atau game yang sudah ditemukan.

### Friend rooms
- POST `/api/v1/rooms`
  - Membuat private room; response berisi kode undangan sekali tampil dan masa berlaku.
- POST `/api/v1/rooms/join`
  - Body: `{ "code": "..." }`
  - Bergabung jika kode valid, room terbuka, belum kedaluwarsa, dan bukan host yang sama.
- DELETE `/api/v1/rooms/{room_id}`
  - Host membatalkan room yang belum dipasangkan.

### Games
- GET `/api/v1/games/{game_id}`
  - Mengembalikan snapshot yang boleh dilihat pemain.
- GET `/api/v1/games/{game_id}/moves`
  - Mengembalikan daftar langkah berurutan.
- POST `/api/v1/games/{game_id}/resign`
  - Menyerah.
- POST `/api/v1/games/{game_id}/draw-offer`
  - Menawarkan remis.
- POST `/api/v1/games/{game_id}/draw-claim`
  - Mengajukan klaim remis jika aturan mengizinkan.

### Leaderboard and history
- GET `/api/v1/leaderboard?time_control=rapid&limit=50&cursor=...`
- GET `/api/v1/players/{player_id}/history?limit=20&cursor=...`

### Computer games
- POST `/api/v1/computer-games`
  - Body berisi time control, warna pemain, dan preset kesulitan.
- AI menghasilkan langkah melalui Stockfish, tetapi server tetap memvalidasi dan menyimpan langkah AI.

## 3. WebSocket

Endpoint: `/api/v1/ws/games/{game_id}`

Autentikasi dilakukan dengan mekanisme aman yang sesuai platform (misalnya token koneksi singkat yang diterbitkan backend); hindari menaruh access token jangka panjang pada query string karena berpotensi masuk log.

### Client → server messages

Join/reconnect:
```json
{ "type": "game.subscribe", "last_seen_version": 12 }
```

Submit move:
```json
{
  "type": "move.submit",
  "client_move_id": "uuid",
  "expected_version": 12,
  "uci": "e2e4"
}
```

Draw response:
```json
{ "type": "draw.respond", "accept": true }
```

Ping:
```json
{ "type": "ping", "client_time": "2026-01-01T00:00:00Z" }
```

### Server → client messages

Snapshot:
```json
{
  "type": "game.snapshot",
  "game_id": "uuid",
  "version": 13,
  "fen": "position-fen",
  "side_to_move": "black",
  "white_time_ms": 178000,
  "black_time_ms": 180000,
  "status": "active",
  "result": null
}
```

Move accepted:
```json
{
  "type": "move.accepted",
  "version": 13,
  "ply": 1,
  "uci": "e2e4",
  "san": "e4",
  "fen": "position-fen",
  "side_to_move": "black",
  "white_time_ms": 178000,
  "black_time_ms": 180000
}
```

Move rejected:
```json
{
  "type": "move.rejected",
  "client_move_id": "uuid",
  "code": "STALE_VERSION"
}
```

Game finished:
```json
{
  "type": "game.finished",
  "version": 80,
  "result": "white_win",
  "termination": "checkmate"
}
```

Other events: `draw.offered`, `draw.responded`, `player.connected`, `player.disconnected`, `clock.updated`, `server.error`, `pong`.

## 4. Server-side move processing

1. Autentikasi koneksi dan pastikan user adalah pemain game.
2. Lock game state atau lakukan compare-and-swap pada version.
3. Pastikan status active dan giliran cocok.
4. Pastikan expected_version sama dengan version terkini.
5. Deduplicate client_move_id.
6. Hitung clock dari timestamp server; tolak bila pemain sudah timeout.
7. Validasi UCI dengan chess rules engine.
8. Simpan move, FEN, side-to-move, clock, dan version baru secara atomik.
9. Tentukan terminal state (checkmate, draw, dll.).
10. Commit transaksi dan broadcast event yang sudah committed.

Client tidak boleh mengirim FEN final, waktu tersisa, pemenang, atau rating sebagai sumber kebenaran.

## 5. Reconnect dan urutan event

- Setiap perubahan state menaikkan version monotonik.
- Saat reconnect, server mengirim snapshot terkini.
- Jika event log tersedia, server dapat mengirim event setelah last_seen_version; jika tidak, snapshot penuh cukup untuk MVP.
- Pesan duplikat tidak boleh mengubah state dua kali.
- Jam dihitung dari timestamp server dan tetap berjalan ketika pemain terputus.

## 6. Rate limit dan keamanan

- Rate limit login-adjacent API, room join, matchmaking, dan WebSocket message.
- Batasi ukuran payload dan jumlah koneksi per akun/IP.
- Validasi semua input dan enum.
- Gunakan origin policy untuk WebSocket web client.
- Log request_id dan event keamanan tanpa menyimpan token.
- Jangan tampilkan stack trace atau secret kepada client.
- Semua endpoint yang mengubah game state memerlukan autentikasi dan otorisasi.

## 7. Versi dan kompatibilitas

- Prefix `/api/v1`.
- Pesan WebSocket memiliki field type dan version.
- Client yang tidak mendukung tipe event baru harus mengabaikan event non-kritis atau meminta snapshot sesuai kebijakan kompatibilitas.
