"""Kanun maddelerini madde madde karşılaştırma ve güncelleme (indirmesiz kontrol için).

python3 araclar/kanun_madde.py karsilastir <no> <madde_ozet.json>
    madde_ozet.json: kanun_kontrol.js sonucundaki madde_ozet[no] ({kod: ozet}).
    Depodaki maddelerle karşılaştırır, {"degisen":[], "yeni":[], "kalkan":[]} yazar.
python3 araclar/kanun_madde.py yaz <no> <maddeler.json> <tarih>
    maddeler.json: {kod: madde metni} (window.kanunMadde[no]'dan sadece değişen/yeni maddeler).
    Madde dosyalarını yazar, fihristi ve liste.json'u günceller.
python3 araclar/kanun_madde.py kaldir <no> <kod> <tarih>
    Güncel metinde artık bulunmayan maddenin dosyasına not düşer (dosyayı silmez).
"""
import hashlib, json, re, sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK / "araclar"))
from kanun_bol import ADLAR, TERTIP, okunur  # noqa: E402


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def ozet(s):
    return hashlib.sha256(norm(s).encode("utf-8")).hexdigest()[:12]


def govde(p):
    t = p.read_text(encoding="utf-8")
    return t.split("\n---\n", 1)[1] if "\n---\n" in t else t


def depo_ozet(no):
    d = KOK / "metinler" / "kanun" / no
    return {p.stem: ozet(govde(p)) for p in d.glob("*.md") if p.stem != "fihrist"}


def karsilastir(no, yol):
    yeni = json.loads(Path(yol).read_text(encoding="utf-8"))
    eski = depo_ozet(no)
    print(json.dumps({"degisen": sorted(k for k in yeni if k in eski and eski[k] != yeni[k]),
                      "yeni": sorted(k for k in yeni if k not in eski),
                      "kalkan": sorted(k for k in eski if k not in yeni)}, ensure_ascii=False))


def fihrist_yenile(no, tarih):
    d = KOK / "metinler" / "kanun" / no
    url = (f"https://www.mevzuat.gov.tr/anasayfa/MevzuatFihristDetayIframe?MevzuatTur=1&MevzuatNo={no}"
           f"&MevzuatTertip={TERTIP.get(no, 5)}")
    def sira(p):
        m = re.match(r"(m|ek|gecici)(\d+)", p.stem)
        return ({"m": 0, "ek": 1, "gecici": 2}[m.group(1)], int(m.group(2)), p.stem) if m else (9, 0, p.stem)
    satir = []
    for p in sorted((p for p in d.glob("*.md") if p.stem != "fihrist"), key=sira):
        ilk = p.read_text(encoding="utf-8").split("\n", 1)[0]
        bas = ilk.split(" — ", 2)[2] if ilk.count(" — ") >= 2 else ""
        satir.append(f"- `{p.stem}` — {okunur(p.stem.split('_')[0])}{': ' + bas if bas else ''}")
    (d / "fihrist.md").write_text(
        f"# {ADLAR.get(no, no)} ({no}) — madde listesi\n\nKaynak: {url}\nSon güncelleme: {tarih}\n"
        f"Madde dosyası: metinler/kanun/{no}/<kod>.md (kod sol sütunda)\n\n" + "\n".join(satir) + "\n", encoding="utf-8")
    lj = KOK / "metinler" / "kanun" / "liste.json"
    liste = json.loads(lj.read_text(encoding="utf-8"))
    for x in liste:
        if x["no"] == no:
            x["guncelleme"] = tarih
            x["madde_sayisi"] = len(satir)
    lj.write_text(json.dumps(liste, ensure_ascii=False, indent=1), encoding="utf-8")


def yaz(no, yol, tarih):
    maddeler = json.loads(Path(yol).read_text(encoding="utf-8"))
    d = KOK / "metinler" / "kanun" / no
    url = (f"https://www.mevzuat.gov.tr/anasayfa/MevzuatFihristDetayIframe?MevzuatTur=1&MevzuatNo={no}"
           f"&MevzuatTertip={TERTIP.get(no, 5)}")
    for kod, metin in maddeler.items():
        p = d / f"{kod}.md"
        baslik = ""
        if p.exists():
            ilk = p.read_text(encoding="utf-8").split("\n", 1)[0]
            baslik = ilk.split(" — ", 2)[2] if ilk.count(" — ") >= 2 else ""
        g = re.sub(r"\n{3,}", "\n\n", metin.replace("\r", "").strip())
        p.write_text(f"# {ADLAR.get(no, no)} ({no}) — {okunur(kod.split('_')[0])}{' — ' + baslik if baslik else ''}\n\n"
                     f"Kaynak: {url}\nMetnin çekildiği tarih: {tarih} (madde güncellendi)\n\n---\n\n{g}\n", encoding="utf-8")
        print("yazildi", no, kod)
    fihrist_yenile(no, tarih)


def kaldir(no, kod, tarih):
    p = KOK / "metinler" / "kanun" / no / f"{kod}.md"
    t = p.read_text(encoding="utf-8")
    bas, _, kalan = t.partition("\n---\n")
    p.write_text(bas + f"\n> UYARI: Bu madde {tarih} tarihli kontrolde mevzuat.gov.tr'deki güncel metinde bulunamadı "
                 "(kaldırılmış ya da numarası değişmiş olabilir). Dayanak gösterme, güncel metni kontrol et.\n\n---\n" + kalan,
                 encoding="utf-8")


if __name__ == "__main__":
    k = sys.argv[1]
    if k == "karsilastir":
        karsilastir(sys.argv[2], sys.argv[3])
    elif k == "yaz":
        yaz(sys.argv[2], sys.argv[3], sys.argv[4])
    elif k == "kaldir":
        kaldir(sys.argv[2], sys.argv[3], sys.argv[4])
