// Günlük güncellik kontrolü — mevzuat.tkgm.gov.tr/mbltkgmmbs.aspx sayfasında çalıştırılır.
// BILINEN değerleri veri/durum.json'daki "sayfa_hash" ve "son_duyuru_id" ile doldurun.
// Sayfaları TEK TEK okur (site aynı anda gelen istekleri karıştırıyor).
// Bittiğinde window.kontrolSonuc: {durum, sayfa_hash, degisen_sayfalar:{sayfa:[[sayfa,kategori,baslik,yayim,mulga,sayi,id],...]}, yeni_duyurular:[{id,tarih,metin}], hata}
// Sonucu almak için ayrıca: JSON.stringify(window.kontrolSonuc)
const BILINEN = { sayfa_hash: {/*"1":"415ab1c3bd6d", ...*/}, son_duyuru_id: 0 };
(async () => {
  window.kontrolSonuc = { durum: 'calisiyor' };
  try {
    const temiz = s => (s || '').replace(/\s+/g, ' ').trim();
    const ozet = async s => [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)))]
      .slice(0, 6).map(b => b.toString(16).padStart(2, '0')).join('');
    const getir = async p => {
      const c = new AbortController(); const t = setTimeout(() => c.abort(), 60000);
      const buf = await (await fetch('mbltkgmmbs.aspx?Baslik=' + p, { cache: 'no-store', signal: c.signal })).arrayBuffer();
      clearTimeout(t);
      return new DOMParser().parseFromString(new TextDecoder('windows-1254').decode(buf), 'text/html');
    };
    const sonuc = { durum: 'bitti', sayfa_hash: {}, degisen_sayfalar: {}, yeni_duyurular: [], son_duyuru_id: BILINEN.son_duyuru_id };
    for (let p = 1; p <= 40; p++) {
      const doc = await getir(p);
      if (p === 1) {
        for (const a of doc.querySelectorAll('a[href*="Duyurular.aspx?Id="]')) {
          const id = +(a.getAttribute('href').match(/Id=(\d+)/) || [])[1];
          if (id > BILINEN.son_duyuru_id) {
            const f = a.querySelectorAll('font');
            sonuc.yeni_duyurular.push({ id, tarih: temiz(f[0]?.innerText), metin: temiz(f[1]?.innerText) });
          }
          if (id > sonuc.son_duyuru_id) sonuc.son_duyuru_id = id;
        }
      }
      const rows = [...doc.querySelectorAll('tr.Kayit')];
      if (!rows.length) break;
      const satirlar = [];
      for (const r of rows) {
        const td = [...r.querySelectorAll('td')];
        const a = r.querySelector('a[href*="Id="]');
        const id = a ? (a.getAttribute('href').match(/Id=(\d+)/) || [])[1] : '';
        if (id) satirlar.push([String(p), temiz(td[0]?.innerText), temiz(td[1]?.innerText), temiz(td[2]?.innerText),
                               temiz(td[3]?.innerText), temiz(td[4]?.innerText), id]);
      }
      const h = await ozet(satirlar.map(s => s.join('\t')).join('\n'));
      sonuc.sayfa_hash[p] = h;
      if (BILINEN.sayfa_hash[p] !== h) sonuc.degisen_sayfalar[p] = satirlar;
    }
    for (const p of Object.keys(BILINEN.sayfa_hash)) if (!(p in sonuc.sayfa_hash)) sonuc.degisen_sayfalar[p] = [];
    window.kontrolSonuc = sonuc;
  } catch (e) { window.kontrolSonuc = { durum: 'hata', hata: String(e) }; }
})();
'basladi';
