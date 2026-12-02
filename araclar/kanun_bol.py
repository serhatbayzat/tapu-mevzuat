"""mevzuat.gov.tr'den çekilen kanun metinlerini maddelere böler.

Kullanım: python3 -I araclar/kanun_bol.py <kanunlar.json> <depo_kok> <tarih>
<kanunlar.json>: {"<kanun no>": "<sayfanın düz metni>", ...}
Çıktı: metinler/kanun/<no>/fihrist.md, metinler/kanun/<no>/<madde>.md, metinler/kanun/liste.json
Madde dosya adları: m26, ek3, gecici7 (ör. metinler/kanun/2644/m26.md)
"""
import hashlib, json, re, sys
from pathlib import Path

ADLAR = {"2644": "Tapu Kanunu", "4721": "Türk Medeni Kanunu", "6102": "Türk Ticaret Kanunu",
         "634": "Kat Mülkiyeti Kanunu", "492": "Harçlar Kanunu"}
TERTIP = {"2644": 3}
BAS = re.compile(r"^[ \t\xa0]*((?:EK|Ek)\s+(?:MADDE|Madde)|(?:GEÇİCİ|Geçici)\s+(?:MADDE|Madde)|(?:MADDE|Madde))"
                 r"\s+(\d+)(?:\s*/\s*([A-Za-z]))?\s*[-–—]", re.M)


def etiket(tur, no, harf):
    t = tur.lower()
    on = "ek" if t.startswith("ek") else "gecici" if t.startswith(("geç", "gec")) else "m"
    return f"{on}{no}{(harf or '').lower()}"


def okunur(e):
    if e.startswith("ek"):
        return "Ek m." + e[2:]
    if e.startswith("gecici"):
        return "Geçici m." + e[6:]
    return "m." + e[1:]


def main(kaynak, kok, tarih):
    veri = json.loads(Path(kaynak).read_text(encoding="utf-8"))
    out = Path(kok) / "metinler" / "kanun"
    liste = {}
    for no, metin in veri.items():
        metin = metin.replace("\r", "")
        d = out / no
        d.mkdir(parents=True, exist_ok=True)
        for f in d.glob("*.md"):
            f.unlink()
        bul = list(BAS.finditer(metin))
        fihrist, sayac = [], {}
        url = (f"https://www.mevzuat.gov.tr/anasayfa/MevzuatFihristDetayIframe?MevzuatTur=1&MevzuatNo={no}"
               f"&MevzuatTertip={TERTIP.get(no, 5)}")
        for i, m in enumerate(bul):
            bas = m.start()
            son = bul[i + 1].start() if i + 1 < len(bul) else len(metin)
            onceki = [s.strip() for s in metin[max(0, bas - 300):bas].split("\n") if s.strip()]
            baslik = onceki[-1] if onceki and len(onceki[-1]) < 120 and not onceki[-1].endswith((".", ")")) and "md." not in onceki[-1] else ""
            e = etiket(m.group(1), m.group(2), m.group(3))
            sayac[e] = sayac.get(e, 0) + 1
            if sayac[e] > 1:
                e = f"{e}_{sayac[e]}"
            govde = re.sub(r"\n{3,}", "\n\n", metin[bas:son].strip())
            (d / f"{e}.md").write_text(
                f"# {ADLAR.get(no, no)} ({no}) — {okunur(e)}{' — ' + baslik if baslik else ''}\n\n"
                f"Kaynak: {url}\nMetnin çekildiği tarih: {tarih}\n\n---\n\n{govde}\n", encoding="utf-8")
            fihrist.append(f"- `{e}` — {okunur(e)}{': ' + baslik if baslik else ''}")
        (d / "fihrist.md").write_text(
            f"# {ADLAR.get(no, no)} ({no}) — madde listesi\n\nKaynak: {url}\nMetnin çekildiği tarih: {tarih}\n"
            f"Madde dosyası: metinler/kanun/{no}/<kod>.md (kod sol sütunda)\n\n" + "\n".join(fihrist) + "\n",
            encoding="utf-8")
        liste[no] = {"no": no, "ad": ADLAR.get(no, no), "madde_sayisi": len(bul), "cekilme": tarih,
                     "ozet": hashlib.sha256(re.sub(r"\s+", " ", metin).encode()).hexdigest()[:12]}
        print(no, ADLAR.get(no), len(bul), "madde")
    (out / "liste.json").write_text(json.dumps(list(liste.values()), ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:4])
