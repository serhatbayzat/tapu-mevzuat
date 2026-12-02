// TKGM mevzuat listesini sayfa sayfa (TEK TEK, aynı anda değil) okur ve
// veri/liste_ham.tsv biçiminde "tkgm_liste_<tarih>.tsv" adıyla indirir.
// mevzuat.tkgm.gov.tr/mbltkgmmbs.aspx sayfasında çalıştırılır.
// Sonuç window.listeSonuc içine yazılır: {durum, sayfa, kayit, hata}
(async () => {
  window.listeSonuc = { durum: 'calisiyor', sayfa: 0, kayit: 0, hata: null };
  try {
    const satirlar = [['sayfa', 'kategori', 'baslik', 'yayim', 'mulga', 'sayi', 'id'].join('\t')];
    const temiz = s => (s || '').replace(/\s+/g, ' ').trim();
    for (let p = 1; p <= 40; p++) {
      const c = new AbortController(); const t = setTimeout(() => c.abort(), 60000);
      const buf = await (await fetch('mbltkgmmbs.aspx?Baslik=' + p, { cache: 'no-store', signal: c.signal })).arrayBuffer();
      clearTimeout(t);
      const doc = new DOMParser().parseFromString(new TextDecoder('windows-1254').decode(buf), 'text/html');
      const rows = [...doc.querySelectorAll('tr.Kayit')];
      if (!rows.length) break;
      for (const r of rows) {
        const td = [...r.querySelectorAll('td')];
        const a = r.querySelector('a[href*="Id="]');
        const id = a ? (a.getAttribute('href').match(/Id=(\d+)/) || [])[1] : '';
        if (!id) continue;
        satirlar.push([p, temiz(td[0]?.innerText), temiz(td[1]?.innerText), temiz(td[2]?.innerText),
                       temiz(td[3]?.innerText), temiz(td[4]?.innerText), id].join('\t'));
      }
      window.listeSonuc.sayfa = p; window.listeSonuc.kayit = satirlar.length - 1;
    }
    const tarih = new Date().toISOString().slice(0, 10);
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([satirlar.join('\n') + '\n'], { type: 'text/tab-separated-values' }));
    a.download = 'tkgm_liste_' + tarih + '.tsv';
    document.body.appendChild(a); a.click();
    window.listeSonuc.durum = 'bitti';
  } catch (e) { window.listeSonuc.durum = 'hata'; window.listeSonuc.hata = String(e); }
})();
'basladi';
