window.GROUPS={"A": {"name": {"id": "Mengapa gudang data", "en": "Why a data warehouse"}, "weeks": "W1–W2", "d": {"id": "OLTP dan OLAP, inventaris sumber data, dan bus matrix sebagai peta gudang data.", "en": "OLTP and OLAP, the source inventory, and the bus matrix as the warehouse map."}}, "B": {"name": {"id": "Pemodelan dimensional", "en": "Dimensional modelling"}, "weeks": "W3–W5", "d": {"id": "Grain, jenis fakta, dimensi tanggal, serta star dan snowflake schema.", "en": "Grain, kinds of facts, the date dimension, and star versus snowflake schemas."}}, "C": {"name": {"id": "Profiling dan pembersihan multi-source", "en": "Profiling and cleaning many sources"}, "weeks": "W6–W7", "d": {"id": "Mengenali masalah data dari banyak sumber, menyeragamkan format, memetakan kode, deduplikasi, dan tabel reject.", "en": "Finding problems in data from many sources, standardising formats, mapping codes, de-duplicating, and reject tables."}}, "D": {"name": {"id": "Memuat gudang data (ETL)", "en": "Loading the warehouse (ETL)"}, "weeks": "W8–W10", "d": {"id": "Surrogate key, SCD tipe 1 dan 2, memuat fakta, muat inkremental, dan job Pentaho.", "en": "Surrogate keys, SCD types 1 and 2, loading facts, incremental loads, and Pentaho jobs."}}, "E": {"name": {"id": "OLAP dan Business Intelligence", "en": "OLAP and Business Intelligence"}, "weeks": "W11–W13", "d": {"id": "Roll-up, slice dan dice, peringkat, tren, KPI yang benar, dan merancang dasbor.", "en": "Roll-up, slice and dice, ranking, trends, correct KPIs, and dashboard design."}}};
window.CATALOG=[
{
"id": "A1",
"slug": "oltp-vs-olap",
"group": "A",
"week": 1,
"level": "Dasar",
"title": {
"id": "OLTP untuk transaksi, OLAP untuk analisis",
"en": "OLTP for transactions, OLAP for analysis"
},
"sum": {
"id": "Database transaksi (OLTP) dirancang untuk mencatat, bukan menganalisis. Pertanyaan analitik yang melintasi beberapa sistem dijawab dari gudang data (OLAP), tempat data dari semua sumber sudah disatukan, dibersihkan, dan diberi riwayat.",
"en": "A transaction database (OLTP) is designed to record, not to analyse. Analytical questions that span several systems are answered from a data warehouse (OLAP), where data from every source has already been integrated, cleaned, and given history."
},
"clues": [
{
"id": "per kategori",
"en": "per category"
},
{
"id": "lintas sistem",
"en": "across systems"
},
{
"id": "laporan manajemen",
"en": "management report"
},
{
"id": "toko dan online",
"en": "store and online"
},
{
"id": "mengapa perlu gudang data",
"en": "why a data warehouse"
}
]
},
{
"id": "A2",
"slug": "inventaris-sumber",
"group": "A",
"week": 1,
"level": "Dasar",
"title": {
"id": "Inventaris sumber data (multi-source)",
"en": "Source inventory (multi-source)"
},
"sum": {
"id": "Sebelum merancang gudang data, daftar semua sistem sumber: format, frekuensi, pemilik, dan kuncinya. Bandingkan sumber satu sama lain, lalu tulis setiap konflik (kode, format, duplikat) sebagai daftar pekerjaan ETL.",
"en": "Before designing a warehouse, list every source system: format, frequency, owner, and keys. Compare the sources with each other, then write each conflict (codes, formats, duplicates) as an ETL work item."
},
"clues": [
{
"id": "sumber data",
"en": "data sources"
},
{
"id": "dari mana saja",
"en": "where from"
},
"multi-source",
{
"id": "format berbeda",
"en": "different formats"
},
{
"id": "kode berbeda",
"en": "different codes"
}
]
},
{
"id": "A3",
"slug": "bus-matrix",
"group": "A",
"week": 2,
"level": "Inti",
"title": {
"id": "Bus matrix dan dimensi bersama",
"en": "Bus matrix and conformed dimensions"
},
"sum": {
"id": "Bus matrix memetakan proses bisnis (baris) terhadap dimensi (kolom). Dimensi yang dipakai banyak proses dibangun sekali sebagai dimensi bersama (conformed), sehingga data dari sumber yang berbeda bisa dibandingkan dalam satu laporan.",
"en": "The bus matrix maps business processes (rows) against dimensions (columns). Dimensions used by many processes are built once as shared (conformed) dimensions, so that data from different sources can be compared in one report."
},
"clues": [
{
"id": "gabungkan toko dan online",
"en": "combine store and online"
},
{
"id": "dimensi bersama",
"en": "shared dimension"
},
"conformed",
{
"id": "rencana gudang data",
"en": "warehouse plan"
},
{
"id": "proses bisnis",
"en": "business process"
}
]
},
{
"id": "B1",
"slug": "tentukan-grain",
"group": "B",
"week": 3,
"level": "Dasar",
"title": {
"id": "Empat langkah: tetapkan grain dulu",
"en": "Four steps: set the grain first"
},
"sum": {
"id": "Desain dimensional (Kimball) punya empat langkah: proses → grain → dimensi → fakta. Grain adalah kalimat \"satu baris = …\". Pilih grain paling rinci yang tersedia; ringkasan selalu bisa dibuat dari detail, tetapi tidak sebaliknya.",
"en": "Dimensional design (Kimball) has four steps: process → grain → dimensions → facts. The grain is the sentence \"one row = …\". Choose the most detailed grain available; summaries can always be built from detail, never the other way round."
},
"clues": [
{
"id": "satu baris berarti",
"en": "one row means"
},
"grain",
{
"id": "tingkat detail",
"en": "level of detail"
},
{
"id": "rancang tabel fakta",
"en": "design a fact table"
},
{
"id": "empat langkah",
"en": "four steps"
}
]
},
{
"id": "B2",
"slug": "jenis-fakta",
"group": "B",
"week": 3,
"level": "Inti",
"title": {
"id": "Fakta aditif, semi-aditif, dan non-aditif",
"en": "Additive, semi-additive, and non-additive facts"
},
"sum": {
"id": "Sebelum memakai SUM, kenali jenis faktanya. Aditif (nilai jual, qty) boleh dijumlah menurut semua dimensi. Semi-aditif (stok, saldo) tidak boleh dijumlah antar waktu. Non-aditif (margin %, harga satuan) harus dihitung ulang dari komponennya.",
"en": "Before using SUM, know the kind of fact. Additive (sales value, qty) may be summed across every dimension. Semi-additive (stock, balance) must not be summed across time. Non-additive (margin %, unit price) must be recomputed from its components."
},
"clues": [
{
"id": "stok",
"en": "stock"
},
{
"id": "saldo",
"en": "balance"
},
{
"id": "persentase",
"en": "percentage"
},
"margin",
{
"id": "rata-rata harga",
"en": "average price"
}
]
},
{
"id": "B3",
"slug": "dimensi-tanggal",
"group": "B",
"week": 4,
"level": "Dasar",
"title": {
"id": "Dimensi tanggal: setiap hari, lengkap dengan atribut",
"en": "The date dimension: every day, with attributes"
},
"sum": {
"id": "Gudang data selalu punya dim_tanggal berisi setiap hari dalam rentang waktu, ada transaksi atau tidak, dengan atribut siap pakai (hari, akhir pekan, minggu, bulan, hari libur). LEFT JOIN dari dim_tanggal membuat hari tanpa penjualan tetap terlihat sebagai 0.",
"en": "A warehouse always has a dim_tanggal with every day in the range, whether or not anything happened, with ready-made attributes (day, weekend, week, month, holiday). A LEFT JOIN from dim_tanggal keeps days without sales visible as 0."
},
"clues": [
{
"id": "per hari",
"en": "per day"
},
{
"id": "akhir pekan",
"en": "weekend"
},
{
"id": "hari tanpa penjualan",
"en": "days without sales"
},
{
"id": "rata-rata harian",
"en": "daily average"
},
{
"id": "per bulan",
"en": "per month"
}
]
},
{
"id": "B4",
"slug": "star-vs-snowflake",
"group": "B",
"week": 5,
"level": "Inti",
"title": {
"id": "Star schema atau snowflake",
"en": "Star schema or snowflake"
},
"sum": {
"id": "Star schema: fakta di tengah, setiap dimensi terhubung langsung dan sengaja didenormalisasi. Snowflake: dimensi dipecah lagi (produk → kategori). Star lebih sederhana dan cepat dibaca; snowflake menambah JOIN dan titik tempat baris bisa hilang.",
"en": "Star schema: the fact in the centre, every dimension joined directly and deliberately denormalised. Snowflake: dimensions are split further (product → category). A star is simpler and faster to read; a snowflake adds JOINs and places where rows can disappear."
},
"clues": [
"star schema",
"snowflake",
{
"id": "denormalisasi dimensi",
"en": "denormalised dimension"
},
{
"id": "skema gudang data",
"en": "warehouse schema"
},
{
"id": "berapa join",
"en": "how many joins"
}
]
},
{
"id": "C1",
"slug": "profiling-sumber",
"group": "C",
"week": 6,
"level": "Dasar",
"title": {
"id": "Profiling sumber sebelum ETL",
"en": "Profile sources before ETL"
},
"sum": {
"id": "Sebelum menulis aturan ETL, ukur isi setiap sumber: jumlah baris, nilai kosong, jumlah nilai berbeda, distribusi nilai, dan kunci ganda. Profiling mengubah dugaan (\"datanya agak berantakan\") menjadi daftar masalah yang bisa dihitung.",
"en": "Before writing ETL rules, measure each source: row counts, empty values, number of distinct values, value distributions, and duplicate keys. Profiling turns a hunch (\"the data is a bit messy\") into a countable list of problems."
},
"clues": [
{
"id": "cek kualitas data",
"en": "check data quality"
},
{
"id": "nilai kosong",
"en": "empty values"
},
{
"id": "duplikat",
"en": "duplicates"
},
{
"id": "variasi penulisan",
"en": "spelling variants"
},
{
"id": "profil kolom",
"en": "column profile"
}
]
},
{
"id": "C2",
"slug": "standarisasi-format",
"group": "C",
"week": 6,
"level": "Inti",
"title": {
"id": "Seragamkan format: teks, kode, dan tanggal",
"en": "Standardise formats: text, codes, and dates"
},
"sum": {
"id": "Data dari banyak sumber ditulis dengan cara berbeda. Seragamkan dalam dua langkah: rapikan (TRIM, UPPER) lalu petakan ke daftar nilai resmi. Untuk tanggal, ubah teks ke DATE dengan pola yang sesuai sumbernya, lalu uji rentangnya.",
"en": "Data from many sources is written in different ways. Standardise in two steps: tidy (TRIM, UPPER), then map to an official list of values. For dates, convert text to DATE with the pattern that matches the source, then test the range."
},
"clues": [
{
"id": "format berbeda",
"en": "different formats"
},
{
"id": "huruf besar kecil",
"en": "upper and lower case"
},
{
"id": "spasi",
"en": "spaces"
},
{
"id": "format tanggal",
"en": "date format"
},
{
"id": "seragamkan",
"en": "standardise"
}
]
},
{
"id": "C3",
"slug": "tabel-pemetaan-kode",
"group": "C",
"week": 7,
"level": "Inti",
"title": {
"id": "Tabel pemetaan kode antar sumber",
"en": "Code mapping tables between sources"
},
"sum": {
"id": "Bila dua sumber menamai barang yang sama dengan kode berbeda (B001 vs SKU-01), buat tabel pemetaan dan gabungkan dengan LEFT JOIN. Kode yang belum terpetakan harus tetap terlihat (NULL) untuk ditangani, bukan hilang karena INNER JOIN.",
"en": "When two sources name the same item with different codes (B001 vs SKU-01), build a mapping table and join it with a LEFT JOIN. Unmapped codes must stay visible (NULL) to be handled, not vanish through an INNER JOIN."
},
"clues": [
{
"id": "kode berbeda",
"en": "different codes"
},
"SKU",
{
"id": "padanan kode",
"en": "code equivalents"
},
"mapping",
{
"id": "cocokkan kode",
"en": "match codes"
}
]
},
{
"id": "C4",
"slug": "deduplikasi-pencocokan",
"group": "C",
"week": 7,
"level": "Inti",
"title": {
"id": "Deduplikasi dan pencocokan pelanggan",
"en": "De-duplication and customer matching"
},
"sum": {
"id": "Orang atau barang yang sama bisa muncul berkali-kali, di satu sumber atau lintas sumber. Cocokkan lewat atribut bersama yang sudah diseragamkan (email huruf kecil), dan buang duplikat dengan ROW_NUMBER() … = 1.",
"en": "The same person or item can appear many times, within one source or across sources. Match through a shared attribute that has been standardised (lower-case email), and remove duplicates with ROW_NUMBER() … = 1."
},
"clues": [
{
"id": "duplikat",
"en": "duplicates"
},
{
"id": "pelanggan yang sama",
"en": "same customer"
},
{
"id": "dobel",
"en": "doubled"
},
{
"id": "cocokkan email",
"en": "match email"
},
{
"id": "unik",
"en": "unique"
}
]
},
{
"id": "C5",
"slug": "aturan-kualitas-reject",
"group": "C",
"week": 7,
"level": "Lanjut",
"title": {
"id": "Aturan kualitas data dan tabel reject",
"en": "Data quality rules and reject tables"
},
"sum": {
"id": "Setiap baris sumber harus berakhir di salah satu tempat yang tercatat: dimuat, dimuat dengan catatan, atau ditolak ke tabel reject beserta alasannya. Jumlah ketiganya harus sama dengan jumlah baris sumber.",
"en": "Every source row must end up in a recorded place: loaded, loaded with a note, or rejected to a reject table with its reason. The three counts must add up to the number of source rows."
},
"clues": [
{
"id": "data tidak valid",
"en": "invalid data"
},
"reject",
{
"id": "ditolak",
"en": "rejected"
},
{
"id": "validasi",
"en": "validation"
},
{
"id": "rekonsiliasi",
"en": "reconciliation"
}
]
},
{
"id": "D1",
"slug": "surrogate-key",
"group": "D",
"week": 8,
"level": "Dasar",
"title": {
"id": "Surrogate key dan baris 'tidak dikenal'",
"en": "Surrogate keys and the 'unknown' row"
},
"sum": {
"id": "Dimensi memakai surrogate key (angka urut buatan gudang data), bukan kode sumber. Alasannya: kode berbeda antar sumber, kode sumber bisa dipakai ulang, dan SCD tipe 2 butuh beberapa baris untuk satu kode. Sediakan baris 0 = Tidak dikenal.",
"en": "Dimensions use a surrogate key (a sequence number made by the warehouse), not the source code. Why: codes differ between sources, sources can reuse codes, and SCD type 2 needs several rows for one code. Provide a row 0 = unknown."
},
"clues": [
{
"id": "kunci dimensi",
"en": "dimension key"
},
"sk_",
{
"id": "id buatan",
"en": "generated id"
},
{
"id": "kode berbeda antar sumber",
"en": "codes that differ between sources"
},
{
"id": "tidak dikenal",
"en": "unknown"
}
]
},
{
"id": "D2",
"slug": "scd-tipe-1",
"group": "D",
"week": 9,
"level": "Inti",
"title": {
"id": "SCD tipe 1: timpa nilai lama",
"en": "SCD type 1: overwrite the old value"
},
"sum": {
"id": "Atribut dimensi berubah di sumber (Slowly Changing Dimension). Pada SCD tipe 1, nilai lama ditimpa: cocok untuk koreksi dan atribut yang riwayatnya tidak dianalisis (no_hp, ejaan nama). Jangan dipakai untuk atribut yang menjadi dasar laporan historis.",
"en": "Dimension attributes change at the source (Slowly Changing Dimension). With SCD type 1, the old value is overwritten: right for corrections and attributes whose history is not analysed (phone number, name spelling). Do not use it for attributes behind historical reports."
},
"clues": [
{
"id": "perubahan data master",
"en": "master data change"
},
{
"id": "timpa",
"en": "overwrite"
},
{
"id": "koreksi",
"en": "correction"
},
{
"id": "update dimensi",
"en": "dimension update"
},
{
"id": "nomor HP berubah",
"en": "phone number changed"
}
]
},
{
"id": "D3",
"slug": "scd-tipe-2",
"group": "D",
"week": 9,
"level": "Lanjut",
"title": {
"id": "SCD tipe 2: simpan riwayat dengan versi",
"en": "SCD type 2: keep history with versions"
},
"sum": {
"id": "Pada SCD tipe 2, perubahan atribut membuat baris versi baru dengan surrogate key baru; versi lama ditutup dengan tanggal berakhir. Fakta menunjuk versi yang berlaku pada tanggal transaksi, sehingga laporan masa lalu tidak ikut berubah.",
"en": "With SCD type 2, an attribute change creates a new version row with a new surrogate key; the old version is closed with an end date. Facts point at the version valid on the transaction date, so past reports do not change."
},
"clues": [
{
"id": "riwayat",
"en": "history"
},
{
"id": "pindah kota",
"en": "moved city"
},
{
"id": "versi",
"en": "version"
},
{
"id": "berlaku mulai",
"en": "valid from"
},
{
"id": "histori pelanggan",
"en": "customer history"
}
]
},
{
"id": "D4",
"slug": "memuat-fakta",
"group": "D",
"week": 10,
"level": "Inti",
"title": {
"id": "Memuat fakta: lookup surrogate key",
"en": "Loading facts: looking up surrogate keys"
},
"sum": {
"id": "Memuat fakta = mengganti setiap kode sumber dengan surrogate key dimensi lewat lookup. Pakai LEFT JOIN + COALESCE(sk, 0) agar tidak ada baris yang hilang, lookup SCD2 dengan tanggal transaksi, lalu rekonsiliasi jumlah baris dan nilai.",
"en": "Loading facts = replacing every source code with the dimension's surrogate key through lookups. Use LEFT JOIN + COALESCE(sk, 0) so no row is lost, look up SCD2 with the transaction date, then reconcile row counts and values."
},
"clues": [
{
"id": "isi tabel fakta",
"en": "fill the fact table"
},
"lookup",
{
"id": "load fakta",
"en": "load facts"
},
{
"id": "baris hilang",
"en": "missing rows"
},
{
"id": "rekonsiliasi",
"en": "reconciliation"
}
]
},
{
"id": "D5",
"slug": "muat-inkremental",
"group": "D",
"week": 10,
"level": "Lanjut",
"title": {
"id": "Muat inkremental dengan watermark",
"en": "Incremental loads with a watermark"
},
"sum": {
"id": "Gudang data tidak memuat ulang seluruh sumber setiap malam. Simpan watermark (waktu atau ID terakhir yang dimuat), ambil hanya baris sesudahnya (&gt;, bukan &gt;=), lalu majukan watermark setelah muatan berhasil.",
"en": "A warehouse does not reload every source every night. Keep a watermark (the last time or ID loaded), take only rows after it (&gt;, not &gt;=), then advance the watermark once the load succeeds."
},
"clues": [
{
"id": "hanya data baru",
"en": "only new data"
},
{
"id": "inkremental",
"en": "incremental"
},
"delta",
"watermark",
{
"id": "muat harian",
"en": "daily load"
}
]
},
{
"id": "D6",
"slug": "job-pentaho",
"group": "D",
"week": 10,
"level": "Inti",
"title": {
"id": "Job Pentaho: urutan, jadwal, dan kegagalan",
"en": "Pentaho jobs: order, schedule, and failure"
},
"sum": {
"id": "Transformasi (.ktr) memproses data; job (.kjb) mengatur urutan dan kegagalan. Urutan baku: staging → dimensi → fakta → rekonsiliasi. Job dijadwalkan dengan Kitchen (cron/Task Scheduler) dan berhenti dengan pemberitahuan bila ada yang tidak cocok.",
"en": "Transformations (.ktr) process data; a job (.kjb) controls order and failure. The standard order: staging → dimensions → facts → reconciliation. The job is scheduled with Kitchen (cron/Task Scheduler) and stops with a notification when something does not match."
},
"clues": [
{
"id": "urutan ETL",
"en": "ETL order"
},
{
"id": "jadwal",
"en": "schedule"
},
"kitchen",
"job",
{
"id": "otomatis tiap malam",
"en": "automatic every night"
}
]
},
{
"id": "E1",
"slug": "roll-up-drill-down",
"group": "E",
"week": 11,
"level": "Inti",
"title": {
"id": "Roll-up dan drill-down",
"en": "Roll-up and drill-down"
},
"sum": {
"id": "Roll-up menaikkan tingkat ringkasan (produk → kategori → total); drill-down menurunkannya. Hierarkinya tersimpan di dimensi. GROUP BY … WITH ROLLUP (MySQL) atau ROLLUP (…) (PostgreSQL) menghasilkan subtotal dan total dalam satu kueri.",
"en": "Roll-up raises the level of summary (product → category → total); drill-down lowers it. The hierarchy lives in the dimension. GROUP BY … WITH ROLLUP (MySQL) or ROLLUP (…) (PostgreSQL) produces subtotals and a total in one query."
},
"clues": [
"subtotal",
{
"id": "total keseluruhan",
"en": "grand total"
},
{
"id": "rincian",
"en": "breakdown"
},
{
"id": "turun ke detail",
"en": "down to detail"
},
{
"id": "hierarki",
"en": "hierarchy"
}
]
},
{
"id": "E2",
"slug": "slice-dice-pivot",
"group": "E",
"week": 11,
"level": "Dasar",
"title": {
"id": "Slice, dice, dan pivot",
"en": "Slice, dice, and pivot"
},
"sum": {
"id": "Slice mengunci satu dimensi, dice mengunci beberapa dimensi, pivot memutar nilai sebuah dimensi menjadi kolom. Di SQL: slice/dice = WHERE pada atribut dimensi; pivot = SUM(CASE WHEN … THEN nilai ELSE 0 END) per kolom.",
"en": "Slice fixes one dimension, dice fixes several, pivot turns a dimension's values into columns. In SQL: slice/dice = WHERE on dimension attributes; pivot = SUM(CASE WHEN … THEN value ELSE 0 END) per column."
},
"clues": [
{
"id": "dibandingkan berdampingan",
"en": "compared side by side"
},
{
"id": "per kolom",
"en": "per column"
},
{
"id": "hanya akhir pekan",
"en": "weekends only"
},
{
"id": "matriks",
"en": "matrix"
},
"pivot"
]
},
{
"id": "E3",
"slug": "peringkat-top-n",
"group": "E",
"week": 12,
"level": "Inti",
"title": {
"id": "Peringkat dan top-N per kelompok",
"en": "Ranking and top-N per group"
},
"sum": {
"id": "Untuk 'N teratas di setiap kelompok', beri nomor dengan ROW_NUMBER() atau RANK() OVER (PARTITION BY kelompok ORDER BY nilai DESC), lalu saring di kueri luar. LIMIT memotong seluruh hasil, bukan per kelompok.",
"en": "For 'the top N in each group', number rows with ROW_NUMBER() or RANK() OVER (PARTITION BY group ORDER BY value DESC), then filter in an outer query. LIMIT cuts the whole result, not per group."
},
"clues": [
{
"id": "terlaris",
"en": "best-selling"
},
"top 3",
{
"id": "peringkat",
"en": "ranking"
},
{
"id": "per kanal",
"en": "per channel"
},
{
"id": "tertinggi di setiap",
"en": "highest in each"
}
]
},
{
"id": "E4",
"slug": "running-total-yoy",
"group": "E",
"week": 12,
"level": "Lanjut",
"title": {
"id": "Running total dan pertumbuhan tahun ke tahun",
"en": "Running totals and year-over-year growth"
},
"sum": {
"id": "Tren dibaca dengan dua alat. Running total: SUM(…) OVER (ORDER BY tanggal) di atas deret tanggal lengkap. Year-over-year: bandingkan dengan bulan yang sama tahun lalu (self-join atau LAG dengan PARTITION BY bulan), bukan dengan baris sebelumnya.",
"en": "Trends are read with two tools. A running total: SUM(…) OVER (ORDER BY date) over a complete date series. Year-over-year: compare with the same month last year (self-join, or LAG with PARTITION BY month), not with the previous row."
},
"clues": [
{
"id": "kumulatif",
"en": "cumulative"
},
{
"id": "sampai hari ini",
"en": "to date"
},
{
"id": "dibanding tahun lalu",
"en": "compared with last year"
},
{
"id": "pertumbuhan",
"en": "growth"
},
{
"id": "tren",
"en": "trend"
}
]
},
{
"id": "E5",
"slug": "measure-kpi",
"group": "E",
"week": 13,
"level": "Lanjut",
"title": {
"id": "Measure KPI yang benar",
"en": "Correct KPI measures"
},
"sum": {
"id": "KPI seperti margin %, pelanggan unik, dan nilai per transaksi tidak bisa dijumlah dari subtotal. Definisikan sekali sebagai measure yang dihitung ulang di setiap tingkat: rasio dari jumlah, COUNT DISTINCT dari kunci alami (bukan surrogate key SCD2), dan pembagi sesuai grain.",
"en": "KPIs such as margin %, unique customers, and value per transaction cannot be summed from subtotals. Define them once as a measure recomputed at every level: ratios from sums, COUNT DISTINCT on the natural key (not an SCD2 surrogate key), and a divisor that matches the grain."
},
"clues": [
"KPI",
{
"id": "pelanggan unik",
"en": "unique customers"
},
{
"id": "rata-rata per transaksi",
"en": "average per transaction"
},
"measure",
{
"id": "persentase",
"en": "percentage"
}
]
},
{
"id": "E6",
"slug": "merancang-dasbor",
"group": "E",
"week": 13,
"level": "Inti",
"title": {
"id": "Merancang dasbor: dari pertanyaan ke visual",
"en": "Designing a dashboard: from question to visual"
},
"sum": {
"id": "Dasbor yang baik dimulai dari pertanyaan pengguna, lalu memilih measure dan visual yang paling cepat dibaca: kartu untuk KPI, garis untuk tren, batang terurut untuk perbandingan, tabel untuk rincian, slicer untuk mengiris.",
"en": "A good dashboard starts from the users' questions, then picks the measure and the visual that is quickest to read: cards for KPIs, lines for trends, sorted bars for comparisons, tables for detail, slicers for filtering."
},
"clues": [
{
"id": "dasbor",
"en": "dashboard"
},
{
"id": "visualisasi",
"en": "visualisation"
},
"Power BI",
{
"id": "grafik apa",
"en": "which chart"
},
{
"id": "laporan manajemen",
"en": "management report"
}
]
}
];
