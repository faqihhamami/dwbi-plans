# Kelompok B · Pemodelan dimensional (Minggu 3–5)
PLANS = []
FK = "FROM fakta_penjualan f JOIN dim_produk p ON p.sk_produk = f.sk_produk JOIN dim_kanal k ON k.sk_kanal = f.sk_kanal"

# ------------------------------------------------------------------ B1
B1_SRC = "Langkah 1 · proses bisnis: penjualan (toko dan online)\nLangkah 2 · grain: satu baris = satu barang dalam satu transaksi\nLangkah 3 · dimensi: tanggal, produk, pelanggan, kanal\nLangkah 4 · fakta (angka): qty, nilai_jual, nilai_hpp"
b1 = [S(1, "Pilih <b>satu proses bisnis</b> yang menghasilkan angka: penjualan. Datanya datang dari dua sumber, POS dan toko online.",
        T("src_pos_transaksi", "SELECT * FROM src_pos_transaksi LIMIT 3", tag="POS"), T("src_online", "SELECT order_id, order_date, email, status FROM src_online LIMIT 3", tag="Online")),
      S(2, "<b>Grain</b> adalah kalimat yang menjelaskan arti satu baris fakta. Pilih yang paling rinci yang tersedia di sumber: satu barang dalam satu transaksi. Struk S001 berisi dua barang, jadi dua baris.",
        T("src_pos_detail", "SELECT no_struk, kode_brg, qty, harga FROM src_pos_detail LIMIT 5", group="no_struk", rn=lambda r: "1 baris = 1 barang" if r["no_struk"] == "S001" and r["kode_brg"] == "B001" else None)),
      S(3, "Dimensi dipilih dari grain: <b>kapan</b> (tanggal), <b>apa</b> (produk), <b>siapa</b> (pelanggan), <b>di mana</b> (kanal). Setiap sumber menyumbang kunci aslinya.",
        T("dimensi dan asal kuncinya", cols=["dimensi", "kunci di gudang", "dari POS", "dari online"],
          rows=[["tanggal", "sk_tanggal", "waktu", "order_date"], ["produk", "sk_produk", "kode_brg", "sku → map_sku"], ["pelanggan", "sk_pelanggan", "id_member", "email"], ["kanal", "sk_kanal", "kode_cabang", "'WEB'"]])),
      S(4, "Fakta adalah <b>angka yang sesuai grain</b>: qty, nilai jual, dan nilai HPP untuk satu barang dalam satu transaksi. Hasilnya: 14 baris dari 2 sumber.",
        T("fakta_penjualan", "SELECT no_transaksi, sk_tanggal, sk_produk, sk_pelanggan, sk_kanal, qty, nilai_jual, nilai_hpp FROM fakta_penjualan", tag="14 baris", tc="g"))]
B1B_SRC = "CREATE TABLE fakta_struk AS\nSELECT no_struk, SUM(qty) AS qty, SUM(qty * harga) AS nilai\nFROM src_pos_detail\nGROUP BY no_struk;"
b1b = [S([1, 2, 3, 4], "Tim memilih grain <b>satu baris = satu struk</b> karena tabelnya lebih kecil.",
         T("fakta_struk", "SELECT no_struk, SUM(qty) AS qty, SUM(qty * harga) AS nilai FROM src_pos_detail GROUP BY no_struk", mk={"bad": lambda r: r["no_struk"] in ("S003", "S007")}, rn={2: "Teh + Kopi", 6: "Kopi"})),
       S(1, "Pertanyaan berikutnya: <b>berapa penjualan Kopi Sachet?</b> Struk S003 berisi Teh dan Kopi yang sudah dijumlahkan menjadi 35.000. Rinciannya hilang dan tidak bisa dikembalikan dari tabel ini.",
         T("yang dibutuhkan (hilang di fakta_struk)", "SELECT no_struk, kode_brg, qty * harga AS nilai FROM src_pos_detail WHERE no_struk IN ('S003', 'S007')", mk={"cur": lambda r: r["kode_brg"] == "B005"}), bad=True)]
PLANS.append(dict(
    id="B1", slug="tentukan-grain", group="B", week=3, level="Dasar",
    title="Empat langkah: tetapkan grain dulu",
    sum="Desain dimensional (Kimball) punya empat langkah: <b>proses → grain → dimensi → fakta</b>. Grain adalah kalimat \"satu baris = …\". Pilih grain <b>paling rinci</b> yang tersedia; ringkasan selalu bisa dibuat dari detail, tetapi tidak sebaliknya.",
    clues=["satu baris berarti", "grain", "tingkat detail", "rancang tabel fakta", "empat langkah"],
    trace=[dict(label="Empat langkah", q="Rancang tabel fakta penjualan Toko Segar.", src=B1_SRC, lang="text", file="desain_fakta_penjualan", steps=b1),
           dict(label="Versi bug: grain per struk", q="Fakta disimpan per struk, lalu ditanya penjualan per produk.", src=B1B_SRC, steps=b1b, bug=True)],
    steps=[["Pilih satu proses bisnis.", "Kata kerja: menjual, menyetok, membeli."],
           ["Tulis grain dalam satu kalimat.", "\"Satu baris = satu barang dalam satu transaksi.\" Pilih yang paling rinci."],
           ["Pilih dimensi yang benar untuk grain itu.", "Setiap dimensi harus bernilai tunggal untuk satu baris."],
           ["Pilih fakta yang terukur di grain itu.", "Angka milik level struk (ongkir, diskon struk) jangan dicampur di baris barang."]],
    roles=[["grain", "definisi baris", "Ditulis sebelum kolom apa pun."],
           ["dimensi", "konteks", "Kapan, apa, siapa, di mana."],
           ["fakta", "angka", "Terukur di grain; sebagian besar bisa dijumlahkan."]],
    code=dict(mysql="-- grain: satu baris = satu barang dalam satu transaksi (toko atau online)\nCREATE TABLE fakta_penjualan (\n  no_transaksi VARCHAR(12) NOT NULL,   -- degenerate dimension\n  sk_tanggal   INT NOT NULL,\n  sk_produk    INT NOT NULL,\n  sk_pelanggan INT NOT NULL,\n  sk_kanal     INT NOT NULL,\n  qty          INT NOT NULL,\n  nilai_jual   DECIMAL(14,2) NOT NULL,\n  nilai_hpp    DECIMAL(14,2),\n  FOREIGN KEY (sk_tanggal)   REFERENCES dim_tanggal(sk_tanggal),\n  FOREIGN KEY (sk_produk)    REFERENCES dim_produk(sk_produk),\n  FOREIGN KEY (sk_pelanggan) REFERENCES dim_pelanggan(sk_pelanggan),\n  FOREIGN KEY (sk_kanal)     REFERENCES dim_kanal(sk_kanal)\n);",
              pg="-- grain: satu baris = satu barang dalam satu transaksi (toko atau online)\nCREATE TABLE fakta_penjualan (\n  no_transaksi VARCHAR(12) NOT NULL,\n  sk_tanggal   INT NOT NULL REFERENCES dim_tanggal,\n  sk_produk    INT NOT NULL REFERENCES dim_produk,\n  sk_pelanggan INT NOT NULL REFERENCES dim_pelanggan,\n  sk_kanal     INT NOT NULL REFERENCES dim_kanal,\n  qty          INT NOT NULL,\n  nilai_jual   NUMERIC(14,2) NOT NULL,\n  nilai_hpp    NUMERIC(14,2)\n);\nCOMMENT ON TABLE fakta_penjualan IS 'grain: satu barang dalam satu transaksi';"),
    dialect=[["Uang", "<code>DECIMAL(14,2)</code>", "<code>NUMERIC(14,2)</code>"], ["Catatan grain di tabel", "<code>CREATE TABLE … COMMENT = '…'</code>", "<code>COMMENT ON TABLE … IS '…'</code>"]],
    pits=[dict(t="Grain terlalu kasar", d="Fakta per struk tidak bisa menjawab pertanyaan per produk.", f="Simpan detail; buat tabel ringkasan terpisah bila perlu cepat.", silent=True),
          dict(t="Grain campuran", d="Ongkir milik struk ditaruh di setiap baris barang, lalu dijumlahkan: ongkir terhitung berkali-kali.", c="SUM(ongkir)  -- dikali jumlah barang", f="Angka level struk masuk fakta level struk, atau dialokasikan per barang.", silent=True),
          dict(t="Grain tidak ditulis", d="Tim menebak-nebak arti satu baris; dua orang menghitung hal yang berbeda.", f="Tulis grain di dokumen dan komentar tabel."),
          dict(t="Dimensi yang tidak bernilai tunggal", d="Pada grain barang-per-transaksi, 'daftar promo yang berlaku' bisa lebih dari satu.", f="Pakai tabel jembatan atau ubah grain.")],
    good="Ucapkan grain dengan lantang sebelum menulis CREATE TABLE. Kalau kalimatnya ragu, desainnya pasti ragu.",
    quiz=[dict(q="Berapa baris fakta_penjualan (toko + online yang PAID)?", o=["10", "14", "15", "7"], a=1, ex="10 baris detail POS + 4 pesanan online PAID.", chk=("SELECT * FROM fakta_penjualan", 14)),
          dict(q="Pada grain 'satu baris = satu struk', pertanyaan mana yang <b>tidak</b> bisa dijawab?", o=["Total penjualan per hari", "Jumlah struk per cabang", "Penjualan per kategori produk", "Rata-rata nilai struk"], a=2, ex="Satu struk bisa berisi beberapa kategori; rinciannya sudah dijumlahkan."),
          dict(q="Fakta mana yang <b>tidak</b> cocok untuk grain barang-per-transaksi?", o=["qty", "nilai_jual", "ongkir pesanan", "nilai_hpp"], a=2, ex="Ongkir milik pesanan, bukan milik satu barang.")],
    ex=["Tulis keempat langkah untuk proses <b>stok harian</b> Toko Segar.",
        "Proses: stok harian\nGrain: satu baris = stok satu produk di satu kanal pada akhir satu hari\nDimensi: tanggal, produk, kanal\nFakta: stok_akhir (semi-aditif), qty_masuk, qty_keluar"],
    cmp=[dict(id="B1", t="Grain", c="1 baris = 1 barang per transaksi", p="Fondasi."),
         dict(id="B2", t="Jenis fakta", c="aditif · semi · non", p="Angka mana yang boleh dijumlahkan."),
         dict(id="A3", t="Bus matrix", c="proses × dimensi", p="Grain untuk setiap baris matriks."),
         dict(id="D4", t="Memuat fakta", c="INSERT … SELECT", p="Mengisi tabel sesuai grain.")],
    prev=["A1", "A3"], next=["B2", "B3"],
))

# ------------------------------------------------------------------ B2
B2_SRC = "SELECT k.nama_kanal, SUM(f.nilai_jual) AS nilai\nFROM fakta_penjualan f\nJOIN dim_kanal k ON k.sk_kanal = f.sk_kanal\nGROUP BY k.nama_kanal;"
b2 = [S([1, 2, 3, 4], "<b>nilai_jual</b> adalah fakta <b>aditif</b>: boleh dijumlahkan menurut dimensi apa pun (kanal, produk, tanggal).",
        T("hasil", "SELECT k.nama_kanal, SUM(f.nilai_jual) AS nilai FROM fakta_penjualan f JOIN dim_kanal k ON k.sk_kanal = f.sk_kanal GROUP BY k.nama_kanal ORDER BY 1"),
        Bars("per kanal", "SELECT k.nama_kanal, SUM(f.nilai_jual) FROM fakta_penjualan f JOIN dim_kanal k ON k.sk_kanal = f.sk_kanal GROUP BY k.nama_kanal ORDER BY 2 DESC", fmt="rp")),
      S(1, "Jumlah ketiga kanal sama dengan total keseluruhan. Itulah ciri fakta aditif.", T("total", "SELECT SUM(nilai_jual) AS total FROM fakta_penjualan", tag="cocok", tc="g"))]
B2B_SRC = "SELECT p.nama_brg, SUM(s.stok_akhir) AS stok\nFROM fakta_stok_harian s\nJOIN dim_produk p ON p.sk_produk = s.sk_produk\nGROUP BY p.nama_brg;"
b2b = [S(2, "Snapshot stok akhir hari, 3 hari.", T("fakta_stok_harian", "SELECT * FROM fakta_stok_harian", group="sk_produk")),
       S([1, 4], "SUM stok menurut <b>tanggal</b>: Air Mineral menjadi 348 botol, padahal di gudang tidak pernah ada lebih dari 118. Stok adalah fakta <b>semi-aditif</b>: boleh dijumlah antar produk atau toko, tetapi <b>tidak antar waktu</b>.",
         T("hasil (salah)", "SELECT p.nama_brg, SUM(s.stok_akhir) AS stok FROM fakta_stok_harian s JOIN dim_produk p ON p.sk_produk = s.sk_produk GROUP BY p.nama_brg", mk={"bad": lambda r: True}), bad=True),
       S(1, "Yang benar: ambil stok pada <b>tanggal terakhir</b> periode (atau rata-rata bila yang ditanya stok rata-rata).",
         T("stok akhir periode", "SELECT p.nama_brg, s.stok_akhir AS stok FROM fakta_stok_harian s JOIN dim_produk p ON p.sk_produk = s.sk_produk WHERE s.sk_tanggal = (SELECT MAX(sk_tanggal) FROM fakta_stok_harian)", mk={"keep": lambda r: True}),
         T("stok rata-rata", "SELECT p.nama_brg, ROUND(AVG(s.stok_akhir), 1) AS rata FROM fakta_stok_harian s JOIN dim_produk p ON p.sk_produk = s.sk_produk GROUP BY p.nama_brg"))]
B2C_SRC = "SELECT p.kategori,\n  ROUND(AVG((f.nilai_jual - f.nilai_hpp) * 100.0 / f.nilai_jual), 1) AS margin\nFROM fakta_penjualan f\nJOIN dim_produk p ON p.sk_produk = f.sk_produk\nWHERE f.sk_produk > 0\nGROUP BY p.kategori;"
MARG_BAD = "SELECT p.kategori, ROUND(AVG((f.nilai_jual - f.nilai_hpp) * 100.0 / f.nilai_jual), 1) AS margin FROM fakta_penjualan f JOIN dim_produk p ON p.sk_produk = f.sk_produk WHERE f.sk_produk > 0 GROUP BY p.kategori ORDER BY 1"
MARG_OK = "SELECT p.kategori, ROUND(SUM(f.nilai_jual - f.nilai_hpp) * 100.0 / SUM(f.nilai_jual), 1) AS margin FROM fakta_penjualan f JOIN dim_produk p ON p.sk_produk = f.sk_produk WHERE f.sk_produk > 0 GROUP BY p.kategori ORDER BY 1"
b2c = [S([2, 3, 4], "Margin per baris dihitung dulu, lalu dirata-rata. Kopi Sachet (margin 40%) dan Air Mineral online (34%) dianggap sama bobotnya, padahal nilainya jauh berbeda.",
         T("margin per baris (Minuman)", "SELECT no_transaksi, p.nama_brg, f.nilai_jual, f.nilai_hpp, ROUND((f.nilai_jual - f.nilai_hpp) * 100.0 / f.nilai_jual, 1) AS margin FROM fakta_penjualan f JOIN dim_produk p ON p.sk_produk = f.sk_produk WHERE p.kategori = 'Minuman'")),
       S(1, "Rata-rata persentase memberi 37,5% untuk Minuman. Margin adalah fakta <b>non-aditif</b>: tidak boleh dijumlah atau dirata-rata langsung.",
         T("hasil (salah)", MARG_BAD, mk={"bad": lambda r: r["kategori"] == "Minuman"}), bad=True),
       S(1, "Simpan komponennya (nilai_jual dan nilai_hpp, keduanya aditif), lalu hitung rasio dari <b>jumlah</b>: SUM(laba) / SUM(jual). Minuman 36,7%.",
         T("hasil (benar)", MARG_OK, mk={"keep": lambda r: r["kategori"] == "Minuman"}))]
PLANS.append(dict(
    id="B2", slug="jenis-fakta", group="B", week=3, level="Inti",
    title="Fakta aditif, semi-aditif, dan non-aditif",
    sum="Sebelum memakai SUM, kenali jenis faktanya. <b>Aditif</b> (nilai jual, qty) boleh dijumlah menurut semua dimensi. <b>Semi-aditif</b> (stok, saldo) tidak boleh dijumlah antar waktu. <b>Non-aditif</b> (margin %, harga satuan) harus dihitung ulang dari komponennya.",
    clues=["stok", "saldo", "persentase", "margin", "rata-rata harga"],
    trace=[dict(label="Aditif: nilai jual", q="Penjualan per kanal, dan apakah jumlahnya cocok dengan total?", src=B2_SRC, steps=b2),
           dict(label="Versi bug: stok dijumlah antar hari", q="Berapa stok Air Mineral dan Susu UHT?", src=B2B_SRC, steps=b2b, bug=True),
           dict(label="Versi bug: rata-rata margin", q="Margin per kategori.", src=B2C_SRC, steps=b2c, bug=True)],
    steps=[["Untuk setiap fakta, tanya: boleh dijumlah menurut tanggal? produk? kanal?", "Semua ya = aditif. Tanggal tidak = semi-aditif. Tidak sama sekali = non-aditif."],
           ["Simpan komponen, bukan rasio.", "Simpan nilai_jual dan nilai_hpp; margin dihitung saat kueri."],
           ["Untuk semi-aditif, pilih agregat waktu yang tepat.", "Nilai akhir periode, awal periode, atau rata-rata."],
           ["Tulis jenis fakta di dokumentasi kolom.", "Supaya pengguna BI tidak memakai SUM sembarangan."]],
    roles=[["aditif", "SUM aman", "nilai_jual, qty, nilai_hpp."],
           ["semi-aditif", "SUM kecuali waktu", "stok_akhir, saldo kas, jumlah member aktif."],
           ["non-aditif", "hitung ulang", "margin %, harga satuan, rasio konversi."]],
    code=dict(mysql="-- semi-aditif: stok pada akhir periode\nSELECT p.nama_brg, s.stok_akhir\nFROM fakta_stok_harian s\nJOIN dim_produk p ON p.sk_produk = s.sk_produk\nWHERE s.sk_tanggal = (SELECT MAX(sk_tanggal) FROM fakta_stok_harian);\n\n-- non-aditif: rasio dari jumlah\nSELECT p.kategori,\n       ROUND(SUM(f.nilai_jual - f.nilai_hpp) * 100 / SUM(f.nilai_jual), 1) AS margin_pct\nFROM fakta_penjualan f\nJOIN dim_produk p ON p.sk_produk = f.sk_produk\nWHERE f.sk_produk > 0\nGROUP BY p.kategori;",
              pg="SELECT p.nama_brg, s.stok_akhir\nFROM fakta_stok_harian s\nJOIN dim_produk p ON p.sk_produk = s.sk_produk\nWHERE s.sk_tanggal = (SELECT MAX(sk_tanggal) FROM fakta_stok_harian);\n\nSELECT p.kategori,\n       ROUND(SUM(f.nilai_jual - f.nilai_hpp) * 100.0 / SUM(f.nilai_jual), 1) AS margin_pct\nFROM fakta_penjualan f\nJOIN dim_produk p ON p.sk_produk = f.sk_produk\nWHERE f.sk_produk > 0\nGROUP BY p.kategori;",
              dax="Margin % =\nDIVIDE (\n    SUM ( fakta_penjualan[nilai_jual] ) - SUM ( fakta_penjualan[nilai_hpp] ),\n    SUM ( fakta_penjualan[nilai_jual] )\n)\n\nStok Akhir =\nCALCULATE (\n    SUM ( fakta_stok_harian[stok_akhir] ),\n    LASTDATE ( dim_tanggal[tanggal] )\n)"),
    dialect=[["Pembagian bilangan bulat", "<code>7 / 2</code> = 3.5000", "<code>7 / 2</code> = 3 (pakai <code>7 * 1.0 / 2</code>)"]],
    pits=[dict(t="SUM stok antar hari", d="Stok 3 hari dijumlah menjadi angka yang tidak pernah ada di gudang.", c="SUM(stok_akhir)  -- antar tanggal", f="Nilai akhir periode atau AVG.", silent=True),
          dict(t="Rata-rata dari persentase", d="Baris kecil dan besar diberi bobot sama.", c="AVG(margin_pct)", f="SUM(laba) / SUM(jual).", silent=True),
          dict(t="Menyimpan rasio di fakta", d="Kolom margin_pct di tabel fakta mengundang orang menjumlahkannya.", f="Simpan komponen; rasio dihitung di kueri atau measure BI."),
          dict(t="Pembagian bilangan bulat di PostgreSQL", d="<code>SUM(int) / SUM(int)</code> dibulatkan ke bawah menjadi 0.", f="Kalikan 100.0 atau CAST ke NUMERIC.", silent=True)],
    good="Setiap kali menulis SUM, tanyakan: SUM menurut apa? Kalau jawabannya 'waktu' dan faktanya saldo, berhenti.",
    quiz=[dict(q="Berapa hasil SUM(stok_akhir) untuk Air Mineral pada versi bug?", o=["112", "118", "348", "116"], a=2, ex="118 + 118 + 112 = 348.", chk=("SELECT SUM(stok_akhir) FROM fakta_stok_harian WHERE sk_produk = 1", ("v", 348))),
          dict(q="Margin Minuman yang benar (SUM laba / SUM jual, satu desimal)?", o=["37.5", "36.7", "40.0", "34.2"], a=1, ex="(120.600 − 76.400) / 120.600 = 36,7%.", chk=("SELECT ROUND(SUM(f.nilai_jual - f.nilai_hpp) * 100.0 / SUM(f.nilai_jual), 1) FROM fakta_penjualan f JOIN dim_produk p ON p.sk_produk = f.sk_produk WHERE p.kategori = 'Minuman'", ("v", 36.7))),
          dict(q="Jumlah member aktif per bulan termasuk fakta jenis apa?", o=["Aditif", "Semi-aditif", "Non-aditif", "Bukan fakta"], a=1, ex="Boleh dijumlah antar cabang, tetapi tidak antar bulan.")],
    ex=["Klasifikasikan: (1) jumlah transaksi, (2) saldo kas akhir hari, (3) harga satuan rata-rata, (4) jumlah kunjungan.",
        "1 aditif · 2 semi-aditif · 3 non-aditif (hitung SUM(nilai)/SUM(qty)) · 4 aditif"],
    cmp=[dict(id="B2", t="Jenis fakta", c="SUM aman / tidak", p="Sebelum agregat."),
         dict(id="E5", t="Measure KPI", c="DIVIDE(SUM, SUM)", p="Penerapan di Power BI."),
         dict(id="B1", t="Grain", c="1 baris = …", p="Fakta harus sesuai grain."),
         dict(id="E4", t="Running total", c="SUM() OVER", p="Agregat menurut waktu.")],
    prev=["B1"], next=["E5"],
))

# ------------------------------------------------------------------ B3
B3_SRC = "SELECT f.sk_tanggal, SUM(f.nilai_jual) AS nilai\nFROM fakta_penjualan f\nJOIN dim_kanal k ON k.sk_kanal = f.sk_kanal\nWHERE k.tipe = 'Toko'\nGROUP BY f.sk_tanggal;"
TOKO = "SELECT f.sk_tanggal, SUM(f.nilai_jual) AS nilai FROM fakta_penjualan f JOIN dim_kanal k ON k.sk_kanal = f.sk_kanal WHERE k.tipe = 'Toko' GROUP BY f.sk_tanggal"
b3 = [S([2, 3, 4], "Penjualan <b>toko</b> per hari, langsung dari tabel fakta.", T("fakta (toko)", "SELECT f.no_transaksi, f.sk_tanggal, f.nilai_jual FROM fakta_penjualan f JOIN dim_kanal k ON k.sk_kanal = f.sk_kanal WHERE k.tipe = 'Toko'", group="sk_tanggal")),
      S(5, "Hasil 5 hari. Tanggal 4 dan 7 September <b>tidak muncul</b> karena tidak ada penjualan toko. Rata-rata harian yang dihitung dari tabel ini dibagi 5, bukan 7.",
        T("hasil", TOKO, tag="5 baris", tc="r"), T("rata-rata (salah)", "SELECT ROUND(AVG(nilai)) AS rata_harian FROM (" + TOKO + ")", mk=["bad"]), bad=True)]
B3B_SRC = "SELECT t.tanggal, t.hari, COALESCE(SUM(x.nilai), 0) AS nilai\nFROM dim_tanggal t\nLEFT JOIN (SELECT f.sk_tanggal, f.nilai_jual AS nilai\n           FROM fakta_penjualan f JOIN dim_kanal k ON k.sk_kanal = f.sk_kanal\n           WHERE k.tipe = 'Toko') x ON x.sk_tanggal = t.sk_tanggal\nGROUP BY t.tanggal, t.hari;"
HARI = "SELECT t.tanggal, t.hari, COALESCE(SUM(x.nilai), 0) AS nilai FROM dim_tanggal t LEFT JOIN (SELECT f.sk_tanggal, f.nilai_jual AS nilai FROM fakta_penjualan f JOIN dim_kanal k ON k.sk_kanal = f.sk_kanal WHERE k.tipe = 'Toko') x ON x.sk_tanggal = t.sk_tanggal GROUP BY t.tanggal, t.hari ORDER BY t.tanggal"
b3b = [S(2, "<b>dim_tanggal</b> berisi <b>setiap hari</b>, ada transaksi atau tidak, lengkap dengan atribut siap pakai: nama hari, akhir pekan, minggu ke-, bulan.",
         T("dim_tanggal", "SELECT sk_tanggal, tanggal, hari, akhir_pekan, minggu_ke FROM dim_tanggal")),
       S([3, 4, 5], "LEFT JOIN dari dim_tanggal ke penjualan toko: hari tanpa penjualan tetap ada, dengan nilai NULL.",
         T("sebelum COALESCE", "SELECT t.tanggal, x.nilai FROM dim_tanggal t LEFT JOIN (SELECT f.sk_tanggal, SUM(f.nilai_jual) AS nilai FROM fakta_penjualan f JOIN dim_kanal k ON k.sk_kanal = f.sk_kanal WHERE k.tipe = 'Toko' GROUP BY f.sk_tanggal) x ON x.sk_tanggal = t.sk_tanggal ORDER BY t.tanggal", mk={"cur": lambda r: r["nilai"] is None})),
       S([1, 6], "COALESCE mengubah NULL menjadi 0. Tujuh hari lengkap; rata-rata harian kini dibagi 7.",
         T("hasil", HARI, mk={"new": lambda r: r["nilai"] == 0}, tag="7 baris", tc="g"),
         Bars("toko per hari", "SELECT t.hari, COALESCE(SUM(x.nilai), 0) FROM dim_tanggal t LEFT JOIN (SELECT f.sk_tanggal, f.nilai_jual AS nilai FROM fakta_penjualan f JOIN dim_kanal k ON k.sk_kanal = f.sk_kanal WHERE k.tipe = 'Toko') x ON x.sk_tanggal = t.sk_tanggal GROUP BY t.tanggal, t.hari ORDER BY t.tanggal", fmt="rp", lw=90))]
B3C_SRC = "SELECT t.akhir_pekan, SUM(f.nilai_jual) AS nilai,\n       COUNT(DISTINCT t.sk_tanggal) AS hari\nFROM fakta_penjualan f\nJOIN dim_tanggal t ON t.sk_tanggal = f.sk_tanggal\nGROUP BY t.akhir_pekan;"
b3c = [S([3, 4], "Atribut <b>akhir_pekan</b> sudah tersedia di dim_tanggal; tidak perlu menghitung hari dari tanggal di setiap laporan.",
         T("fakta + tanggal", "SELECT f.no_transaksi, t.tanggal, t.hari, t.akhir_pekan, f.nilai_jual FROM fakta_penjualan f JOIN dim_tanggal t ON t.sk_tanggal = f.sk_tanggal ORDER BY t.tanggal", group="akhir_pekan")),
       S([1, 2, 5], "Hasil: penjualan akhir pekan vs hari kerja, dengan jumlah hari yang berjualan.",
         T("hasil", "SELECT t.akhir_pekan, SUM(f.nilai_jual) AS nilai, COUNT(DISTINCT t.sk_tanggal) AS hari FROM fakta_penjualan f JOIN dim_tanggal t ON t.sk_tanggal = f.sk_tanggal GROUP BY t.akhir_pekan"))]
PLANS.append(dict(
    id="B3", slug="dimensi-tanggal", group="B", week=4, level="Dasar",
    title="Dimensi tanggal: setiap hari, lengkap dengan atribut",
    sum="Gudang data selalu punya <b>dim_tanggal</b> berisi setiap hari dalam rentang waktu, ada transaksi atau tidak, dengan atribut siap pakai (hari, akhir pekan, minggu, bulan, hari libur). LEFT JOIN dari dim_tanggal membuat hari tanpa penjualan tetap terlihat sebagai 0.",
    clues=["per hari", "akhir pekan", "hari tanpa penjualan", "rata-rata harian", "per bulan"],
    trace=[dict(label="Versi bug: hari kosong hilang", q="Penjualan toko per hari dan rata-rata hariannya.", src=B3_SRC, steps=b3, bug=True),
           dict(label="LEFT JOIN dari dim_tanggal", q="Penjualan toko per hari, termasuk hari tanpa penjualan.", src=B3B_SRC, steps=b3b),
           dict(label="Akhir pekan vs hari kerja", q="Apakah penjualan lebih besar di akhir pekan?", src=B3C_SRC, steps=b3c)],
    steps=[["Buat dim_tanggal untuk seluruh rentang (misalnya 2020–2030).", "Satu baris per hari; sk_tanggal = YYYYMMDD."],
           ["Isi atribut yang sering dipakai laporan.", "hari, akhir_pekan, minggu_ke, bulan, kuartal, tahun, hari_libur."],
           ["Untuk deret waktu, mulai FROM dim_tanggal lalu LEFT JOIN fakta.", "Hari tanpa transaksi tetap muncul."],
           ["Ubah NULL menjadi 0 dengan COALESCE.", "Lalu hitung rata-rata dengan pembagi yang benar."]],
    roles=[["sk_tanggal", "kunci pintar", "20260905: mudah dibaca dan urut. Pengecualian yang lazim untuk aturan surrogate key."],
           ["atribut", "label laporan", "hari, akhir_pekan, hari_libur: dihitung sekali saat ETL."],
           ["LEFT JOIN", "pelengkap deret", "Tanggal dari dimensi, angka dari fakta."]],
    code=dict(mysql="-- isi dim_tanggal 2026 dengan CTE rekursif (MySQL 8)\nSET SESSION cte_max_recursion_depth = 1000;\nINSERT INTO dim_tanggal (sk_tanggal, tanggal, hari, akhir_pekan, minggu_ke, bulan, tahun)\nWITH RECURSIVE d AS (\n  SELECT DATE '2026-01-01' AS t\n  UNION ALL SELECT t + INTERVAL 1 DAY FROM d WHERE t < '2026-12-31'\n)\nSELECT DATE_FORMAT(t, '%Y%m%d'), t,\n       ELT(DAYOFWEEK(t), 'Minggu','Senin','Selasa','Rabu','Kamis','Jumat','Sabtu'),\n       IF(DAYOFWEEK(t) IN (1, 7), 'Ya', 'Tidak'),\n       WEEK(t, 3), MONTH(t), YEAR(t)\nFROM d;",
              pg="-- isi dim_tanggal 2026 dengan generate_series\nINSERT INTO dim_tanggal (sk_tanggal, tanggal, hari, akhir_pekan, minggu_ke, bulan, tahun)\nSELECT TO_CHAR(t, 'YYYYMMDD')::int, t::date,\n       (ARRAY['Minggu','Senin','Selasa','Rabu','Kamis','Jumat','Sabtu'])[EXTRACT(DOW FROM t) + 1],\n       CASE WHEN EXTRACT(ISODOW FROM t) >= 6 THEN 'Ya' ELSE 'Tidak' END,\n       EXTRACT(WEEK FROM t), EXTRACT(MONTH FROM t), EXTRACT(YEAR FROM t)\nFROM generate_series(DATE '2026-01-01', DATE '2026-12-31', INTERVAL '1 day') AS t;",
              pdi="Transformasi: dim_tanggal.ktr\n\n[Generate rows]      limit = 3653, field mulai = 2020-01-01\n      ↓\n[Add sequence]       hari_ke = 0, 1, 2, …\n      ↓\n[Calculator]         tanggal = mulai + hari_ke (Date A + B days)\n                     hari = Day of week of date A\n      ↓\n[Formula]            akhir_pekan = IF([hari] >= 6; \"Ya\"; \"Tidak\")\n      ↓\n[Select values]      sk_tanggal = format yyyyMMdd → Integer\n      ↓\n[Table output]       dwh_segar.dim_tanggal"),
    dialect=[["Deret tanggal", "<code>WITH RECURSIVE</code>", "<code>generate_series()</code>"], ["Nama hari", "<code>DAYOFWEEK()</code> 1 = Minggu", "<code>EXTRACT(DOW)</code> 0 = Minggu"], ["Format YYYYMMDD", "<code>DATE_FORMAT(t, '%Y%m%d')</code>", "<code>TO_CHAR(t, 'YYYYMMDD')</code>"]],
    pits=[dict(t="Hari tanpa transaksi hilang", d="GROUP BY dari tabel fakta hanya membuat kelompok untuk tanggal yang ada.", f="FROM dim_tanggal LEFT JOIN fakta.", silent=True),
          dict(t="Rata-rata harian dibagi hari berjualan", d="Rata-rata 5 hari terlihat lebih tinggi dari kenyataan 7 hari.", f="Hitung dari deret lengkap.", silent=True),
          dict(t="Menghitung atribut tanggal di setiap laporan", d="Satu laporan memakai Senin sebagai awal minggu, laporan lain Minggu.", f="Simpan minggu_ke, akhir_pekan, hari_libur di dim_tanggal."),
          dict(t="Filter kanal di WHERE setelah LEFT JOIN", d="<code>WHERE k.tipe = 'Toko'</code> setelah LEFT JOIN membuang hari kosong lagi.", f="Saring di subquery atau di ON.", silent=True)],
    good="Untuk grafik deret waktu, mulailah selalu dari dim_tanggal.",
    quiz=[dict(q="Berapa baris hasil versi bug (GROUP BY dari fakta toko)?", o=["5", "6", "7", "14"], a=0, ex="Hanya tanggal yang ada penjualan toko: 1, 2, 3, 5, 6 September.", chk=(TOKO, 5)),
          dict(q="Berapa rata-rata harian penjualan toko yang benar (7 hari)?", o=["38.300", "27.357", "25.000", "29.100"], a=1, ex="191.500 / 7 = 27.357 (dibulatkan). Versi bug membagi 5 dan memberi 38.300.", chk=("SELECT ROUND(AVG(nilai)) FROM (" + HARI + ")", ("v", 27357.0))),
          dict(q="Mengapa sk_tanggal boleh berbentuk 20260905, padahal surrogate key biasanya angka tanpa arti?", o=["Karena MySQL mewajibkannya", "Tanggal tidak pernah berubah dan formatnya urut, sehingga aman dan mudah dibaca", "Supaya bisa dijumlahkan", "Karena tidak ada SCD"], a=1, ex="Kalender stabil; kunci pintar memudahkan partisi dan debugging.")],
    ex=["Tulis kueri jumlah transaksi (no_transaksi unik) per <b>hari</b> untuk semua kanal, termasuk hari tanpa transaksi.",
        "SELECT t.tanggal, COUNT(DISTINCT f.no_transaksi) AS transaksi\nFROM dim_tanggal t\nLEFT JOIN fakta_penjualan f ON f.sk_tanggal = t.sk_tanggal\nGROUP BY t.tanggal\nORDER BY t.tanggal;"],
    cmp=[dict(id="B3", t="Dimensi tanggal", c="FROM dim_tanggal LEFT JOIN", p="Deret lengkap."),
         dict(id="E4", t="Running total", c="SUM() OVER (ORDER BY tanggal)", p="Butuh deret lengkap."),
         dict(id="B4", t="Star schema", c="fakta + dimensi", p="Tanggal salah satu dimensinya."),
         dict(id="E2", t="Slice dan dice", c="WHERE akhir_pekan = 'Ya'", p="Mengiris dengan atribut tanggal.")],
    prev=["B1"], next=["B4", "E4"],
))

# ------------------------------------------------------------------ B4
def STAR(**kw):
    return ERD("star schema penjualan", 860, 330, [
        Ent("F", "fakta_penjualan", 430, 165), Ent("DT", "dim_tanggal", 150, 60), Ent("DP", "dim_produk", 710, 60),
        Ent("DC", "dim_pelanggan", 150, 270), Ent("DK", "dim_kanal", 710, 270),
        Lnk("F", "DT", "N", id="L1"), Lnk("F", "DP", "N", id="L2"), Lnk("F", "DC", "N", id="L3"), Lnk("F", "DK", "N", id="L4"),
        Note("qty · nilai_jual · nilai_hpp", 430, 205, id="n0"), Note("tanggal · hari · akhir_pekan", 150, 100, id="n1"),
        Note("kode_brg · nama_brg · kategori", 710, 100, id="n2"), Note("id · nama · kota (SCD 2)", 150, 310, id="n3"), Note("kode · nama · tipe", 710, 310, id="n4")], **kw)
B4_SRC = "Star schema: satu tabel fakta di tengah\nsetiap dimensi terhubung langsung ke fakta (satu JOIN)\ndimensi didenormalisasi: kategori ikut disimpan di dim_produk\nkueri: fakta JOIN dimensi yang dibutuhkan, GROUP BY atribut"
b4 = [S(1, "Di tengah: <b>tabel fakta</b> berisi kunci ke dimensi dan angka.", STAR(hi=["F"], dim=["DT", "DP", "DC", "DK", "L1", "L2", "L3", "L4", "n1", "n2", "n3", "n4"])),
      S(2, "Setiap dimensi terhubung <b>langsung</b> ke fakta lewat surrogate key. Bentuknya seperti bintang.", STAR(hi=["DT", "DP", "DC", "DK", "L1", "L2", "L3", "L4"])),
      S(3, "Dimensi sengaja <b>tidak dinormalisasi</b>: kategori disimpan langsung di dim_produk walaupun berulang. Lebih sedikit JOIN, lebih mudah dipahami pengguna BI.",
        STAR(hi=["DP", "n2"]), T("dim_produk", "SELECT sk_produk, nama_brg, kategori FROM dim_produk", group="kategori")),
      S(4, "Pertanyaan apa pun cukup dijawab dengan fakta + dimensi yang relevan. Penjualan per kategori: <b>satu JOIN</b>.",
        T("hasil", "SELECT p.kategori, SUM(f.nilai_jual) AS nilai FROM fakta_penjualan f JOIN dim_produk p ON p.sk_produk = f.sk_produk GROUP BY p.kategori ORDER BY nilai DESC", tag="1 JOIN", tc="g"))]
B4B_SRC = "SELECT k.kategori, SUM(f.nilai_jual) AS nilai\nFROM fakta_penjualan f\nJOIN dim_produk_sf p ON p.sk_produk = f.sk_produk\nJOIN dim_kategori k  ON k.sk_kategori = p.sk_kategori\nGROUP BY k.kategori;"
SF = ERD("snowflake: kategori dipisah", 860, 230, [
    Ent("F", "fakta_penjualan", 150, 110), Ent("DP", "dim_produk_sf", 430, 110), Ent("KA", "dim_kategori", 710, 110),
    Lnk("F", "DP", "N", id="L1"), Lnk("DP", "KA", "N", id="L2"), Note("sk_produk · nama_brg · sk_kategori", 430, 150, id="n1"), Note("sk_kategori · kategori", 710, 150, id="n2")], hi=["DP", "KA", "L2"])
b4b = [S([3, 4], "<b>Snowflake</b>: dimensi dinormalisasi. Kategori dipindah ke tabel sendiri, sehingga kueri butuh <b>satu JOIN lagi</b>.", SF,
         T("dim_produk_sf", "SELECT * FROM dim_produk_sf"), T("dim_kategori", "SELECT * FROM dim_kategori")),
       S([1, 5], "Hasilnya hampir sama, tetapi baris <b>'Tidak dikenal' (25.000) hilang</b>: sk_produk 0 tidak punya kategori di tabel snowflake, sehingga rantai INNER JOIN membuangnya. Total turun dari 313.600 menjadi 288.600 tanpa error.",
         T("hasil snowflake", "SELECT k.kategori, SUM(f.nilai_jual) AS nilai FROM fakta_penjualan f JOIN dim_produk_sf p ON p.sk_produk = f.sk_produk JOIN dim_kategori k ON k.sk_kategori = p.sk_kategori GROUP BY k.kategori ORDER BY nilai DESC"),
         T("total", "SELECT (SELECT SUM(nilai_jual) FROM fakta_penjualan) AS star, (SELECT SUM(f.nilai_jual) FROM fakta_penjualan f JOIN dim_produk_sf p ON p.sk_produk = f.sk_produk JOIN dim_kategori k ON k.sk_kategori = p.sk_kategori) AS snowflake", mk=["bad"]), bad=True)]
PLANS.append(dict(
    id="B4", slug="star-vs-snowflake", group="B", week=5, level="Inti",
    title="Star schema atau snowflake",
    sum="<b>Star schema</b>: fakta di tengah, setiap dimensi terhubung langsung dan sengaja didenormalisasi. <b>Snowflake</b>: dimensi dipecah lagi (produk → kategori). Star lebih sederhana dan cepat dibaca; snowflake menambah JOIN dan titik tempat baris bisa hilang.",
    clues=["star schema", "snowflake", "denormalisasi dimensi", "skema gudang data", "berapa join"],
    trace=[dict(label="Star schema", q="Bentuk skema gudang data Toko Segar.", src=B4_SRC, lang="text", file="star_schema", steps=b4),
           dict(label="Versi bug: snowflake membuang baris", q="Penjualan per kategori dengan dimensi produk versi snowflake.", src=B4B_SRC, steps=b4b, bug=True)],
    steps=[["Mulai dari star schema.", "Satu dimensi = satu tabel, terhubung langsung ke fakta."],
           ["Simpan atribut hierarki (kategori, kota, provinsi) di dimensi yang sama.", "Pengulangan nilai di dimensi bukan masalah: dimensi kecil."],
           ["Pertimbangkan snowflake hanya dengan alasan kuat.", "Dimensi sangat besar dengan atribut yang jarang dipakai, atau kebijakan tool tertentu."],
           ["Bila snowflake, pastikan baris 'tidak dikenal' ada di setiap tingkat.", "Atau pakai LEFT JOIN; bandingkan total dengan star."]],
    roles=[["fakta", "pusat", "Kunci + angka."],
           ["dimensi star", "denormalisasi", "Semua atribut produk di satu tabel."],
           ["dimensi snowflake", "dinormalisasi", "Hierarki dipecah ke beberapa tabel."]],
    code=dict(mysql="-- star: atribut kategori langsung di dim_produk\nCREATE TABLE dim_produk (\n  sk_produk  INT PRIMARY KEY,\n  kode_brg   VARCHAR(10) NOT NULL,\n  nama_brg   VARCHAR(60) NOT NULL,\n  kategori   VARCHAR(30) NOT NULL,\n  harga_beli DECIMAL(12,2)\n);\n\nSELECT p.kategori, SUM(f.nilai_jual) AS nilai\nFROM fakta_penjualan f\nJOIN dim_produk p ON p.sk_produk = f.sk_produk\nGROUP BY p.kategori;",
              pg="CREATE TABLE dim_produk (\n  sk_produk  INT PRIMARY KEY,\n  kode_brg   VARCHAR(10) NOT NULL,\n  nama_brg   VARCHAR(60) NOT NULL,\n  kategori   VARCHAR(30) NOT NULL,\n  harga_beli NUMERIC(12,2)\n);\n\nSELECT p.kategori, SUM(f.nilai_jual) AS nilai\nFROM fakta_penjualan f\nJOIN dim_produk p ON p.sk_produk = f.sk_produk\nGROUP BY p.kategori;"),
    pits=[dict(t="Menormalisasi dimensi karena kebiasaan OLTP", d="Aturan 3NF dari Sistem Basis Data diterapkan ke gudang data; kueri BI menjadi panjang.", f="Gudang data dioptimalkan untuk dibaca: star dulu."),
          dict(t="Baris 'tidak dikenal' hilang di rantai JOIN", d="sk 0 ada di dim_produk tetapi tidak di dim_kategori.", c="JOIN dim_kategori k ON …  -- 25.000 hilang", f="Sediakan baris 0 di setiap tingkat, atau LEFT JOIN.", silent=True),
          dict(t="Fakta terhubung ke tabel snowflake tingkat dua", d="fakta.sk_kategori di samping fakta.sk_produk membuat dua jalur yang bisa tidak konsisten.", f="Fakta hanya menunjuk dimensi tingkat terbawah."),
          dict(t="Dimensi raksasa yang menggabungkan semuanya", d="Satu dim_semua berisi produk × kanal × pelanggan.", f="Satu dimensi per 'siapa/apa/di mana'.")],
    good="Setiap selesai mengubah skema, bandingkan total SUM(nilai_jual) dari fakta saja dengan total setelah semua JOIN. Harus sama.",
    quiz=[dict(q="Berapa total penjualan dari versi snowflake (rantai INNER JOIN)?", o=["313.600", "288.600", "25.000", "338.600"], a=1, ex="Baris sk_produk 0 (25.000) tidak punya kategori di dim_kategori.",
               chk=("SELECT SUM(f.nilai_jual) FROM fakta_penjualan f JOIN dim_produk_sf p ON p.sk_produk = f.sk_produk JOIN dim_kategori k ON k.sk_kategori = p.sk_kategori", ("v", 288600))),
          dict(q="Berapa JOIN minimal untuk 'penjualan per kategori per kanal' di star schema?", o=["1", "2", "3", "4"], a=1, ex="fakta JOIN dim_produk JOIN dim_kanal."),
          dict(q="Alasan utama memilih star daripada snowflake?", o=["Menghemat ruang disk", "Kueri lebih sederhana dan mudah dipahami pengguna BI", "Wajib di MySQL", "Mencegah duplikasi fakta"], a=1, ex="Dimensi kecil; penghematan ruang snowflake jarang sepadan dengan JOIN tambahan.")],
    ex=["Dim_pelanggan punya kota dan provinsi. Tunjukkan versi star dan versi snowflake-nya (kolom saja).",
        "star:      dim_pelanggan(sk_pelanggan, id, nama, kota, provinsi)\nsnowflake: dim_pelanggan(sk_pelanggan, id, nama, sk_kota)\n           dim_kota(sk_kota, kota, provinsi)"],
    cmp=[dict(id="B4", t="Star vs snowflake", c="1 JOIN vs 2 JOIN", p="Bentuk skema."),
         dict(id="D1", t="Surrogate key", c="sk_produk, baris 0", p="Kunci yang menghubungkan."),
         dict(id="B1", t="Grain", c="1 baris = …", p="Isi tabel di tengah."),
         dict(id="E1", t="Roll-up", c="kategori → produk", p="Hierarki di dimensi star.")],
    prev=["B3"], next=["D1", "E1"],
))
