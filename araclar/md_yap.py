"""Doğrulanmış metinlerden depo için metinler/<id>.md ve metinler/liste.json üretir.
Kullanım: python3 -I md_yap.py <metin_klasoru> <depo_kok> <tarih> [ocr_id,...]
"""
import json, re, sys
from pathlib import Path

src, repo, tarih = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
ocr = set(sys.argv[4].split(",")) if len(sys.argv) > 4 and sys.argv[4] else set()
dizin = {x["id"]: x for x in json.loads((repo / "veri/dizin.json").read_text(encoding="utf-8"))}
out = repo / "metinler"
out.mkdir(exist_ok=True)
liste_yol = out / "liste.json"
liste = {x["id"]: x for x in json.loads(liste_yol.read_text(encoding="utf-8"))} if liste_yol.exists() else {}

for f in sorted(src.glob("*.txt"), key=lambda p: int(p.stem)):
    i = f.stem
    x = dizin[i]
    satirlar = []
    for s in f.read_text(encoding="utf-8", errors="ignore").replace("\f", "\n").splitlines():
        s = re.sub(r"[ \t]{2,}", " ", s).strip()
        satirlar.append(s)
    metin = re.sub(r"\n{3,}", "\n\n", "\n".join(satirlar)).strip()
    not_ = ("\n> Not: Bu belge taranmış görüntüdür; metin otomatik okuma (OCR) ile çıkarıldı. "
            "Rakam ve madde numaralarını kesin söylemeden önce asıl PDF'e bakılması önerilir.\n") if i in ocr else ""
    baslik = (f"# {x['baslik']}\n\n"
              f"- Kategori: {x['kategori']}\n- Sayı: {x['sayi']}\n- Yayım: {x['yayim']}\n"
              f"- Durum (çekildiği gün): {x['durum']}\n"
              f"- Kaynak: https://mevzuat.tkgm.gov.tr/XydfED458VgerXzdswWeq23.aspx?Id={i}\n"
              f"- Metnin çekildiği tarih: {tarih}\n{not_}\n---\n\n")
    (out / f"{i}.md").write_text(baslik + metin + "\n", encoding="utf-8")
    liste[i] = {"id": i, "baslik": x["baslik"], "sayi": x["sayi"], "kategori": x["kategori"],
                "ocr": i in ocr, "cekilme": tarih}

liste_yol.write_text(json.dumps(sorted(liste.values(), key=lambda y: int(y["id"])),
                                ensure_ascii=False, indent=1), encoding="utf-8")
print(len(liste), "belge metni hazır")
