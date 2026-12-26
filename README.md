# Chess Arena Online

Game catur lintas platform untuk Android, Windows, dan Web. Produk **Free to Play** dengan mode multiplayer online dan bermain melawan komputer (AI).

## Status proyek

- Tahap: fondasi backend dan mesin aturan catur sudah dibuat.
- FastAPI, wrapper aturan catur, dan Game Service berbasis memori sudah tersedia.
- GitHub Actions backend CI terakhir: **22 tes lulus** (run #7).
- Belum ada autentikasi produksi, database persisten, multiplayer WebSocket, aplikasi client, atau deployment produksi.

## Keputusan produk

- Platform: Android + Windows + Web.
- Mode: online multiplayer + AI, termasuk opsi bermain offline melawan komputer.
- Model akses: gratis; tidak ada pembelian yang memberi keunggulan kompetitif.
- Satu akun lintas platform.
- Satu backend dan protokol pertandingan bersama.
- Server authoritative: server memvalidasi langkah, waktu, status, dan hasil pertandingan.

## Teknologi rancangan

| Area | Pilihan |
|---|---|
| Android | Kotlin native |
| Windows | Delphi VCL |
| Web | TypeScript + React |
| Backend/API | Python + FastAPI |
| Real-time | WebSocket |
| Aturan catur | python-chess di server; library client hanya untuk tampilan/interaksi |
| AI | Stockfish |
| Database/Auth | Supabase PostgreSQL + Supabase Auth |
| Web hosting | Cloudflare Pages (opsi) |
| CI/build | GitHub Actions |

Teknologi dan free-tier perlu diverifikasi kembali saat implementasi. Gratis untuk pemain tidak berarti seluruh infrastruktur bebas biaya tanpa batas.

## Dokumentasi

Mulai dari [Indeks Dokumentasi](docs/README.md) untuk melihat seluruh spesifikasi, rancangan database/API, arsitektur, keamanan, pengujian, dan deployment.

Dokumen utama:
- [Project Specification](docs/PROJECT_SPEC.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Database Design](docs/DATABASE.md)
- [API & WebSocket Specification](docs/API_SPEC.md)
- [Roadmap MVP](docs/ROADMAP.md)
- [Game Service](docs/GAME_SERVICE.md)
- [Security](docs/SECURITY.md)
- [Testing](docs/TESTING.md)
- [Deployment](docs/DEPLOYMENT.md)

## Prinsip keamanan

1. Client tidak pernah menjadi sumber kebenaran untuk langkah, timer, rating, atau hasil.
2. Semua langkah multiplayer divalidasi backend.
3. Kredensial `service_role` Supabase hanya berada di backend, tidak pernah di aplikasi client.
4. Tabel pertandingan dan rating tidak dapat dimodifikasi langsung oleh pemain.
5. Operasi penyelesaian pertandingan dan pembaruan rating harus idempotent dan transaksional.

## Struktur repository target

```text
backend/       FastAPI, game service, WebSocket, tests
android/       Kotlin Android client
desktop/       Delphi VCL client
web/           React + TypeScript client
database/      SQL migrations dan seed non-rahasia
docs/          Spesifikasi dan keputusan teknis
.github/       GitHub Actions workflows
```

Struktur client dan database di atas masih merupakan target; belum seluruh folder dibuat. Tidak ada secret, password, atau kredensial yang disimpan di repository ini.
