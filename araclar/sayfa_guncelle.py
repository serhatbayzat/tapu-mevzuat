"""gunluk_kontrol.js sonucunu işler.

Kullanım: python3 araclar/sayfa_guncelle.py <sonuc.json> <YYYY-AA-GG>

- Değişen sayfaların satırlarını eski listeye işleyip yeni bir liste kurar,
  araclar/kontrol.py ile karşılaştırır (yeni belge / mülga değişikliği).
- durum.json'a sayfa özetlerini, son duyuru numarasını ve yeni duyuruları yazar.
- Hiçbir sayfa değişmediyse sadece tarih ve duyurular güncellenir.
"""
import csv, json, subprocess, sys, tempfile
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
sonuc = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
tarih = sys.argv[2]
if sonuc.get("durum") != "bitti":
    sys.exit(f"Kontrol tamamlanmamış: {sonuc}")

degisen = sonuc.get("degisen_sayfalar", {})
ozet = {"tarih": tarih, "degisen_sayfa": sorted(degisen, key=int), "yeni_duyurular": sonuc.get("yeni_duyurular", [])}

if degisen:
    with open(KOK / "veri/liste_ham.tsv", encoding="utf-8", newline="") as f:
        eski = list(csv.DictReader(f, delimiter="\t"))
    alanlar = ["sayfa", "kategori", "baslik", "yayim", "mulga", "sayi", "id"]
    kalan = [r for r in eski if r["sayfa"] not in degisen]
    yeni = [dict(zip(alanlar, s)) for p in degisen for s in degisen[p]]
    tum = sorted(kalan + yeni, key=lambda r: (int(r["sayfa"]), int(r["id"])))
    tmp = Path(tempfile.mkstemp(suffix=".tsv")[1])
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=alanlar, delimiter="\t", lineterminator="\n")
        w.writeheader(); w.writerows(tum)
    r = subprocess.run([sys.executable, str(KOK / "araclar/kontrol.py"), str(tmp), tarih],
                       capture_output=True, text=True, check=True)
    ozet["kontrol"] = json.loads(r.stdout)

durum_yol = KOK / "veri/durum.json"
durum = json.loads(durum_yol.read_text(encoding="utf-8"))
durum["son_kontrol"] = tarih
durum["sayfa_hash"] = sonuc["sayfa_hash"]
durum["son_duyuru_id"] = sonuc.get("son_duyuru_id", durum.get("son_duyuru_id", 0))
if sonuc.get("yeni_duyurular"):
    durum["duyurular"] = ([dict(d, goruldu=tarih) for d in sonuc["yeni_duyurular"]] + durum.get("duyurular", []))[:30]
durum_yol.write_text(json.dumps(durum, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(ozet, ensure_ascii=False, indent=1))
