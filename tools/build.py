#!/usr/bin/env python3
"""Build DWBI Plans.

Membaca kartu dari tools/src/*.py, menjalankan kueri trace di SQLite
(data latihan multi-source minimarket "Toko Segar"), memeriksa jawaban kuis, lalu menulis:
  data/catalog.js, data/plans/<slug>.js, plans/<slug>.html

Jalankan dari folder repo:  python3 tools/build.py
Hanya butuh Python 3 (sqlite3 bawaan). Tidak ada dependensi lain.
"""
import glob, html, importlib.util, json, os, re, sqlite3, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------------------------------------------------------------- data latihan
# Empat sumber dengan format berbeda (sengaja tidak rapi), lalu gudang data hasil ETL.
SCHEMA = """
-- SUMBER 1: POS (MySQL, dua cabang)
CREATE TABLE src_pos_transaksi (no_struk TEXT PRIMARY KEY, waktu TEXT, kode_cabang TEXT, id_member TEXT);
CREATE TABLE src_pos_detail (no_struk TEXT, kode_brg TEXT, qty INT, harga INT);
INSERT INTO src_pos_transaksi VALUES
 ('S001','2026-09-01 08:15','BDG','M01'),('S002','2026-09-01 09:40','CMH',NULL),('S003','2026-09-02 10:05','BDG','M04'),
 ('S004','2026-09-03 17:20','CMH','M03'),('S005','2026-09-05 19:00','BDG','M02'),('S006','2026-09-06 11:30','CMH','M04'),
 ('S007','2026-09-06 12:10','BDG',NULL);
INSERT INTO src_pos_detail VALUES
 ('S001','B001',2,4000),('S001','B003',1,15000),('S002','B006',5,3500),('S003','B002',3,5000),('S003','B005',10,2000),
 ('S004','B004',2,18000),('S005','B004',1,18000),('S005','B001',6,4000),('S006','B003',2,15000),('S007','B005',4,2000);
-- SUMBER 2: toko online (JSON dari API, sudah diratakan)
CREATE TABLE src_online (order_id TEXT, order_date TEXT, email TEXT, sku TEXT, qty INT, price INT, status TEXT);
INSERT INTO src_online VALUES
 ('ON-1001','02/09/2026','rina@mail.id','SKU-04',1,17500,'PAID'),('ON-1002','04/09/2026','tono@mail.id','SKU-01',12,3800,'PAID'),
 ('ON-1003','04/09/2026','sari@mail.id','SKU-02',2,5000,'CANCELLED'),('ON-1004','06/09/2026','RINA@MAIL.ID','SKU-99',1,25000,'PAID'),
 ('ON-1005','07/09/2026','tono@mail.id','SKU-06',10,3400,'PAID');
-- SUMBER 3: CRM member (CSV ekspor 1 Sept) dan ekstrak baru (5 Sept)
CREATE TABLE src_member (id_member TEXT, nama TEXT, kota TEXT, email TEXT, no_hp TEXT);
INSERT INTO src_member VALUES
 ('M01','Rina','Bandung','rina@mail.id','0812-1111'),('M02','Dodi','bdg','dodi@mail.id','0812-2222'),
 ('M03','Sari','Cimahi','sari@mail.id','0812-3333'),('M04','Andi','BANDUNG ','andi@mail.id','0812-4444'),
 ('M05','Maya','cimahi','maya@mail.id',NULL);
CREATE TABLE src_member_0905 (id_member TEXT, nama TEXT, kota TEXT, email TEXT, no_hp TEXT);
INSERT INTO src_member_0905 VALUES
 ('M01','Rina','Bandung','rina@mail.id','0812-1111'),('M02','Dodi','Bandung','dodi@mail.id','0812-2222'),
 ('M03','Sari','Cimahi','sari@mail.id','0812-3333'),('M04','Andi','Cimahi','andi@mail.id','0812-4444'),
 ('M05','Maya','Cimahi','maya@mail.id','0812-5555');
-- SUMBER 4: master produk dari pemasok (CSV)
CREATE TABLE src_produk (kode_brg TEXT, nama_brg TEXT, kategori TEXT, satuan TEXT, harga_beli INT);
INSERT INTO src_produk VALUES
 ('B001','Air Mineral 600ml','Minuman','pcs',2500),('B002','Teh Botol 350ml','minuman','pcs',3200),
 ('B003','Roti Tawar','Roti','pcs',10000),('B003','Roti Tawar','Roti','pcs',10000),('B004','Susu UHT 1L','Susu ','pcs',13000),
 ('B005','Kopi Sachet','MINUMAN','pcs',1200),('B006','Mi Instan','Makanan','pcs',2600);
-- tabel pemetaan kode online -> kode barang
CREATE TABLE map_sku (sku TEXT PRIMARY KEY, kode_brg TEXT);
INSERT INTO map_sku VALUES ('SKU-01','B001'),('SKU-02','B002'),('SKU-03','B003'),('SKU-04','B004'),('SKU-05','B005'),('SKU-06','B006');

-- ================= GUDANG DATA (hasil ETL) =================
CREATE TABLE dim_tanggal (sk_tanggal INT PRIMARY KEY, tanggal TEXT, hari TEXT, akhir_pekan TEXT, minggu_ke INT, bulan INT, nama_bulan TEXT, tahun INT);
WITH RECURSIVE d(t) AS (SELECT '2026-09-01' UNION ALL SELECT date(t,'+1 day') FROM d WHERE t < '2026-09-07')
INSERT INTO dim_tanggal SELECT CAST(strftime('%Y%m%d',t) AS INT), t,
  CASE strftime('%w',t) WHEN '0' THEN 'Minggu' WHEN '1' THEN 'Senin' WHEN '2' THEN 'Selasa' WHEN '3' THEN 'Rabu' WHEN '4' THEN 'Kamis' WHEN '5' THEN 'Jumat' ELSE 'Sabtu' END,
  CASE WHEN strftime('%w',t) IN ('0','6') THEN 'Ya' ELSE 'Tidak' END, 36, 9, 'September', 2026 FROM d;
CREATE TABLE dim_produk (sk_produk INT PRIMARY KEY, kode_brg TEXT, nama_brg TEXT, kategori TEXT, harga_beli INT);
INSERT INTO dim_produk VALUES (0,'?','Tidak dikenal','Tidak dikenal',NULL);
INSERT INTO dim_produk SELECT ROW_NUMBER() OVER (ORDER BY kode_brg), kode_brg, nama_brg,
  UPPER(SUBSTR(TRIM(kategori),1,1)) || LOWER(SUBSTR(TRIM(kategori),2)), harga_beli
  FROM (SELECT DISTINCT kode_brg, nama_brg, kategori, harga_beli FROM src_produk);
CREATE TABLE dim_pelanggan (sk_pelanggan INT PRIMARY KEY, id_pelanggan TEXT, nama TEXT, kota TEXT, no_hp TEXT, email TEXT,
  berlaku_mulai TEXT, berlaku_sampai TEXT, aktif INT);
INSERT INTO dim_pelanggan VALUES
 (0,'NON','Non-member','Tidak diketahui',NULL,NULL,'1900-01-01','9999-12-31',1),
 (1,'M01','Rina','Bandung','0812-1111','rina@mail.id','2026-09-01','9999-12-31',1),
 (2,'M02','Dodi','Bandung','0812-2222','dodi@mail.id','2026-09-01','9999-12-31',1),
 (3,'M03','Sari','Cimahi','0812-3333','sari@mail.id','2026-09-01','9999-12-31',1),
 (4,'M04','Andi','Bandung','0812-4444','andi@mail.id','2026-09-01','2026-09-04',0),
 (5,'M05','Maya','Cimahi','0812-5555','maya@mail.id','2026-09-01','9999-12-31',1),
 (6,'M04','Andi','Cimahi','0812-4444','andi@mail.id','2026-09-05','9999-12-31',1),
 (7,'WEB:tono@mail.id','tono','Tidak diketahui',NULL,'tono@mail.id','2026-09-04','9999-12-31',1);
CREATE TABLE dim_kanal (sk_kanal INT PRIMARY KEY, kode_kanal TEXT, nama_kanal TEXT, tipe TEXT);
INSERT INTO dim_kanal VALUES (1,'BDG','Toko Bandung','Toko'),(2,'CMH','Toko Cimahi','Toko'),(3,'WEB','Toko Online','Online');
CREATE TABLE fakta_penjualan (no_transaksi TEXT, sk_tanggal INT, sk_produk INT, sk_pelanggan INT, sk_kanal INT,
  qty INT, nilai_jual INT, nilai_hpp INT);
INSERT INTO fakta_penjualan
SELECT t.no_struk, CAST(strftime('%Y%m%d',substr(t.waktu,1,10)) AS INT), p.sk_produk, COALESCE(c.sk_pelanggan,0), k.sk_kanal,
       d.qty, d.qty*d.harga, d.qty*p.harga_beli
FROM src_pos_detail d JOIN src_pos_transaksi t ON t.no_struk=d.no_struk
JOIN dim_produk p ON p.kode_brg=d.kode_brg JOIN dim_kanal k ON k.kode_kanal=t.kode_cabang
LEFT JOIN dim_pelanggan c ON c.id_pelanggan=t.id_member AND substr(t.waktu,1,10) BETWEEN c.berlaku_mulai AND c.berlaku_sampai;
INSERT INTO fakta_penjualan
SELECT o.order_id, CAST(substr(o.order_date,7,4)||substr(o.order_date,4,2)||substr(o.order_date,1,2) AS INT),
       COALESCE(p.sk_produk,0), COALESCE(c.sk_pelanggan,0), 3, o.qty, o.qty*o.price, o.qty*p.harga_beli
FROM src_online o LEFT JOIN map_sku m ON m.sku=o.sku LEFT JOIN dim_produk p ON p.kode_brg=m.kode_brg AND p.sk_produk>0
LEFT JOIN dim_pelanggan c ON (c.email=LOWER(o.email) OR c.id_pelanggan='WEB:'||LOWER(o.email))
  AND substr(o.order_date,7,4)||'-'||substr(o.order_date,4,2)||'-'||substr(o.order_date,1,2) BETWEEN c.berlaku_mulai AND c.berlaku_sampai
WHERE o.status='PAID';
-- versi snowflake: kategori dipisah ke tabel sendiri
CREATE TABLE dim_kategori (sk_kategori INT PRIMARY KEY, kategori TEXT);
INSERT INTO dim_kategori SELECT ROW_NUMBER() OVER (ORDER BY kategori), kategori FROM (SELECT DISTINCT kategori FROM dim_produk WHERE sk_produk > 0);
CREATE TABLE dim_produk_sf (sk_produk INT PRIMARY KEY, kode_brg TEXT, nama_brg TEXT, sk_kategori INT);
INSERT INTO dim_produk_sf SELECT p.sk_produk, p.kode_brg, p.nama_brg, k.sk_kategori FROM dim_produk p JOIN dim_kategori k ON k.kategori = p.kategori;
-- snapshot stok akhir hari (semi-aditif)
CREATE TABLE fakta_stok_harian (sk_tanggal INT, sk_produk INT, stok_akhir INT);
INSERT INTO fakta_stok_harian VALUES (20260901,1,118),(20260902,1,118),(20260903,1,112),(20260901,4,30),(20260902,4,30),(20260903,4,28);
-- ringkasan bulanan (ribu rupiah) untuk perbandingan tahun lalu
CREATE TABLE penjualan_bulanan (tahun INT, bulan INT, tipe TEXT, nilai INT);
INSERT INTO penjualan_bulanan VALUES (2025,7,'Toko',4200),(2025,8,'Toko',4500),(2025,9,'Toko',4100),(2026,7,'Toko',4600),(2026,8,'Toko',4700),(2026,9,'Toko',4400),
 (2025,7,'Online',600),(2025,8,'Online',750),(2025,9,'Online',800),(2026,7,'Online',1200),(2026,8,'Online',1500),(2026,9,'Online',1650);
-- catatan ETL untuk muat inkremental
CREATE TABLE etl_log (tabel TEXT, terakhir_dimuat TEXT);
INSERT INTO etl_log VALUES ('src_pos_transaksi','2026-09-03 23:59');
"""
DB = sqlite3.connect(":memory:")
DB.executescript(SCHEMA)


def q(sql):
    cur = DB.execute(sql)
    cols = [d[0] for d in cur.description]
    return cols, [list(r) for r in cur.fetchall()]


# ---------------------------------------------------------------- helpers untuk kartu
def T(t, sql=None, cols=None, rows=None, mk=None, tag=None, tc=None, rn=None, group=None, foot=None, text=None, hl=None):
    """Satu panel. Dengan sql=..., isinya dihitung oleh SQLite.
    mk: list kelas per baris, atau dict {kelas: [indeks] | fungsi(row_dict)}.
    rn: dict {indeks: catatan} atau fungsi(row_dict) -> catatan/None.
    group: nama kolom -> pita warna g0..g3 per nilai."""
    p = {"t": t}
    if tag: p["tag"] = tag
    if tc: p["tc"] = tc
    if text is not None:
        p["text"] = text.strip("\n")
        if hl: p["hl"] = hl
        if mk: p["mk"] = mk
        if rn: p["rn"] = {str(k): v for k, v in rn.items()}
        return p
    if sql:
        cols, rows = q(sql)
        p["_q"] = 1
    p["cols"], p["rows"] = list(cols), [list(r) for r in rows]
    dicts = [dict(zip(cols, r)) for r in rows]
    marks = [""] * len(rows)
    if isinstance(mk, list):
        marks = (mk + [""] * len(rows))[: len(rows)]
    elif isinstance(mk, dict):
        for cls, rule in mk.items():
            for i, d in enumerate(dicts):
                if (callable(rule) and rule(d)) or (isinstance(rule, (list, tuple, set)) and i in rule):
                    marks[i] = cls
    if group:
        seen = []
        for i, d in enumerate(dicts):
            v = d[group]
            if v not in seen: seen.append(v)
            if not marks[i]: marks[i] = "g%d" % (seen.index(v) % 4)
    if any(marks): p["mk"] = marks
    if rn:
        notes = {}
        for i, d in enumerate(dicts):
            n = rn(d) if callable(rn) else rn.get(i)
            if n: notes[str(i)] = n
        if notes: p["rn"] = notes
    if foot is not None: p["foot"] = foot
    return p


def S(l, m, *panels, bad=False):
    """Satu langkah trace: baris kode yang disorot, narasi (HTML), panel."""
    s = {"l": l if isinstance(l, list) else [l], "m": m, "p": list(panels)}
    if bad: s["bad"] = True
    return s


def rows_of(sql):
    cols, rows = q(sql)
    return cols, [dict(zip(cols, r)) for r in rows]


def join_trace(left, right, lkey, rkey, jcols, kind="left", lines=(3, 4), show=None, noun="baris",
               ltitle=None, rtitle=None, lcols=None, rcols=None):
    """Langkah-langkah JOIN baris demi baris. left/right: SQL tabel sumber.
    jcols: [(side 'L'|'R', kolom, label)]. Mengembalikan (steps, joined) dengan joined = list (Ld, Rd|None)."""
    lc, L = rows_of(left)
    rc, R = rows_of(right)
    lcols = lcols or lc; rcols = rcols or rc
    labels = [j[2] for j in jcols]
    joined, steps = [], []
    def jrows():
        return [[(a if s == "L" else (b or {})).get(c) if (s == "L" or b) else None for s, c, _ in jcols] for a, b in joined]
    for i, a in enumerate(L):
        match = [j for j, b in enumerate(R) if b[rkey] == a[lkey]]
        start = len(joined)
        for j in match: joined.append((a, R[j]))
        if not match and kind == "left": joined.append((a, None))
        new = list(range(start, len(joined)))
        who = "<b>%s</b>" % html.escape(str(a[show])) if show else "Baris %s" % html.escape(str(a[lkey]))
        whoe = "<b>%s</b>" % html.escape(str(a[show])) if show else "Row %s" % html.escape(str(a[lkey]))
        k = (lkey, a[lkey])
        if match:
            m = {"id": "%s (%s = %s): ketemu <b>%d</b> pasangan di tabel kanan, jadi %d baris masuk hasil." % ((who,) + k + (len(match), len(match))),
                 "en": "%s (%s = %s): <b>%d</b> match%s found in the right table, so %d row%s enter%s the result." % ((whoe,) + k + (len(match), "" if len(match) == 1 else "es", len(match), "" if len(match) == 1 else "s", "s" if len(match) == 1 else ""))}
        elif kind == "left":
            m = {"id": "%s (%s = %s): <b>tidak ada pasangan</b>. LEFT JOIN tetap memasukkan satu baris; semua kolom tabel kanan diisi NULL." % ((who,) + k),
                 "en": "%s (%s = %s): <b>no match</b>. LEFT JOIN still adds one row; every right-table column is filled with NULL." % ((whoe,) + k)}
        else:
            m = {"id": "%s (%s = %s): <b>tidak ada pasangan</b>. INNER JOIN tidak memasukkan apa pun untuk baris ini." % ((who,) + k),
                 "en": "%s (%s = %s): <b>no match</b>. INNER JOIN adds nothing for this row." % ((whoe,) + k)}
        jr = jrows()
        steps.append(S(list(lines), m,
                       T(ltitle or "kiri", cols=lcols, rows=[[d[c] for c in lcols] for d in L], mk={"cur": [i]}, tag={"id": "kiri", "en": "left"}, tc="o"),
                       T(rtitle or "kanan", cols=rcols, rows=[[d[c] for c in rcols] for d in R], mk={"match": match}, tag={"id": "kanan", "en": "right"}),
                       T({"id": "hasil sementara", "en": "result so far"}, cols=labels, rows=jr, mk={"new": new}, foot={"id": "%d baris sejauh ini" % len(jr), "en": "%d row%s so far" % (len(jr), "" if len(jr) == 1 else "s")})))
    return steps, joined


def joined_rows(joined, jcols):
    return [[(a if s == "L" else (b or {})).get(c) if (s == "L" or b) else None for s, c, _ in jcols] for a, b in joined]


# ---- ERD notasi Chen (dirender sebagai SVG oleh plan.js)
def Ent(id, n, x, y, weak=False): return {"k": "E", "id": id, "n": n, "x": x, "y": y, **({"weak": 1} if weak else {})}
def Rel(id, n, x, y, ident=False): return {"k": "R", "id": id, "n": n, "x": x, "y": y, **({"ident": 1} if ident else {})}
def Att(id, n, x, y, of, t=""): return {"k": "A", "id": id, "n": n, "x": x, "y": y, "of": of, **({"t": t} if t else {})}
def Lnk(a, b, card=None, total=False, id=None): return {"k": "L", "id": id or ("L_" + a + "_" + b), "a": a, "b": b, **({"card": card} if card else {}), **({"total": 1} if total else {})}
def Pt(id, x, y): return {"k": "P", "id": id, "x": x, "y": y}
def Note(n, x, y, id=None): return {"k": "T", "id": id or ("N%d_%d" % (x, y)), "n": n, "x": x, "y": y}
def ERD(t, w, h, items, **kw):
    p = {"t": t, "erd": {"w": w, "h": h, "items": [i for i in items if i]}}
    for k in ("hi", "dim", "bad", "ok", "new", "tag", "tc"):
        if k in kw: p[k] = kw[k]
    return p


# ---- alur transformasi Pentaho (SVG) dan grafik batang
def N(id, n, c, r, t="tf", sub=None):
    """Satu step PDI. t: in|csv|js|db|tf|lk|dq|out|err. c, r: kolom dan baris di kanvas."""
    d = {"id": id, "n": n, "c": c, "r": r, "t": t}
    if sub: d["s"] = sub
    return d
def Flow(t, nodes, edges, **kw):
    """edges: (dari, ke[, label[, 'err']])."""
    p = {"t": t, "flow": {"nodes": nodes, "edges": [list(e) + [None] * (4 - len(e)) if len(e) < 4 else list(e) for e in edges]}}
    for e in p["flow"]["edges"]:
        if e[2] is None: e[2] = ""
        if e[3] is None: e[3] = ""
    for k in ("hi", "dim", "bad", "ok", "tag", "tc"):
        if k in kw: p[k] = kw[k]
    return p
def Bars(t, sql=None, rows=None, mk=None, fmt=None, lw=None, tag=None, tc=None, foot=None):
    """Grafik batang mendatar. sql: kolom 1 = label, kolom 2 = nilai, kolom 3 (opsional) = teks nilai."""
    if sql:
        _, rows = q(sql)
    rows = [list(r) for r in rows]
    if fmt == "rp":
        rows = [[r[0], r[1], "Rp " + format(int(r[1] or 0), ",").replace(",", ".")] for r in rows]
    p = {"t": t, "bars": {"rows": rows}}
    if lw: p["bars"]["lw"] = lw
    if isinstance(mk, dict):
        p["mk"] = [next((c for c, f in mk.items() if (f(r) if callable(f) else i in f)), "") for i, r in enumerate(rows)]
    elif mk: p["mk"] = mk
    if tag: p["tag"] = tag
    if tc: p["tc"] = tc
    if foot: p["foot"] = foot
    return p


HELPERS = dict(T=T, S=S, q=q, rows_of=rows_of, join_trace=join_trace, joined_rows=joined_rows,
               Ent=Ent, Rel=Rel, Att=Att, Lnk=Lnk, Pt=Pt, Note=Note, ERD=ERD, N=N, Flow=Flow, Bars=Bars)

# ---------------------------------------------------------------- kelompok
GROUPS = {
    "A": {"name": {"id": "Mengapa gudang data", "en": "Why a data warehouse"}, "weeks": "W1–W2", "d": {"id": "OLTP dan OLAP, inventaris sumber data, dan bus matrix sebagai peta gudang data.", "en": "OLTP and OLAP, the source inventory, and the bus matrix as the warehouse map."}},
    "B": {"name": {"id": "Pemodelan dimensional", "en": "Dimensional modelling"}, "weeks": "W3–W5", "d": {"id": "Grain, jenis fakta, dimensi tanggal, serta star dan snowflake schema.", "en": "Grain, kinds of facts, the date dimension, and star versus snowflake schemas."}},
    "C": {"name": {"id": "Profiling dan pembersihan multi-source", "en": "Profiling and cleaning many sources"}, "weeks": "W6–W7", "d": {"id": "Mengenali masalah data dari banyak sumber, menyeragamkan format, memetakan kode, deduplikasi, dan tabel reject.", "en": "Finding problems in data from many sources, standardising formats, mapping codes, de-duplicating, and reject tables."}},
    "D": {"name": {"id": "Memuat gudang data (ETL)", "en": "Loading the warehouse (ETL)"}, "weeks": "W8–W10", "d": {"id": "Surrogate key, SCD tipe 1 dan 2, memuat fakta, muat inkremental, dan job Pentaho.", "en": "Surrogate keys, SCD types 1 and 2, loading facts, incremental loads, and Pentaho jobs."}},
    "E": {"name": {"id": "OLAP dan Business Intelligence", "en": "OLAP and Business Intelligence"}, "weeks": "W11–W13", "d": {"id": "Roll-up, slice dan dice, peringkat, tren, KPI yang benar, dan merancang dasbor.", "en": "Roll-up, slice and dice, ranking, trends, correct KPIs, and dashboard design."}},
}

REQUIRED = ["id", "slug", "group", "week", "level", "title", "sum", "trace", "steps", "code", "pits", "quiz", "cmp"]


def _got(sql, exp):
    """int -> jumlah baris; list -> nilai kolom pertama; ('v', x) atau float/str -> nilai sel pertama."""
    _, rows = q(sql)
    if isinstance(exp, tuple) and exp and exp[0] == "v":
        return rows[0][0], exp[1]
    if isinstance(exp, int) and not isinstance(exp, bool):
        return len(rows), exp
    if isinstance(exp, list):
        return [r[0] for r in rows], exp
    return rows[0][0], exp


def check_quiz(p):
    for i, qz in enumerate(p.get("quiz", [])):
        assert 0 <= qz["a"] < len(qz["o"]), "%s kuis %d: indeks jawaban" % (p["id"], i + 1)
        chk = qz.pop("chk", None)
        if chk:
            sql, exp = chk
            got, exp = _got(sql, exp)
            assert got == exp, "%s kuis %d: diharapkan %r, SQLite memberi %r" % (p["id"], i + 1, exp, got)
    for sql, exp in p.pop("verify", []):
        got, exp = _got(sql, exp)
        assert got == exp, "%s verify: %s -> diharapkan %r, dapat %r" % (p["id"], sql[:60], exp, got)


def strip_tags(s):
    if isinstance(s, dict):
        return {k: strip_tags(v) for k, v in s.items()}
    return re.sub(r"<[^>]+>", "", s)


# ---------------------------------------------------------------- terjemahan
# Kata yang tidak perlu diterjemahkan: nama tabel/kolom, isi data, kata kunci SQL.
IDENT = set("""
src_pos_transaksi src_pos_detail src_online src_member src_member_0905 src_produk map_sku no_struk waktu kode_cabang id_member
kode_brg qty harga order_id order_date email sku price status paid cancelled nama kota no_hp nama_brg kategori satuan harga_beli
dim_tanggal dim_produk dim_pelanggan dim_kanal fakta_penjualan fakta_stok_harian penjualan_bulanan etl_log sk_tanggal tanggal hari
akhir_pekan minggu_ke bulan nama_bulan tahun sk_produk sk_pelanggan id_pelanggan berlaku_mulai berlaku_sampai aktif sk_kanal
kode_kanal nama_kanal tipe no_transaksi nilai_jual nilai_hpp stok_akhir nilai tabel terakhir_dimuat bdg cmh web rina dodi sari andi
maya tono bandung cimahi minuman roti susu makanan mineral teh botol tawar uht kopi sachet instan pcs toko online
null select from where join left right inner outer group order limit count sum avg max min distinct having exists not and set insert
into values update delete create table alter drop with rollup over partition row_number rank dense_rank lag lead coalesce case when
then else end cast trim upper lower substr str_to_date to_date date_format to_char extract interval mysql postgresql pentaho pdi spoon
kitchen dax calculate divide sumx averagex filter all var return sameperiodlastyear rankx ktr kjb csv json api etl elt olap oltp
true false int varchar date text decimal serial identity primary key foreign references unique default
""""".split())
SYSMSG = re.compile(r"^(ERROR|Query OK|INSERT 0|UPDATE \d|SELECT \d|\d+ tabel|20\d\d/)")


def needs(v):
    if not isinstance(v, str):
        return False
    words = re.findall(r"[a-zà-ÿ_]{3,}", v.lower())
    return any(w not in IDENT for w in words)


def candidates(p):
    refs = []
    def add(o, k):
        try:
            v = o[k]
        except (KeyError, IndexError, TypeError):
            return
        if needs(v):
            refs.append((o, k))
    for k in ("title", "sum", "traceNote", "codeNote", "good"):
        if k in p: add(p, k)
    for i in range(len(p.get("clues", []))): add(p["clues"], i)
    if "aside" in p: add(p["aside"], 0); add(p["aside"], 1)
    for v in p["trace"]:
        add(v, "label"); add(v, "q")
        if v.get("lang") == "text": add(v, "src")
        for s in v["steps"]:
            add(s, "m")
            for pn in s["p"]:
                for k in ("t", "tag", "foot"): add(pn, k)
                for k in list(pn.get("rn", {})): add(pn["rn"], k)
                if "text" in pn and not pn.get("hl") and not SYSMSG.match(pn["text"] if isinstance(pn["text"], str) else ""): add(pn, "text")
                for it in (pn.get("erd") or {}).get("items", []):
                    if it.get("k") == "T": add(it, "n")
                if "cols" in pn and not pn.get("_q"):
                    for i in range(len(pn["cols"])): add(pn["cols"], i)
                    for r in pn["rows"]:
                        for i in range(len(r)): add(r, i)
    for st in p["steps"]:
        add(st, 0); add(st, 1)
    for r in p.get("roles", []):
        for i in range(3): add(r, i)
    for r in p.get("dialect", []):
        for i in range(3): add(r, i)
    for pt in p["pits"]:
        for k in ("t", "d", "f"): add(pt, k)
    for qz in p["quiz"]:
        add(qz, "q")
        for i in range(len(qz["o"])): add(qz["o"], i)
        for k in ("ex", "yes", "no"): add(qz, k)
    if "ex" in p:
        add(p["ex"], 0)
        if "text" in p["code"] and "mysql" not in p["code"]: add(p["ex"], 1)
    for c in p["cmp"]:
        add(c, "t"); add(c, "p")
    if "text" in p["code"]: add(p["code"], "text")
    # alur Pentaho (ditambahkan paling akhir agar urutan teks lain tidak bergeser)
    for v in p["trace"]:
        for st in v["steps"]:
            for pn in st["p"]:
                fl = pn.get("flow")
                if not fl: continue
                for nd in fl["nodes"]:
                    add(nd, "n"); add(nd, "s")
                for e in fl["edges"]:
                    add(e, 2)
    for v in p["trace"]:
        if v.get("lang") == "pdi": add(v, "src")
    return refs


def strip_q(o):
    if isinstance(o, dict):
        o.pop("_q", None)
        for v in o.values(): strip_q(v)
    elif isinstance(o, list):
        for v in o: strip_q(v)


def load_i18n():
    d = os.path.join(ROOT, "tools", "i18n")
    common, en = {}, {}
    for f in sorted(glob.glob(os.path.join(d, "*.py"))):
        g = {}
        exec(open(f, encoding="utf-8").read(), g)
        common.update(g.get("COMMON", {}))
        en.update(g.get("EN", {}))
    return common, en


def translate(plans):
    common, en = load_i18n()
    dump, missing = {}, []
    for p in plans:
        refs = candidates(p)
        uniq = []
        for o, k in refs:
            s = o[k]
            if s in common or s in uniq: continue
            uniq.append(s)
        dump.setdefault(p["group"], []).append((p["id"], uniq))
        tl = en.get(p["id"])
        ok = tl is not None and len(tl) == len(uniq)
        if not ok:
            missing.append("%s (%d teks%s)" % (p["id"], len(uniq), "" if tl is None else ", berkas EN berisi %d" % len(tl)))
        table = dict(common)
        if ok: table.update(dict(zip(uniq, tl)))
        for o, k in refs:
            s = o[k]
            if not isinstance(s, str): continue
            t = table.get(s)
            if t is not None and t != "=" and t != s:
                o[k] = {"id": s, "en": t}
        strip_q(p)
    out = os.path.join(ROOT, "tools", "i18n", "id")
    os.makedirs(out, exist_ok=True)
    for g, lst in dump.items():
        with open(os.path.join(out, g.lower() + ".txt"), "w", encoding="utf-8") as fh:
            for pid, uniq in lst:
                fh.write("## %s (%d)\n" % (pid, len(uniq)))
                for i, s in enumerate(uniq):
                    fh.write("%d| %s\n" % (i + 1, s.replace("\n", "⏎")))
    return missing


PAGE = """<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{id} · {title} · DWBI Plans</title>
<meta name="description" content="{desc}">
<meta name="dbp-root" content="../">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans:wght@400;500;600&display=swap">
<link rel="stylesheet" href="../assets/css/dwplans.css">
</head>
<body>
<a class="skip" href="#lihat" data-i18n data-id="Langsung ke trace" data-en="Skip to the trace">Langsung ke trace</a>
<header class="top"><div class="wrap">
  <a class="logo" href="../index.html"><span class="p">dw</span>_plans<span class="c"></span></a>
  <nav aria-label="Navigasi"><a href="../../index.html" data-i18n data-id="← profil" data-en="← profile">← profil</a><a href="../index.html#katalog" data-i18n data-id="katalog" data-en="catalog">katalog</a><a href="../index.html#cari" data-i18n data-id="cari plan" data-en="find a plan">cari plan</a><a href="../referensi.html" data-i18n data-id="referensi" data-en="references">referensi</a></nav>
  <span class="tools"><span class="dial"><span id="dlab">dialek</span> <span class="tog" id="dtog"></span></span><span class="dial">ID/EN <span class="tog" id="ltog"></span></span></span>
</div></header>
<main id="app"><div class="wrap"><noscript><p>Kartu ini membutuhkan JavaScript. · This card needs JavaScript.</p></noscript></div></main>
<footer class="ft"><div class="wrap">
  <p data-i18n data-id="DWBI Plans · Data Warehouse dan Business Intelligence · data latihan multi-source minimarket Toko Segar." data-en="DWBI Plans · Data Warehouse and Business Intelligence · multi-source practice data from the Toko Segar minimarket.">DWBI Plans · Data Warehouse dan Business Intelligence · data latihan multi-source minimarket Toko Segar.</p>
  <p data-i18n data-id="Konsep &lt;i&gt;programming plans&lt;/i&gt;: Soloway &amp;amp; Ehrlich (1984). Teks CC BY-SA 4.0 · kode MIT. &lt;a href=&quot;../referensi.html&quot;&gt;Referensi&lt;/a&gt;" data-en="The &lt;i&gt;programming plans&lt;/i&gt; idea: Soloway &amp;amp; Ehrlich (1984). Text CC BY-SA 4.0 · code MIT. &lt;a href=&quot;../referensi.html&quot;&gt;References&lt;/a&gt;">Konsep <i>programming plans</i>: Soloway &amp; Ehrlich (1984). Teks CC BY-SA 4.0 · kode MIT. <a href="../referensi.html">Referensi</a></p>
</div></footer>
<script src="../data/catalog.js"></script>
<script src="../data/plans/{slug}.js"></script>
<script src="../assets/js/plan.js"></script>
</body>
</html>
"""


def idtext(x):
    return x["id"] if isinstance(x, dict) else x


def main():
    plans = []
    for f in sorted(glob.glob(os.path.join(ROOT, "tools", "src", "*.py"))):
        spec = importlib.util.spec_from_file_location(os.path.basename(f)[:-3], f)
        mod = importlib.util.module_from_spec(spec)
        mod.__dict__.update(HELPERS)
        spec.loader.exec_module(mod)
        plans.extend(mod.PLANS)
    ids = set()
    for p in plans:
        miss = [k for k in REQUIRED if k not in p]
        assert not miss, "%s kurang field %s" % (p.get("id"), miss)
        assert p["id"] not in ids, "id ganda " + p["id"]
        ids.add(p["id"])
        for v in p["trace"]:
            for s in v["steps"]:
                n = len(v.get("src", "").split("\n"))
                assert all(1 <= x <= n for x in s["l"]), "%s: baris sorot %s di luar kode (%d baris)" % (p["id"], s["l"], n)
    for p in plans:
        for k in ("prev", "next"):
            for x in p.get(k, []):
                if x not in ids and not os.environ.get("DBP_LAX"): raise AssertionError("%s: %s menunjuk %s yang tidak ada" % (p["id"], k, x))
        check_quiz(p)

    order = list(GROUPS)
    plans.sort(key=lambda p: (order.index(p["group"]), int(re.sub(r"\D", "", p["id"]) or 0)))
    missing = translate(plans)
    os.makedirs(os.path.join(ROOT, "data", "plans"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "plans"), exist_ok=True)
    for old in glob.glob(os.path.join(ROOT, "data", "plans", "*.js")) + glob.glob(os.path.join(ROOT, "plans", "*.html")):
        os.remove(old)
    catalog = []
    for p in plans:
        catalog.append({k: p[k] for k in ("id", "slug", "group", "week", "level", "title")} | {"sum": strip_tags(p["sum"]), "clues": p.get("clues", [])})
        with open(os.path.join(ROOT, "data", "plans", p["slug"] + ".js"), "w", encoding="utf-8") as fh:
            fh.write("window.PLAN=" + json.dumps(p, ensure_ascii=False, separators=(",", ":")) + ";\n")
        with open(os.path.join(ROOT, "plans", p["slug"] + ".html"), "w", encoding="utf-8") as fh:
            fh.write(PAGE.format(id=p["id"], title=html.escape(idtext(p["title"])), desc=html.escape(strip_tags(idtext(p["sum"])))[:300], slug=p["slug"]))
    with open(os.path.join(ROOT, "data", "catalog.js"), "w", encoding="utf-8") as fh:
        fh.write("window.GROUPS=" + json.dumps(GROUPS, ensure_ascii=False) + ";\n")
        fh.write("window.CATALOG=" + json.dumps(catalog, ensure_ascii=False, indent=0) + ";\n")
    print("OK: %d kartu ditulis." % len(plans))
    by = {}
    for p in plans: by.setdefault(p["group"], []).append(p["id"])
    for g in order: print("  %s %-34s %s" % (g, GROUPS[g]["name"]["id"], " ".join(by.get(g, []))))
    if missing:
        print("Belum diterjemahkan ke EN (%d kartu): %s" % (len(missing), ", ".join(missing)))
        print("Daftar teks per kelompok: tools/i18n/id/<kelompok>.txt")
        if os.environ.get("DBP_STRICT_I18N"): sys.exit(1)


if __name__ == "__main__":
    main()
