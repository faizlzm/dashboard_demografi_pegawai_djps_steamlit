# V2.10 — Navigasi Langsung dan Kapitalisasi Judul

- Klik tombol utama Demografi Pegawai dari halaman lain untuk membuka halaman dan submenu sekaligus. Klik lagi pada halaman Demografi untuk menutup submenu tanpa pindah halaman. Klik kembali untuk membuka. Tombol grafik tetap menuju grafik terkait. Navigasi tidak mengubah filter atau tema.
- Judul grafik, judul kelompok, label sumbu dan label antarmuka terpilih memakai kapitalisasi judul. Kata penghubung seperti `dan` dan `menurut` tetap huruf kecil; PNS, PPPK, CPNS dan kode kategori tetap asli. Data, urutan LAKIN dan agregasi tidak berubah. Judul laporan ekspor mengikuti judul grafik bersama.
- Patch dari V2.9: salin seluruh file dalam patch sesuai struktur folder. Tidak perlu install ulang dependencies atau Run All notebook. Restart Streamlit. Uji klik dropdown, submenu, filter dan ekspor di browser lokal.
- Streamlit tidak tersedia di environment pengujian; uji state navigasi dilakukan sebagai unit test, bukan UAT browser Streamlit.

# V2.9 — Filter Global terbuka

- Semua kontrol Filter Global langsung tampil di sidebar; tidak ada expander untuk Profil demografi, Kepegawaian, atau Organisasi & wilayah. Pengelompokan menggunakan judul statis dan pemisah native.
- Reset, state filter, cascading Kelompok penempatan → Unit Kerja / Satuan Kerja, dan konteks laporan tetap sama seperti V2.8. Navigasi, tema, dan sumber data tetap memakai dropdown.
- Patch dari V2.8: cukup ganti `app.py`, lalu restart Streamlit. Tidak perlu instal ulang atau Run All notebook.

# Dashboard Demografi Pegawai DJPS — V2.7

Revisi brief mentor dan penyelarasan Laporan Kinerja Direktorat Jenderal Prasarana Strategis TA 2025 (LAKIN), khususnya Bab I bagian 1.3.2, Tabel 1.3–1.10 (halaman cetak 13–20, PDF 29–36). V2.4 dikembangkan langsung dari source V2.3; pipeline, pengurutan LAKIN, master, notebook dan ekspor dipertahankan. Aplikasi lokal, untuk penggunaan internal.

## Perubahan V2.7 — Navigasi langsung dan tipografi branding

- Tidak ada lagi tombol Buka semua grafik. Dropdown Demografi selalu menyediakan 11 pilihan grafik dan Awal halaman & unduhan, termasuk saat Overview aktif. Setiap tombol native memilih halaman dan tujuan sekaligus, tanpa mengubah filter atau tema. Scroll dijalankan sekali oleh komponen HTML lokal ketika laporan telah dirender; browser harus mengizinkan akses dokumen induk pada iframe Streamlit. Jika data tidak tersedia atau filter kosong, lengkapi sumber/reset filter.
- Logo tetap 54 × 54 px, sudut siku. Judul menjadi 17 px, subtitle 14 px, dua baris rapat (tinggi standar 20 + 2 + 16 + 16 = 54 px). Teks membungkus bila sidebar sangat sempit, logo tetap proporsional.
- Patch V2.6 ke V2.7: app.py, assets/dashboard.css, components/sidebar.py, components/chart_navigation.py, tests/test_pipeline.py. Tidak ada dependensi baru. Stop dan restart Streamlit, tidak perlu setup ulang atau Run All notebook.
- Pengujian native Streamlit tetap perlu dilakukan lokal; uji klik langsung dari Overview, pindah grafik, dan filter aktif. Pengujian terpisah tidak menggantikan UAT Streamlit. Hasil: 9 unit test lulus dengan Excel asli; Chromium menguji 12 tujuan scroll dalam fixture iframe yang sama-origin, serta branding pada lebar 245, 280, 320 dan 360 px. Pada 280–360 px logo dan blok teks sama-sama 54 px; pada 245 px teks membungkus tanpa overflow. Streamlit tidak tersedia di lingkungan pengembangan, sehingga integrasi aktual perlu diuji pada instalasi pengguna.

## Perubahan V2.6 — Indeks grafik & proporsi logo

- Demografi Pegawai menjadi dropdown. Dari halaman lain, buka dropdown lalu klik **Buka semua grafik**. Setelah halaman Demografi aktif, tersedia 11 tautan ke grafik, dikelompokkan dalam tiga bagian sesuai urutan laporan, serta tautan awal halaman/unduhan. Tautan fragment tidak membuat halaman baru atau mengubah filter global. Jika data filter kosong, reset filter sebelum menuju grafik.
- Logo PU bersudut siku (tanpa radius), 54 × 54 px, setinggi blok teks pada layout standar (18 + 4 + 16 + 16 px). Jika teks membungkus di sidebar sangat sempit, logo tetap rata tengah dan tidak terdistorsi. File logo asli dipertahankan.
- Patch untuk V2.5: `app.py`, `assets/dashboard.css`, `components/sidebar.py`, `components/chart_navigation.py` (baru), `tests/test_pipeline.py`. Tidak perlu menginstal ulang atau menjalankan notebook.
- Uji tambahan memeriksa bahwa 11 tujuan navigasi sesuai dengan judul dan urutan laporan. Runtime Streamlit perlu diuji lokal; tautan menggunakan anchor heading native Streamlit.

## Perubahan V2.5 — Margin grafik dan branding

- Semua grafik laporan Plotly menggunakan margin yang memadai, automargin kedua sumbu, jarak judul sumbu, legend sesuai urutan tabel, dan jarak batang yang lebih seimbang. Label segmen yang sangat kecil disembunyikan untuk mencegah benturan; angka tetap tersedia melalui tooltip dan tabel. Toolbar grafik disembunyikan; ekspor laporan tetap tersedia.
- Kartu branding menggunakan satu blok HTML beraliran normal, flexbox lokal, logo PU asli 44 px dan teks dengan jarak yang kompak. CSS tidak mengubah layout internal Streamlit.
- Uji regresi: 8 unit test lulus dengan Excel asli. Sebelas grafik dari data aktual dirender secara terpisah menggunakan Chromium pada viewport 480, 800 dan 1200 px. Pemeriksaan batas label sumbu dan legenda serta benturan judul sumbu Y terhadap angka tidak menemukan masalah pada pengujian tersebut. Kartu branding juga dirender terpisah. Runtime Streamlit lengkap belum diuji karena paket Streamlit tidak tersedia di environment pengembangan.
- Patch V2.5 untuk instalasi V2.4 berisi `app.py`, `charts.py`, `components/sidebar.py`, `assets/dashboard.css`. Tidak ada perubahan dependensi, pipeline, urutan LAKIN, master, notebook atau exporter. Restart Streamlit sesudah mengganti file.

## Perubahan V2.4 — Perbaikan layout native

- Menghapus override CSS terhadap gap blok vertikal, padding sidebar, posisi header, tinggi kartu, dan margin label. Streamlit menangani pengukuran dan susunan elemen secara native.
- Label NAVIGASI, PREFERENSI, PENGATURAN DATA, dan FILTER GLOBAL menggunakan `st.caption` (bukan div HTML). Branding menggunakan `st.container`, `st.columns`, `st.image` dan teks native, dengan logo PU asli.
- KPI memakai `st.metric(border=True)`; Insight Eksekutif memakai container berbingkai native dalam dua kolom, tanpa tinggi minimum buatan. Ringkasan filter juga memakai container native.
- CSS dibatasi pada warna dan alignment tombol navigasi/reset; empat pilihan tema, logo, dropdown, filter, chart/tabel LAKIN, dan ekspor dipertahankan. Sebagian komponen native mengikuti tema dasar Streamlit.
- Paket lengkap tidak berisi Excel mentah. Untuk memperbarui instalasi V2.3 yang sudah berjalan, cukup ganti `app.py`, `components/sidebar.py`, dan `assets/dashboard.css` dari patch V2.4, lalu restart Streamlit. Tidak perlu instal ulang atau Run All notebook.
- Uji regresi dengan Excel aktual: 8 unit test lulus. Pemeriksaan sintaks berhasil. Streamlit tidak tersedia pada environment pengujian dan instalasi paket tidak berhasil, sehingga perbaikan tampilan belum dikonfirmasi lewat browser. Uji pada zoom 100%, 80%, 125%, navigasi, filter, tema, dan ekspor.

## Perubahan V2.2 yang dipertahankan

- Overview hanya KPI dan Insight Eksekutif dinamis; tidak ada chart, tabel, atau KPI Pendidikan Tercatat.
- Satu halaman Demografi Pegawai berisi 11 pasangan grafik dan tabel, terbagi menjadi tiga bagian yang mengikuti urutan LAKIN. Unit kerja induk dan Unit Kerja / Satuan Kerja dibedakan. Tidak ada drill-down atau filter dari klik grafik. Global filter tetap tersedia antarhalaman.
- Filter Status Validasi Satker dan Provinsi Penempatan Terverifikasi dihapus. Status validasi tetap dicatat pada Kualitas Data untuk audit. Filter kelompok penempatan tetap ada.
- Empat tema: Biru Institusional, Navy & Emas, Hijau Teal, Monokrom Slate. Tema mengubah palet grafik, branding, aksen navigasi, KPI, dan laporan. Sebagian widget native Streamlit tetap mengikuti config.toml.
- Unduhan satu laporan penuh: PDF berpaginasi, PNG berupa satu gambar vertikal panjang, XLSX berisi sheet Informasi dan 11 sheet dengan agregat/grafik Excel. Semua ekspor berasal dari konteks filter aktif, bukan screenshot browser. Ekspor tidak memakai Chrome/Kaleido atau koneksi layanan eksternal.
- Navigasi: Overview, Demografi Pegawai, dropdown Data & eksplorasi (Kualitas Data, Eksplorasi Agregat). Tema, sumber, dan filter ada pada panel terpisah.

## Setup Windows (PowerShell)

1. Ekstrak ZIP ke folder baru, jangan menimpa instalasi sebelumnya. Buka folder dashboard_demografi_v2_9 di VS Code.
2. Salin file Excel asli `laporan-pegawai-1795404093676.xlsx` ke `data/raw/`. Data mentah tidak disertakan dalam ZIP. Master satuan kerja sudah disertakan; tidak perlu menggantinya.
3. Jalankan dari folder yang berisi app.py:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -q
```

Python 3.11/3.12 direkomendasikan. Jika menggunakan notebook, pilih `.venv` sebagai kernel, buka `analisis_kesiapan_data_demografi.ipynb`, lalu Run All. Notebook akan membuat agregat CSV dan audit JSON/CSV. Pastikan hanya satu Excel di data/raw atau tentukan variabel lingkungan PEGAWAI_XLSX. Notebook tidak wajib dijalankan untuk menjalankan dashboard.

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

Buka http://127.0.0.1:8501. Jika port sedang dipakai, hentikan aplikasi lama (Ctrl+C) atau tambahkan `--server.port 8502`.

## Unduh laporan

Masuk Demografi Pegawai. Tentukan filter dan tema di sidebar, pilih format PDF/PNG/XLSX lalu klik **Siapkan unduhan** dan **Unduh**. Ketika filter, tema, atau sumber berubah, siapkan laporan ulang. PDF/PNG menampilkan grafik dan tabel dengan nama organisasi disingkat pada grafik, nama lengkap pada tabel. PDF memecah grafik satker panjang per 10 baris, dengan subtotal bagian dan total dimensi di judul. XLSX menyediakan grafik native Excel dan tabel dengan urutan yang sama. Tidak ada data identitas individu di laporan.

## Metodologi dan perbedaan LAKIN

- LAKIN adalah referensi kategori/urutan, bukan sumber angka. Snapshot LAKIN 31 Desember 2025 berisi 982 pegawai; Excel yang digunakan berisi 1.304 pegawai unik.
- Tabel 1.4 (hal. 14–15) menjadi acuan urutan organisasi, bukan Tabel 1.2 yang mempunyai urutan berbeda (Bengkulu/Jambi, Sulawesi Tengah/Tenggara). Direktorat Jenderal sebagai Eselon I tersedia pada daftar urutan namun tidak dibuat sebagai baris pegawai baru apabila tidak ada dalam Excel. Nama satker mengikuti master aktual; alias Jakarta Metropolitan dipertahankan.
- Status PNS, PPPK, CPNS; golongan PNS/CPNS dan PPPK masing-masing diurutkan sesuai hierarki; Jabatan Struktural, Fungsional, Pelaksana, lalu kategori tambahan. Kategori yang tidak ada dalam konteks filter tidak dipaksakan muncul.
- Usia 21–25, 26–30, 31–35, 36–40, 41–45, 46–50, 51–55, 56–60 (batas inklusif). Jika ada usia valid di luar rentang tersebut, kategori tambahan ditampilkan. Usia memakai nilai snapshot, bukan dihitung ulang berdasarkan tanggal hari ini.
- Pendidikan satu dimensi mengikuti Tabel 1.9, rendah ke tinggi; silang usia–pendidikan mengikuti Tabel 1.8 (tinggi ke rendah). S3 serta Tidak diketahui tetap ada. Label SM/D-3 dipertahankan sesuai Excel (posisi D3 dalam urutan), bukan menyatakan seluruhnya D3. SLTA/SLTP/SD dipetakan ke Di bawah D3. Tidak ada imputasi pendidikan kosong. Jabatan Lainnya tidak dipaksa ke kategori LAKIN.
- Master 39 unit/satker berasal dari Excel; lima unit pusat dikonfirmasi pengguna, 34 satker daerah belum diverifikasi untuk lokasi fisik pegawai. LAKIN memberi acuan organisasi 2025 tetapi tidak membuktikan lokasi aktual setiap pegawai. Kolom urutan_lakin ditambahkan sebagai metadata; kode resmi satker tidak dikarang.
- Data mentah dibaca tanpa modifikasi; NIP digunakan internal untuk deduplikasi, tidak dipaparkan. Konflik demografi dikarantina. Audit kualitas data memakai seluruh sumber, tidak mengikuti filter global.

## Hasil pengujian

Dengan Excel asli: 1.318 baris sumber, 47 kolom, 1.304 NIP unik, 14 duplikat tambahan, 0 konflik demografi, 869 PNS, 435 PPPK, 846 laki-laki, 458 perempuan, 39 unit/satker, 239 pusat dan 1.065 daerah (klasifikasi organisasi), 2 pendidikan kosong. Kelompok usia 21–25: 91; 26–30: 321; 31–35: 269; 36–40: 208; 41–45: 199; 46–50: 107; 51–55: 80; 56–60: 29. Delapan unit test lulus, tujuh code cell notebook dijalankan. PDF, PNG, XLSX dihasilkan dengan data aktual. Tanpa Excel asli, benchmark snapshot akan dilewati (skip).

### UAT yang perlu dilakukan di browser

- Overview hanya KPI dan insight (tidak ada grafik/tabel); tujuh KPI untuk snapshot ini.
- Demografi Pegawai memiliki sebelas grafik/tabel, tanpa drill-down; urutan tabel sama dengan grafik. Saat klik kolom tabel, pengguna dapat menyortir tampilan sementara; data ekspor tetap mengikuti urutan LAKIN.
- Filter PNS: 869; PPPK: 435; S1/D4: 953; usia 26–30: 321; Pusat: 239. Reset: 1.304. Uji kombinasi kosong dan tab lain.
- Uji empat tema dan tiga format unduhan, termasuk setelah mengganti filter.
- Periksa label, sidebar, ukuran browser. Streamlit tidak tersedia dalam environment pengembangan sehingga pengujian runtime/browser masih perlu dilakukan oleh pengguna.

## Struktur kode

`app.py`: dashboard; `components/sidebar.py`: navigasi dan filter; `assets/dashboard.css`: styling; `assets/logo_kementerian_pu.svg` dan `.png`: branding; `pipeline.py`: validasi/cleaning; `reference.py`: master; `lakin.py`: urutan; `reporting.py`: tabel kanonis; `charts.py`: Plotly; `themes.py`: palet; `exporters.py`: laporan; `tests/`: pengujian. Seluruh output notebook disimpan di data/processed dan data/audit.

## Keamanan

Jangan unggah Excel mentah atau hasil internal ke repositori publik. Aplikasi hanya diikat pada localhost, belum memiliki autentikasi/RBAC untuk produksi. File sumber dan audit hasil eksekusi tidak dikemas dalam ZIP. Simpan laporan sesuai kebijakan instansi.
