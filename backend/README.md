# Chess Arena Online — Backend

Backend awal menggunakan Python 3.12+ dan FastAPI.

## Menjalankan lokal

Dari direktori `backend`:

```bash
python -m venv .venv
```

Aktifkan virtual environment, lalu:

```bash
python -m pip install -e ".[dev]"
uvicorn app.main:app --reload
```

Endpoint pemeriksaan:

- `GET /health` — status layanan.
- `GET /` — informasi API.
- `/docs` — dokumentasi OpenAPI saat aplikasi berjalan.

## Konfigurasi

Salin `.env.example` menjadi `.env` bila ingin mengubah konfigurasi lokal. Jangan commit secret atau file `.env`.

## Batas tahap fondasi

Belum ada koneksi database, autentikasi, matchmaking, WebSocket, maupun endpoint permainan. Aturan catur dan seluruh keputusan pertandingan nantinya harus divalidasi backend, bukan dipercaya dari client.
