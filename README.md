# tapu-mevzuat

Tapu müdürlüğü işlemleri için mevzuat dizini. Tapu mevzuat ajanı (beceri) bu depodaki dosyaları okuyarak hangi mevzuatın ilgili ve yürürlükte olduğunu bulur.

Kaynak: TKGM Mevzuat Bilgi Sistemi — https://mevzuat.tkgm.gov.tr/mbltkgmmbs.aspx

## Dosyalar

| Dosya | Ne işe yarar |
|---|---|
| `veri/dizin.json` | Kapsamdaki 650 belge (365'i yürürlükte). Her kayıt: id, kategori, başlık, yayım tarihi, sayı, daire, durum (yürürlükte / MÜLGA + gerekçe), konu etiketleri. Ajanın asıl kullandığı dosya. |
| `veri/liste_ham.tsv` | TKGM listesinin ham hali (1016 kayıt, 17 sayfa) — kapsam dışı olanlar dahil. Günlük kontrolde karşılaştırma için. |
| `veri/daire.txt` | Hangi belge hangi daireye (TAPU, KADASTRO, YABANCI İŞLER…) ait. |

## Belge metnine ulaşma

Belge PDF'i: `https://mevzuat.tkgm.gov.tr/XydfED458VgerXzdswWeq23.aspx?Id=<id>`

## Kapsam

Kanunlar, Tüzük, Yönetmelikler, Genelgeler, Duyurular/Talimatlar, Ret Kararları. Tapu işlemleriyle ilgisi olmayanlar (personel, arşiv, strateji vb.) dışarıda bırakıldı.

## Güncellik

Liste her gün 16:00'da TKGM sitesinden kontrol edilir; yeni belge ya da mülga değişikliği olursa bu dosyalar güncellenir. Son güncelleme: 01.12.2026.
