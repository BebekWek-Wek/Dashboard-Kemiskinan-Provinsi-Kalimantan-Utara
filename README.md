# Poverty Intelligence Dashboard – Kalimantan Utara
## Menjalankan (Python 3.10+)
    pip install -r requirements.txt
    streamlit run app.py
## Data otomatis
Dashboard tampil dari data lokal; data dicek di latar belakang tiap 24 jam.
## Peta
Diunduh otomatis dari layanan resmi BIG saat pertama dibuka, lalu disimpan di data/geo/. Berkas SHP/GeoJSON sendiri di data/geo/ akan diutamakan untuk peta Kaltara.
## Gambar (opsional)
`assets/`: hero.jpg, kota.jpg, hutan.jpg (ilustrasi dari mockup); tambahkan logo_bps.png bila ada.
## Keamanan
API key hanya disimpan lokal di `.streamlit/secrets.toml`.
## Berkas
- app.py: navigasi
- views/: empat menu
- src/: config, bps_api (API, cache, error), data (olah/validasi), charts, geo, ui
- data/: raw (JSON), processed (CSV bersih), manual, geo
## Catatan visualisasi
Tiap grafik memuat pertanyaan (judul), variabel (label sumbu), cara membaca, dan batasan.
Lollipop: peringkat. Garis: urutan waktu. Heatmap: wilayah x tahun. Dumbbell: dua periode (posisi pada skala sama).
Scatter/bubble: hubungan 2-3 variabel. Batang 100%: komposisi. Spearman: hanya lintas provinsi (n cukup).

Lambang daerah (opsional): assets/lambang_bulungan.png, lambang_malinau.png, lambang_nunukan.png, lambang_tana_tidung.png, lambang_tarakan.png.
Ikon: Bootstrap Icons (MIT).

Galeri: foto di assets/galeri/ otomatis tampil di bawah Menu 1; nama berkas menjadi keterangan.

## API key
Salin `.streamlit/secrets.toml.example` menjadi `.streamlit/secrets.toml`, lalu isi key Anda. Jangan bagikan file itu.
## Sinkronisasi
Berjalan di latar belakang. Manual: `python -m src.auto` (tambahkan `--cari` untuk mencari ulang variabel yang gagal).

## Catatan v15
Dashboard membaca CSV lokal. Sinkronisasi BPS hanya manual (tombol di sidebar atau `python -m src.auto`). Peta: tombol di kotak peta atau `python -m src.geo`. TPT dan UMK ada di data/manual/sosial.csv beserta sumbernya.
