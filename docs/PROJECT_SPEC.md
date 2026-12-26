# Chess Arena Online — Project Specification

## 1. Visi produk

Chess Arena Online adalah permainan catur digital lintas platform yang mempertemukan pemain Android, Windows, dan Web dalam satu ekosistem. Produk gratis, mudah diakses, dan menjaga integritas pertandingan melalui server authoritative.

## 2. Sasaran platform

- Android: aplikasi native Kotlin.
- Windows: aplikasi desktop Delphi VCL.
- Web: aplikasi React + TypeScript.
- Semua platform memakai akun, API, format data, dan protokol pertandingan yang sama.

## 3. Mode permainan

### 3.1 Online Match
- Matchmaking otomatis berdasarkan kontrol waktu dan rentang rating.
- Pemain dipasangkan dengan lawan yang sesuai.
- Server membuat game dan menetapkan warna.
- Satu pemain maksimal mempunyai satu pertandingan aktif pada MVP.

### 3.2 Play with Friend
- Pemain membuat private room dan membagikan kode/link undangan.
- Pemilik room dapat memilih warna atau menyerahkan pilihan warna secara acak.
- Room memiliki masa berlaku dan batas jumlah peserta dua pemain.
- Spectator tidak termasuk MVP.

### 3.3 Play vs Computer
- Stockfish menjadi engine AI.
- Lima preset tingkat kesulitan untuk pengalaman pengguna; kedalaman/waktu pencarian dikontrol backend atau engine wrapper.
- MVP online dapat memakai server AI; mode offline lokal dapat menyusul setelah integrasi platform stabil.
- Langkah AI tetap diperiksa oleh aturan catur.

## 4. Kontrol waktu

Preset awal yang diusulkan:
- Bullet: 1+0 dan 2+1.
- Blitz: 3+0, 3+2, dan 5+0.
- Rapid: 10+0 dan 15+10.
- Classical: ditunda setelah MVP.

Format kontrol waktu disimpan sebagai initial_seconds dan increment_seconds. Server menghitung sisa waktu dari timestamp server, bukan mempercayai jam client.

## 5. Aturan catur

Backend harus mendukung aturan standar:
- Legal move, check, checkmate, stalemate.
- Castling dan en passant.
- Pawn promotion.
- Draw berdasarkan insufficient material, stalemate, threefold repetition, dan aturan 50-move.
- Resign, timeout, dan agreed draw.
- Validasi urutan giliran dan status game.

Aturan klaim draw yang memerlukan tindakan pemain harus dibedakan dari kondisi draw otomatis. Detail perilaku mengikuti implementasi aturan catur yang dipilih dan diuji.

## 6. Akun dan profil

- Registrasi/login melalui Supabase Auth.
- Username unik dan display name.
- Avatar opsional.
- Negara opsional.
- Satu akun dapat login dari ketiga platform.
- Pemain dapat memperbarui data profil yang diizinkan, tetapi tidak dapat mengubah rating atau hasil pertandingan.

## 7. Rating dan statistik

Rating terpisah untuk Bullet, Blitz, dan Rapid. Sistem awal menggunakan Elo dengan rating awal 1200 dan K-factor yang ditetapkan konfigurasi server. Rumus, K-factor, dan perlakuan pemain provisional didokumentasikan dan diuji sebelum rating publik diaktifkan.

Statistik: games played, wins, losses, draws, win rate, dan rating tertinggi. Rating dihitung hanya dari pertandingan valid yang selesai.

## 8. Riwayat dan replay

- Simpan setiap langkah dalam UCI dan SAN.
- Simpan FEN setelah setiap langkah untuk pemulihan dan replay.
- Simpan metadata kontrol waktu, pemain, warna, hasil, serta waktu mulai/selesai.
- Replay MVP dapat memutar langkah maju/mundur dari daftar langkah.

## 9. Integritas dan anti-cheat dasar

- Server adalah satu-satunya otoritas untuk legalitas langkah, giliran, timer, hasil, dan rating.
- Client mengirim permintaan langkah, bukan status papan final.
- Server memeriksa game ID, pemain, giliran, status, dan legalitas langkah.
- Gunakan sequence number/ply untuk menolak langkah duplikat atau kedaluwarsa.
- Jangan menerima FEN atau rating yang dikirim client sebagai kebenaran.
- Simpan audit event penting.
- Analisis engine untuk mendeteksi kecurangan bukan fitur MVP; jangan melakukan pemblokiran otomatis tanpa bukti dan proses banding.

## 10. Koneksi dan pemulihan

- WebSocket untuk update pertandingan real-time.
- Reconnect menggunakan token sesi yang terautentikasi dan game state dari server.
- Disconnect tidak otomatis mengakhiri game; jam tetap berjalan.
- Aturan grace period dan hasil timeout harus konsisten dan diputuskan server.
- Client menerima snapshot lengkap saat reconnect, kemudian melanjutkan event berdasarkan sequence number.

## 11. UX dan visual

Arah visual: navy, biru, dan putih; bersih, responsif, fokus pada papan catur.
Layar utama: Home, Play, Game, Profile, Leaderboard, History, Settings.
Game screen: papan, jam kedua pemain, indikator giliran, status check, tombol resign/draw, dan koneksi.

## 12. Di luar MVP

- Turnamen dan liga.
- Chat dan voice.
- Spectator mode.
- Klub, tim, dan komunitas.
- Analisis pascapertandingan mendalam.
- Monetisasi kosmetik opsional.
- Anti-cheat berbasis analisis engine skala besar.

## 13. Prinsip arsitektur

Backend FastAPI mengelola autentikasi terverifikasi, matchmaking, room, game lifecycle, WebSocket, aturan catur, clock, dan rating. Supabase menyediakan Auth dan PostgreSQL. Supabase Realtime bukan jalur otoritatif untuk langkah pertandingan; WebSocket game server yang mengirim event pertandingan.
