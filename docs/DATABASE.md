# Database Design

Rancangan awal untuk Supabase PostgreSQL. Ini adalah spesifikasi, bukan migration yang sudah dijalankan. Nama tabel menggunakan snake_case.

## 1. Prinsip

- Gunakan UUID sebagai primary key.
- `profiles.id` mereferensikan `auth.users.id`.
- Simpan waktu dalam timestamptz UTC.
- Simpan langkah sebagai event berurutan; jangan mengandalkan FEN client.
- Backend memakai transaksi untuk matchmaking, penyelesaian game, dan rating.
- Client tidak memperoleh hak tulis langsung pada game state, moves, queue, atau ratings.
- Service-role key hanya di backend.

## 2. Tabel

### profiles
| Kolom | Tipe | Aturan |
|---|---|---|
| id | uuid | PK, FK auth.users(id), on delete cascade |
| username | text | unique, lowercase, validasi panjang/karakter |
| display_name | text | not null |
| avatar_url | text | nullable |
| country_code | char(2) | nullable |
| created_at | timestamptz | default now() |
| updated_at | timestamptz | default now() |

### player_ratings
| Kolom | Tipe | Aturan |
|---|---|---|
| player_id | uuid | PK, FK profiles(id) |
| bullet_rating | integer | default 1200 |
| blitz_rating | integer | default 1200 |
| rapid_rating | integer | default 1200 |
| bullet_games | integer | default 0 |
| blitz_games | integer | default 0 |
| rapid_games | integer | default 0 |
| updated_at | timestamptz | default now() |

Statistik menang/kalah/seri dapat disimpan di tabel agregat terpisah atau dihitung dari hasil game. Jangan menggandakan data tanpa kebutuhan performa.

### games
| Kolom | Tipe | Aturan |
|---|---|---|
| id | uuid | PK |
| white_player_id | uuid | FK profiles(id), nullable untuk AI |
| black_player_id | uuid | FK profiles(id), nullable untuk AI |
| game_mode | text | online, friend, computer |
| time_control | text | bullet, blitz, rapid |
| initial_seconds | integer | not null |
| increment_seconds | integer | not null |
| initial_fen | text | not null |
| current_fen | text | not null |
| status | text | waiting, active, finished, aborted |
| result | text | white_win, black_win, draw, nullable |
| termination | text | checkmate, resignation, timeout, stalemate, repetition, fifty_move, insufficient_material, agreement, abandonment, nullable |
| side_to_move | text | white / black |
| white_time_ms | bigint | remaining time snapshot |
| black_time_ms | bigint | remaining time snapshot |
| last_move_at | timestamptz | nullable |
| version | bigint | monotonic state version |
| created_at | timestamptz | default now() |
| started_at | timestamptz | nullable |
| finished_at | timestamptz | nullable |

Constraint: untuk game online, kedua pemain harus berbeda. Validasi kombinasi game_mode, status, result, dan termination dilakukan di backend dan dapat diperkuat dengan CHECK constraints.

### game_moves
| Kolom | Tipe | Aturan |
|---|---|---|
| id | bigint generated identity | PK |
| game_id | uuid | FK games(id) on delete cascade |
| ply | integer | not null |
| player_id | uuid | FK profiles(id), nullable untuk langkah AI |
| uci | text | not null |
| san | text | not null |
| fen_after | text | not null |
| created_at | timestamptz | default now() |

Unique constraint: (game_id, ply). Backend hanya menambah langkah setelah validasi. Jangan izinkan update/delete dari client.

### matchmaking_queue
| Kolom | Tipe | Aturan |
|---|---|---|
| player_id | uuid | PK, FK profiles(id) |
| time_control | text | bullet, blitz, rapid |
| rating_snapshot | integer | not null |
| queued_at | timestamptz | default now() |
| region | text | nullable |

Antrean harus diproses secara atomik, misalnya dengan transaksi PostgreSQL dan SELECT ... FOR UPDATE SKIP LOCKED. Untuk skala lebih besar, pertimbangkan Redis; bukan syarat MVP.

### friendships
| Kolom | Tipe | Aturan |
|---|---|---|
| requester_id | uuid | FK profiles(id) |
| receiver_id | uuid | FK profiles(id) |
| status | text | pending, accepted, blocked |
| created_at | timestamptz | default now() |
| updated_at | timestamptz | default now() |

PK gabungan (requester_id, receiver_id), larang pertemanan dengan diri sendiri, dan normalisasi arah pasangan agar tidak ada relasi ganda.

### game_rooms
| Kolom | Tipe | Aturan |
|---|---|---|
| id | uuid | PK |
| room_code_hash | text | unique |
| host_player_id | uuid | FK profiles(id) |
| game_id | uuid | nullable FK games(id) |
| status | text | open, paired, expired, cancelled |
| expires_at | timestamptz | not null |
| created_at | timestamptz | default now() |

Simpan hash kode room, bukan kode undangan mentah. Kode harus cukup acak dan memiliki batas percobaan.

### game_events (opsional untuk audit)
| Kolom | Tipe | Aturan |
|---|---|---|
| id | bigint generated identity | PK |
| game_id | uuid | FK games(id) |
| event_type | text | not null |
| actor_id | uuid | nullable |
| payload | jsonb | data minimum, tanpa secret |
| created_at | timestamptz | default now() |

## 3. Relasi utama

- auth.users 1—1 profiles.
- profiles 1—1 player_ratings.
- profiles berpartisipasi dalam banyak games.
- games 1—N game_moves.
- profiles 1—0/1 matchmaking_queue.
- profiles saling terhubung melalui friendships.
- game_rooms dapat menunjuk ke game setelah dua pemain bergabung.

## 4. Index yang direncanakan

- profiles(username) unique.
- game_moves(game_id, ply) unique.
- games(status, created_at).
- games(white_player_id, finished_at).
- games(black_player_id, finished_at).
- matchmaking_queue(time_control, queued_at).
- game_rooms(room_code_hash) unique.
- game_rooms(expires_at) untuk pembersihan room.

Tambahkan partial indexes untuk game aktif bila hasil pengukuran menunjukkan kebutuhan.

## 5. RLS dan akses

- profiles: pengguna dapat membaca profil publik dan mengubah kolom profil miliknya yang diizinkan.
- player_ratings: baca publik; tidak ada update dari client.
- games/game_moves: pemain terkait dapat membaca sesuai kebijakan privasi; semua write melalui backend.
- matchmaking_queue: tidak ada akses langsung dari client; gunakan API backend.
- friendships: hanya pihak terkait dapat membaca/mengubah permintaan sesuai transisi status.
- game_rooms: akses melalui backend untuk mencegah enumerasi kode.
- game_events: tidak dapat diubah client.

RLS harus diaktifkan dan policy diuji dengan akun berbeda. Backend tetap memvalidasi otorisasi; RLS bukan pengganti validasi aplikasi.

## 6. Transaksi penting

### Matchmaking
1. Kunci kandidat antrean menggunakan transaksi dan SKIP LOCKED.
2. Pastikan kedua pemain belum punya game aktif.
3. Hapus kedua antrean.
4. Buat satu game dan tetapkan warna.
5. Commit; kirim notifikasi melalui WebSocket.

### Apply move
1. Kunci row game atau gunakan optimistic version check.
2. Pastikan status active, pemain benar, giliran benar, dan ply/version sesuai.
3. Hitung waktu server dan periksa timeout.
4. Validasi UCI dengan chess rules engine.
5. Simpan move, FEN baru, jam, side_to_move, dan version.
6. Jika game berakhir, finalisasi hasil serta rating dalam transaksi.
7. Commit sebelum mengirim event ke kedua client.

### Finish game
Gunakan idempotency guard: game hanya boleh difinalisasi sekali. Pembaruan rating dan statistik harus berada dalam transaksi yang sama dengan perubahan status game.

## 7. Catatan evolusi

Skema ini fondasi MVP. Sebelum membuat migration, tinjau constraint, enum/check, kebijakan retensi, indeks, dan strategi backup. Jangan memasukkan kredensial atau data pribadi nyata ke seed.
