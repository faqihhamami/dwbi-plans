# DWBI Plans

Katalog pola (*plan*) untuk mata kuliah **Data Warehouse dan Business Intelligence**: 24 kartu dalam 5 kelompok,
dengan data latihan **multi-source** minimarket fiktif *Toko Segar* (POS MySQL, toko online JSON, CRM CSV, CSV pemasok).

| kelompok | minggu | isi |
|---|---|---|
| A · Mengapa gudang data | 1–2 | OLTP vs OLAP, inventaris sumber, bus matrix |
| B · Pemodelan dimensional | 3–5 | grain, jenis fakta, dimensi tanggal, star vs snowflake |
| C · Profiling dan pembersihan multi-source | 6–7 | profiling, standarisasi, pemetaan kode, deduplikasi, tabel reject |
| D · Memuat gudang data (ETL) | 8–10 | surrogate key, SCD 1 dan 2, memuat fakta, muat inkremental, job Pentaho |
| E · OLAP dan BI | 11–13 | roll-up, slice/dice/pivot, peringkat, running total & YoY, measure KPI, dasbor |

Setiap kartu berisi:

- **lihat**: trace langkah demi langkah bergaya konsol `mysql>` / `dwh=#`, lembar desain, atau alur step Pentaho;
  termasuk contoh *versi bug* yang tidak error tapi angkanya salah
- **langkah**: resep yang berlaku di tool mana pun
- **kode**: MySQL dan PostgreSQL, ditambah Pentaho PDI dan/atau DAX (Power BI) bila relevan
- **jebakan**: kesalahan yang paling sering muncul, bertanda bila *tanpa error*
- **coba**: tiga soal kuis (jawabannya diperiksa otomatis terhadap data) dan satu latihan
- **bandingkan**: plan yang mirip dan peta prasyarat

Situs ini statis: hanya HTML, CSS, dan JavaScript. Tidak ada server dan tidak ada basis data.

---

## Cara memasang di GitHub Pages

1. Buat repositori baru bernama `dwbi-plans` (Public) di akun yang sama dengan halaman profil.
2. Klik **uploading an existing file**, seret **semua isi** folder ini (bukan foldernya), lalu **Commit changes**.
3. **Settings → Pages → Deploy from a branch → main / (root) → Save**.
4. Situs tampil di `https://<username>.github.io/dwbi-plans/`. Tautan "← profil" di bilah atas mengarah ke halaman utama `https://<username>.github.io/`.

Mencoba di komputer sendiri: klik dua kali `index.html`.

---

## Struktur folder

```
index.html              katalog, data latihan, pencari plan
referensi.html          buku, riset, dan dokumentasi
plans/<slug>.html       satu halaman per kartu (dibuat oleh build.py)
data/catalog.js         daftar semua kartu (dibuat oleh build.py)
data/plans/<slug>.js    isi satu kartu (dibuat oleh build.py)
assets/css/dwplans.css  tema konsol (aksen mint)
assets/js/plan.js       mesin tampilan: tabel, ERD, alur Pentaho, grafik batang
tools/build.py          skrip build + data latihan (SQLite)
tools/src/*.py          SUMBER isi kartu, satu berkas per kelompok (A–E)
tools/i18n/             terjemahan EN
```

---

## Mengubah atau menambah kartu

Isi kartu ditulis di `tools/src/`. Setelah mengubah, jalankan `python3 tools/build.py` (Python 3 saja). Skrip ini:

- membangun data latihan di SQLite: empat sumber + gudang data hasil ETL (`dim_*`, `fakta_*`);
- menjalankan setiap kueri trace, jadi angka di tabel dan grafik **dihitung**, bukan diketik;
- memeriksa jawaban kuis yang punya `chk=(sql, harapan)` dan **gagal** bila tidak cocok;
- menulis ulang `data/` dan `plans/`.

Panel yang tersedia di trace:

- `T(judul, sql=… | cols=…, rows=…, mk=…, rn=…, group=…)`: tabel (konsol atau lembar kerja)
- `ERD(judul, w, h, [Ent(…), Lnk(…), Note(…)], hi=[…])`: diagram (dipakai untuk star schema)
- `Flow(judul, [N(id, nama, kolom, baris, tipe, sub)], [(dari, ke, label, 'err')], hi=[…], ok=[…], dim=[…])`: alur step Pentaho
- `Bars(judul, sql=…, fmt="rp", mk=…)`: grafik batang mendatar

Trace bergaya Pentaho memakai `lang="pdi"`; lembar desain memakai `lang="text"`.
Kode kartu: `code=dict(mysql=…, pg=…, pdi=…, dax=…, text=…)`, semua opsional.

---

## Bahasa Indonesia dan Inggris (ID/EN)

Sama seperti Database Plans: teks ID di `tools/src/`, terjemahan per kelompok di `tools/i18n/en_<g>.py`
dengan urutan sama persis seperti `tools/i18n/id/<g>.txt` (dibuat ulang oleh build). `"="` berarti dibiarkan apa adanya.
Periksa dengan `python3 tools/i18n_check.py`. Nama tabel, kolom, data, dan kode tidak diterjemahkan.
Pilihan bahasa tersimpan di peramban dan sama untuk profil, Database Plans, dan DWBI Plans.

---

## Lisensi

- Teks dan isi pelajaran: **CC BY-SA 4.0**
- Kode (HTML, CSS, JavaScript, skrip build, contoh SQL/DAX/PDI): **MIT**

Pemodelan dimensional mengikuti Kimball & Ross (2013). Format katalog plan terinspirasi oleh
*buatkode · Programming Plans* (Hasibuan, 2026); tampilan, mesin, dan teks di repositori ini ditulis sendiri.
