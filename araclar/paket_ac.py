"""Tarayıcıdan gelen paket dosyasını açar, her PDF'i ayrı kaydeder, metnini çıkarır.
Kullanım: python3 -I paket_ac.py <paket> <pdf_klasoru> <metin_klasoru>
"""
import json, subprocess, sys
from pathlib import Path

paket, pdf_dir, txt_dir = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
pdf_dir.mkdir(parents=True, exist_ok=True)
txt_dir.mkdir(parents=True, exist_ok=True)
data = paket.read_bytes()
hl = int(data[:10])
index = json.loads(data[10:10 + hl])
base = 10 + hl
for x in index:
    b = data[base + x["off"]: base + x["off"] + x["len"]]
    pdf = pdf_dir / f"{x['id']}.pdf"
    pdf.write_bytes(b)
    txt = txt_dir / f"{x['id']}.txt"
    r = subprocess.run(["pdftotext", "-layout", str(pdf), str(txt)], capture_output=True)
    n = len(txt.read_text(encoding="utf-8", errors="ignore").strip()) if txt.exists() else 0
    print(x["id"], x["ct"], x["len"], "metin:", n, "HATA" if r.returncode else "")
