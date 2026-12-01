#!/usr/bin/env python3
"""Periksa keselarasan terjemahan: tandai pasangan ID–EN yang mencurigakan."""
import glob, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IDW = re.compile(r"\b(yang|dan|tidak|untuk|dengan|bila|karena|adalah|dari|ke|di|setiap|harus|bisa|belum|sudah|hanya|lalu|jadi|baris|tabel|kolom|kunci|satu|semua|tanpa|sama|baru|lama)\b", re.I)
bad = 0
for f in sorted(glob.glob(os.path.join(ROOT, "tools", "i18n", "en_*.py"))):
    g = {}; exec(open(f, encoding="utf-8").read(), g)
    grp = os.path.basename(f)[3]
    txt = open(os.path.join(ROOT, "tools", "i18n", "id", grp + ".txt"), encoding="utf-8").read()
    for blk in txt.split("## ")[1:]:
        pid = blk.split(" ")[0]
        ids = [l.split("| ", 1)[1].replace("⏎", "\n") for l in blk.split("\n")[1:] if "| " in l]
        en = g["EN"].get(pid)
        if en is None: continue
        if len(en) != len(ids):
            print("%s: jumlah beda (ID %d, EN %d)" % (pid, len(ids), len(en))); bad += 1; continue
        for i, (a, b) in enumerate(zip(ids, en)):
            if b == "=":
                if IDW.search(re.sub(r"<[^>]+>|_[^_]+_|\b[A-Za-z]+_[A-Za-z_]+\b", "", a)) and len(a) > 25:
                    print("%s #%d '=' untuk teks berbahasa ID: %s" % (pid, i + 1, a[:70])); bad += 1
                continue
            la, lb = len(a), len(b)
            if la > 30 and (lb < la * 0.45 or lb > la * 2.2):
                print("%s #%d panjang janggal: %s  ||  %s" % (pid, i + 1, a[:50], b[:50])); bad += 1
            if a.count("\n") != b.count("\n"):
                print("%s #%d jumlah baris beda" % (pid, i + 1)); bad += 1
print("selesai, %d catatan" % bad)
