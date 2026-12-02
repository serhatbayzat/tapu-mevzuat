// Kanun metinleri değişti mi? — www.mevzuat.gov.tr sayfasında (herhangi bir sayfa) çalıştırılır.
// BILINEN'i veri/durum.json'daki "kanun_hash" ile doldurun.
// Bittiğinde window.kanunSonuc: {durum, kanun_hash:{no:ozet}, degisen:[no,...]}
// Değişen kanun varsa metinleri window.kanunMetin içinde durur; indirmek için sayfaya
// "KANUNLARI İNDİR" bağlantısı eklenir (bağlantıya tıklanınca kanunlar.json iner — araclar/kanun_bol.py ile işlenir).
const BILINEN = {/*"2644":"abc123...", ...*/};
(async () => {
  window.kanunSonuc = { durum: 'calisiyor' };
  try {
    const LISTE = [['2644', 3], ['4721', 5], ['6102', 5], ['634', 5], ['492', 5]];
    const ozet = async s => [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)))]
      .slice(0, 6).map(b => b.toString(16).padStart(2, '0')).join('');
    const sonuc = { durum: 'bitti', kanun_hash: {}, degisen: [] }; window.kanunMetin = {};
    for (const [no, t] of LISTE) {
      const r = await fetch(`/anasayfa/MevzuatFihristDetayIframe?MevzuatTur=1&MevzuatNo=${no}&MevzuatTertip=${t}`, { cache: 'no-store' });
      const d = new DOMParser().parseFromString(await r.text(), 'text/html');
      const x = d.body ? (d.body.innerText || d.body.textContent) : '';
      if (x.length < 5000) throw new Error(no + ' metni alınamadı');
      const h = await ozet(x.replace(/\s+/g, ' ').trim());
      sonuc.kanun_hash[no] = h; window.kanunMetin[no] = x;
      if (BILINEN[no] && BILINEN[no] !== h) sonuc.degisen.push(no);
    }
    if (sonuc.degisen.length) {
      const sec = Object.fromEntries(sonuc.degisen.map(no => [no, window.kanunMetin[no]]));
      const a = document.createElement('a'); a.id = 'kanunIndir'; a.textContent = 'KANUNLARI İNDİR';
      a.href = URL.createObjectURL(new Blob([JSON.stringify(sec)], { type: 'application/json' })); a.download = 'kanunlar.json';
      a.style.cssText = 'position:fixed;top:10px;left:10px;z-index:99999;background:#c00;color:#fff;padding:20px;font-size:20px';
      document.body.appendChild(a);
    }
    window.kanunSonuc = sonuc;
  } catch (e) { window.kanunSonuc = { durum: 'hata', hata: String(e) }; }
})();
'basladi';
