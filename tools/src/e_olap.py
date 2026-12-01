# Kelompok E · OLAP dan Business Intelligence (Minggu 11–13)
PLANS = []
FP = "FROM fakta_penjualan f JOIN dim_produk p ON p.sk_produk = f.sk_produk"
FPK = FP + " JOIN dim_kanal k ON k.sk_kanal = f.sk_kanal"

# ------------------------------------------------------------------ E1
E1_SRC = "SELECT p.kategori, p.nama_brg, SUM(f.nilai_jual) AS nilai\nFROM fakta_penjualan f\nJOIN dim_produk p ON p.sk_produk = f.sk_produk\nGROUP BY p.kategori, p.nama_brg WITH ROLLUP;"
E1_PG = "SELECT p.kategori, p.nama_brg, SUM(f.nilai_jual) AS nilai\nFROM fakta_penjualan f\nJOIN dim_produk p ON p.sk_produk = f.sk_produk\nGROUP BY ROLLUP (p.kategori, p.nama_brg);"
DET = "SELECT p.kategori, p.nama_brg, SUM(f.nilai_jual) AS nilai " + FP + " GROUP BY p.kategori, p.nama_brg"
ROLL = ("SELECT kategori, nama_brg, nilai FROM (" + DET + " UNION ALL SELECT p.kategori, NULL, SUM(f.nilai_jual) " + FP + " GROUP BY p.kategori"
        " UNION ALL SELECT NULL, NULL, SUM(f.nilai_jual) " + FP + ") x ORDER BY kategori IS NULL, kategori, nama_brg IS NULL, nama_brg")
e1 = [S([1, 2, 3], "Tingkat paling rinci: kategori × produk.", T("detail", DET + " ORDER BY p.kategori, p.nama_brg", group="kategori")),
      S(4, "<b>WITH ROLLUP</b> menambahkan baris <b>subtotal</b> per kategori (nama_brg NULL) setelah setiap kelompok.",
        T("dengan subtotal", "SELECT kategori, nama_brg, nilai FROM (" + DET + " UNION ALL SELECT p.kategori, NULL, SUM(f.nilai_jual) " + FP + " GROUP BY p.kategori) x ORDER BY kategori, nama_brg IS NULL, nama_brg",
          mk={"new": lambda r: r["nama_brg"] is None}, rn=lambda r: "subtotal" if r["nama_brg"] is None else None)),
      S(4, "Baris terakhir: <b>total keseluruhan</b> (kedua kolom NULL). Satu kueri memberi tiga tingkat: produk → kategori → semua.",
        T("hasil ROLLUP", ROLL, mk={"new": lambda r: r["nama_brg"] is None and r["kategori"] is not None, "cur": lambda r: r["kategori"] is None}, rn=lambda r: "TOTAL" if r["kategori"] is None else ("subtotal" if r["nama_brg"] is None else None)),
        Bars("subtotal per kategori", "SELECT p.kategori, SUM(f.nilai_jual) " + FP + " GROUP BY p.kategori ORDER BY 2 DESC", fmt="rp"))]
E1B_SRC = "-- tingkat 1: kategori\nSELECT p.kategori, SUM(f.nilai_jual) FROM … GROUP BY p.kategori;\n-- tingkat 2: produk dalam Minuman\nSELECT p.nama_brg, SUM(f.nilai_jual) FROM … WHERE p.kategori = 'Minuman' GROUP BY p.nama_brg;\n-- tingkat 3: transaksi Kopi Sachet\nSELECT f.no_transaksi, t.tanggal, f.qty, f.nilai_jual FROM … WHERE p.nama_brg = 'Kopi Sachet';"
e1b = [S(2, "<b>Drill-down</b> dimulai dari ringkasan: Minuman paling besar.", Bars("per kategori", "SELECT p.kategori, SUM(f.nilai_jual) " + FP + " GROUP BY p.kategori ORDER BY 2 DESC", fmt="rp", mk={"hi": lambda r: r[0] == "Minuman"})),
       S(4, "Turun satu tingkat ke produk di dalam Minuman. Hierarki kategori → produk tersimpan di dim_produk.", Bars("Minuman per produk", "SELECT p.nama_brg, SUM(f.nilai_jual) " + FP + " WHERE p.kategori = 'Minuman' GROUP BY p.nama_brg ORDER BY 2 DESC", fmt="rp", lw=170, mk={"hi": lambda r: r[0] == "Kopi Sachet"})),
       S(6, "Turun lagi ke transaksi Kopi Sachet. <b>Roll-up</b> adalah arah sebaliknya: dari transaksi naik ke produk, kategori, total.",
         T("transaksi Kopi Sachet", "SELECT f.no_transaksi, t.tanggal, f.qty, f.nilai_jual " + FP + " JOIN dim_tanggal t ON t.sk_tanggal = f.sk_tanggal WHERE p.nama_brg = 'Kopi Sachet'"))]
PLANS.append(dict(
    id="E1", slug="roll-up-drill-down", group="E", week=11, level="Inti",
    title="Roll-up dan drill-down",
    sum="<b>Roll-up</b> menaikkan tingkat ringkasan (produk → kategori → total); <b>drill-down</b> menurunkannya. Hierarkinya tersimpan di dimensi. <code>GROUP BY … WITH ROLLUP</code> (MySQL) atau <code>ROLLUP (…)</code> (PostgreSQL) menghasilkan subtotal dan total dalam satu kueri.",
    clues=["subtotal", "total keseluruhan", "rincian", "turun ke detail", "hierarki"],
    trace=[dict(label="WITH ROLLUP", q="Penjualan per produk, subtotal per kategori, dan total.", src=E1_SRC, srcPg=E1_PG, steps=e1),
           dict(label="Drill-down", q="Minuman paling laku; produk apa, dan transaksi mana?", src=E1B_SRC, steps=e1b)],
    steps=[["Pastikan hierarki tersimpan di dimensi.", "kategori → produk di dim_produk; tahun → bulan → hari di dim_tanggal."],
           ["GROUP BY dari tingkat atas ke bawah, lalu ROLLUP.", "Urutan kolom = urutan hierarki."],
           ["Beri label baris subtotal.", "<code>GROUPING(kolom)</code> = 1 berarti baris subtotal."],
           ["Untuk drill-down, tambahkan WHERE pada nilai yang dipilih dan turunkan GROUP BY satu tingkat.", "Di Power BI: hierarki di sumbu visual."]],
    roles=[["ROLLUP", "pembuat subtotal", "Satu tingkat ringkasan per kolom."],
           ["GROUPING()", "penanda", "Membedakan NULL subtotal dari NULL data."],
           ["hierarki", "jalur", "Kategori → produk; tahun → bulan → hari."]],
    code=dict(mysql="SELECT IF(GROUPING(p.kategori), 'SEMUA', p.kategori)  AS kategori,\n       IF(GROUPING(p.nama_brg), 'subtotal', p.nama_brg) AS produk,\n       SUM(f.nilai_jual) AS nilai\nFROM fakta_penjualan f\nJOIN dim_produk p ON p.sk_produk = f.sk_produk\nGROUP BY p.kategori, p.nama_brg WITH ROLLUP;",
              pg="SELECT CASE WHEN GROUPING(p.kategori) = 1 THEN 'SEMUA' ELSE p.kategori END AS kategori,\n       CASE WHEN GROUPING(p.nama_brg) = 1 THEN 'subtotal' ELSE p.nama_brg END AS produk,\n       SUM(f.nilai_jual) AS nilai\nFROM fakta_penjualan f\nJOIN dim_produk p ON p.sk_produk = f.sk_produk\nGROUP BY ROLLUP (p.kategori, p.nama_brg)\nORDER BY 1, 2;\n\n-- semua kombinasi dua dimensi\n-- GROUP BY CUBE (p.kategori, k.tipe)",
              dax="// Power BI: buat hierarki Kategori → Produk di dim_produk,\n// lalu taruh di sumbu visual; tombol drill-down muncul otomatis.\nPenjualan = SUM ( fakta_penjualan[nilai_jual] )\n\n// subtotal sebagai persen dari induknya\n% dari Kategori =\nDIVIDE (\n    [Penjualan],\n    CALCULATE ( [Penjualan], ALLEXCEPT ( dim_produk, dim_produk[kategori] ) )\n)"),
    dialect=[["Subtotal", "<code>GROUP BY a, b WITH ROLLUP</code>", "<code>GROUP BY ROLLUP (a, b)</code>"], ["Semua kombinasi", "tidak ada CUBE (pakai UNION)", "<code>GROUP BY CUBE (a, b)</code>"], ["ORDER BY bersama ROLLUP", "didukung sejak MySQL 8.0.12", "didukung"]],
    pits=[dict(t="NULL subtotal tertukar dengan NULL data", d="Bila ada kategori yang memang NULL, barisnya terlihat sama dengan subtotal.", f="Pakai GROUPING(); isi NULL data dengan 'Tidak dikenal' saat ETL.", silent=True),
          dict(t="Menjumlahkan hasil ROLLUP lagi", d="SUM kolom nilai pada hasil ROLLUP menghitung detail + subtotal + total: tiga kali lipat.", f="Saring dengan GROUPING() sebelum dijumlah lagi.", silent=True),
          dict(t="Urutan kolom ROLLUP terbalik", d="<code>ROLLUP(nama_brg, kategori)</code> memberi subtotal per produk yang tidak berarti.", f="Kolom tingkat atas lebih dulu."),
          dict(t="Hierarki tidak ada di dimensi", d="Laporan menghitung kategori dengan CASE di setiap kueri.", f="Simpan atribut hierarki di dimensi (star).")],
    good="Periksa: total ROLLUP harus sama dengan SUM(nilai_jual) dari fakta.",
    quiz=[dict(q="Berapa baris hasil ROLLUP (detail + subtotal + total)?", o=["7", "12", "13", "14"], a=2, ex="7 baris produk + 5 subtotal kategori + 1 total = 13.", chk=(ROLL, 13)),
          dict(q="Berapa subtotal Minuman?", o=["77.600", "120.600", "28.000", "15.000"], a=1, ex="Air Mineral 77.600 + Teh 15.000 + Kopi 28.000.", chk=("SELECT SUM(f.nilai_jual) " + FP + " WHERE p.kategori = 'Minuman'", ("v", 120600))),
          dict(q="Fungsi untuk membedakan baris subtotal dari NULL data?", o=["COALESCE", "GROUPING", "IFNULL", "NULLIF"], a=1, ex="GROUPING(kolom) = 1 pada baris subtotal.")],
    ex=["Tulis kueri PostgreSQL penjualan per tipe kanal dan nama kanal dengan subtotal per tipe dan total.",
        "SELECT k.tipe, k.nama_kanal, SUM(f.nilai_jual) AS nilai\nFROM fakta_penjualan f\nJOIN dim_kanal k ON k.sk_kanal = f.sk_kanal\nGROUP BY ROLLUP (k.tipe, k.nama_kanal)\nORDER BY 1, 2;"],
    cmp=[dict(id="E1", t="Roll-up", c="WITH ROLLUP", p="Naik-turun hierarki."),
         dict(id="E2", t="Slice, dice, pivot", c="WHERE + CASE", p="Mengiris dan memutar."),
         dict(id="B4", t="Star schema", c="hierarki di dimensi", p="Tempat hierarki disimpan."),
         dict(id="E3", t="Peringkat", c="ROW_NUMBER() OVER", p="Top-N di setiap tingkat.")],
    prev=["B4", "D6"], next=["E2", "E3"],
))

# ------------------------------------------------------------------ E2
E2_SRC = "SELECT p.kategori,\n  SUM(CASE WHEN k.tipe = 'Toko'   THEN f.nilai_jual ELSE 0 END) AS toko,\n  SUM(CASE WHEN k.tipe = 'Online' THEN f.nilai_jual ELSE 0 END) AS online\nFROM fakta_penjualan f\nJOIN dim_produk p ON p.sk_produk = f.sk_produk\nJOIN dim_kanal k ON k.sk_kanal = f.sk_kanal\nGROUP BY p.kategori;"
PIV = "SELECT p.kategori, SUM(CASE WHEN k.tipe = 'Toko' THEN f.nilai_jual ELSE 0 END) AS toko, SUM(CASE WHEN k.tipe = 'Online' THEN f.nilai_jual ELSE 0 END) AS online " + FPK + " GROUP BY p.kategori ORDER BY p.kategori"
e2 = [S([4, 5, 6], "Data dalam bentuk <b>panjang</b>: satu baris per kategori × tipe kanal.", T("bentuk panjang", "SELECT p.kategori, k.tipe, SUM(f.nilai_jual) AS nilai " + FPK + " GROUP BY p.kategori, k.tipe ORDER BY p.kategori, k.tipe", group="kategori")),
      S([2, 3], "<b>Pivot</b>: setiap nilai tipe menjadi kolom lewat <code>SUM(CASE WHEN … THEN nilai ELSE 0 END)</code>.", T("kolom toko", "SELECT p.kategori, SUM(CASE WHEN k.tipe = 'Toko' THEN f.nilai_jual ELSE 0 END) AS toko " + FPK + " GROUP BY p.kategori ORDER BY p.kategori")),
      S([1, 7], "Hasil pivot: satu baris per kategori, toko dan online berdampingan. Mudah dibandingkan dan siap dipindah ke visual matriks.", T("hasil", PIV, tag="pivot", tc="g"))]
E2B_SRC = "-- slice: satu dimensi dikunci\nSELECT p.kategori, SUM(f.nilai_jual) AS nilai\nFROM fakta_penjualan f\nJOIN dim_produk p ON p.sk_produk = f.sk_produk\nJOIN dim_tanggal t ON t.sk_tanggal = f.sk_tanggal\nJOIN dim_kanal k ON k.sk_kanal = f.sk_kanal\nWHERE t.akhir_pekan = 'Ya'\n  AND k.tipe = 'Toko'          -- dice: dua dimensi atau lebih\nGROUP BY p.kategori;"
e2b = [S([1, 2, 3, 4, 5, 6, 7, 9], "<b>Slice</b>: kunci satu dimensi (akhir pekan saja), lihat sisanya.",
         Bars("akhir pekan, semua kanal", "SELECT p.kategori, SUM(f.nilai_jual) " + FPK + " JOIN dim_tanggal t ON t.sk_tanggal = f.sk_tanggal WHERE t.akhir_pekan = 'Ya' GROUP BY p.kategori ORDER BY 2 DESC", fmt="rp")),
       S(8, "<b>Dice</b>: kunci dua dimensi atau lebih (akhir pekan <b>dan</b> toko). Kubus diiris menjadi kubus yang lebih kecil.",
         Bars("akhir pekan, toko", "SELECT p.kategori, SUM(f.nilai_jual) " + FPK + " JOIN dim_tanggal t ON t.sk_tanggal = f.sk_tanggal WHERE t.akhir_pekan = 'Ya' AND k.tipe = 'Toko' GROUP BY p.kategori ORDER BY 2 DESC", fmt="rp"),
         T("baris yang lolos", "SELECT f.no_transaksi, t.hari, k.nama_kanal, p.nama_brg, f.nilai_jual " + FPK + " JOIN dim_tanggal t ON t.sk_tanggal = f.sk_tanggal WHERE t.akhir_pekan = 'Ya' AND k.tipe = 'Toko'"))]
E2C_SRC = "SELECT p.kategori,\n  COUNT(CASE WHEN k.tipe = 'Online' THEN 1 ELSE 0 END) AS baris_online\nFROM fakta_penjualan f\nJOIN dim_produk p ON p.sk_produk = f.sk_produk\nJOIN dim_kanal k ON k.sk_kanal = f.sk_kanal\nGROUP BY p.kategori;"
e2c = [S([1, 2, 6], "Menghitung baris online per kategori dengan COUNT + CASE … ELSE 0. COUNT menghitung semua nilai yang <b>bukan NULL</b>, dan 0 bukan NULL, jadi setiap baris terhitung.",
         T("hasil (salah)", "SELECT p.kategori, COUNT(CASE WHEN k.tipe = 'Online' THEN 1 ELSE 0 END) AS baris_online " + FPK + " GROUP BY p.kategori ORDER BY p.kategori", mk={"bad": lambda r: r["kategori"] in ("Roti", "Minuman", "Susu", "Makanan")}, rn={2: "Roti tidak pernah dijual online"}), bad=True),
       S(2, "Perbaikan: buang ELSE (hasilnya NULL dan tidak dihitung) atau pakai SUM(CASE … THEN 1 ELSE 0 END).",
         T("hasil (benar)", "SELECT p.kategori, COUNT(CASE WHEN k.tipe = 'Online' THEN 1 END) AS baris_online " + FPK + " GROUP BY p.kategori ORDER BY p.kategori", mk={"keep": lambda r: True}))]
PLANS.append(dict(
    id="E2", slug="slice-dice-pivot", group="E", week=11, level="Dasar",
    title="Slice, dice, dan pivot",
    sum="<b>Slice</b> mengunci satu dimensi, <b>dice</b> mengunci beberapa dimensi, <b>pivot</b> memutar nilai sebuah dimensi menjadi kolom. Di SQL: slice/dice = WHERE pada atribut dimensi; pivot = <code>SUM(CASE WHEN … THEN nilai ELSE 0 END)</code> per kolom.",
    clues=["dibandingkan berdampingan", "per kolom", "hanya akhir pekan", "matriks", "pivot"],
    trace=[dict(label="Pivot toko vs online", q="Penjualan per kategori, toko dan online berdampingan.", src=E2_SRC, steps=e2),
           dict(label="Slice dan dice", q="Penjualan akhir pekan, lalu akhir pekan di toko saja.", src=E2B_SRC, steps=e2b),
           dict(label="Versi bug: COUNT dengan ELSE 0", q="Berapa baris online per kategori?", src=E2C_SRC, steps=e2c, bug=True)],
    steps=[["Slice/dice: saring di WHERE dengan atribut dimensi.", "akhir_pekan, tipe kanal, kategori."],
           ["Pivot: satu SUM(CASE …) per nilai yang menjadi kolom.", "Nilai kolom harus diketahui sebelumnya."],
           ["Untuk menghitung baris, pakai SUM(CASE … 1 ELSE 0) atau COUNT tanpa ELSE.", "COUNT menghitung 0."],
           ["Periksa: jumlah semua kolom pivot = total.", "Toko + online = SUM(nilai_jual)."]],
    roles=[["WHERE dimensi", "pengiris", "Slice (satu) atau dice (beberapa)."],
           ["SUM(CASE …)", "pemutar", "Baris → kolom."],
           ["visual matriks", "pivot di BI", "Baris dan kolom diisi dimensi."]],
    code=dict(mysql=E2_SRC,
              pg="-- PostgreSQL: klausa FILTER lebih ringkas\nSELECT p.kategori,\n  SUM(f.nilai_jual) FILTER (WHERE k.tipe = 'Toko')   AS toko,\n  SUM(f.nilai_jual) FILTER (WHERE k.tipe = 'Online') AS online\nFROM fakta_penjualan f\nJOIN dim_produk p ON p.sk_produk = f.sk_produk\nJOIN dim_kanal k ON k.sk_kanal = f.sk_kanal\nGROUP BY p.kategori;",
              dax="// pivot di Power BI: visual Matrix\n// Rows = dim_produk[kategori], Columns = dim_kanal[tipe], Values = [Penjualan]\nPenjualan = SUM ( fakta_penjualan[nilai_jual] )\n\n// slice/dice sebagai measure\nPenjualan Toko Akhir Pekan =\nCALCULATE (\n    [Penjualan],\n    dim_kanal[tipe] = \"Toko\",\n    dim_tanggal[akhir_pekan] = \"Ya\"\n)"),
    dialect=[["Agregat bersyarat", "<code>SUM(CASE WHEN … THEN x ELSE 0 END)</code>", "<code>SUM(x) FILTER (WHERE …)</code>"], ["Pivot otomatis", "tidak ada", "ekstensi <code>tablefunc</code>: <code>crosstab()</code>"]],
    pits=[dict(t="COUNT(CASE … ELSE 0)", d="COUNT menghitung angka 0; hasilnya sama dengan jumlah baris.", c="COUNT(CASE WHEN k.tipe = 'Online' THEN 1 ELSE 0 END)", f="COUNT tanpa ELSE, atau SUM(… 1 ELSE 0).", silent=True),
          dict(t="Nilai kolom pivot baru tidak muncul", d="Tipe kanal baru 'Reseller' tidak punya kolom; penjualannya tidak terlihat.", f="Tambahkan kolom 'lainnya' (ELSE), atau pivot di tool BI.", silent=True),
          dict(t="SUM tanpa ELSE 0 di MySQL", d="Kategori tanpa penjualan online menampilkan NULL, bukan 0.", f="ELSE 0, atau COALESCE di luar."),
          dict(t="Slice dengan teks yang salah ketik", d="<code>WHERE akhir_pekan = 'ya'</code> di PostgreSQL mengembalikan 0 baris.", f="Ambil nilai dari daftar; di BI pakai slicer.", silent=True)],
    good="Setiap pivot diakhiri dengan cek: jumlah kolom = total sebelum pivot.",
    quiz=[dict(q="Berapa penjualan online kategori Minuman?", o=["45.600", "75.000", "120.600", "0"], a=0, ex="ON-1002 Air Mineral 45.600.", chk=("SELECT online FROM (" + PIV + ") x WHERE kategori = 'Minuman'", ("v", 45600))),
          dict(q="Pada versi bug, berapa nilai baris_online untuk Roti?", o=["0", "1", "2", "3"], a=2, ex="Roti punya 2 baris fakta (toko); COUNT menghitung kedua angka 0.", chk=("SELECT COUNT(CASE WHEN k.tipe = 'Online' THEN 1 ELSE 0 END) " + FPK + " WHERE p.kategori = 'Roti'", ("v", 2))),
          dict(q="WHERE t.akhir_pekan = 'Ya' AND k.tipe = 'Toko' termasuk operasi apa?", o=["Slice", "Dice", "Pivot", "Drill-down"], a=1, ex="Dua dimensi dikunci sekaligus.")],
    ex=["Tulis pivot MySQL: penjualan per kanal (baris) dengan kolom akhir_pekan 'Ya' dan 'Tidak'.",
        "SELECT k.nama_kanal,\n  SUM(CASE WHEN t.akhir_pekan = 'Ya'    THEN f.nilai_jual ELSE 0 END) AS akhir_pekan,\n  SUM(CASE WHEN t.akhir_pekan = 'Tidak' THEN f.nilai_jual ELSE 0 END) AS hari_kerja\nFROM fakta_penjualan f\nJOIN dim_kanal k ON k.sk_kanal = f.sk_kanal\nJOIN dim_tanggal t ON t.sk_tanggal = f.sk_tanggal\nGROUP BY k.nama_kanal;"],
    cmp=[dict(id="E2", t="Slice, dice, pivot", c="WHERE + SUM(CASE)", p="Mengiris dan memutar."),
         dict(id="E1", t="Roll-up", c="WITH ROLLUP", p="Naik-turun hierarki."),
         dict(id="B3", t="Dimensi tanggal", c="akhir_pekan", p="Atribut untuk mengiris."),
         dict(id="E6", t="Dasbor", c="Matrix + slicer", p="Pivot dan slice di BI.")],
    prev=["E1"], next=["E3", "E6"],
))

# ------------------------------------------------------------------ E3
E3_SRC = "SELECT * FROM (\n  SELECT k.nama_kanal, p.nama_brg, SUM(f.nilai_jual) AS nilai,\n         ROW_NUMBER() OVER (PARTITION BY k.nama_kanal ORDER BY SUM(f.nilai_jual) DESC) AS peringkat\n  FROM fakta_penjualan f\n  JOIN dim_produk p ON p.sk_produk = f.sk_produk\n  JOIN dim_kanal k ON k.sk_kanal = f.sk_kanal\n  GROUP BY k.nama_kanal, p.nama_brg) x\nWHERE peringkat <= 2;"
AGG = "SELECT k.nama_kanal, p.nama_brg, SUM(f.nilai_jual) AS nilai " + FPK + " GROUP BY k.nama_kanal, p.nama_brg"
RN = "SELECT k.nama_kanal, p.nama_brg, SUM(f.nilai_jual) AS nilai, ROW_NUMBER() OVER (PARTITION BY k.nama_kanal ORDER BY SUM(f.nilai_jual) DESC, p.nama_brg) AS peringkat " + FPK + " GROUP BY k.nama_kanal, p.nama_brg"
e3 = [S([2, 4, 5, 6, 7], "Langkah 1: penjualan per kanal × produk.", T("agregat", AGG + " ORDER BY k.nama_kanal, nilai DESC", group="nama_kanal")),
      S(3, "Langkah 2: <b>ROW_NUMBER() OVER (PARTITION BY kanal ORDER BY nilai DESC)</b> memberi nomor 1, 2, 3, … yang dimulai ulang di setiap kanal.",
        T("dengan peringkat", RN + " ORDER BY k.nama_kanal, peringkat", group="nama_kanal", mk={"cur": lambda r: False})),
      S([1, 8], "Langkah 3: saring peringkat ≤ 2 di kueri luar (fungsi window tidak bisa dipakai di WHERE yang sama). Dua produk teratas di <b>setiap</b> kanal.",
        T("hasil", "SELECT * FROM (" + RN + ") x WHERE peringkat <= 2 ORDER BY nama_kanal, peringkat", group="nama_kanal", tag="2 per kanal", tc="g"))]
E3B_SRC = "SELECT k.nama_kanal, p.nama_brg, SUM(f.nilai_jual) AS nilai\nFROM fakta_penjualan f\nJOIN dim_produk p ON p.sk_produk = f.sk_produk\nJOIN dim_kanal k ON k.sk_kanal = f.sk_kanal\nGROUP BY k.nama_kanal, p.nama_brg\nORDER BY nilai DESC\nLIMIT 2;"
e3b = [S([6, 7], "ORDER BY + LIMIT memotong <b>seluruh</b> hasil, bukan per kanal. Toko Bandung tidak muncul sama sekali.",
         T("hasil (salah)", AGG + " ORDER BY nilai DESC LIMIT 2", mk={"bad": lambda r: True}, tag="2 baris total", tc="r"), bad=True)]
E3C_SRC = "SELECT p.nama_brg, SUM(f.nilai_jual) AS nilai,\n       ROW_NUMBER() OVER (ORDER BY SUM(f.nilai_jual) DESC) AS rn,\n       RANK()       OVER (ORDER BY SUM(f.nilai_jual) DESC) AS rnk\nFROM fakta_penjualan f\nJOIN dim_produk p ON p.sk_produk = f.sk_produk\nWHERE f.sk_kanal = 1\nGROUP BY p.nama_brg;"
TIE = "SELECT p.nama_brg, SUM(f.nilai_jual) AS nilai, ROW_NUMBER() OVER (ORDER BY SUM(f.nilai_jual) DESC, p.nama_brg) AS rn, RANK() OVER (ORDER BY SUM(f.nilai_jual) DESC) AS rnk " + FP + " WHERE f.sk_kanal = 1 GROUP BY p.nama_brg ORDER BY nilai DESC, p.nama_brg"
e3c = [S([1, 2, 3, 4], "Toko Bandung: Roti Tawar dan Teh Botol sama-sama 15.000. <b>ROW_NUMBER</b> tetap memberi 4 dan 5 (siapa yang 4 ditentukan urutan lain). <b>RANK</b> memberi keduanya 4.",
         T("hasil", TIE, mk={"cur": lambda r: r["nilai"] == 15000}, rn=lambda r: "seri" if r["nilai"] == 15000 else None)),
       S(1, "Untuk 'top 4 produk Toko Bandung', ROW_NUMBER membuang salah satu produk yang seri tanpa alasan; RANK memasukkan keduanya (5 baris). Putuskan aturan seri bersama pengguna laporan.",
         T("rn <= 4", "SELECT nama_brg, nilai FROM (" + TIE + ") x WHERE rn <= 4", mk={"bad": lambda r: r["nilai"] == 15000}), T("rnk <= 4", "SELECT nama_brg, nilai FROM (" + TIE + ") x WHERE rnk <= 4", mk={"keep": lambda r: r["nilai"] == 15000}))]
PLANS.append(dict(
    id="E3", slug="peringkat-top-n", group="E", week=12, level="Inti",
    title="Peringkat dan top-N per kelompok",
    sum="Untuk 'N teratas di <b>setiap</b> kelompok', beri nomor dengan <code>ROW_NUMBER()</code> atau <code>RANK() OVER (PARTITION BY kelompok ORDER BY nilai DESC)</code>, lalu saring di kueri luar. <code>LIMIT</code> memotong seluruh hasil, bukan per kelompok.",
    clues=["terlaris", "top 3", "peringkat", "per kanal", "tertinggi di setiap"],
    trace=[dict(label="Top-2 per kanal", q="Dua produk terlaris di setiap kanal.", src=E3_SRC, steps=e3),
           dict(label="Versi bug: LIMIT", q="Sama, dengan ORDER BY … LIMIT 2.", src=E3B_SRC, steps=e3b, bug=True),
           dict(label="ROW_NUMBER vs RANK", q="Top-4 produk Toko Bandung bila ada nilai seri.", src=E3C_SRC, steps=e3c)],
    steps=[["Agregat dulu sampai satu baris per kelompok × item.", "GROUP BY kanal, produk."],
           ["Tambahkan fungsi window dengan PARTITION BY kelompok.", "ORDER BY nilai DESC di dalam OVER."],
           ["Saring di kueri luar.", "WHERE peringkat <= N; window tidak boleh di WHERE yang sama."],
           ["Tentukan aturan seri.", "ROW_NUMBER (tepat N), RANK (bisa lebih), DENSE_RANK (tanpa lompatan)."]],
    roles=[["PARTITION BY", "pengulang nomor", "Nomor dimulai lagi di setiap kanal."],
           ["ROW_NUMBER", "tepat N", "Nilai seri tetap dapat nomor berbeda."],
           ["RANK / DENSE_RANK", "adil untuk seri", "Seri mendapat nomor sama."]],
    code=dict(mysql=E3_SRC, pg=E3_SRC.replace("SELECT * FROM (", "SELECT * FROM (", 1),
              dax="// peringkat produk di dalam kanal yang sedang difilter\nPeringkat Produk =\nRANKX (\n    ALL ( dim_produk[nama_brg] ),\n    [Penjualan],\n    ,\n    DESC,\n    Dense\n)\n\n// visual: Rows = dim_kanal[nama_kanal], dim_produk[nama_brg]\n// filter visual: Peringkat Produk <= 2"),
    dialect=[["Fungsi window", "MySQL 8.0+", "sejak lama (8.4+)"], ["Filter hasil window tanpa subquery", "tidak ada", "tidak ada (QUALIFY tidak didukung)"]],
    pits=[dict(t="LIMIT untuk top-N per kelompok", d="Memotong seluruh hasil; sebagian kelompok tidak muncul.", c="ORDER BY nilai DESC LIMIT 2", f="ROW_NUMBER() OVER (PARTITION BY …).", silent=True),
          dict(t="Fungsi window di WHERE", d="<code>WHERE ROW_NUMBER() OVER (…) &lt;= 2</code> ditolak.", f="Bungkus dalam subquery atau CTE."),
          dict(t="ROW_NUMBER pada nilai seri tanpa aturan", d="Produk yang masuk top-N berganti-ganti setiap kueri dijalankan.", f="Tambahkan kolom pemecah seri, atau pakai RANK.", silent=True),
          dict(t="PARTITION BY lupa", d="Nomor berjalan di seluruh hasil; hasilnya sama dengan LIMIT.", c="ROW_NUMBER() OVER (ORDER BY nilai DESC)", f="PARTITION BY kelompok.", silent=True)],
    good="Untuk setiap top-N, tanyakan: N per apa? Jawabannya adalah PARTITION BY.",
    quiz=[dict(q="Berapa baris hasil top-2 per kanal?", o=["2", "4", "6", "7"], a=2, ex="3 kanal × 2.", chk=("SELECT * FROM (" + RN + ") x WHERE peringkat <= 2", 6)),
          dict(q="Produk terlaris di Toko Cimahi?", o=["Roti Tawar", "Susu UHT 1L", "Mi Instan", "Air Mineral 600ml"], a=1, ex="Susu 36.000, Roti 30.000, Mi 17.500.", chk=("SELECT nama_brg FROM (" + RN + ") x WHERE nama_kanal = 'Toko Cimahi' AND peringkat = 1", ["Susu UHT 1L"])),
          dict(q="Berapa baris bila top-4 Toko Bandung memakai RANK (rnk <= 4)?", o=["3", "4", "5", "6"], a=2, ex="Dua produk seri di peringkat 4.", chk=("SELECT * FROM (" + TIE + ") x WHERE rnk <= 4", 5))],
    ex=["Tulis kueri pelanggan (id_pelanggan) dengan belanja terbesar di setiap tipe kanal (Toko/Online), tanpa Non-member.",
        "SELECT * FROM (\n  SELECT k.tipe, c.id_pelanggan, SUM(f.nilai_jual) AS nilai,\n         ROW_NUMBER() OVER (PARTITION BY k.tipe ORDER BY SUM(f.nilai_jual) DESC) AS rn\n  FROM fakta_penjualan f\n  JOIN dim_kanal k ON k.sk_kanal = f.sk_kanal\n  JOIN dim_pelanggan c ON c.sk_pelanggan = f.sk_pelanggan\n  WHERE f.sk_pelanggan > 0\n  GROUP BY k.tipe, c.id_pelanggan) x\nWHERE rn = 1;"],
    cmp=[dict(id="E3", t="Peringkat", c="ROW_NUMBER() OVER (PARTITION BY …)", p="Top-N per kelompok."),
         dict(id="E4", t="Running total", c="SUM() OVER (ORDER BY …)", p="Fungsi window lain."),
         dict(id="C4", t="Deduplikasi", c="ROW_NUMBER() … = 1", p="Pola yang sama untuk membuang duplikat."),
         dict(id="E1", t="Roll-up", c="WITH ROLLUP", p="Ringkasan bertingkat.")],
    prev=["E1"], next=["E4"],
))

# ------------------------------------------------------------------ E4
E4_SRC = "SELECT t.tanggal, COALESCE(SUM(f.nilai_jual), 0) AS harian,\n       SUM(COALESCE(SUM(f.nilai_jual), 0)) OVER (ORDER BY t.tanggal) AS kumulatif\nFROM dim_tanggal t\nLEFT JOIN fakta_penjualan f ON f.sk_tanggal = t.sk_tanggal\nGROUP BY t.tanggal;"
RUN = "SELECT t.tanggal, COALESCE(SUM(f.nilai_jual), 0) AS harian, SUM(COALESCE(SUM(f.nilai_jual), 0)) OVER (ORDER BY t.tanggal) AS kumulatif FROM dim_tanggal t LEFT JOIN fakta_penjualan f ON f.sk_tanggal = t.sk_tanggal GROUP BY t.tanggal ORDER BY t.tanggal"
e4 = [S([1, 3, 4, 5], "Penjualan harian semua kanal, dari dim_tanggal (B3) agar tidak ada hari yang hilang.", T("harian", "SELECT t.tanggal, COALESCE(SUM(f.nilai_jual), 0) AS harian FROM dim_tanggal t LEFT JOIN fakta_penjualan f ON f.sk_tanggal = t.sk_tanggal GROUP BY t.tanggal ORDER BY t.tanggal")),
      S(2, "<b>SUM(…) OVER (ORDER BY tanggal)</b> menjumlahkan dari hari pertama sampai baris yang sedang dibaca. Agregat di dalam agregat diperbolehkan karena window dihitung setelah GROUP BY.",
        T("hasil", RUN, mk={"cur": lambda r: r["tanggal"] == "2026-09-07"}), Bars("kumulatif", "SELECT t.tanggal, SUM(COALESCE(SUM(f.nilai_jual), 0)) OVER (ORDER BY t.tanggal) FROM dim_tanggal t LEFT JOIN fakta_penjualan f ON f.sk_tanggal = t.sk_tanggal GROUP BY t.tanggal ORDER BY t.tanggal", fmt="rp", lw=100))]
E4B_SRC = "SELECT b.tipe, b.bulan, b.nilai AS tahun_ini, l.nilai AS tahun_lalu,\n       ROUND((b.nilai - l.nilai) * 100.0 / l.nilai, 1) AS tumbuh_pct\nFROM penjualan_bulanan b\nJOIN penjualan_bulanan l ON l.tipe = b.tipe AND l.bulan = b.bulan AND l.tahun = b.tahun - 1\nWHERE b.tahun = 2026;"
YOY = "SELECT b.tipe, b.bulan, b.nilai AS tahun_ini, l.nilai AS tahun_lalu, ROUND((b.nilai - l.nilai) * 100.0 / l.nilai, 1) AS tumbuh_pct FROM penjualan_bulanan b JOIN penjualan_bulanan l ON l.tipe = b.tipe AND l.bulan = b.bulan AND l.tahun = b.tahun - 1 WHERE b.tahun = 2026 ORDER BY b.tipe DESC, b.bulan"
e4b = [S(3, "Ringkasan bulanan (ribu rupiah) dua tahun, Juli–September.", T("penjualan_bulanan", "SELECT * FROM penjualan_bulanan ORDER BY tipe DESC, tahun, bulan", group="tahun")),
       S(4, "Setiap bulan 2026 dipasangkan dengan <b>bulan yang sama</b> tahun sebelumnya: tipe sama, bulan sama, tahun − 1.",
         T("pasangan", "SELECT b.tipe, b.tahun, b.bulan, l.tahun AS tahun_lalu, l.bulan AS bulan_lalu FROM penjualan_bulanan b JOIN penjualan_bulanan l ON l.tipe = b.tipe AND l.bulan = b.bulan AND l.tahun = b.tahun - 1 WHERE b.tahun = 2026 ORDER BY b.tipe DESC, b.bulan", mk={"match": lambda r: True})),
       S([1, 2, 5], "Pertumbuhan year-over-year: toko tumbuh tipis (4–10%), online <b>berlipat dua</b>.",
         T("hasil", YOY, mk={"keep": lambda r: r["tipe"] == "Online"}),
         Bars("pertumbuhan YoY September", "SELECT b.tipe, ROUND((b.nilai - l.nilai) * 100.0 / l.nilai, 1), ROUND((b.nilai - l.nilai) * 100.0 / l.nilai, 1) || ' %' FROM penjualan_bulanan b JOIN penjualan_bulanan l ON l.tipe = b.tipe AND l.bulan = b.bulan AND l.tahun = b.tahun - 1 WHERE b.tahun = 2026 AND b.bulan = 9 ORDER BY 2 DESC"))]
E4C_SRC = "SELECT tipe, tahun, bulan, nilai,\n       LAG(nilai) OVER (PARTITION BY tipe ORDER BY tahun, bulan) AS tahun_lalu\nFROM penjualan_bulanan;"
LAGB = "SELECT tipe, tahun, bulan, nilai, LAG(nilai) OVER (PARTITION BY tipe ORDER BY tahun, bulan) AS tahun_lalu FROM penjualan_bulanan ORDER BY tipe DESC, tahun, bulan"
e4c = [S(2, "LAG mengambil nilai dari <b>baris sebelumnya</b>, bukan dari tahun lalu. Untuk Juli 2026, baris sebelumnya adalah September 2025.",
         T("hasil (salah)", LAGB, mk={"bad": lambda r: r["tahun"] == 2026}, rn=lambda r: "= Sep 2025, bukan Jul 2025" if r["tahun"] == 2026 and r["bulan"] == 7 else None), bad=True),
       S(2, "Perbaikan: <code>PARTITION BY tipe, bulan ORDER BY tahun</code>, sehingga baris sebelumnya adalah bulan yang sama tahun lalu.",
         T("hasil (benar)", "SELECT tipe, tahun, bulan, nilai, LAG(nilai) OVER (PARTITION BY tipe, bulan ORDER BY tahun) AS tahun_lalu FROM penjualan_bulanan ORDER BY tipe DESC, tahun, bulan", mk={"keep": lambda r: r["tahun"] == 2026}))]
PLANS.append(dict(
    id="E4", slug="running-total-yoy", group="E", week=12, level="Lanjut",
    title="Running total dan pertumbuhan tahun ke tahun",
    sum="Tren dibaca dengan dua alat. <b>Running total</b>: <code>SUM(…) OVER (ORDER BY tanggal)</code> di atas deret tanggal lengkap. <b>Year-over-year</b>: bandingkan dengan <b>bulan yang sama tahun lalu</b> (self-join atau LAG dengan PARTITION BY bulan), bukan dengan baris sebelumnya.",
    clues=["kumulatif", "sampai hari ini", "dibanding tahun lalu", "pertumbuhan", "tren"],
    trace=[dict(label="Running total harian", q="Penjualan kumulatif minggu pertama September.", src=E4_SRC, steps=e4),
           dict(label="YoY dengan self-join", q="Pertumbuhan penjualan dibanding bulan yang sama tahun lalu.", src=E4B_SRC, steps=e4b),
           dict(label="Versi bug: LAG tanpa PARTITION BY bulan", q="Tahun lalu diambil dengan LAG biasa.", src=E4C_SRC, steps=e4c, bug=True)],
    steps=[["Mulai dari dim_tanggal agar deret lengkap.", "Hari tanpa penjualan bernilai 0, bukan hilang."],
           ["Running total: SUM(agregat) OVER (ORDER BY tanggal).", "Tambahkan PARTITION BY untuk mulai ulang per bulan/kanal."],
           ["YoY: pasangkan bulan yang sama tahun lalu.", "Self-join (tahun − 1) atau LAG … PARTITION BY bulan ORDER BY tahun."],
           ["Hitung persen dengan pembagi tahun lalu.", "(ini − lalu) / lalu × 100; hati-hati pembagi 0."]],
    roles=[["SUM() OVER (ORDER BY …)", "akumulator", "Jumlah berjalan."],
           ["LAG()", "pengintip baris sebelumnya", "Hanya benar bila 'sebelumnya' = periode pembanding."],
           ["tahun − 1", "pasangan YoY", "Self-join yang eksplisit dan mudah diuji."]],
    code=dict(mysql=E4_SRC + "\n\n-- YoY\n" + E4B_SRC,
              pg=E4_SRC + "\n\n-- YoY dengan LAG yang benar\nSELECT tipe, tahun, bulan, nilai,\n       LAG(nilai) OVER (PARTITION BY tipe, bulan ORDER BY tahun) AS tahun_lalu\nFROM penjualan_bulanan;",
              dax="Penjualan = SUM ( fakta_penjualan[nilai_jual] )\n\nPenjualan Kumulatif =\nCALCULATE (\n    [Penjualan],\n    FILTER ( ALL ( dim_tanggal ), dim_tanggal[tanggal] <= MAX ( dim_tanggal[tanggal] ) )\n)\n\nPenjualan Tahun Lalu =\nCALCULATE ( [Penjualan], SAMEPERIODLASTYEAR ( dim_tanggal[tanggal] ) )\n\nTumbuh YoY % =\nDIVIDE ( [Penjualan] - [Penjualan Tahun Lalu], [Penjualan Tahun Lalu] )\n\n// syarat: dim_tanggal ditandai 'Mark as date table' dan berisi tanggal lengkap"),
    dialect=[["Window di atas agregat", "MySQL 8.0+", "didukung"], ["Pembagian aman", "<code>x / NULLIF(y, 0)</code>", "<code>x / NULLIF(y, 0)</code>"]],
    pits=[dict(t="LAG dianggap 'tahun lalu'", d="LAG mengambil baris sebelumnya; dengan data Juli–September, Juli dibandingkan dengan September tahun lalu.", c="LAG(nilai) OVER (PARTITION BY tipe ORDER BY tahun, bulan)", f="PARTITION BY tipe, bulan ORDER BY tahun; atau self-join tahun − 1.", silent=True),
          dict(t="Running total di atas deret bolong", d="Hari tanpa penjualan hilang; grafik kumulatif tetap naik tetapi tanggalnya melompat.", f="FROM dim_tanggal LEFT JOIN fakta.", silent=True),
          dict(t="Pembagi nol", d="Produk baru tidak punya penjualan tahun lalu.", f="NULLIF(lalu, 0) dan tampilkan 'baru' di laporan."),
          dict(t="SAMEPERIODLASTYEAR tanpa tabel tanggal", d="Measure DAX memberi kosong atau galat.", f="Tandai dim_tanggal sebagai date table dan pastikan tanggal berurutan tanpa celah.")],
    good="Sebelum mempublikasikan angka YoY, cek satu baris dengan tangan: bulan apa dibandingkan dengan bulan apa?",
    quiz=[dict(q="Berapa penjualan kumulatif sampai 7 September?", o=["279.600", "313.600", "34.000", "298.000"], a=1, ex="Sama dengan total fakta.", chk=("SELECT kumulatif FROM (" + RUN + ") x WHERE tanggal = '2026-09-07'", ("v", 313600))),
          dict(q="Pertumbuhan YoY online September 2026?", o=["100,0%", "106,3%", "10,0%", "7,3%"], a=1, ex="(1.650 − 800) / 800 = 106,3%.", chk=("SELECT tumbuh_pct FROM (" + YOY + ") x WHERE tipe = 'Online' AND bulan = 9", ("v", 106.3))),
          dict(q="Pada versi bug, nilai 'tahun_lalu' untuk Toko Juli 2026?", o=["4.200", "4.100", "4.500", "NULL"], a=1, ex="Baris sebelumnya adalah September 2025 (4.100), bukan Juli 2025 (4.200).", chk=("SELECT tahun_lalu FROM (" + LAGB + ") x WHERE tipe = 'Toko' AND tahun = 2026 AND bulan = 7", ("v", 4100)))],
    ex=["Tulis running total penjualan per kanal (dimulai ulang di setiap kanal) urut tanggal.",
        "SELECT k.nama_kanal, t.tanggal, SUM(f.nilai_jual) AS harian,\n       SUM(SUM(f.nilai_jual)) OVER (PARTITION BY k.nama_kanal ORDER BY t.tanggal) AS kumulatif\nFROM fakta_penjualan f\nJOIN dim_kanal k ON k.sk_kanal = f.sk_kanal\nJOIN dim_tanggal t ON t.sk_tanggal = f.sk_tanggal\nGROUP BY k.nama_kanal, t.tanggal;"],
    cmp=[dict(id="E4", t="Running total & YoY", c="SUM() OVER · tahun − 1", p="Tren."),
         dict(id="B3", t="Dimensi tanggal", c="deret lengkap", p="Fondasi deret waktu."),
         dict(id="E3", t="Peringkat", c="ROW_NUMBER() OVER", p="Fungsi window lain."),
         dict(id="E5", t="Measure KPI", c="DIVIDE()", p="Persen yang benar.")],
    prev=["E3", "B3"], next=["E5"],
))

# ------------------------------------------------------------------ E5
E5_SRC = "SELECT k.tipe, COUNT(DISTINCT c.id_pelanggan) AS pelanggan\nFROM fakta_penjualan f\nJOIN dim_kanal k ON k.sk_kanal = f.sk_kanal\nJOIN dim_pelanggan c ON c.sk_pelanggan = f.sk_pelanggan\nWHERE f.sk_pelanggan > 0\nGROUP BY k.tipe;"
DCT = "SELECT k.tipe, COUNT(DISTINCT c.id_pelanggan) AS pelanggan FROM fakta_penjualan f JOIN dim_kanal k ON k.sk_kanal = f.sk_kanal JOIN dim_pelanggan c ON c.sk_pelanggan = f.sk_pelanggan WHERE f.sk_pelanggan > 0 GROUP BY k.tipe ORDER BY k.tipe DESC"
e5 = [S([3, 4, 5], "Pelanggan per tipe kanal (tanpa Non-member).", T("transaksi member", "SELECT k.tipe, c.id_pelanggan, c.nama, f.no_transaksi FROM fakta_penjualan f JOIN dim_kanal k ON k.sk_kanal = f.sk_kanal JOIN dim_pelanggan c ON c.sk_pelanggan = f.sk_pelanggan WHERE f.sk_pelanggan > 0 ORDER BY c.id_pelanggan", group="id_pelanggan")),
      S([1, 6], "Toko 4 pelanggan, online 2.", T("per tipe", DCT)),
      S(1, "Total pelanggan <b>bukan 4 + 2 = 6</b>, melainkan 5: Rina belanja di toko <b>dan</b> online. Jumlah unik adalah fakta <b>non-aditif</b>; total harus dihitung ulang, bukan dijumlahkan dari subtotal.",
        T("total yang benar", "SELECT COUNT(DISTINCT c.id_pelanggan) AS pelanggan_unik FROM fakta_penjualan f JOIN dim_pelanggan c ON c.sk_pelanggan = f.sk_pelanggan WHERE f.sk_pelanggan > 0", mk=["keep"]),
        T("dijumlah (salah)", "SELECT SUM(pelanggan) AS jumlah_subtotal FROM (" + DCT + ") x", mk=["bad"]))]
E5B_SRC = "SELECT COUNT(DISTINCT f.sk_pelanggan) AS pelanggan\nFROM fakta_penjualan f\nJOIN dim_kanal k ON k.sk_kanal = f.sk_kanal\nWHERE f.sk_pelanggan > 0 AND k.tipe = 'Toko';"
e5b = [S([1, 2, 3, 4], "Menghitung pelanggan dari <b>surrogate key</b>. Andi punya dua versi (sk 4 Bandung, sk 6 Cimahi) karena SCD2, sehingga ia terhitung dua kali.",
         T("sk yang terhitung", "SELECT DISTINCT f.sk_pelanggan, c.id_pelanggan, c.kota FROM fakta_penjualan f JOIN dim_kanal k ON k.sk_kanal = f.sk_kanal JOIN dim_pelanggan c ON c.sk_pelanggan = f.sk_pelanggan WHERE f.sk_pelanggan > 0 AND k.tipe = 'Toko' ORDER BY c.id_pelanggan", mk={"bad": lambda r: r["id_pelanggan"] == "M04"}),
         T("hasil (salah)", "SELECT COUNT(DISTINCT f.sk_pelanggan) AS pelanggan FROM fakta_penjualan f JOIN dim_kanal k ON k.sk_kanal = f.sk_kanal WHERE f.sk_pelanggan > 0 AND k.tipe = 'Toko'", mk=["bad"], tag="5, seharusnya 4", tc="r"), bad=True)]
E5C_SRC = "SELECT AVG(nilai_jual) AS rata_per_baris,\n       SUM(nilai_jual) / COUNT(DISTINCT no_transaksi) AS rata_per_transaksi\nFROM fakta_penjualan;"
e5c = [S(1, "<b>AVG(nilai_jual)</b> merata-rata per <b>baris</b> (per barang), bukan per transaksi. Struk berisi dua barang dihitung dua kali.", T("AVG per baris", "SELECT ROUND(AVG(nilai_jual)) AS rata_per_baris FROM fakta_penjualan", mk=["bad"])),
       S(2, "KPI 'nilai rata-rata per transaksi' = SUM(nilai) / COUNT(DISTINCT no_transaksi). Grain fakta menentukan pembaginya.",
         T("hasil", "SELECT ROUND(AVG(nilai_jual)) AS rata_per_baris, SUM(nilai_jual) / COUNT(DISTINCT no_transaksi) AS rata_per_transaksi, COUNT(*) AS baris, COUNT(DISTINCT no_transaksi) AS transaksi FROM fakta_penjualan", mk=["keep"]))]
PLANS.append(dict(
    id="E5", slug="measure-kpi", group="E", week=13, level="Lanjut",
    title="Measure KPI yang benar",
    sum="KPI seperti margin %, pelanggan unik, dan nilai per transaksi <b>tidak bisa dijumlah dari subtotal</b>. Definisikan sekali sebagai <b>measure</b> yang dihitung ulang di setiap tingkat: rasio dari jumlah, COUNT DISTINCT dari kunci alami (bukan surrogate key SCD2), dan pembagi sesuai grain.",
    clues=["KPI", "pelanggan unik", "rata-rata per transaksi", "measure", "persentase"],
    trace=[dict(label="Pelanggan unik tidak aditif", q="Berapa pelanggan member per kanal, dan totalnya?", src=E5_SRC, steps=e5),
           dict(label="Versi bug: COUNT DISTINCT surrogate key", q="Pelanggan toko dihitung dari sk_pelanggan.", src=E5B_SRC, steps=e5b, bug=True),
           dict(label="Nilai per transaksi", q="Berapa rata-rata nilai belanja per transaksi?", src=E5C_SRC, steps=e5c)],
    steps=[["Tulis definisi KPI dalam satu kalimat bersama pemilik laporan.", "\"Nilai per transaksi = total penjualan / jumlah transaksi.\""],
           ["Simpan komponen yang aditif di fakta.", "nilai_jual, nilai_hpp, no_transaksi."],
           ["Hitung KPI dari komponen di setiap tingkat.", "Rasio dari SUM; COUNT DISTINCT dihitung ulang, tidak dijumlah."],
           ["Uji satu tingkat dengan tangan.", "Total harus dihitung ulang, bukan penjumlahan subtotal."]],
    roles=[["measure", "definisi tunggal", "Satu rumus dipakai semua visual."],
           ["COUNT(DISTINCT id_pelanggan)", "pelanggan unik", "Kunci alami agar versi SCD2 tidak terhitung ganda."],
           ["COUNT(DISTINCT no_transaksi)", "pembagi", "Grain fakta adalah barang; transaksi dihitung unik."]],
    code=dict(mysql="SELECT k.tipe,\n       SUM(f.nilai_jual)                                         AS penjualan,\n       ROUND(SUM(f.nilai_jual - f.nilai_hpp) * 100 / SUM(f.nilai_jual), 1) AS margin_pct,\n       COUNT(DISTINCT c.id_pelanggan)                            AS pelanggan_unik,\n       ROUND(SUM(f.nilai_jual) / COUNT(DISTINCT f.no_transaksi)) AS nilai_per_transaksi\nFROM fakta_penjualan f\nJOIN dim_kanal k ON k.sk_kanal = f.sk_kanal\nJOIN dim_pelanggan c ON c.sk_pelanggan = f.sk_pelanggan\nWHERE f.sk_produk > 0\nGROUP BY k.tipe WITH ROLLUP;   -- baris total dihitung ulang, bukan dijumlah",
              pg="SELECT k.tipe,\n       SUM(f.nilai_jual) AS penjualan,\n       ROUND(SUM(f.nilai_jual - f.nilai_hpp) * 100.0 / SUM(f.nilai_jual), 1) AS margin_pct,\n       COUNT(DISTINCT c.id_pelanggan) AS pelanggan_unik,\n       ROUND(SUM(f.nilai_jual) / COUNT(DISTINCT f.no_transaksi)) AS nilai_per_transaksi\nFROM fakta_penjualan f\nJOIN dim_kanal k ON k.sk_kanal = f.sk_kanal\nJOIN dim_pelanggan c ON c.sk_pelanggan = f.sk_pelanggan\nWHERE f.sk_produk > 0\nGROUP BY ROLLUP (k.tipe);",
              dax="Penjualan = SUM ( fakta_penjualan[nilai_jual] )\n\nMargin % =\nDIVIDE ( [Penjualan] - SUM ( fakta_penjualan[nilai_hpp] ), [Penjualan] )\n\n// kunci alami: versi SCD2 tidak terhitung dua kali\nPelanggan Unik =\nCALCULATE (\n    DISTINCTCOUNT ( dim_pelanggan[id_pelanggan] ),\n    fakta_penjualan,\n    dim_pelanggan[sk_pelanggan] <> 0\n)\n\nNilai per Transaksi =\nDIVIDE ( [Penjualan], DISTINCTCOUNT ( fakta_penjualan[no_transaksi] ) )"),
    dialect=[["Pembagian dengan hasil desimal", "<code>/</code> selalu desimal", "<code>int / int</code> dibulatkan ke bawah"]],
    pits=[dict(t="Menjumlahkan pelanggan unik dari subtotal", d="Pelanggan yang belanja di dua kanal terhitung dua kali.", c="SUM(pelanggan_per_kanal)", f="COUNT DISTINCT dihitung ulang di setiap tingkat.", silent=True),
          dict(t="COUNT DISTINCT surrogate key pada dimensi SCD2", d="Pelanggan yang pindah kota terhitung sebagai dua orang.", c="COUNT(DISTINCT f.sk_pelanggan)", f="COUNT(DISTINCT c.id_pelanggan).", silent=True),
          dict(t="AVG pada fakta bergrain barang", d="AVG(nilai_jual) memberi rata-rata per barang, bukan per transaksi.", f="SUM / COUNT(DISTINCT no_transaksi).", silent=True),
          dict(t="Measure dibuat ulang di setiap laporan", d="Dua dasbor menampilkan margin berbeda untuk bulan yang sama.", f="Satu measure di model semantik (Power BI dataset), dipakai bersama.")],
    good="Tulis 'kamus KPI': nama, kalimat definisi, rumus SQL, rumus DAX, dan satu angka uji yang sudah dihitung dengan tangan.",
    quiz=[dict(q="Berapa pelanggan member unik di semua kanal?", o=["4", "5", "6", "7"], a=1, ex="M01, M02, M03, M04, dan tono (online). Rina dihitung sekali.", chk=("SELECT COUNT(DISTINCT c.id_pelanggan) FROM fakta_penjualan f JOIN dim_pelanggan c ON c.sk_pelanggan = f.sk_pelanggan WHERE f.sk_pelanggan > 0", ("v", 5))),
          dict(q="Hasil COUNT(DISTINCT sk_pelanggan) untuk toko (versi bug)?", o=["4", "5", "6", "3"], a=1, ex="sk 1, 2, 3, 4, 6: Andi terhitung dua kali.", chk=("SELECT COUNT(DISTINCT f.sk_pelanggan) FROM fakta_penjualan f JOIN dim_kanal k ON k.sk_kanal = f.sk_kanal WHERE f.sk_pelanggan > 0 AND k.tipe = 'Toko'", ("v", 5))),
          dict(q="Berapa nilai rata-rata per transaksi (dibulatkan)?", o=["22.400", "28.509", "31.360", "26.133"], a=1, ex="313.600 / 11 transaksi = 28.509.", chk=("SELECT ROUND(SUM(nilai_jual) * 1.0 / COUNT(DISTINCT no_transaksi)) FROM fakta_penjualan", ("v", 28509.0)))],
    ex=["Tulis measure DAX 'Barang per Transaksi' (jumlah qty dibagi jumlah transaksi unik).",
        "Barang per Transaksi =\nDIVIDE (\n    SUM ( fakta_penjualan[qty] ),\n    DISTINCTCOUNT ( fakta_penjualan[no_transaksi] )\n)"],
    cmp=[dict(id="E5", t="Measure KPI", c="DIVIDE · DISTINCTCOUNT", p="Definisi tunggal."),
         dict(id="B2", t="Jenis fakta", c="aditif · semi · non", p="Dasar teorinya."),
         dict(id="D3", t="SCD tipe 2", c="beberapa sk per pelanggan", p="Penyebab hitung ganda."),
         dict(id="E6", t="Dasbor", c="kartu KPI", p="Tempat measure ditampilkan.")],
    prev=["E4", "B2"], next=["E6"],
))

# ------------------------------------------------------------------ E6
E6_SRC = "1 Pertanyaan: kanal mana yang tumbuh, dan produk apa yang laku?\n2 Kartu KPI: penjualan, margin %, pelanggan unik, nilai per transaksi\n3 Tren: penjualan harian dan kumulatif (garis)\n4 Perbandingan: penjualan per kategori (batang mendatar, diurutkan)\n5 Rincian: top-2 produk per kanal (tabel)\n6 Filter: tanggal, kanal, kategori (slicer)"
KPI = "SELECT SUM(f.nilai_jual) AS penjualan, ROUND(SUM(CASE WHEN f.sk_produk > 0 THEN f.nilai_jual - f.nilai_hpp END) * 100.0 / SUM(CASE WHEN f.sk_produk > 0 THEN f.nilai_jual END), 1) AS margin_pct, (SELECT COUNT(DISTINCT c.id_pelanggan) FROM fakta_penjualan x JOIN dim_pelanggan c ON c.sk_pelanggan = x.sk_pelanggan WHERE x.sk_pelanggan > 0) AS pelanggan, ROUND(SUM(f.nilai_jual) * 1.0 / COUNT(DISTINCT f.no_transaksi)) AS per_transaksi FROM fakta_penjualan f"
e6 = [S(1, "Dasbor dimulai dari <b>pertanyaan</b>, bukan dari grafik yang tersedia. Satu dasbor = satu kelompok pengguna, beberapa pertanyaan.",
        T("pengguna dan pertanyaan", cols=["pengguna", "pertanyaan"], rows=[["pemilik toko", "Kanal mana yang tumbuh?"], ["pemilik toko", "Produk apa yang laku di setiap kanal?"], ["kepala toko", "Hari apa paling ramai?"]])),
      S(2, "Baris atas: 3–5 <b>kartu KPI</b>, masing-masing satu measure yang sudah didefinisikan (E5).", T("kartu KPI", KPI, mk=["cur"])),
      S(3, "Tren memakai <b>garis</b> di atas sumbu waktu yang lengkap (dim_tanggal).",
        Bars("penjualan harian", "SELECT t.hari, COALESCE(SUM(f.nilai_jual), 0) FROM dim_tanggal t LEFT JOIN fakta_penjualan f ON f.sk_tanggal = t.sk_tanggal GROUP BY t.tanggal, t.hari ORDER BY t.tanggal", fmt="rp", lw=90)),
      S(4, "Perbandingan antar kategori: <b>batang mendatar, diurutkan</b> dari terbesar. Mata langsung menemukan yang terbesar dan terkecil.",
        Bars("per kategori", "SELECT p.kategori, SUM(f.nilai_jual) " + FP + " GROUP BY p.kategori ORDER BY 2 DESC", fmt="rp", mk={"hi": [0]})),
      S([5, 6], "Tabel rincian di bawah, dan slicer untuk mengiris (E2). Susunan akhir:",
        T("tata letak", text="┌──────────┬──────────┬──────────┬──────────┐\n│ Penjualan│ Margin % │ Pelanggan│ Per trx  │\n├──────────┴──────────┴────┬─────┴──────────┤\n│ tren harian (garis)      │ per kategori   │\n│                          │ (batang)       │\n├──────────────────────────┴────────────────┤\n│ top-2 produk per kanal (tabel)            │\n└───────────────────────────────────────────┘\n slicer: tanggal · kanal · kategori"))]
E6B_SRC = "Kategori tidak diurutkan (alfabetis)\nSumbu nilai dipotong mulai 40.000\n7 warna berbeda tanpa arti\nTanpa judul yang menjawab pertanyaan"
e6b = [S(1, "Urutan alfabetis memaksa pembaca membandingkan panjang batang satu per satu.",
         Bars("per kategori (alfabetis)", "SELECT p.kategori, SUM(f.nilai_jual) " + FP + " GROUP BY p.kategori ORDER BY p.kategori", fmt="rp"), bad=True),
       S(2, "Sumbu yang dipotong membuat Susu (71.500) terlihat <b>enam kali</b> Roti (45.000), padahal hanya 1,6 kali. Grafik batang harus mulai dari nol.",
         Bars("sumbu mulai 40.000 (menyesatkan)", rows=[["Minuman", 80600, "Rp 120.600"], ["Susu", 31500, "Rp 71.500"], ["Makanan", 11500, "Rp 51.500"], ["Roti", 5000, "Rp 45.000"]], mk=["bad", "bad", "bad", "bad"]), bad=True),
       S([3, 4], "Perbaikan: urutkan, mulai dari nol, satu warna (sorot hanya yang penting), dan judul berupa jawaban: \"Minuman menyumbang 38% penjualan\".",
         Bars("Minuman menyumbang 38% penjualan", "SELECT p.kategori, SUM(f.nilai_jual) " + FP + " GROUP BY p.kategori ORDER BY 2 DESC", fmt="rp", mk={"hi": [0]}))]
PLANS.append(dict(
    id="E6", slug="merancang-dasbor", group="E", week=13, level="Inti",
    title="Merancang dasbor: dari pertanyaan ke visual",
    sum="Dasbor yang baik dimulai dari <b>pertanyaan pengguna</b>, lalu memilih <b>measure</b> dan <b>visual</b> yang paling cepat dibaca: kartu untuk KPI, garis untuk tren, batang terurut untuk perbandingan, tabel untuk rincian, slicer untuk mengiris.",
    clues=["dasbor", "visualisasi", "Power BI", "grafik apa", "laporan manajemen"],
    trace=[dict(label="Menyusun dasbor penjualan", q="Rancang dasbor penjualan mingguan untuk pemilik Toko Segar.", src=E6_SRC, lang="text", file="rancangan_dasbor", steps=e6),
           dict(label="Versi bug: grafik yang menyesatkan", q="Grafik kategori yang tidak diurutkan dan sumbunya dipotong.", src=E6B_SRC, lang="text", file="rancangan_dasbor", steps=e6b, bug=True)],
    steps=[["Tulis pengguna dan 3–5 pertanyaannya.", "Satu dasbor, satu kelompok pengguna."],
           ["Pilih measure untuk setiap pertanyaan.", "Measure dari kamus KPI (E5), bukan dihitung di visual."],
           ["Pilih visual menurut jenis pertanyaan.", "Tren → garis; bandingkan → batang terurut; komposisi sedikit kategori → batang bertumpuk; detail → tabel."],
           ["Tata letak: KPI di atas, tren dan perbandingan di tengah, rincian di bawah.", "Slicer di satu tempat yang konsisten."]],
    roles=[["kartu KPI", "jawaban cepat", "Satu angka + pembanding (tahun lalu)."],
           ["garis", "tren", "Sumbu waktu lengkap."],
           ["batang mendatar terurut", "perbandingan", "Mulai dari nol, label terbaca."]],
    code=dict(dax="// kamus measure untuk dasbor (tabel _Measures)\nPenjualan          = SUM ( fakta_penjualan[nilai_jual] )\nMargin %           = DIVIDE ( [Penjualan] - SUM ( fakta_penjualan[nilai_hpp] ), [Penjualan] )\nPelanggan Unik     = DISTINCTCOUNT ( dim_pelanggan[id_pelanggan] )\nNilai per Transaksi= DIVIDE ( [Penjualan], DISTINCTCOUNT ( fakta_penjualan[no_transaksi] ) )\nPenjualan LY       = CALCULATE ( [Penjualan], SAMEPERIODLASTYEAR ( dim_tanggal[tanggal] ) )\nTumbuh YoY %       = DIVIDE ( [Penjualan] - [Penjualan LY], [Penjualan LY] )\n\n// judul dinamis yang menjawab pertanyaan\nJudul Kategori =\nVAR top = TOPN ( 1, VALUES ( dim_produk[kategori] ), [Penjualan] )\nRETURN\n    CONCATENATEX ( top, dim_produk[kategori] ) & \" menyumbang \"\n        & FORMAT ( DIVIDE ( CALCULATE ( [Penjualan], top ), [Penjualan] ), \"0%\" ) & \" penjualan\"",
              text="RANCANGAN DASBOR · Penjualan Mingguan Toko Segar\npengguna : pemilik toko\npertanyaan:\n  1. kanal mana yang tumbuh?            → Tumbuh YoY % per tipe (kartu + batang)\n  2. produk apa yang laku per kanal?    → tabel top-2 (RANKX ≤ 2)\n  3. hari apa paling ramai?             → garis penjualan harian\n\nhalaman 1\n  baris 1: kartu Penjualan · Margin % · Pelanggan Unik · Nilai per Transaksi\n  baris 2: garis harian (kiri, 2/3) · batang kategori terurut (kanan, 1/3)\n  baris 3: tabel top-2 produk per kanal\n  slicer : tanggal (rentang) · kanal · kategori\n\naturan visual: sumbu batang mulai 0 · satu warna dasar + satu warna sorot\n               judul berupa jawaban · angka dengan pemisah ribuan"),
    pits=[dict(t="Grafik tidak diurutkan", d="Urutan alfabetis menyembunyikan peringkat.", f="Urutkan menurut nilai."),
          dict(t="Sumbu batang dipotong", d="Selisih kecil tampak besar.", f="Batang selalu mulai dari 0; untuk selisih kecil pakai garis atau titik.", silent=True),
          dict(t="Pie chart dengan banyak irisan", d="Lebih dari 4–5 irisan sulit dibandingkan.", f="Batang mendatar terurut."),
          dict(t="Terlalu banyak KPI", d="12 kartu di baris atas; tidak ada yang menonjol.", f="3–5 KPI yang menjawab pertanyaan pengguna.")],
    good="Uji dasbor dengan pengguna: minta ia menjawab pertanyaannya dalam 10 detik. Kalau tidak bisa, ubah visualnya, bukan penjelasannya.",
    quiz=[dict(q="Visual terbaik untuk membandingkan penjualan 7 kategori?", o=["Pie chart", "Batang mendatar yang diurutkan", "Garis", "Peta"], a=1, ex="Panjang batang paling mudah dibandingkan; urutan memperlihatkan peringkat."),
          dict(q="Berapa persen kontribusi Minuman terhadap total penjualan (dibulatkan)?", o=["24%", "38%", "45%", "52%"], a=1, ex="120.600 / 313.600 = 38%.", chk=("SELECT ROUND(SUM(CASE WHEN p.kategori = 'Minuman' THEN f.nilai_jual END) * 100.0 / SUM(f.nilai_jual)) " + FP, ("v", 38.0))),
          dict(q="Mengapa sumbu grafik batang harus mulai dari nol?", o=["Aturan Power BI", "Panjang batang mewakili nilai; memotong sumbu memperbesar selisih secara palsu", "Supaya warnanya rata", "Agar label muat"], a=1, ex="Pembaca membandingkan panjang, bukan angka.")],
    ex=["Kepala toko Cimahi ingin tahu jam berapa toko paling ramai. Measure, dimensi, dan visual apa yang kamu usulkan? Apa yang perlu ditambahkan ke gudang data?",
        "measure  : jumlah transaksi = DISTINCTCOUNT(no_transaksi)\ndimensi  : jam (0–23) → perlu dim_waktu atau kolom jam di fakta (dari waktu POS)\nvisual   : batang vertikal per jam (urut jam, bukan nilai), slicer kanal = Toko Cimahi"],
    cmp=[dict(id="E6", t="Dasbor", c="pertanyaan → measure → visual", p="Penyajian."),
         dict(id="E5", t="Measure KPI", c="kamus KPI", p="Isi kartu."),
         dict(id="E2", t="Slice dan dice", c="slicer", p="Interaksi."),
         dict(id="A1", t="OLTP vs OLAP", c="1 star join", p="Asal semua angka di dasbor.")],
    prev=["E5"], next=[],
))
