// Kanun metinleri değişti mi? — www.mevzuat.gov.tr sayfasında çalıştırılır. Dosya İNDİRMEZ.
// BILINEN'i veri/durum.json'daki "kanun_hash" ile doldurun.
// Bittiğinde window.kanunSonuc: {durum, kanun_hash:{no:ozet}, degisen:[no,...], madde_ozet:{no:{kod:ozet}}}
// Değişen kanun için madde_ozet döner; depodakiyle karşılaştırmak için: python3 araclar/kanun_madde.py ozetle <no>
// Değişen maddelerin metni: window.kanunMadde[no][kod]  (ör. JSON.stringify({m26: window.kanunMadde['2644'].m26}))
// Bölme kuralı araclar/kanun_bol.py ile birebir aynıdır.
const BILINEN = {/*"2644":"abc123...", ...*/};
(async () => {
  window.kanunSonuc = { durum: 'calisiyor' };
  try {
    const LISTE = [['2644', 3], ['4721', 5], ['6102', 5], ['634', 5], ['492', 5]];
    const ozet = async s => [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)))]
      .slice(0, 6).map(b => b.toString(16).padStart(2, '0')).join('');
    const BAS = /^[ \t ]*((?:EK|Ek)\s+(?:MADDE|Madde)|(?:GEÇİCİ|Geçici)\s+(?:MADDE|Madde)|(?:MADDE|Madde))\s+(\d+)(?:\s*\/\s*([A-Za-z]))?\s*[-–—]/gm;
    const etiket = (tur, no, harf) => { const t = tur.toLocaleLowerCase('tr');
      const on = t.startsWith('ek') ? 'ek' : (t.startsWith('geç') || t.startsWith('gec')) ? 'gecici' : 'm';
      return on + no + (harf || '').toLowerCase(); };
    const bol = metin => { metin = metin.replace(/\r/g, ''); const bul = [...metin.matchAll(BAS)]; const out = {}; const say = {};
      bul.forEach((m, i) => { const son = i + 1 < bul.length ? bul[i + 1].index : metin.length; let e = etiket(m[1], m[2], m[3]);
        say[e] = (say[e] || 0) + 1; if (say[e] > 1) e = e + '_' + say[e]; out[e] = metin.slice(m.index, son).trim(); }); return out; };
    const sonuc = { durum: 'bitti', kanun_hash: {}, degisen: [], madde_ozet: {} }; window.kanunMadde = {};
    for (const [no, t] of LISTE) {
      const r = await fetch(`/anasayfa/MevzuatFihristDetayIframe?MevzuatTur=1&MevzuatNo=${no}&MevzuatTertip=${t}`, { cache: 'no-store' });
      const d = new DOMParser().parseFromString(await r.text(), 'text/html');
      const x = d.body ? (d.body.innerText || d.body.textContent) : '';
      if (x.length < 5000) throw new Error(no + ' metni alınamadı');
      const h = await ozet(x.replace(/\s+/g, ' ').trim());
      sonuc.kanun_hash[no] = h;
      if (BILINEN[no] && BILINEN[no] !== h) {
        sonuc.degisen.push(no);
        const md = bol(x); window.kanunMadde[no] = md; sonuc.madde_ozet[no] = {};
        for (const [k, v] of Object.entries(md)) sonuc.madde_ozet[no][k] = await ozet(v.replace(/\s+/g, ' ').trim());
      }
    }
    window.kanunSonuc = sonuc;
  } catch (e) { window.kanunSonuc = { durum: 'hata', hata: String(e) }; }
})();
'basladi';
