# Dashboard Demografi Pegawai DJPS

Dashboard internal berbasis **Python + Streamlit** untuk analisis demografi pegawai Direktorat Jenderal Prasarana Strategis (DJPS). Aplikasi membaca laporan pegawai Excel, melakukan validasi/deduplikasi berbasis NIP, lalu menyajikan agregat demografi yang aman (tanpa identitas pribadi).

> **Catatan privasi:** repositori ini tidak menyertakan data pegawai mentah. Jangan mengunggah file Excel pegawai, hasil ekspor individual, atau data pribadi ke GitHub.

## Fitur

- **Ringkasan eksekutif** — KPI utama (total pegawai, PNS/PPPK, gender, unit/satker indikatif, rata-rata usia, cakupan pendidikan), grafik status × gender, donut gender, distribusi usia & pendidikan, tabel jabatan, dan insight otomatis.
- **Demografi pegawai** — statistik usia, distribusi usia/gender, pendidikan menurut kelompok usia (jumlah/persentase), usia/pendidikan menurut status, matriks pendidikan × usia.
- **Kepegawaian & golongan** — komposisi status × gender, distribusi golongan PNS/PPPK (urutan hierarki atau jumlah terbesar), matriks jabatan × gender.
- **Unit kerja & satuan kerja** — Top-N unit, pencarian unit/satker, matriks PNS/PPPK per unit, drill-down profil unit (usia, pendidikan, jabatan).
- **Kualitas data** — audit sumber penuh (bukan hasil filter): baris sumber, duplikat, NIP konflik/kosong, kelengkapan atribut, audit duplikasi per atribut (hanya jumlah), validasi master satker/lokasi, provinsi tercatat sumber, aturan validasi.
- **Eksplorasi agregat** — tabulasi silang dimensi pilihan pengguna + unduh CSV agregat (tanpa NIP/nama/alamat/tanggal lahir).
- **Filter global** — status, gender, unit, satker, pendidikan, jabatan, golongan, kelompok usia, status validasi satker, provinsi penempatan, rentang usia. Audit kualitas tetap memakai sumber penuh.
- **Ekspor** — setiap tabel agregat dapat diunduh sebagai CSV (`utf-8-sig`).

## Struktur Proyek

```text
.
├── app.py                         # Aplikasi Streamlit (UI, filter, halaman, KPI)
├── pipeline.py                    # Baca Excel, validasi, deduplikasi, normalisasi, agregasi
├── charts.py                      # Visualisasi Plotly (bar/donut) yang konsisten
├── reference.py                   # Enrichment & validasi master satuan kerja/lokasi
├── requirements.txt               # Dependensi Python
├── analisis_kesiapan_data_demografi.ipynb  # Notebook analisis (pakai pipeline/charts yang sama)
├── .streamlit/
│   └── config.toml                # Tema Streamlit
├── data/
│   ├── raw/                       # (lokal) tempat file Excel mentah; tidak di-commit
│   ├── reference/
│   │   └── master_satuan_kerja.csv # Master referensi satker/lokasi (tanpa data pribadi)
│   ├── processed/                 # (lokal) output agregat notebook; tidak di-commit
│   └── audit/                     # (lokal) output audit notebook; tidak di-commit
└── tests/
    └── test_pipeline.py           # Pengujian pipeline/agregasi/grafik/referensi
```

## Cara Menjalankan

### Prasyarat
- Python 3.10+ (disarankan)
- File laporan pegawai Excel (`.xlsx`) dengan kolom wajib: `NIP`, `STATUS PEGAWAI`, `JENIS KELAMIN`, `USIA`, `GOLONGAN`, `TINGKAT PENDIDIKAN`, `JENIS JABATAN`, `UNIT KERJA`, `JABATAN LENGKAP`.

### Windows (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

### macOS / Linux

```bash
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

Aplikasi akan terbuka di alamat lokal yang ditampilkan terminal (umumnya `http://localhost:8501`).

### Sumber data

1. Unggah file Excel lewat panel **Sumber data** di sidebar, **atau**
2. Simpan file Excel di `data/raw/` (folder lokal, tidak di-commit).

Jangan mengekspos aplikasi ke jaringan publik tanpa autentikasi dan persetujuan organisasi.

## Notebook

`analisis_kesiapan_data_demografi.ipynb` memakai `pipeline.py` dan `charts.py` yang sama dengan aplikasi.

1. Buka notebook dari folder proyek.
2. Gunakan kernel dari environment yang sama.
3. Letakkan Excel di `data/raw/` (atau set variabel `SOURCE` secara eksplisit jika ada lebih dari satu file).
4. Jalankan **Run All**.

Notebook dapat menulis agregat ke `data/processed/` dan audit agregat ke `data/audit/` (keduanya di-ignore dari Git). Output notebook yang dibagikan sebaiknya dikosongkan.

## Metodologi & Aturan Data

- **Deteksi header:** baris header Excel dideteksi otomatis (mencari kolom `NIP`, `STATUS PEGAWAI`, `USIA`) dalam 20 baris pertama. Data Excel asli tidak diubah.
- **Deduplikasi NIP:** baris dengan NIP sama dan atribut analitis konsisten dihitung sekali (aturan demografi, bukan penghapusan riwayat sumber). NIP kosong dan NIP dengan konflik atribut dikarantina dari analisis.
- **Usia:** memakai nilai usia snapshot dari Excel (bukan usia terkini). Usia harus bilangan bulat valid 15–80 tahun; di luar itu ditandai tidak valid/kosong. Kelompok usia memakai interval eksplisit: 20–24, 25–29, dst.
- **Pendidikan:** nilai asli dipertahankan di pipeline (`pendidikan_asli`); normalisasi analitis memetakan SD/SLTP/SLTA/SMP/SMA/SMK/D1/D2 ke `Di bawah SM/D-3`, D3 ke `SM/D-3`, S1/D4 ke `S1/D4`. Nilai kosong tetap `Tidak diketahui` (tidak diimputasi).
- **Satuan kerja:** diekstraksi dari segmen `JABATAN LENGKAP` (pola `Satuan Kerja Pelaksanaan Prasarana Strategis ...`), dengan fallback `UNIT KERJA`.
- **Validasi lokasi:** `data/reference/master_satuan_kerja.csv` adalah master referensi pasangan unit/satker. Lokasi hanya ditandai **Terverifikasi** bila status, sumber validasi, dan provinsi penempatan terisi. `PROPINSI` dari sumber diperlakukan sebagai “provinsi tercatat”, bukan bukti lokasi penempatan fisik.
- **Privasi:** output analisis tidak menampilkan NIP, nama, tanggal lahir, alamat, atau ekspor tingkat individu. Agregat kecil tetap berisiko re-identifikasi; gunakan di lingkungan internal dengan pengendalian akses.
- **Agregasi:** persentase grafik standar dihitung terhadap konteks grafik; grafik 100% memakai denominator masing-masing kelompok. Top-N memakai subset yang ditampilkan.

## Master Referensi Satker

File: `data/reference/master_satuan_kerja.csv`

Kolom: `unit_induk`, `nama_satker`, `kode_satker`, `provinsi_penempatan`, `status_validasi`, `sumber_validasi`, `indikasi_wilayah`.

Panduan pemutakhiran:
- Pertahankan `unit_induk` dan `nama_satker` sesuai hasil ekstraksi pipeline.
- Isi `kode_satker` (bila ada), `provinsi_penempatan`, dan `sumber_validasi` (dokumen/rujukan resmi).
- Ubah `status_validasi` menjadi `Terverifikasi` hanya setelah verifikasi.
- Pasangan unit/satker baru yang belum ada di master akan ditandai `Belum dipetakan`.
- Jangan memasukkan data pribadi ke master. Simpan sebagai CSV UTF-8.

## Pengujian

```bash
python -m pytest -q
python -m compileall -q app.py pipeline.py charts.py reference.py
```

Pengujian saat ini mencakup pipeline (deduplikasi/karantina konflik/header), agregasi, serialisasi grafik, dan validasi master referensi.

## Keterbatasan

- Aplikasi belum dilengkapi autentikasi/otorisasi bawaan; jangan expose ke publik.
- Belum ada mekanisme penyamaran otomatis untuk sel agregat kecil.
- Belum ada cross-filter semua chart/cascading filter penuh.
- Rendering browser/interaksi Streamlit perlu diuji lokal (UAT) pada environment target.
- Angka pada dashboard bergantung pada file sumber yang diunggah/dibaca; tidak ada hardcode nilai statistik.

## Lisensi

Belum ditentukan. Tambahkan lisensi sesuai kebijakan organisasi sebelum publikasi luas.
