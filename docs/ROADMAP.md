# Roadmap — Chess Arena Online

## Status saat ini (26 Desember 2026)

Fondasi backend sudah mulai diimplementasikan. Ini bukan berarti MVP sudah selesai.

| Komponen | Status |
|---|---|
| Spesifikasi produk, API, database, arsitektur, keamanan, testing, deployment | Terdokumentasi sebagai rancangan/panduan |
| FastAPI + health endpoint | Implemented |
| python-chess wrapper + unit tests | Implemented |
| Game Service + in-memory repository + unit tests | Implemented; development only |
| Backend CI | Aktif; run #7 lulus dengan 22 tes |
| Supabase Auth/JWT verification | Belum |
| PostgreSQL repository dan migration | Belum |
| Public game REST/WebSocket | Belum |
| Matchmaking, friend room, clocks | Belum |
| Stockfish | Belum |
| Web, Android, Delphi clients | Belum |
| Production deployment | Belum |

## Prinsip pelaksanaan

Bangun dan uji satu alur end-to-end sebelum memperbanyak platform. Client Web menjadi reference client pertama; setelah API dan protokol stabil, Android dan Delphi mengimplementasikan kontrak yang sama.

## Phase 0 — Project foundation
- [x] Tetapkan keputusan arsitektur awal dan versi runtime backend.
- [x] Siapkan repository dan struktur backend awal.
- [x] Tambahkan dokumentasi produk, arsitektur, keamanan, pengujian, dan operasional.
- [ ] Tetapkan coding standards dan aturan kontribusi rinci.
- [ ] Lengkapi CI dengan lint, type-check, dependency/security scan, dan build checks.
- [x] Buat daftar konfigurasi environment; tidak menyimpan secret di Git.

Exit criteria: struktur proyek dan pipeline dasar berjalan. **Fondasi awal tercapai; quality gates lanjutan masih terbuka.**

## Phase 1 — Chess rules and backend foundation
- [x] FastAPI app dan health endpoint.
- [ ] Supabase Auth token verification.
- [ ] Database schema dan RLS migrations (setelah review dan persetujuan).
- [x] Integrasi python-chess untuk validasi legal move.
- [ ] Lengkapi unit test repetition dan seluruh kondisi draw yang relevan.
- [x] Model game state, versioning dasar, dan in-memory move history.
- [ ] Server-authoritative clock dan timeout.
- [ ] REST profile, game snapshot, dan history dasar.

Exit criteria: backend dapat membuat game uji, menerima langkah legal, menolak langkah ilegal, dan menentukan kondisi akhir secara konsisten. **Aturan catur dan service dasar tersedia; autentikasi, persistence, clock, dan API publik masih harus dibuat.**

## Phase 2 — Real-time multiplayer
- [ ] WebSocket authentication.
- [ ] Subscribe, snapshot, reconnect.
- [ ] Submit move dengan expected_version dan idempotency key.
- [ ] Clock authoritative dan timeout.
- [ ] Matchmaking queue transaksional.
- [ ] Private room dan kode undangan.
- [ ] Resign, draw offer/claim, dan disconnect handling.
- [ ] Integration test dua client simultan dan race conditions.

Exit criteria: dua browser berbeda dapat menyelesaikan pertandingan online tanpa state divergence.

## Phase 3 — Web reference client
- [ ] React + TypeScript shell.
- [ ] Login/register.
- [ ] Home dan pilihan mode.
- [ ] Papan catur, drag/tap interaction, legal move hints.
- [ ] Jam dan status koneksi.
- [ ] Online matchmaking dan friend room.
- [ ] Game result, history, dan replay.
- [ ] Responsive desktop/mobile browser.

Exit criteria: pemain dapat login dan memainkan game end-to-end dari browser.

## Phase 4 — AI and rating
- [ ] Integrasi Stockfish dan pengelolaan proses/resource.
- [ ] Lima preset tingkat kesulitan.
- [ ] Computer game lifecycle.
- [ ] Elo calculation dan rating terpisah Bullet/Blitz/Rapid.
- [ ] Finalisasi game + update rating dalam satu transaksi.
- [ ] Leaderboard dan statistik.
- [ ] Test rating dengan hasil menang/kalah/seri dan idempotency.

Exit criteria: game AI dapat dimainkan dan game online valid memperbarui rating tepat sekali.

## Phase 5 — Android client
- [ ] Kotlin project dan desain visual.
- [ ] Auth dan profile.
- [ ] Board interaction.
- [ ] WebSocket, reconnect, dan timer.
- [ ] Matchmaking, friend room, AI, history.
- [ ] Build APK melalui GitHub Actions.
- [ ] Uji lintas perangkat dan jaringan.

Exit criteria: Android dapat bermain melawan browser dengan aturan yang sama.

## Phase 6 — Windows Delphi client
- [ ] Delphi VCL project.
- [ ] Auth dan REST client.
- [ ] WebSocket client.
- [ ] Board rendering dan input.
- [ ] Timer, reconnect, room, AI, history.
- [ ] Build Windows melalui runner yang sesuai.
- [ ] Uji pertandingan Windows vs Android/Web.

Exit criteria: Windows dapat bermain melawan platform lain.

## Phase 7 — MVP hardening and release
- [ ] Security review dan RLS tests.
- [ ] Load test matchmaking/WebSocket.
- [ ] Backup dan restore test.
- [ ] Monitoring, structured logs, dan alert dasar.
- [ ] Privacy policy dan terms.
- [ ] Test matrix Android/Windows/Web.
- [ ] Release checklist dan rollback plan.

Exit criteria: MVP stabil, terdokumentasi, dan dapat dipasang/digunakan publik.

## Setelah MVP
- Tournament/league.
- Spectator mode.
- Chat dan friend presence.
- Clubs/teams.
- Analisis pertandingan dan review engine.
- Moderation/reporting.
- Anti-cheat analysis dengan human review.
- Optimasi kapasitas dan biaya.

## Definisi MVP 1.0

MVP dinyatakan tercapai ketika:
1. Satu akun bekerja pada Web, Android, dan Windows.
2. Dua pemain pada platform berbeda dapat menyelesaikan pertandingan online.
3. Room teman dan matchmaking bekerja.
4. Timer, disconnect/reconnect, resign, draw, dan timeout konsisten.
5. Pemain dapat melawan Stockfish.
6. Rating, leaderboard, history, dan replay dasar tersedia.
7. Tidak ada client yang dapat memalsukan langkah, waktu, hasil, atau rating.
8. CI dan test utama lulus.
