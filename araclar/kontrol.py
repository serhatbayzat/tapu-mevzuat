"""Günlük güncellik kontrolü.

Kullanım:  python3 araclar/kontrol.py <yeni_liste.tsv> <YYYY-AA-GG>

<yeni_liste.tsv>: TKGM listesinden o gün çekilen ham liste (veri/liste_ham.tsv ile aynı sütunlar).
Yaptığı iş:
  - Yeni eklenen belgeleri bulur (kapsam dışı daireler hariç dizine eklenir, etiketsiz ve "incelenecek" notuyla).
  - Mülga durumu değişen belgeleri bulur ve dizinde günceller.
  - veri/liste_ham.tsv'yi yenisiyle değiştirir, veri/durum.json'u günceller.
  - Değişiklik özetini ekrana yazar.
"""
import csv, json, sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
KAPSAM_KATEGORI = {"Kanunlar", "Tüzük", "Yönetmelikler", "Genelgeler",
                   "Duyurular/Talimatlar", "Ret Kararları"}
KAPSAM_DISI_DAIRE = {"PERSONEL", "ARŞİV", "STRATEJİ"}


def oku_tsv(yol):
    with open(yol, encoding="utf-8", newline="") as f:
        return {r["id"]: r for r in csv.DictReader(f, delimiter="\t") if r.get("id")}


def mulga_metni(r):
    m = (r.get("mulga") or "").strip()
    return "" if m in ("", "/") else m.strip(" /")


def daire_haritasi():
    h = {}
    for satir in (KOK / "veri/daire.txt").read_text(encoding="utf-8").splitlines():
        if "::" in satir:
            ad, ids = satir.split("::", 1)
            for i in ids.split(","):
                if i.strip():
                    h[i.strip()] = ad.strip()
    return h


def main(yeni_yol, tarih):
    eski = oku_tsv(KOK / "veri/liste_ham.tsv")
    yeni = oku_tsv(yeni_yol)
    dizin = json.loads((KOK / "veri/dizin.json").read_text(encoding="utf-8"))
    by_id = {x["id"]: x for x in dizin}
    daire = daire_haritasi()
    degisiklikler = []

    for i, r in yeni.items():
        if i not in eski:
            d = daire.get(i, "BİLİNMİYOR")
            kapsamda = r["kategori"] in KAPSAM_KATEGORI and d not in KAPSAM_DISI_DAIRE
            degisiklikler.append({"tur": "yeni", "id": i, "baslik": r["baslik"],
                                  "kategori": r["kategori"], "kapsamda": kapsamda})
            if kapsamda and i not in by_id:
                m = mulga_metni(r)
                kayit = {"id": i, "kategori": r["kategori"], "baslik": r["baslik"],
                         "yayim": r["yayim"], "sayi": r["sayi"].strip(" /"), "daire": d,
                         "durum": f"MÜLGA: {m}" if m else "yürürlükte", "etiket": [],
                         "not": f"{tarih} tarihinde eklendi; etiketlenecek"}
                dizin.append(kayit)
                by_id[i] = kayit
        else:
            m_eski, m_yeni = mulga_metni(eski[i]), mulga_metni(r)
            if m_eski != m_yeni:
                degisiklikler.append({"tur": "durum", "id": i, "baslik": r["baslik"],
                                      "eski": m_eski or "yürürlükte", "yeni": m_yeni or "yürürlükte"})
                if i in by_id:
                    by_id[i]["durum"] = f"MÜLGA: {m_yeni}" if m_yeni else "yürürlükte"

    for i in eski:
        if i not in yeni:
            degisiklikler.append({"tur": "listeden_cikti", "id": i, "baslik": eski[i]["baslik"]})

    (KOK / "veri/dizin.json").write_text(json.dumps(dizin, ensure_ascii=False, indent=0), encoding="utf-8")
    (KOK / "veri/liste_ham.tsv").write_bytes(Path(yeni_yol).read_bytes())

    durum_yol = KOK / "veri/durum.json"
    durum = json.loads(durum_yol.read_text(encoding="utf-8"))
    durum["son_kontrol"] = tarih
    durum["kayit_sayisi"] = len(dizin)
    durum["yururlukte"] = sum(1 for x in dizin if x["durum"] == "yürürlükte")
    if degisiklikler:
        durum["son_degisiklikler"] = ([dict(c, tarih=tarih) for c in degisiklikler]
                                      + durum.get("son_degisiklikler", []))[:50]
    durum_yol.write_text(json.dumps(durum, ensure_ascii=False, indent=1), encoding="utf-8")

    print(json.dumps({"tarih": tarih, "degisiklik_sayisi": len(degisiklikler),
                      "degisiklikler": degisiklikler}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
