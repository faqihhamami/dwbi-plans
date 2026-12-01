# Kelompok C · Profiling dan pembersihan multi-source (Minggu 6–7)
PLANS = []
KOTA_STD = "CASE UPPER(TRIM(kota)) WHEN 'BDG' THEN 'Bandung' WHEN 'BANDUNG' THEN 'Bandung' WHEN 'CIMAHI' THEN 'Cimahi' ELSE 'Tidak diketahui' END"
TGL_OK = "substr(order_date,7,4)||'-'||substr(order_date,4,2)||'-'||substr(order_date,1,2)"
TGL_BAD = "substr(order_date,7,4)||'-'||substr(order_date,1,2)||'-'||substr(order_date,4,2)"

# ------------------------------------------------------------------ C1
C1_SRC = "SELECT COUNT(*) AS baris,\n       COUNT(no_hp) AS hp_terisi,\n       COUNT(DISTINCT kota) AS kota_beda,\n       COUNT(DISTINCT LOWER(TRIM(kota))) AS kota_rapi\nFROM src_member;"
c1 = [S(5, "Profiling dimulai dengan <b>melihat</b>, bukan menebak. Sumber: CSV member dari CRM.", T("src_member", "SELECT * FROM src_member")),
      S([1, 2], "<b>COUNT(*)</b> menghitung semua baris; <b>COUNT(kolom)</b> melewati NULL. Selisihnya = jumlah nilai kosong: 1 no_hp kosong.",
        T("profil", "SELECT COUNT(*) AS baris, COUNT(no_hp) AS hp_terisi, COUNT(*) - COUNT(no_hp) AS hp_kosong FROM src_member", mk=["cur"])),
      S(3, "Ada <b>5 tulisan kota</b> untuk wilayah yang seharusnya hanya 2.", T("profil", "SELECT COUNT(DISTINCT kota) AS kota_beda FROM src_member", mk=["bad"])),
      S(4, "Setelah huruf kecil dan spasi dirapikan masih tersisa 3 (bandung, bdg, cimahi). Artinya TRIM/LOWER saja tidak cukup; 'bdg' butuh <b>tabel atau aturan pemetaan</b> (C2).",
        T("profil lengkap", "SELECT COUNT(*) AS baris, COUNT(no_hp) AS hp_terisi, COUNT(DISTINCT kota) AS kota_beda, COUNT(DISTINCT LOWER(TRIM(kota))) AS kota_rapi FROM src_member", mk=["cur"], tag="temuan → C2", tc="o"))]
C1B_SRC = "SELECT kota, COUNT(*) AS jml\nFROM src_member\nGROUP BY kota\nORDER BY jml DESC;"
c1b = [S([1, 2, 3, 4], "Distribusi nilai memperlihatkan <b>setiap variasi</b> beserta jumlahnya. Tanda kutip dipakai agar spasi di akhir terlihat.",
         T("pola nilai kota", "SELECT '''' || kota || '''' AS kota, COUNT(*) AS jml FROM src_member GROUP BY kota ORDER BY jml DESC, kota", mk={"bad": lambda r: r["kota"] not in ("'Bandung'", "'Cimahi'")}, rn=lambda r: "spasi di akhir" if r["kota"] == "'BANDUNG '" else ("singkatan" if r["kota"] == "'bdg'" else None)))]
C1C_SRC = "SELECT kode_brg, COUNT(*) AS jml\nFROM src_produk\nGROUP BY kode_brg\nHAVING COUNT(*) > 1;"
c1c = [S([1, 2, 3], "Kunci yang seharusnya unik dikelompokkan. Setiap kelompok berisi lebih dari satu baris berarti duplikat.", T("src_produk", "SELECT kode_brg, nama_brg, kategori FROM src_produk", group="kode_brg")),
       S(4, "B003 muncul dua kali. Tanpa dibersihkan, setiap JOIN ke tabel ini menggandakan penjualan Roti (lihat A1).", T("kunci ganda", C1C_SRC.replace("\n", " ").rstrip(";"), mk=["bad"], tag="temuan → C4", tc="o"))]
PLANS.append(dict(
    id="C1", slug="profiling-sumber", group="C", week=6, level="Dasar",
    title="Profiling sumber sebelum ETL",
    sum="Sebelum menulis aturan ETL, <b>ukur</b> isi setiap sumber: jumlah baris, nilai kosong, jumlah nilai berbeda, distribusi nilai, dan kunci ganda. Profiling mengubah dugaan (\"datanya agak berantakan\") menjadi daftar masalah yang bisa dihitung.",
    clues=["cek kualitas data", "nilai kosong", "duplikat", "variasi penulisan", "profil kolom"],
    trace=[dict(label="Profil kolom", q="Seberapa bersih CSV member dari CRM?", src=C1_SRC, db="staging", steps=c1),
           dict(label="Pola nilai", q="Variasi apa saja yang ada di kolom kota?", src=C1B_SRC, db="staging", steps=c1b),
           dict(label="Kunci ganda", q="Adakah kode barang yang tercatat lebih dari sekali di CSV pemasok?", src=C1C_SRC, db="staging", steps=c1c)],
    steps=[["Hitung baris dan nilai kosong per kolom.", "<code>COUNT(*)</code> vs <code>COUNT(kolom)</code>."],
           ["Hitung nilai berbeda, sebelum dan sesudah dirapikan.", "<code>COUNT(DISTINCT kolom)</code> vs <code>COUNT(DISTINCT LOWER(TRIM(kolom)))</code>."],
           ["Lihat distribusi nilai untuk kolom kategori/kode.", "<code>GROUP BY kolom ORDER BY COUNT(*) DESC</code>."],
           ["Uji keunikan kunci.", "<code>GROUP BY kunci HAVING COUNT(*) > 1</code>."]],
    roles=[["COUNT(*) − COUNT(kolom)", "nilai kosong", "NULL per kolom."],
           ["COUNT(DISTINCT …)", "keragaman", "Bandingkan dengan jumlah yang seharusnya."],
           ["HAVING COUNT(*) > 1", "pendeteksi duplikat", "Untuk kolom yang seharusnya unik."]],
    code=dict(mysql="-- profil satu tabel\nSELECT COUNT(*) AS baris,\n       COUNT(no_hp) AS hp_terisi,\n       COUNT(DISTINCT kota) AS kota_beda,\n       COUNT(DISTINCT LOWER(TRIM(kota))) AS kota_rapi,\n       MIN(LENGTH(email)) AS email_terpendek\nFROM src_member;\n\n-- pola nilai\nSELECT CONCAT('''', kota, '''') AS kota, COUNT(*) AS jml\nFROM src_member GROUP BY kota ORDER BY jml DESC;\n\n-- format tanggal yang tidak sesuai pola DD/MM/YYYY\nSELECT order_id, order_date FROM src_online\nWHERE order_date NOT REGEXP '^[0-9]{2}/[0-9]{2}/[0-9]{4}$';\n\n-- kunci ganda\nSELECT kode_brg, COUNT(*) FROM src_produk\nGROUP BY kode_brg HAVING COUNT(*) > 1;",
              pg="SELECT COUNT(*) AS baris,\n       COUNT(no_hp) AS hp_terisi,\n       COUNT(DISTINCT kota) AS kota_beda,\n       COUNT(DISTINCT LOWER(TRIM(kota))) AS kota_rapi,\n       MIN(LENGTH(email)) AS email_terpendek\nFROM src_member;\n\nSELECT '''' || kota || '''' AS kota, COUNT(*) AS jml\nFROM src_member GROUP BY kota ORDER BY jml DESC;\n\nSELECT order_id, order_date FROM src_online\nWHERE order_date !~ '^[0-9]{2}/[0-9]{2}/[0-9]{4}$';\n\nSELECT kode_brg, COUNT(*) FROM src_produk\nGROUP BY kode_brg HAVING COUNT(*) > 1;",
              pdi="Transformasi: profil_member.ktr\n\n[CSV file input]       src_member.csv, delimiter ;\n      ↓\n[Memory group by]      group: kota  →  jml = Number of values\n      ↓\n[Sort rows]            jml descending\n      ↓\n[Text file output]     profil_kota.csv\n\nAlternatif: klik kanan step CSV input → Preview, lalu\nmenu Tools → Data Profiling (plugin DataCleaner)."),
    dialect=[["Uji pola teks", "<code>REGEXP '…'</code>", "<code>~ '…'</code> (tidak cocok: <code>!~</code>)"], ["Gabung teks", "<code>CONCAT(a, b)</code>", "<code>a || b</code>"]],
    pits=[dict(t="Profiling hanya dengan melihat 10 baris pertama", d="Variasi 'BANDUNG ' ada di baris ke-4; di data asli bisa di baris ke-40.000.", f="Pakai agregat atas seluruh tabel."),
          dict(t="Lupa spasi di akhir teks", d="'BANDUNG ' dan 'BANDUNG' terlihat sama di layar.", f="Tampilkan dengan pembatas, atau bandingkan LENGTH dengan LENGTH(TRIM())."),
          dict(t="COUNT(kolom) dikira jumlah baris", d="COUNT(no_hp) = 4, padahal barisnya 5.", f="COUNT(*) untuk baris; COUNT(kolom) untuk nilai terisi.", silent=True),
          dict(t="Tidak menyimpan hasil profil", d="Bulan depan sumber berubah dan tidak ada pembanding.", f="Simpan angka profil setiap kali ETL berjalan.")],
    good="Profil setiap sumber baru, dan jalankan ulang profil yang sama setiap kali ETL berjalan. Angka yang tiba-tiba berubah adalah alarm pertama.",
    quiz=[dict(q="Berapa nilai kota yang berbeda setelah LOWER(TRIM(kota))?", o=["2", "3", "4", "5"], a=1, ex="bandung, bdg, cimahi. Singkatan 'bdg' perlu pemetaan.", chk=("SELECT COUNT(DISTINCT LOWER(TRIM(kota))) FROM src_member", ("v", 3))),
          dict(q="Kueri mana yang menemukan kode barang ganda?", o=["SELECT DISTINCT kode_brg FROM src_produk", "SELECT kode_brg FROM src_produk GROUP BY kode_brg HAVING COUNT(*) > 1", "SELECT COUNT(kode_brg) FROM src_produk", "SELECT kode_brg FROM src_produk WHERE kode_brg IS NULL"], a=1, ex="Kelompok berisi lebih dari satu baris = duplikat.",
               chk=("SELECT kode_brg FROM src_produk GROUP BY kode_brg HAVING COUNT(*) > 1", ["B003"])),
          dict(q="Berapa baris src_online yang email-nya mengandung huruf besar?", o=["0", "1", "2", "5"], a=1, ex="RINA@MAIL.ID.", chk=("SELECT * FROM src_online WHERE email <> LOWER(email)", 1))],
    ex=["Tulis satu kueri profil untuk src_online: jumlah baris, jumlah email berbeda (apa adanya dan setelah LOWER), dan jumlah SKU berbeda.",
        "SELECT COUNT(*) AS baris,\n       COUNT(DISTINCT email) AS email_beda,\n       COUNT(DISTINCT LOWER(email)) AS email_rapi,\n       COUNT(DISTINCT sku) AS sku_beda\nFROM src_online;"],
    cmp=[dict(id="C1", t="Profiling", c="COUNT, DISTINCT, HAVING", p="Mengukur."),
         dict(id="C2", t="Standarisasi", c="TRIM, UPPER, CASE", p="Memperbaiki format."),
         dict(id="C4", t="Deduplikasi", c="ROW_NUMBER() … = 1", p="Membuang baris ganda."),
         dict(id="A2", t="Inventaris sumber", c="lembar konflik", p="Daftar yang diukur di sini.")],
    prev=["A2"], next=["C2", "C4"],
))

# ------------------------------------------------------------------ C2
C2_SRC = "SELECT id_member, kota,\n  CASE UPPER(TRIM(kota))\n    WHEN 'BDG' THEN 'Bandung' WHEN 'BANDUNG' THEN 'Bandung'\n    WHEN 'CIMAHI' THEN 'Cimahi' ELSE 'Tidak diketahui' END AS kota_std\nFROM src_member;"
c2 = [S(5, "Lima tulisan kota dari CRM.", T("src_member", "SELECT id_member, '''' || kota || '''' AS kota FROM src_member", mk={"bad": lambda r: r["kota"] not in ("'Bandung'", "'Cimahi'")})),
      S(2, "Langkah 1: <b>TRIM</b> membuang spasi di tepi, <b>UPPER</b> menyeragamkan huruf. Variasi tinggal BANDUNG, BDG, CIMAHI.",
        T("setelah UPPER(TRIM())", "SELECT id_member, kota, UPPER(TRIM(kota)) AS dirapikan FROM src_member", mk={"cur": lambda r: True})),
      S([3, 4], "Langkah 2: <b>pemetaan</b> ke daftar nilai resmi. Nilai di luar daftar tidak dibuang diam-diam, tetapi diberi label 'Tidak diketahui' agar terlihat.",
        T("hasil", "SELECT id_member, kota, " + KOTA_STD + " AS kota_std FROM src_member", mk={"keep": lambda r: True}, tag="5 → 2 nilai", tc="g"))]
C2B_SRC = "SELECT order_id, order_date,\n       STR_TO_DATE(order_date, '%d/%m/%Y') AS tgl\nFROM src_online;"
C2B_PG = "SELECT order_id, order_date,\n       TO_DATE(order_date, 'DD/MM/YYYY') AS tgl\nFROM src_online;"
c2b = [S(3, "Tanggal dari toko online berupa <b>teks</b> berformat hari/bulan/tahun.", T("src_online", "SELECT order_id, order_date FROM src_online")),
       S(2, "Ubah ke tipe DATE dengan <b>pola yang sesuai</b>: <code>%d/%m/%Y</code> (MySQL) atau <code>DD/MM/YYYY</code> (PostgreSQL). Hasilnya bisa dicocokkan dengan dim_tanggal.",
         T("hasil", "SELECT order_id, order_date, " + TGL_OK + " AS tgl FROM src_online", mk={"keep": lambda r: True}))]
C2C_SRC = "SELECT order_id, order_date,\n       STR_TO_DATE(order_date, '%m/%d/%Y') AS tgl\nFROM src_online;"
C2C_PG = "SELECT order_id, order_date,\n       TO_DATE(order_date, 'MM/DD/YYYY') AS tgl\nFROM src_online;"
c2c = [S(2, "Pola bulan/hari tertukar. Semua tanggal tetap valid (bulan 02, 04, 06, 07), jadi <b>tidak ada error</b>: pesanan 2 September tercatat 9 Februari.",
         T("hasil (salah)", "SELECT order_id, order_date, " + TGL_BAD + " AS tgl FROM src_online", mk={"bad": lambda r: True}, rn=lambda r: "seharusnya " + r["order_date"][6:] + "-" + r["order_date"][3:5] + "-" + r["order_date"][:2]), bad=True),
       S(1, "Akibatnya, saat dicocokkan dengan dim_tanggal September, semua pesanan online <b>tidak menemukan tanggal</b>. Uji sederhana: semua tanggal hasil konversi harus berada di rentang periode ekstrak.",
         T("uji rentang", "SELECT COUNT(*) AS di_luar_september FROM src_online WHERE " + TGL_BAD + " NOT BETWEEN '2026-09-01' AND '2026-09-30'", mk=["bad"]), bad=True)]
C2D_SRC = "CSV file input     src_member.csv\nString operations  kota: trim both, upper\nValue mapper       BDG → Bandung, BANDUNG → Bandung, CIMAHI → Cimahi\nSelect values      ganti nama kota → kota_std\nTable output       staging.stg_member"
FL = [N("a", "CSV file input", 0, 0, "csv", "src_member.csv"), N("b", "String operations", 1, 0, "tf", "trim + upper"), N("c", "Value mapper", 2, 0, "tf", "kota → resmi"),
      N("d", "Select values", 3, 0, "tf", "rename"), N("e", "Table output", 4, 0, "out", "stg_member")]
FE = [("a", "b"), ("b", "c"), ("c", "d"), ("d", "e")]
def fl(on, **kw):
    allids = ["a", "b", "c", "d", "e"]
    return Flow("standarisasi_member.ktr", FL, FE, hi=on, dim=[x for x in allids if x not in on and x not in kw.get("ok", [])], ok=kw.get("ok", []))
c2d = [S(1, "Di Pentaho PDI, standarisasi disusun sebagai <b>rangkaian step</b>. CSV member dibaca apa adanya.", fl(["a"]), T("keluaran step", "SELECT id_member, kota FROM src_member")),
       S(2, "<b>String operations</b>: Trim type = both, Lower/Upper = upper.", fl(["b"], ok=["a"]), T("keluaran step", "SELECT id_member, UPPER(TRIM(kota)) AS kota FROM src_member")),
       S(3, "<b>Value mapper</b>: daftar nilai sumber → nilai tujuan. Isi kolom 'Default upon non-matching' dengan 'Tidak diketahui'.", fl(["c"], ok=["a", "b"]),
         T("tabel Value mapper", cols=["source value", "target value"], rows=[["BDG", "Bandung"], ["BANDUNG", "Bandung"], ["CIMAHI", "Cimahi"]])),
       S([4, 5], "<b>Select values</b> mengganti nama kolom, lalu <b>Table output</b> menulis ke staging. Seluruh alur bisa dijalankan ulang setiap ekspor CSV baru datang.",
         fl(["d", "e"], ok=["a", "b", "c"]), T("stg_member", "SELECT id_member, nama, " + KOTA_STD + " AS kota_std FROM src_member", tag="5 baris", tc="g"))]
PLANS.append(dict(
    id="C2", slug="standarisasi-format", group="C", week=6, level="Inti",
    title="Seragamkan format: teks, kode, dan tanggal",
    sum="Data dari banyak sumber ditulis dengan cara berbeda. Seragamkan dalam dua langkah: <b>rapikan</b> (TRIM, UPPER) lalu <b>petakan</b> ke daftar nilai resmi. Untuk tanggal, ubah teks ke DATE dengan <b>pola yang sesuai sumbernya</b>, lalu uji rentangnya.",
    clues=["format berbeda", "huruf besar kecil", "spasi", "format tanggal", "seragamkan"],
    trace=[dict(label="Kota", q="Seragamkan kolom kota dari CSV member.", src=C2_SRC, db="staging", steps=c2),
           dict(label="Tanggal teks → DATE", q="Ubah tanggal toko online menjadi DATE.", src=C2B_SRC, srcPg=C2B_PG, db="staging", steps=c2b),
           dict(label="Versi bug: pola tanggal tertukar", q="Sama, dengan pola bulan/hari.", src=C2C_SRC, srcPg=C2C_PG, db="staging", steps=c2c, bug=True),
           dict(label="Di Pentaho PDI", q="Alur standarisasi member sebagai transformasi PDI.", src=C2D_SRC, lang="pdi", file="standarisasi_member.ktr", steps=c2d)],
    steps=[["Rapikan dulu: TRIM dan UPPER/LOWER.", "Mengurangi variasi tanpa mengubah arti."],
           ["Petakan ke daftar nilai resmi.", "CASE, tabel pemetaan, atau Value mapper; nilai asing diberi label, bukan dibuang."],
           ["Untuk tanggal, tulis pola sesuai sumber.", "<code>%d/%m/%Y</code> ≠ <code>%m/%d/%Y</code>."],
           ["Uji hasilnya.", "Jumlah nilai berbeda harus turun ke yang diharapkan; semua tanggal harus di rentang ekstrak."]],
    roles=[["TRIM / UPPER", "perapi", "Spasi dan huruf."],
           ["CASE / Value mapper", "pemeta", "Variasi → nilai resmi."],
           ["STR_TO_DATE / TO_DATE", "pengurai tanggal", "Teks → DATE dengan pola eksplisit."]],
    code=dict(mysql="CREATE TABLE stg_member AS\nSELECT id_member, nama, LOWER(TRIM(email)) AS email, no_hp,\n  CASE UPPER(TRIM(kota))\n    WHEN 'BDG' THEN 'Bandung' WHEN 'BANDUNG' THEN 'Bandung'\n    WHEN 'CIMAHI' THEN 'Cimahi' ELSE 'Tidak diketahui'\n  END AS kota\nFROM src_member;\n\nCREATE TABLE stg_online AS\nSELECT order_id, STR_TO_DATE(order_date, '%d/%m/%Y') AS tgl,\n       LOWER(TRIM(email)) AS email, sku, qty, price, status\nFROM src_online;\n\n-- uji: tidak boleh ada tanggal di luar periode ekstrak\nSELECT COUNT(*) FROM stg_online\nWHERE tgl NOT BETWEEN '2026-09-01' AND '2026-09-30';",
              pg="CREATE TABLE stg_member AS\nSELECT id_member, nama, LOWER(TRIM(email)) AS email, no_hp,\n  CASE UPPER(TRIM(kota))\n    WHEN 'BDG' THEN 'Bandung' WHEN 'BANDUNG' THEN 'Bandung'\n    WHEN 'CIMAHI' THEN 'Cimahi' ELSE 'Tidak diketahui'\n  END AS kota\nFROM src_member;\n\nCREATE TABLE stg_online AS\nSELECT order_id, TO_DATE(order_date, 'DD/MM/YYYY') AS tgl,\n       LOWER(TRIM(email)) AS email, sku, qty, price, status\nFROM src_online;\n\nSELECT COUNT(*) FROM stg_online\nWHERE tgl NOT BETWEEN DATE '2026-09-01' AND DATE '2026-09-30';",
              pdi="Transformasi: standarisasi_member.ktr\n\n[CSV file input]      src_member.csv\n      ↓\n[String operations]   kota: Trim type = both, Lower/Upper = upper\n                      email: Trim = both, Lower/Upper = lower\n      ↓\n[Value mapper]        field: kota\n                      BDG → Bandung · BANDUNG → Bandung · CIMAHI → Cimahi\n                      Default upon non-matching: Tidak diketahui\n      ↓\n[Select values]       Meta-data: tanggal (String → Date, format dd/MM/yyyy)\n      ↓\n[Table output]        staging.stg_member (Truncate table: Y)"),
    dialect=[["Teks → tanggal", "<code>STR_TO_DATE(s, '%d/%m/%Y')</code>", "<code>TO_DATE(s, 'DD/MM/YYYY')</code>"], ["Tanggal tidak valid", "NULL + warning (atau error di mode ketat)", "error: kueri berhenti"]],
    pits=[dict(t="Pola tanggal tertukar", d="02/09 dibaca 9 Februari. Semua nilai tetap valid, jadi tidak ada error.", c="STR_TO_DATE(order_date, '%m/%d/%Y')", f="Pastikan pola dari contoh nyata; uji rentang tanggal.", silent=True),
          dict(t="Nilai asing dibuang diam-diam", d="ELSE NULL membuat member dengan kota baru hilang dari laporan per kota.", f="ELSE 'Tidak diketahui', lalu pantau jumlahnya."),
          dict(t="Standarisasi di setiap laporan", d="Analis A memetakan 'bdg', analis B lupa.", f="Standarisasi sekali di ETL; laporan membaca hasil bersih."),
          dict(t="Mengubah data di sistem sumber", d="ETL menulis balik ke CRM.", f="Sumber hanya dibaca; perbaikan ditulis di staging dan dilaporkan ke pemilik sumber.")],
    good="Setiap aturan standarisasi disertai satu kueri uji: jumlah nilai berbeda sesudahnya, atau jumlah baris yang gagal.",
    quiz=[dict(q="Berapa nilai kota_std berbeda setelah aturan CASE di atas?", o=["2", "3", "4", "5"], a=0, ex="Bandung dan Cimahi.", chk=("SELECT COUNT(DISTINCT " + KOTA_STD + ") FROM src_member", ("v", 2))),
          dict(q="Dengan pola tertukar, berapa pesanan online yang tanggalnya jatuh di luar September 2026?", o=["0", "1", "4", "5"], a=3, ex="Kelima tanggal menjadi Februari, April, Juni, atau Juli.", chk=("SELECT COUNT(*) FROM src_online WHERE " + TGL_BAD + " NOT BETWEEN '2026-09-01' AND '2026-09-30'", ("v", 5))),
          dict(q="Pola MySQL yang benar untuk '02/09/2026' (2 September)?", o=["'%m/%d/%Y'", "'%d/%m/%Y'", "'%Y-%m-%d'", "'DD/MM/YYYY'"], a=1, ex="Hari dulu, lalu bulan. 'DD/MM/YYYY' adalah pola PostgreSQL.")],
    ex=["CSV pemasok menulis kategori 'Minuman', 'minuman', 'MINUMAN', 'Susu '. Tulis ekspresi SQL yang menghasilkan 'Minuman' dan 'Susu' (huruf pertama besar).",
        "CONCAT(UPPER(LEFT(TRIM(kategori), 1)),\n       LOWER(SUBSTRING(TRIM(kategori), 2)))   -- MySQL\n-- PostgreSQL: INITCAP(TRIM(kategori))"],
    cmp=[dict(id="C2", t="Standarisasi", c="TRIM → UPPER → CASE", p="Format seragam."),
         dict(id="C3", t="Pemetaan kode", c="map_sku", p="Kode berbeda antar sumber."),
         dict(id="C1", t="Profiling", c="COUNT(DISTINCT …)", p="Mengukur sebelum dan sesudah."),
         dict(id="C5", t="Aturan kualitas", c="dq_reject", p="Yang tidak bisa dipetakan.")],
    prev=["C1"], next=["C3"],
))

# ------------------------------------------------------------------ C3
C3_SRC = "SELECT o.order_id, o.sku, m.kode_brg\nFROM src_online o\nLEFT JOIN map_sku m\n  ON m.sku = o.sku;"
c3_steps, _ = join_trace("SELECT order_id, sku FROM src_online", "SELECT sku, kode_brg FROM map_sku", "sku", "sku",
                         [("L", "order_id", "order_id"), ("L", "sku", "sku"), ("R", "kode_brg", "kode_brg")], kind="left", lines=(3, 4), show="order_id",
                         ltitle="src_online", rtitle="map_sku")
c3 = [S([3, 4], "Toko online memakai <b>SKU-01</b>, POS memakai <b>B001</b>. Jembatannya adalah <b>tabel pemetaan</b> yang dirawat bersama tim online: satu baris per SKU.",
        T("map_sku", "SELECT * FROM map_sku"))] + c3_steps + [
      S(1, "Hasil: empat pesanan menemukan kode barang. <b>SKU-99</b> tidak ada di tabel pemetaan; LEFT JOIN mempertahankannya dengan kode_brg NULL supaya bisa ditangani (C5), bukan hilang.",
        T("hasil", C3_SRC.replace("\n", " ").rstrip(";"), mk={"bad": lambda r: r["kode_brg"] is None}, rn=lambda r: "SKU baru, belum dipetakan" if r["kode_brg"] is None else None))]
C3B_SRC = "SELECT o.order_id, o.sku, m.kode_brg, o.qty * o.price AS nilai\nFROM src_online o\nJOIN map_sku m ON m.sku = o.sku\nWHERE o.status = 'PAID';"
c3b = [S([1, 2, 3, 4], "INNER JOIN hanya mempertahankan pesanan yang SKU-nya ada di tabel pemetaan.",
         T("hasil", "SELECT o.order_id, o.sku, m.kode_brg, o.qty * o.price AS nilai FROM src_online o JOIN map_sku m ON m.sku = o.sku WHERE o.status = 'PAID'", tag="3 baris", tc="r")),
       S(1, "ON-1004 (25.000) <b>hilang tanpa jejak</b>. Penjualan online di gudang data lebih kecil dari laporan toko online, dan tidak ada yang tahu sebabnya.",
         T("rekonsiliasi", "SELECT (SELECT SUM(qty*price) FROM src_online WHERE status = 'PAID') AS di_sumber, (SELECT SUM(o.qty*o.price) FROM src_online o JOIN map_sku m ON m.sku = o.sku WHERE o.status = 'PAID') AS setelah_join", mk=["bad"]), bad=True)]
C3C_SRC = "Table input     src_online\nStream lookup   map_sku: sku → kode_brg\nFilter rows     kode_brg IS NOT NULL ?\n  ya → Table output     stg_online\n  tidak → Table output  dq_sku_baru (untuk tim online)"
CF = [N("a", "Table input", 0, 0, "in", "src_online"), N("m", "Table input", 1, 1, "in", "map_sku"), N("b", "Stream lookup", 1, 0, "lk", "sku → kode_brg"),
      N("c", "Filter rows", 2, 0, "dq", "kode_brg ada?"), N("d", "Table output", 3, 0, "out", "stg_online"), N("e", "Table output", 3, 1, "err", "dq_sku_baru")]
CE = [("a", "b"), ("m", "b", "lookup"), ("b", "c"), ("c", "d", "ya"), ("c", "e", "tidak", "err")]
ALL_C = ["a", "m", "b", "c", "d", "e"]
def cf(on, ok=()):
    return Flow("map_sku.ktr", CF, CE, hi=list(on), ok=list(ok), dim=[x for x in ALL_C if x not in on and x not in ok])
c3c = [S(1, "Baca pesanan online.", cf(["a"])),
       S(2, "<b>Stream lookup</b> memuat map_sku ke memori dan mencari kode_brg untuk setiap baris. Bila tidak ketemu, kode_brg diisi NULL (atau nilai default).", cf(["m", "b"], ["a"])),
       S([3, 4, 5], "<b>Filter rows</b> memisahkan aliran: yang terpetakan ke staging, yang tidak ke tabel <code>dq_sku_baru</code> untuk dilengkapi tim online.", cf(["c", "d", "e"], ["a", "m", "b"]),
         T("dq_sku_baru", "SELECT o.order_id, o.sku FROM src_online o LEFT JOIN map_sku m ON m.sku = o.sku WHERE m.kode_brg IS NULL", mk=["bad"]))]
PLANS.append(dict(
    id="C3", slug="tabel-pemetaan-kode", group="C", week=7, level="Inti",
    title="Tabel pemetaan kode antar sumber",
    sum="Bila dua sumber menamai barang yang sama dengan kode berbeda (B001 vs SKU-01), buat <b>tabel pemetaan</b> dan gabungkan dengan <b>LEFT JOIN</b>. Kode yang belum terpetakan harus tetap terlihat (NULL) untuk ditangani, bukan hilang karena INNER JOIN.",
    clues=["kode berbeda", "SKU", "padanan kode", "mapping", "cocokkan kode"],
    trace=[dict(label="LEFT JOIN ke map_sku", q="Cari kode barang (B…) untuk setiap pesanan online.", src=C3_SRC, db="staging", steps=c3),
           dict(label="Versi bug: INNER JOIN", q="Sama, dengan JOIN biasa, lalu dijumlah.", src=C3B_SRC, db="staging", steps=c3b, bug=True),
           dict(label="Di Pentaho PDI", q="Pemetaan SKU dengan Stream lookup.", src=C3C_SRC, lang="pdi", file="map_sku.ktr", steps=c3c)],
    steps=[["Buat tabel pemetaan: satu baris per kode sumber.", "<code>map_sku(sku PRIMARY KEY, kode_brg)</code>; dirawat pemilik data."],
           ["LEFT JOIN data sumber ke tabel pemetaan.", "Semua baris sumber tetap ada."],
           ["Pisahkan yang tidak terpetakan.", "Ke tabel dq untuk dilengkapi; atau muat dengan sk 0 'Tidak dikenal'."],
           ["Rekonsiliasi: total sebelum = total sesudah.", "Selisih berarti ada baris yang hilang."]],
    roles=[["map_sku", "kamus", "Kode online → kode barang."],
           ["LEFT JOIN", "penjaga baris", "Kode asing tetap muncul dengan NULL."],
           ["dq_sku_baru", "daftar tindak lanjut", "Dikirim ke pemilik data untuk dipetakan."]],
    code=dict(mysql="CREATE TABLE map_sku (\n  sku      VARCHAR(10) PRIMARY KEY,\n  kode_brg VARCHAR(10) NOT NULL\n);\n\nCREATE TABLE stg_online_map AS\nSELECT o.*, m.kode_brg\nFROM stg_online o\nLEFT JOIN map_sku m ON m.sku = o.sku;\n\n-- tindak lanjut: SKU yang belum dipetakan\nSELECT DISTINCT sku FROM stg_online_map WHERE kode_brg IS NULL;\n\n-- rekonsiliasi\nSELECT (SELECT SUM(qty*price) FROM stg_online WHERE status = 'PAID')     AS sumber,\n       (SELECT SUM(qty*price) FROM stg_online_map WHERE status = 'PAID') AS hasil;",
              pg="CREATE TABLE map_sku (\n  sku      VARCHAR(10) PRIMARY KEY,\n  kode_brg VARCHAR(10) NOT NULL\n);\n\nCREATE TABLE stg_online_map AS\nSELECT o.*, m.kode_brg\nFROM stg_online o\nLEFT JOIN map_sku m ON m.sku = o.sku;\n\nSELECT DISTINCT sku FROM stg_online_map WHERE kode_brg IS NULL;",
              pdi="Transformasi: map_sku.ktr\n\n[Table input] src_online ──┐\n                           ↓\n[Table input] map_sku ──→ [Stream lookup]\n                           key: sku = sku · retrieve: kode_brg (default: kosong)\n                           ↓\n                          [Filter rows]  kode_brg IS NOT NULL\n                           ├─ true  → [Table output] stg_online\n                           └─ false → [Table output] dq_sku_baru\n\nCatatan: Stream lookup memuat tabel kecil ke memori (cepat).\nUntuk tabel besar pakai Database lookup atau Merge join."),
    pits=[dict(t="INNER JOIN ke tabel pemetaan", d="Kode yang belum dipetakan hilang tanpa jejak.", c="JOIN map_sku m ON m.sku = o.sku", f="LEFT JOIN + tabel dq + rekonsiliasi.", silent=True),
          dict(t="Tabel pemetaan tanpa PRIMARY KEY", d="SKU-01 dipetakan dua kali; setiap pesanan SKU-01 menjadi dua baris.", f="<code>sku PRIMARY KEY</code>.", silent=True),
          dict(t="Pemetaan ditulis di CASE yang panjang", d="Setiap SKU baru menuntut mengubah kode ETL.", f="Simpan di tabel; pemilik data cukup menambah baris."),
          dict(t="Lupa rekonsiliasi", d="Tanpa membandingkan total, kehilangan baris baru ketahuan saat rapat.", f="Hitung SUM dan COUNT sebelum dan sesudah setiap JOIN.")],
    good="Rekonsiliasi adalah uji termurah di ETL: COUNT dan SUM sebelum dan sesudah.",
    quiz=[dict(q="Berapa pesanan online yang kode_brg-nya NULL setelah LEFT JOIN?", o=["0", "1", "2", "5"], a=1, ex="SKU-99.", chk=("SELECT * FROM src_online o LEFT JOIN map_sku m ON m.sku = o.sku WHERE m.kode_brg IS NULL", 1)),
          dict(q="Berapa nilai penjualan online PAID yang hilang pada versi INNER JOIN?", o=["0", "17.500", "25.000", "45.600"], a=2, ex="ON-1004, 1 × 25.000.", chk=("SELECT (SELECT SUM(qty*price) FROM src_online WHERE status = 'PAID') - (SELECT SUM(o.qty*o.price) FROM src_online o JOIN map_sku m ON m.sku = o.sku WHERE o.status = 'PAID')", ("v", 25000))),
          dict(q="Step PDI yang paling sesuai untuk mencari kode di tabel kecil yang dimuat ke memori?", o=["Table output", "Stream lookup", "Sort rows", "Text file output"], a=1, ex="Stream lookup membaca tabel referensi dari hop kedua dan mencarinya di memori.")],
    ex=["Pemasok mengirim kode 'BRS-RT' untuk Roti Tawar (B003). Tulis perintah yang menambahkan padanannya, lalu kueri yang memastikan tidak ada kode pemasok yang belum terpetakan (tabel src_kirim(kode_pemasok, qty)).",
        "INSERT INTO map_pemasok (kode_pemasok, kode_brg) VALUES ('BRS-RT', 'B003');\n\nSELECT k.kode_pemasok\nFROM src_kirim k\nLEFT JOIN map_pemasok m ON m.kode_pemasok = k.kode_pemasok\nWHERE m.kode_brg IS NULL;"],
    cmp=[dict(id="C3", t="Pemetaan kode", c="LEFT JOIN map_sku", p="Kode berbeda."),
         dict(id="C4", t="Pencocokan pelanggan", c="LOWER(email)", p="Tanpa tabel pemetaan; lewat atribut bersama."),
         dict(id="C5", t="Aturan kualitas", c="dq_reject", p="Menangani yang tidak terpetakan."),
         dict(id="D4", t="Memuat fakta", c="COALESCE(sk, 0)", p="Kode tak dikenal → sk 0.")],
    prev=["C2"], next=["C4", "C5"],
))

# ------------------------------------------------------------------ C4
C4_SRC = "SELECT DISTINCT LOWER(o.email) AS email, m.id_member\nFROM src_online o\nLEFT JOIN src_member m ON m.email = LOWER(o.email)\nWHERE o.status = 'PAID';"
C4_RES = "SELECT DISTINCT LOWER(o.email) AS email, m.id_member FROM src_online o LEFT JOIN src_member m ON m.email = LOWER(o.email) WHERE o.status = 'PAID'"
c4 = [S(2, "Pembeli online dikenali dari email. Rina muncul dua kali dengan tulisan berbeda.", T("src_online (PAID)", "SELECT order_id, email FROM src_online WHERE status = 'PAID'", mk={"cur": lambda r: r["email"].lower() == "rina@mail.id"})),
      S(3, "Email diseragamkan dengan LOWER, lalu dicocokkan dengan email member di CRM.", T("src_member", "SELECT id_member, nama, email FROM src_member", mk={"match": lambda r: r["id_member"] == "M01"})),
      S([1, 4], "Hasil: dua pelanggan berbeda. Rina dikenali sebagai M01 (dari dua pesanan). Tono <b>bukan member</b>: ia menjadi pelanggan baru dengan kunci <code>WEB:tono@mail.id</code> di dim_pelanggan.",
        T("hasil", C4_RES, mk={"keep": lambda r: r["id_member"] is not None, "new": lambda r: r["id_member"] is None}, rn=lambda r: "pelanggan baru (non-member)" if r["id_member"] is None else None, tag="2 pelanggan", tc="g"))]
C4B_SRC = "SELECT DISTINCT o.email, m.id_member\nFROM src_online o\nLEFT JOIN src_member m ON m.email = o.email\nWHERE o.status = 'PAID';"
c4b = [S([1, 2, 3, 4], "Tanpa LOWER, 'RINA@MAIL.ID' tidak sama dengan 'rina@mail.id'. Hasilnya <b>tiga</b> pelanggan; Rina yang kedua dianggap orang baru.",
         T("hasil (salah)", "SELECT DISTINCT o.email, m.id_member FROM src_online o LEFT JOIN src_member m ON m.email = o.email WHERE o.status = 'PAID'", mk={"bad": lambda r: r["email"] == "RINA@MAIL.ID"}, rn=lambda r: "Rina lagi" if r["email"] == "RINA@MAIL.ID" else None, tag="3 pelanggan", tc="r"), bad=True)]
C4C_SRC = "SELECT kode_brg, nama_brg, kategori\nFROM (SELECT p.*, ROW_NUMBER() OVER (PARTITION BY kode_brg ORDER BY nama_brg) AS rn\n      FROM src_produk p) x\nWHERE rn = 1;"
c4c = [S(3, "<b>ROW_NUMBER() OVER (PARTITION BY kode_brg)</b> memberi nomor urut di dalam setiap kode. Baris pertama bernomor 1, duplikatnya 2, 3, …",
         T("dengan nomor", "SELECT kode_brg, nama_brg, ROW_NUMBER() OVER (PARTITION BY kode_brg ORDER BY nama_brg) AS rn FROM src_produk", mk={"drop": lambda r: r["rn"] > 1, "keep": lambda r: r["rn"] == 1})),
       S([1, 4], "Ambil hanya rn = 1. Enam barang, satu baris masing-masing.",
         T("hasil", "SELECT kode_brg, nama_brg, kategori FROM (SELECT p.*, ROW_NUMBER() OVER (PARTITION BY kode_brg ORDER BY nama_brg) AS rn FROM src_produk p) x WHERE rn = 1", tag="7 → 6", tc="g"))]
PLANS.append(dict(
    id="C4", slug="deduplikasi-pencocokan", group="C", week=7, level="Inti",
    title="Deduplikasi dan pencocokan pelanggan",
    sum="Orang atau barang yang sama bisa muncul berkali-kali, di satu sumber atau lintas sumber. Cocokkan lewat atribut bersama yang sudah <b>diseragamkan</b> (email huruf kecil), dan buang duplikat dengan <b>ROW_NUMBER() … = 1</b>.",
    clues=["duplikat", "pelanggan yang sama", "dobel", "cocokkan email", "unik"],
    trace=[dict(label="Cocokkan lewat email", q="Pembeli online mana yang sudah menjadi member?", src=C4_SRC, db="staging", steps=c4),
           dict(label="Versi bug: tanpa LOWER", q="Sama, tanpa menyeragamkan huruf.", src=C4B_SRC, db="staging", steps=c4b, bug=True),
           dict(label="Buang baris ganda", q="Ambil satu baris per kode barang dari CSV pemasok.", src=C4C_SRC, db="staging", steps=c4c)],
    steps=[["Tentukan atribut pencocok yang ada di kedua sumber.", "Email, no_hp, NIK. Hindari nama saja."],
           ["Seragamkan atribut itu di kedua sisi.", "LOWER(TRIM(email)); no_hp tanpa tanda baca."],
           ["Cocokkan dengan LEFT JOIN.", "Yang tidak cocok menjadi entitas baru, bukan dibuang."],
           ["Untuk duplikat dalam satu sumber, ROW_NUMBER() OVER (PARTITION BY kunci) lalu rn = 1.", "Tentukan urutan: baris terbaru atau terlengkap."]],
    roles=[["LOWER(email)", "kunci pencocok", "Atribut bersama yang diseragamkan."],
           ["ROW_NUMBER() OVER", "penomor", "1 = baris yang disimpan."],
           ["WEB:email", "kunci pelanggan baru", "Untuk pembeli online yang bukan member."]],
    code=dict(mysql="-- satu baris per kode barang (MySQL 8)\nCREATE TABLE stg_produk AS\nSELECT kode_brg, nama_brg, kategori, harga_beli\nFROM (SELECT p.*, ROW_NUMBER() OVER (PARTITION BY kode_brg ORDER BY nama_brg) AS rn\n      FROM src_produk p) x\nWHERE rn = 1;\n\n-- pelanggan online: member atau baru\nSELECT DISTINCT LOWER(TRIM(o.email)) AS email,\n       COALESCE(m.id_member, CONCAT('WEB:', LOWER(TRIM(o.email)))) AS id_pelanggan\nFROM src_online o\nLEFT JOIN src_member m ON LOWER(m.email) = LOWER(TRIM(o.email))\nWHERE o.status = 'PAID';",
              pg="-- PostgreSQL punya DISTINCT ON\nCREATE TABLE stg_produk AS\nSELECT DISTINCT ON (kode_brg) kode_brg, nama_brg, kategori, harga_beli\nFROM src_produk\nORDER BY kode_brg, nama_brg;\n\nSELECT DISTINCT LOWER(TRIM(o.email)) AS email,\n       COALESCE(m.id_member, 'WEB:' || LOWER(TRIM(o.email))) AS id_pelanggan\nFROM src_online o\nLEFT JOIN src_member m ON LOWER(m.email) = LOWER(TRIM(o.email))\nWHERE o.status = 'PAID';",
              pdi="Transformasi: dedup_produk.ktr\n\n[CSV file input]    src_produk.csv\n      ↓\n[Sort rows]         kode_brg ascending     ← wajib sebelum Unique rows\n      ↓\n[Unique rows]       compare: kode_brg  (redirect duplicate rows → dq_duplikat)\n      ↓\n[Table output]      staging.stg_produk\n\nPencocokan pelanggan:\n[String operations] email lower + trim → [Stream lookup] src_member by email\n→ [Formula] id_pelanggan = IF(ISBLANK([id_member]); \"WEB:\" & [email]; [id_member])"),
    dialect=[["Satu baris per kelompok", "<code>ROW_NUMBER() … = 1</code>", "<code>DISTINCT ON (kunci)</code> atau ROW_NUMBER"], ["Bandingkan teks tanpa huruf besar-kecil", "collation bawaan sudah tidak peka", "peka; pakai <code>LOWER()</code> atau <code>ILIKE</code>"]],
    pits=[dict(t="Mencocokkan tanpa menyeragamkan", d="RINA@MAIL.ID dianggap orang baru; jumlah pelanggan membengkak.", f="LOWER(TRIM()) di kedua sisi.", silent=True),
          dict(t="Unique rows tanpa Sort rows", d="Step Unique rows di PDI hanya membandingkan baris yang bersebelahan.", f="Sort rows dulu, atau pakai Unique rows (HashSet).", silent=True),
          dict(t="Mencocokkan lewat nama", d="Dua 'Andi' berbeda digabung menjadi satu.", f="Pakai atribut yang unik: email, no_hp, NIK."),
          dict(t="Duplikat dibuang tanpa aturan urutan", d="ROW_NUMBER tanpa ORDER BY yang jelas memilih baris acak.", f="ORDER BY tanggal_update DESC (terbaru) atau kelengkapan.")],
    good="Setelah deduplikasi, uji keunikan lagi: GROUP BY kunci HAVING COUNT(*) > 1 harus kosong.",
    quiz=[dict(q="Berapa pelanggan online berbeda (PAID) setelah email diseragamkan?", o=["1", "2", "3", "4"], a=1, ex="rina@mail.id dan tono@mail.id.", chk=(C4_RES, 2)),
          dict(q="Berapa baris src_produk setelah ROW_NUMBER() … rn = 1?", o=["5", "6", "7", "8"], a=1, ex="7 baris, B003 ganda → 6.", chk=("SELECT * FROM (SELECT p.*, ROW_NUMBER() OVER (PARTITION BY kode_brg ORDER BY nama_brg) AS rn FROM src_produk p) x WHERE rn = 1", 6)),
          dict(q="Pembeli online 'tono@mail.id' tidak ada di CRM. Yang tepat?", o=["Dibuang dari fakta", "Dimasukkan sebagai pelanggan baru dengan kunci sendiri", "Digabung ke member pertama", "Diberi id_member M06 di CRM oleh ETL"], a=1, ex="ETL tidak mengubah sumber; pelanggan baru dibuat di dim_pelanggan (WEB:tono@mail.id).")],
    ex=["CRM punya kolom no_hp dengan format '0812-1111', toko online menyimpan '+62 812 1111'. Tulis ekspresi MySQL yang menyeragamkan keduanya menjadi '08121111'.",
        "-- CRM\nREPLACE(no_hp, '-', '')\n-- online\nCONCAT('0', REPLACE(SUBSTRING(no_hp, 4), ' ', ''))"],
    cmp=[dict(id="C4", t="Deduplikasi", c="ROW_NUMBER() … = 1", p="Satu baris per entitas."),
         dict(id="C1", t="Profiling", c="HAVING COUNT(*) > 1", p="Menemukan duplikat."),
         dict(id="D3", t="SCD tipe 2", c="berlaku_mulai/sampai", p="Satu pelanggan, beberapa versi: bukan duplikat."),
         dict(id="C3", t="Pemetaan kode", c="map_sku", p="Pencocokan lewat tabel.")],
    prev=["C3"], next=["C5", "D1"],
))

# ------------------------------------------------------------------ C5
C5_SRC = "SELECT o.order_id, o.sku, o.status,\n  CASE WHEN o.status <> 'PAID'     THEN 'tidak dimuat: bukan penjualan'\n       WHEN m.kode_brg IS NULL     THEN 'dimuat sk 0 + catat'\n       ELSE 'lolos' END AS hasil\nFROM src_online o LEFT JOIN map_sku m ON m.sku = o.sku;"
C5_RES = "SELECT o.order_id, o.sku, o.status, CASE WHEN o.status <> 'PAID' THEN 'tidak dimuat: bukan penjualan' WHEN m.kode_brg IS NULL THEN 'dimuat sk 0 + catat' ELSE 'lolos' END AS hasil FROM src_online o LEFT JOIN map_sku m ON m.sku = o.sku"
c5 = [S(5, "Aturan kualitas ditulis sebagai <b>CASE berurutan</b>: aturan pertama yang cocok menentukan nasib baris.", T("src_online + map_sku", "SELECT o.order_id, o.sku, o.qty, o.status, m.kode_brg FROM src_online o LEFT JOIN map_sku m ON m.sku = o.sku")),
      S(2, "Aturan 1: pesanan yang bukan PAID <b>tidak dimuat</b>; itu bukan penjualan. ON-1003.", T("aturan 1", C5_RES, mk={"drop": lambda r: r["status"] != "PAID"})),
      S(3, "Aturan 2: SKU tidak dikenal tetap <b>dimuat</b> (uangnya nyata) dengan produk 'Tidak dikenal' (sk 0), dan <b>dicatat</b> untuk tindak lanjut. ON-1004.", T("aturan 2", C5_RES, mk={"drop": lambda r: r["status"] != "PAID", "cur": lambda r: r["sku"] == "SKU-99"})),
      S([1, 4], "Sisanya lolos. Hitung per hasil: 3 + 1 + 1 = 5, <b>sama dengan baris sumber</b>. Setiap baris punya nasib yang tercatat.",
        T("hasil", C5_RES, mk={"drop": lambda r: r["status"] != "PAID", "cur": lambda r: r["sku"] == "SKU-99" and r["status"] == "PAID", "keep": lambda r: r["status"] == "PAID" and r["sku"] != "SKU-99"}),
        T("rekonsiliasi", "SELECT hasil, COUNT(*) AS baris FROM (" + C5_RES + ") x GROUP BY hasil", foot="total 5 = baris sumber", tag="cocok", tc="g"))]
C5B_SRC = "SELECT o.order_id, o.qty * o.price AS nilai\nFROM src_online o JOIN map_sku m ON m.sku = o.sku\nWHERE o.status = 'PAID';"
c5b = [S([1, 2, 3], "Semua aturan diselipkan ke WHERE dan JOIN. Baris yang gagal <b>lenyap</b>.", T("hasil", "SELECT o.order_id, o.qty * o.price AS nilai FROM src_online o JOIN map_sku m ON m.sku = o.sku WHERE o.status = 'PAID'", tag="3 baris", tc="r")),
       S(1, "5 baris masuk, 3 keluar. Dua baris hilang dan tidak ada catatan mengapa; yang satu (ON-1004) seharusnya tetap dihitung sebagai penjualan.",
         T("rekonsiliasi", "SELECT (SELECT COUNT(*) FROM src_online) AS masuk, (SELECT COUNT(*) FROM src_online o JOIN map_sku m ON m.sku = o.sku WHERE o.status = 'PAID') AS keluar, 'tidak tercatat' AS selisih", mk=["bad"]), bad=True)]
C5C_SRC = "Table input      src_online\nStream lookup    map_sku → kode_brg\nData validator   status = PAID, qty > 0\n  lolos → Table output stg_online\n  gagal → Table output dq_reject (+ alasan, waktu)"
VF = [N("a", "Table input", 0, 0, "in", "src_online"), N("b", "Stream lookup", 1, 0, "lk", "map_sku"), N("c", "Data validator", 2, 0, "dq", "status, qty"),
      N("d", "Table output", 3, 0, "out", "stg_online"), N("e", "Table output", 3, 1, "err", "dq_reject")]
VE = [("a", "b"), ("b", "c"), ("c", "d", "lolos"), ("c", "e", "error", "err")]
def vf(on, ok=()):
    return Flow("validasi_online.ktr", VF, VE, hi=list(on), ok=list(ok), dim=[x for x in "abcde" if x not in on and x not in ok])
c5c = [S([1, 2], "Baca pesanan dan petakan SKU (C3).", vf(["a", "b"])),
       S(3, "<b>Data validator</b>: setiap aturan diisi sebagai validasi (status harus salah satu dari daftar 'PAID'; qty minimal 1). Centang <i>Report all errors</i> agar satu baris bisa membawa beberapa alasan.", vf(["c"], ["a", "b"])),
       S([4, 5], "Klik kanan step → <b>Define error handling</b>: baris gagal dialirkan ke <code>dq_reject</code> lengkap dengan kode dan deskripsi galat. Aliran utama tetap jalan.", vf(["d", "e"], ["a", "b", "c"]),
         T("dq_reject", cols=["order_id", "alasan", "dicatat"], rows=[["ON-1003", "status bukan PAID", "2026-09-08 01:00"]], mk=["bad"]))]
PLANS.append(dict(
    id="C5", slug="aturan-kualitas-reject", group="C", week=7, level="Lanjut",
    title="Aturan kualitas data dan tabel reject",
    sum="Setiap baris sumber harus berakhir di salah satu tempat yang <b>tercatat</b>: dimuat, dimuat dengan catatan, atau ditolak ke tabel reject beserta alasannya. Jumlah ketiganya harus sama dengan jumlah baris sumber.",
    clues=["data tidak valid", "reject", "ditolak", "validasi", "rekonsiliasi"],
    trace=[dict(label="Nasib setiap baris", q="Terapkan aturan kualitas pada pesanan online.", src=C5_SRC, db="staging", steps=c5),
           dict(label="Versi bug: disaring diam-diam", q="Aturan diselipkan ke WHERE dan JOIN.", src=C5B_SRC, db="staging", steps=c5b, bug=True),
           dict(label="Di Pentaho PDI", q="Data validator dengan error handling.", src=C5C_SRC, lang="pdi", file="validasi_online.ktr", steps=c5c)],
    steps=[["Tulis aturan sebagai daftar berurutan.", "Bukan penjualan → tidak dimuat; kode asing → dimuat sk 0 + catat; selebihnya lolos."],
           ["Beri setiap baris label hasil.", "CASE di SQL, Data validator + error handling di PDI."],
           ["Tulis baris yang ditolak ke tabel reject beserta alasan dan waktu.", "Bisa ditindaklanjuti pemilik sumber."],
           ["Rekonsiliasi: dimuat + catatan + ditolak = sumber.", "Jalankan setiap kali ETL berjalan."]],
    roles=[["aturan", "penyaring", "Ditulis eksplisit, bukan terselip di WHERE."],
           ["dq_reject", "arsip penolakan", "order_id, alasan, waktu."],
           ["rekonsiliasi", "uji akhir", "Tidak ada baris yang hilang tanpa jejak."]],
    code=dict(mysql="CREATE TABLE dq_reject (\n  sumber   VARCHAR(20),\n  kunci    VARCHAR(20),\n  alasan   VARCHAR(100),\n  dicatat  DATETIME DEFAULT CURRENT_TIMESTAMP\n);\n\nINSERT INTO dq_reject (sumber, kunci, alasan)\nSELECT 'online', order_id,\n       CASE WHEN status <> 'PAID' THEN 'status bukan PAID'\n            WHEN qty <= 0 THEN 'qty tidak valid' END\nFROM stg_online\nWHERE status <> 'PAID' OR qty <= 0;\n\n-- rekonsiliasi\nSELECT (SELECT COUNT(*) FROM stg_online) AS sumber,\n       (SELECT COUNT(*) FROM stg_online WHERE status = 'PAID' AND qty > 0) AS dimuat,\n       (SELECT COUNT(*) FROM dq_reject WHERE sumber = 'online') AS ditolak;",
              pg="CREATE TABLE dq_reject (\n  sumber   VARCHAR(20),\n  kunci    VARCHAR(20),\n  alasan   VARCHAR(100),\n  dicatat  TIMESTAMP DEFAULT now()\n);\n\nINSERT INTO dq_reject (sumber, kunci, alasan)\nSELECT 'online', order_id,\n       CASE WHEN status <> 'PAID' THEN 'status bukan PAID'\n            WHEN qty <= 0 THEN 'qty tidak valid' END\nFROM stg_online\nWHERE status <> 'PAID' OR qty <= 0;",
              pdi="Transformasi: validasi_online.ktr\n\n[Table input] src_online → [Stream lookup] map_sku\n      ↓\n[Data validator]\n   validasi 1: status · allowed values: PAID\n   validasi 2: qty · min value: 1 · data type Integer\n   [x] Report all errors, not only the first\n      ├─ lolos → [Table output] stg_online\n      └─ error (Define error handling: nrErrors, errDesc, errFields)\n               → [Add constants] sumber = online\n               → [Get system info] dicatat = system date\n               → [Table output] dq_reject"),
    dialect=[["Waktu sekarang sebagai default", "<code>DEFAULT CURRENT_TIMESTAMP</code>", "<code>DEFAULT now()</code>"]],
    pits=[dict(t="Aturan terselip di WHERE dan INNER JOIN", d="Baris gagal hilang tanpa catatan.", f="Label hasil + tabel reject + rekonsiliasi.", silent=True),
          dict(t="Menolak baris yang seharusnya dimuat", d="SKU tak dikenal ditolak, padahal uangnya nyata; total penjualan menjadi terlalu kecil.", f="Muat dengan sk 0 'Tidak dikenal' dan catat untuk diperbaiki.", silent=True),
          dict(t="Tabel reject tanpa alasan dan waktu", d="Tidak bisa ditindaklanjuti.", f="Simpan sumber, kunci, alasan, waktu."),
          dict(t="Tidak ada yang membaca tabel reject", d="Tabel reject membengkak berbulan-bulan.", f="Kirim ringkasannya ke pemilik sumber setelah setiap ETL.")],
    good="Tiga angka setelah setiap ETL: masuk, dimuat, ditolak. Kalau tidak cocok, jangan publikasikan laporan.",
    quiz=[dict(q="Berapa pesanan online yang berakhir 'lolos'?", o=["2", "3", "4", "5"], a=1, ex="ON-1001, ON-1002, ON-1005.", chk=("SELECT * FROM (" + C5_RES + ") x WHERE hasil = 'lolos'", 3)),
          dict(q="Mengapa ON-1004 (SKU-99) dimuat, bukan ditolak?", o=["Karena nilainya kecil", "Karena penjualannya nyata; hanya produknya belum dikenali", "Karena statusnya CANCELLED", "Karena email-nya huruf besar"], a=1, ex="Uang 25.000 benar-benar diterima; produk ditandai sk 0 dan dicatat."),
          dict(q="Di PDI, bagaimana baris yang gagal Data validator diarahkan ke tabel lain?", o=["Lewat Filter rows", "Klik kanan step → Define error handling", "Dengan Sort rows", "Tidak bisa; transformasi berhenti"], a=1, ex="Error handling membuat hop galat (garis merah) beserta kolom nrErrors dan errDesc.")],
    ex=["Tambahkan aturan: qty online di atas 100 dianggap mencurigakan (tetap dimuat, tetapi dicatat). Tulis CASE-nya.",
        "CASE WHEN o.status <> 'PAID' THEN 'tidak dimuat: bukan penjualan'\n     WHEN m.kode_brg IS NULL THEN 'dimuat sk 0 + catat'\n     WHEN o.qty > 100 THEN 'dimuat + catat: qty mencurigakan'\n     ELSE 'lolos' END"],
    cmp=[dict(id="C5", t="Aturan kualitas", c="CASE → dq_reject", p="Nasib setiap baris."),
         dict(id="C3", t="Pemetaan kode", c="LEFT JOIN map_sku", p="Sumber baris sk 0."),
         dict(id="D4", t="Memuat fakta", c="rekonsiliasi COUNT/SUM", p="Uji yang sama di tahap load."),
         dict(id="D6", t="Job Pentaho", c="Success / Abort", p="Hentikan job bila rekonsiliasi gagal.")],
    prev=["C3", "C4"], next=["D4"],
))
