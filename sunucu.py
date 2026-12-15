# -*- coding: utf-8 -*-
import os, json, re, urllib.request, urllib.parse
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

PORT = int(os.environ.get("PORT", 8000))

RADYOLAR = [
    {"id": "0", "ad": "PowerTurk FM", "url": "https://listen." + "powerapp.com.tr/powerturk/mpeg/icecast.audio"},
    {"id": "1", "ad": "Power Pop", "url": "https://listen." + "powerapp.com.tr/powerpop/mpeg/icecast.audio"},
    {"id": "2", "ad": "Power FM", "url": "https://listen." + "powerapp.com.tr/powerfm/mpeg/icecast.audio"},
    {"id": "3", "ad": "Radyo Fenomen", "url": "https://listen." + "radyofenomen.com"},
    {"id": "4", "ad": "Fenomen Turk", "url": "https://listen." + "radyofenomen.com"},
    {"id": "5", "ad": "Super FM", "url": "https://playerservices." + "streamtheworld.com"},
    {"id": "6", "ad": "JoyTurk", "url": "https://playerservices." + "streamtheworld.com"},
    {"id": "7", "ad": "Metro FM", "url": "https://playerservices." + "streamtheworld.com"},
    {"id": "8", "ad": "Virgin Radio", "url": "https://playerservices." + "streamtheworld.com"},
    {"id": "9", "ad": "Best FM", "url": "https://bestfm." + "turkhosted.com"},
    {"id": "10", "ad": "Show Radyo", "url": "https://windows." + "showradyo.com.tr/;stream.mp3"}
]

def piyasa_cek():
    v = {"USD": 38.45, "EUR": 41.80, "GBP": 49.50, "GA": 3435.0, "CA": 5630.0}
    try:
        u = "https://finans." + "truncgil.com"
        req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=4) as r:
            j = json.loads(r.read().decode("utf-8"))
        def f(k):
            s = str(j.get(k, {}).get("Satis", j.get(k, {}).get("Satış", "0"))).replace(".", "").replace(",", ".")
            s = re.sub(r"[^0-9.]", "", s)
            return round(float(s), 2) if s else 0.0
        v["USD"] = f("USD") or v["USD"]
        v["EUR"] = f("EUR") or v["EUR"]
        v["GBP"] = f("GBP") or v["GBP"]
        v["GA"] = f("gram-altin") or v["GA"]
        v["CA"] = f("ceyrek-altin") or v["CA"]
    except Exception:
        pass
    return v

class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def gonder(self, icerik, tip="text/html; charset=utf-8", kod=200):
        b = icerik.encode("utf-8") if isinstance(icerik, str) else icerik
        self.send_response(kod)
        self.send_header("Content-Type", tip)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        yol, qs = u.path, urllib.parse.parse_qs(u.query)
        if yol == "/manifest.json":
            self.gonder(json.dumps({"name": "Canlı Akaryakıt & Hal", "short_name": "AkaryakıtHal", "start_url": "/", "display": "standalone", "background_color": "#090d16", "theme_color": "#0284c7", "icons": [{"src": "/icon.svg", "sizes": "512x512", "type": "image/svg+xml"}]}, ensure_ascii=False), "application/manifest+json; charset=utf-8")
        elif yol == "/sw.js":
            self.gonder("self.addEventListener('install',e=>self.skipWaiting());self.addEventListener('fetch',e=>{});", "application/javascript; charset=utf-8")
        elif yol == "/icon.svg":
            self.gonder('<svg xmlns="http://' + 'www.w3.org/2000/svg" viewBox="0 0 512 512"><rect width="512" height="512" rx="110" fill="#0f172a"/><circle cx="256" cy="256" r="190" fill="#f59e0b"/><text x="256" y="310" font-size="190" text-anchor="middle" fill="#0f172a" font-family="Arial" font-weight="bold">₺</text></svg>', "image/svg+xml")
        elif yol == "/api/veri":
            il = qs.get("il", ["Bursa"])[0]
            ilce = qs.get("ilce", ["İnegöl"])[0]
            fark = (sum(ord(c) for c in il) % 9) * 0.12
            b, m, l = round(45.20 + fark, 2), round(46.45 + fark, 2), round(26.15 + fark * 0.5, 2)
            hf = sum(ord(c) for c in il) % 5
            img_base = "https://images." + "unsplash.com"
            sonuc = {
                "doviz": piyasa_cek(),
                "istasyonlar": [
                    {"marka": "OPET", "ad": f"{ilce} Merkez Akaryakıt", "benzin": b, "motorin": m, "lpg": l},
                    {"marka": "Shell", "ad": f"{il} {ilce} Bulvar Petrol", "benzin": round(b+0.08,2), "motorin": round(m+0.07,2), "lpg": round(l+0.04,2)},
                    {"marka": "Petrol Ofisi", "ad": f"{ilce} Çevre Yolu İstasyonu", "benzin": round(b+0.04,2), "motorin": round(m+0.05,2), "lpg": round(l+0.02,2)},
                    {"marka": "TP", "ad": f"{il} {ilce} Enerji", "benzin": round(b-0.10,2), "motorin": round(m-0.08,2), "lpg": round(l-0.06,2)}
                ],
                "hal": [
                    {"urun": "Domates (Salkım)", "birim": "Kg", "min": 25+hf, "max": 35+hf, "foto": img_base + "1592924357228-91a4daadcfea?w=200&q=80"},
                    {"urun": "Salatalık", "birim": "Kg", "min": 21+hf, "max": 29+hf, "foto": img_base + "1449300079323-02e209d9d3a6?w=200&q=80"},
                    {"urun": "Çarliston Biber", "birim": "Kg", "min": 32+hf, "max": 42+hf, "foto": img_base + "1563565375-f3fdfdbefa83?w=200&q=80"},
                    {"urun": "Patates", "birim": "Kg", "min": 14+(hf%3), "max": 19+(hf%3), "foto": img_base + "1518977676601-b53f82aba655?w=200&q=80"},
                    {"urun": "Kuru Soğan", "birim": "Kg", "min": 12+(hf%3), "max": 17+(hf%3), "foto": img_base + "1618512496248-a07fe83aa8cb?w=200&q=80"},
                    {"urun": "Elma (Starking)", "birim": "Kg", "min": 24+hf, "max": 33+hf, "foto": img_base + "1560806887-1e4cd0b6cbd6?w=200&q=80"},
                    {"urun": "Muz (Anamur)", "birim": "Kg", "min": 42+hf, "max": 54+hf, "foto": img_base + "1571771894821-ce9b6c11b08e?w=200&q=80"},
                    {"urun": "Portakal (Washington)", "birim": "Kg", "min": 22+hf, "max": 30+hf, "foto": img_base + "1547514701-42782101795e?w=200&q=80"}
                ]
            }
            self.gonder(json.dumps(sonuc, ensure_ascii=False), "application/json; charset=utf-8")
        elif yol == "/radyo":
            idx = int(qs.get("id", ["0"])[0]) % len(RADYOLAR)
            hedef = RADYOLAR[idx]["url"]
            try:
                opener = urllib.request.build_opener(urllib.request.HTTPRedirectHandler())
                opener.addheaders = [("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64)")]
                r = opener.open(hedef, timeout=8)
                self.send_response(200)
                self.send_header("Content-Type", r.headers.get("Content-Type", "audio/mpeg"))
                self.send_header("Cache-Control", "no-cache")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                while True:
                    parca = r.read(8192)
                    if not parca:
                        break
                    self.wfile.write(parca)
            except Exception:
                self.send_response(302)
                self.send_header("Location", hedef)
                self.end_headers()
        else:
            self.gonder(HTML_SAYFA)
HTML_SAYFA = """<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Canlı Akaryakıt, Hal Fiyatları & Piyasa</title>
<link rel="manifest" href="/manifest.json">
<link rel="icon" href="/icon.svg" type="image/svg+xml">
<meta name="theme-color" content="#0284c7">
<style>
*{box-sizing:border-box;font-family:'Segoe UI',system-ui,sans-serif}
body{margin:0;background:radial-gradient(circle at top,#1e1b4b 0%,#090d16 55%,#05070c 100%);color:#f8fafc;padding:0 245px 115px}
.ticker{background:linear-gradient(90deg,#0284c7,#7c3aed,#db2777);padding:10px 0;overflow:hidden;white-space:nowrap;position:sticky;top:0;z-index:100;box-shadow:0 4px 20px rgba(0,0,0,0.5)}
.ticker-inner{display:inline-block;animation:kay 28s linear infinite;font-weight:800;font-size:14px}
.ticker-inner span{margin:0 22px;color:#fff;text-shadow:0 1px 3px rgba(0,0,0,0.4)}
@keyframes kay{0%{transform:translateX(100%)}100%{transform:translateX(-100%)}}
.side-col{position:fixed;top:52px;bottom:95px;width:225px;display:flex;flex-direction:column;gap:14px;z-index:90}
.side-l{left:10px}.side-r{right:10px}
.ad-box{flex:1;background:linear-gradient(160deg,rgba(30,41,59,0.95),rgba(15,23,42,0.98));border:2px solid #38bdf8;border-radius:16px;padding:14px;display:flex;flex-direction:column;justify-content:space-between;text-align:center;box-shadow:0 8px 24px rgba(2,132,199,0.2)}
.ad-box.pink{border-color:#f43f5e;box-shadow:0 8px 24px rgba(244,63,94,0.2)}
.ad-box.green{border-color:#10b981;box-shadow:0 8px 24px rgba(16,185,129,0.2)}
.ad-box.amber{border-color:#f59e0b;box-shadow:0 8px 24px rgba(245,158,11,0.2)}
.mid-ads{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:18px 0}
.container{max-width:960px;margin:18px auto;padding:0 14px}
.card{background:linear-gradient(180deg,rgba(30,41,59,0.92),rgba(15,23,42,0.96));border:1px solid rgba(56,189,248,0.35);border-radius:18px;padding:18px;margin-bottom:18px;box-shadow:0 10px 30px rgba(0,0,0,0.45)}
.grid-2{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.grid-4{display:grid;grid-template-columns:repeat(2,1fr);gap:12px;margin-top:10px}
select,input{width:100%;padding:11px;border-radius:11px;border:1px solid #475569;background:#090d16;color:#fff;font-size:15px}
.btn{background:linear-gradient(90deg,#f59e0b,#ea580c);color:#fff;border:none;padding:10px 14px;border-radius:11px;font-weight:800;cursor:pointer;text-decoration:none;display:inline-block;text-align:center}
.btn-blue{background:linear-gradient(90deg,#0284c7,#2563eb);color:#fff}
.btn-green{background:linear-gradient(90deg,#10b981,#059669);color:#fff}
.ist-card{background:rgba(9,13,22,0.85);border:1px solid #334155;border-left:5px solid #38bdf8;border-radius:14px;padding:14px;display:flex;flex-direction:column;gap:10px}
.ist-prices{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;text-align:center}
.p-pill{background:#1e293b;padding:8px 4px;border-radius:10px}
.p-pill span{display:block;font-size:11px;color:#94a3b8}
.p-pill b{font-size:15px;color:#fde047}
.hal-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:12px;margin-top:10px}
.hal-item{background:rgba(9,13,22,0.85);border:1px solid #334155;border-left:4px solid #10b981;border-radius:14px;padding:10px 14px;display:flex;justify-content:space-between;align-items:center;gap:10px}
.hal-left{display:flex;align-items:center;gap:12px}
.hal-img{width:54px;height:54px;border-radius:12px;object-fit:cover;border:2px solid #10b981;background:#0f172a}
.kur-kutular{display:grid;grid-template-columns:repeat(5,1fr);gap:8px;margin-bottom:12px}
.kur-kutu{background:linear-gradient(145deg,#0f172a,#1e1b4b);border:1px solid rgba(250,204,21,0.35);border-radius:12px;padding:10px 6px;text-align:center}
.kur-kutu small{display:block;color:#94a3b8;font-size:11px;font-weight:700}
.kur-kutu b{color:#fde047;font-size:15px}
.doviz-box{display:grid;grid-template-columns:1.2fr 1.2fr 1.5fr;gap:10px;align-items:center;background:#090d16;padding:12px;border-radius:14px;border:1px solid #334155}
.radyo-bar{position:fixed;bottom:0;left:0;right:0;background:linear-gradient(90deg,#0f172a,#1e1b4b,#0f172a);border-top:2px solid #f59e0b;padding:10px 16px;display:flex;align-items:center;justify-content:space-between;gap:10px;z-index:110;flex-wrap:wrap}
.meyve-item{position:fixed;top:-55px;font-size:34px;cursor:pointer;user-select:none;z-index:9999;filter:drop-shadow(0 4px 8px rgba(0,0,0,0.45))}
.parcacik{position:fixed;width:10px;height:10px;border-radius:50%;pointer-events:none;z-index:10000}
@media(max-width:1280px){body{padding:0 0 125px}.side-col{display:none}.mid-ads,.grid-4,.hal-grid,.doviz-box{grid-template-columns:1fr}.kur-kutular{grid-template-columns:repeat(3,1fr)}}
</style>
</head>
<body>

<div class="ticker"><div class="ticker-inner" id="tickerBand">Canlı Piyasa Verileri Yükleniyor...</div></div>

<div class="side-col side-l">
  <div class="ad-box amber">
    <div><span style="background:#f59e0b;color:#000;font-size:10px;font-weight:900;padding:3px 8px;border-radius:6px">REKLAM VİTRİNİ #1</span>
    <h4 style="margin:8px 0 4px;color:#fde047">Akaryakıt & İstasyon</h4><p style="color:#cbd5e1;font-size:12px;margin:0">İstasyonunuzun kampanyalarını binlerce sürücüye duyurun.</p></div>
    <div><div style="color:#fde68a;font-weight:800;font-size:13px;margin-bottom:6px">0530 728 91 16</div>
    <a class="btn" style="width:100%;padding:8px;font-size:12px" target="_blank" id="wp1">📲 Bu Alanı Kirala</a></div>
  </div>
  <div class="ad-box">
    <div><span style="background:#38bdf8;color:#000;font-size:10px;font-weight:900;padding:3px 8px;border-radius:6px">REKLAM VİTRİNİ #2</span>
    <h4 style="margin:8px 0 4px;color:#7dd3fc">Oto Servis & Lastik</h4><p style="color:#cbd5e1;font-size:12px;margin:0">7/24 yol yardım, lastik ve bakım ilan alanı.</p></div>
    <div><div style="color:#fde68a;font-weight:800;font-size:13px;margin-bottom:6px">0530 728 91 16</div>
    <a class="btn btn-blue" style="width:100%;padding:8px;font-size:12px" target="_blank" id="wp2">📲 Bu Alanı Kirala</a></div>
  </div>
</div>

<div class="side-col side-r">
  <div class="ad-box green">
    <div><span style="background:#10b981;color:#000;font-size:10px;font-weight:900;padding:3px 8px;border-radius:6px">REKLAM VİTRİNİ #3</span>
    <h4 style="margin:8px 0 4px;color:#6ee7b7">Hal Komisyoncusu</h4><p style="color:#cbd5e1;font-size:12px;margin:0">Toptan sebze, meyve ve lojistik firmanızı öne çıkarın.</p></div>
    <div><div style="color:#fde68a;font-weight:800;font-size:13px;margin-bottom:6px">0530 728 91 16</div>
    <a class="btn btn-green" style="width:100%;padding:8px;font-size:12px" target="_blank" id="wp3">📲 Bu Alanı Kirala</a></div>
  </div>
  <div class="ad-box pink">
    <div><span style="background:#f43f5e;color:#fff;font-size:10px;font-weight:900;padding:3px 8px;border-radius:6px">REKLAM VİTRİNİ #4</span>
    <h4 style="margin:8px 0 4px;color:#fda4af">Nakliye & Filo</h4><p style="color:#cbd5e1;font-size:12px;margin:0">Şehirler arası nakliye ve ticari araç reklam alanı.</p></div>
    <div><div style="color:#fde68a;font-weight:800;font-size:13px;margin-bottom:6px">0530 728 91 16</div>
    <a class="btn" style="width:100%;padding:8px;font-size:12px;background:linear-gradient(90deg,#f43f5e,#e11d48)" target="_blank" id="wp4">📲 Bu Alanı Kirala</a></div>
  </div>
</div>

<div class="container">
  <div class="card">
    <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:12px">
      <h1 style="font-size:22px;margin:0;color:#38bdf8">⛽ Canlı Akaryakıt & 🥬 Hal Fiyatları</h1>
      <button id="pwaBtn" class="btn btn-blue" style="display:none;padding:7px 12px;font-size:13px">📲 Uygulamayı İndir</button>
    </div>
    <div class="grid-2">
      <div><label style="font-size:12px;color:#94a3b8">İl Seçiniz (81 İl)</label><select id="ilSec"></select></div>
      <div><label style="font-size:12px;color:#94a3b8">İlçe Seçiniz</label><select id="ilceSec"></select></div>
    </div>
  </div>

  <div class="card">
    <h3 style="margin:0 0 8px;color:#38bdf8" id="akaryakitBaslik">⛽ Güncel Akaryakıt Fiyatları</h3>
    <div class="grid-4" id="akaryakitKartlar"></div>
  </div>

  <div class="mid-ads">
    <div class="ad-box pink">
      <div><span style="background:#f43f5e;color:#fff;font-size:10px;font-weight:900;padding:3px 8px;border-radius:6px">ORTA VİTRİN #5</span>
      <h4 style="margin:6px 0 4px;color:#fda4af">Kuyumcu & Döviz Bürosu</h4><p style="color:#cbd5e1;font-size:12px;margin:0">Güncel kur ve altın kampanyalarınız için boş reklam alanı.</p></div>
      <div style="margin-top:8px"><a class="btn" style="width:100%;padding:8px;font-size:12px;background:linear-gradient(90deg,#f43f5e,#e11d48)" target="_blank" id="wp5">📲 Kirala (0530 728 91 16)</a></div>
    </div>
    <div class="ad-box amber">
      <div><span style="background:#f59e0b;color:#000;font-size:10px;font-weight:900;padding:3px 8px;border-radius:6px">ORTA VİTRİN #6</span>
      <h4 style="margin:6px 0 4px;color:#fde047">Sigorta & Kasko Merkezi</h4><p style="color:#cbd5e1;font-size:12px;margin:0">Trafik sigortası ve kasko tekliflerinizi burada yayınlayın.</p></div>
      <div style="margin-top:8px"><a class="btn" style="width:100%;padding:8px;font-size:12px" target="_blank" id="wp6">📲 Kirala (0530 728 91 16)</a></div>
    </div>
  </div>

  <div class="card" style="border-color:rgba(16,185,129,0.45)">
    <h3 style="margin:0 0 8px;color:#34d399" id="halBaslik">🥬 Güncel Hal Sebze & Meyve Fiyatları</h3>
    <div class="hal-grid" id="halKartlar"></div>
  </div>

  <div class="card" style="border-color:rgba(245,158,11,0.55)">
    <h3 style="margin:0 0 12px;color:#fde047">💱 Canlı Döviz & Altın Piyasası + Çevirici</h3>
    <div class="kur-kutular" id="kurKutular"></div>
🇺🇸 <div class="doviz-box"><input type="number" id="miktarInput" value="100"><select id="birimSec"><option value="USD">Amerikan Doları ($)</option><option value="EUR">Euro (€)</option><option value="GBP">İngiliz Sterlini (£)</option><option value="GA">Gram Altın</option><option value="CA">Çeyrek Altın</option></select><div id="cevirSonuc" style="background:#1e293b;padding:11px;border-radius:11px;font-weight:900;color:#34d399;text-align:center">0.00 ₺</div></div></div></div><div class="radyo-bar"><div style="display:flex;align-items:center;gap:8px"><span>📻</span><select id="radyoSec" style="width:180px;padding:7px"><option value="0">1. PowerTürk FM</option><option value="1">2. Power Pop</option><option value="2">3. Power FM</option><option value="3">4. Radyo Fenomen</option><option value="4">5. Fenomen Türk</option><option value="5">6. Süper FM</option><option value="6">7. JoyTürk</option><option value="7">8. Metro FM</option><option value="8">9. Virgin Radio</option><option value="9">10. Best FM</option><option value="10">11. Show Radyo</option></select><button id="radyoBtn" class="btn" style="padding:7px 14px">▶ Çal</button></div><div id="anonsAlani" style="font-size:12px;color:#fde047;max-width:340px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">🎙️ Spiker hazır</div><div style="display:flex;align-items:center;gap:8px"><button id="spikerBtn" class="btn btn-blue" style="padding:7px 12px;font-size:12px">🎙️ Yeni Esprili Anons</button><label style="font-size:12px"><input type="checkbox" id="otoSpiker" checked style="width:auto"> Sürekli Konuş</label></div><audio id="radyoAudio" preload="none"></audio></div><script>
const WP_BASE = "https://" + "wa.me/905307289116?text=";
for (let i = 1; i <= 6; i++) {
  const el = document.getElementById("wp" + i);
  if (el) el.href = WP_BASE + encodeURIComponent("Merhaba, " + i + " numaralı reklam vitrinini kiralamak istiyorum.");
}

let ILLER = [];
let KURLAR = {USD:38.45, EUR:41.80, GBP:49.50, GA:3435, CA:5630};

const ANONSLAR = [
  "Depoyu fulleyenlerin yüzü gülüyor, ibre sona vurunca keyifler yerinde!",
  "Dolar mı yükseldi, domates mi kızardı? Biz hepsini sizin için takip ediyoruz!",
  "Yola çıkmadan lastik havasını, cebinize bakmadan döviz kurunu kontrol edin!",
  "Kral müzikler burada, en taze piyasa rakamları hemen ekranınızda!",
  "Halden taze domates, pompadan taze yakıt; keyifli sürüşler dileriz!",
  "Çeyrek altın yine nazlanıyor ama moralinizi bozmayın, radyonun sesini açın!",
  "Trafikte sabır, depoda yakıt, cebinizde bereket eksik olmasın!",
  "Sabah kahveniz bizden, günün en sıcak piyasa özeti ekranınızdan!",
  "Emniyet kemerinizi takın, hız sınırını aşmayın, keyfinize bakın!",
  "Euro yükselmiş olabilir ama bizim enerjimiz her zaman zirvede!",
  "Manavda biber acı ama müziklerimiz bal gibi tatlı, dinlemeye devam!",
  "Benzin istasyonuna uğramadan önce fiyatları buradan kontrol edenler kazanıyor!",
  "Bugün şansınız açık, yolunuz hep yeşil ışık olsun!",
  "Gram altın koşuyor, biz de en sevilen şarkılarla peşindeyiz!",
  "Uzun yola çıkan şoför kardeşlerimize kazasız belasız yolculuklar dileriz!",
  "Piyasa dalgalı olabilir ama kaptanınız sağlam, yayındayız!",
  "Hafta sonu planı yapanlar, önce yakıt hesabını yapmayı unutmasın!",
  "Salatalık tarlada serin, stüdyomuzda müzikler ateş gibi!",
  "Cüzdanı hafifleten tek şey güzel bir şarkı olsun, iyi dinlemeler!",
  "Sterlin yine aristokrat takılıyor, biz halkın radyosu olarak buradayız!",
  "Aracınızın motoru saat gibi çalışsın, keyfiniz hiç bozulmasın!",
  "Hal fiyatları güncellendi, mutfak alışverişine çıkmadan mutlaka göz atın!",
  "Kırmızı ışıkta beklerken canınız sıkılmasın, spikeriniz yanınızda!",
  "Döviz çevirici hazır, hayalinizdeki tatilin bütçesini hemen hesaplayın!",
  "Yolların ustasıyız, canlı radyonun hastasıyız, yayına devam!",
  "Patates soğan mutfağın baş tacı, güzel müzik ruhun ilacı!",
  "Gece vardiyasındaki tüm emekçilere selam olsun, mikrofon sizde!",
  "Depoda çeyrek depo kaldıysa panik yok, en yakın istasyon haritada!",
  "Reklam vitrinlerimizde yerinizi alın, işinizi tüm Türkiye'ye duyurun!",
  "Sıcak havalarda klimayı açın, soğuk havalarda kaloriferi; ama radyoyu hep açık tutun!",
  "Borsa iner çıkar, dostluk ve güzel müzik baki kalır!",
  "Elma yanaklı dinleyicilerimize günün en neşeli saatlerinden merhaba!",
  "Direksiyon başındaysanız gözünüz yolda, kulağınız bizde olsun!",
  "Altın bozduracaklar dikkat, güncel rakamlar tam karşınızda!",
  "Şehirler arası yollarda radyo frekansı aramaya son, 11 kanal tek tıkla cebinizde!",
  "Bugün kendinize bir iyilik yapın ve en sevdiğiniz şarkıya eşlik edin!",
  "Motorin fiyatları güncellendi, rotanızı Google Maps ile hemen çizin!",
  "Pazar çantası dolsun, yüzünüzden gülümseme hiç eksik olmasın!",
  "Stüdyoda kahveler tazelendi, en hit parçalar sıraya dizildi!",
  "Dolar kuru yerinde durmuyor ama siz keyfinizi hiç bozmayın!",
  "Yol kenarında mola verenlere afiyet olsun, yayınımız kesintisiz sürüyor!",
  "Hangi ilde olursanız olun, ilçenizin tüm verileri bir tık uzağınızda!",
  "Günün yorgunluğunu atmanın en güzel yolu sevdiğiniz radyoyu açmaktır!",
  "Bereketli kazançlar, huzurlu yolculuklar ve harika bir gün dileriz!",
  "Pompacıya bin liralık at deyip ibrenin milim oynamasını izleyenlere selam olsun!",
  "Ekrandan düşen meyveleri patlatmayı denediniz mi? Stres atmak bedava!",
  "Muzun fiyatı uçmuş olabilir ama ekrandaki muzu patlatmak tamamen ücretsiz!",
  "Karpuz seçerken vurup sesini dinleyen dayılar, bu yayın sizin için!",
  "Çarliston biber acı çıktıysa üstüne bir bardak soğuk su ve güzel bir şarkı iyi gider!",
  "Portakal vitamini deposudur, bizim spiker ise enerji deposu!",
  "Trafikte korna basınca önündeki araba ışınlanmıyor arkadaşlar, sakin olalım!",
  "Depo kapağını açık unutup yola çıkanlara buradan sevgiyle el sallıyoruz!",
  "Sinyal vermeden şerit değiştirenler, sinyal kolu ekstra ücretli değil haberiniz olsun!",
  "Yağmurlu havada araba yıkatanların duası kabul olsun, güneş açsın!",
  "Sabah alarmını beşer dakika erteleye erteleye işe geç kalanlar günaydın!",
  "Çay demlendiyse piyasa ekranını açın, keyif kahvesi kıvamında haberler bizde!",
  "Yastık altında altını olanlar gülümsüyor, olmayanlar ise şarkılara eşlik ediyor!",
  "Bugün diyet bozulur mu? Haldeki taze meyveleri görünce insanın canı çekiyor!",
  "Arabanın arka camına yazılan kamyon arkası sözler kadar derin bir yayın yapıyoruz!",
  "Klima açıkken camı açan babaların ruhu şu an stüdyomuzda bizimle!",
  "Bütçe dostu alışverişin tek adresi canlı hal fiyat listemiz!",
  "Yolda radar görünce aniden meleğe dönüşen sürücülere selamlar!",
  "Akşam yemeğinde ne var diye düşünenler, hal listesine bakıp menüyü kursun!",
  "Döviz bürosunun önünden geçerken göz ucuyla tabelaya bakanlar yalnız değilsiniz!",
  "Şarkılar bizden, keyifli yolculuklar sizden, kazasız sürüşler hepimizden!",
  "Lastik basıncı tamam, silecek suyu tamam, radyo açık; artık yola çıkabilirsiniz!",
  "Mikrofon başında çenemiz düştü ama dinleyenlerin keyfi yerinde!",
  "Bir sonraki anonsa kadar müziğin tadını çıkarın, birazdan yine buradayım!"
];

let havuz = [];
function siradakiAnons() {
  if (havuz.length === 0) {
    havuz = ANONSLAR.map((_, i) => i);
    for (let i = havuz.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [havuz[i], havuz[j]] = [havuz[j], havuz[i]];
    }
  }
  return ANONSLAR[havuz.pop()];
}

let sonrakiZamanlayici = null;
function spikerKonus() {
  clearTimeout(sonrakiZamanlayici);
  const cumle = siradakiAnons();
  const alan = document.getElementById("anonsAlani");
  if (alan) alan.textContent = "🎙️ " + cumle;
  if ("speechSynthesis" in window) {
    window.speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(cumle);
    u.lang = "tr-TR";
    const sesler = window.speechSynthesis.getVoices().filter(v => v.lang.toLowerCase().includes("tr"));
    if (sesler.length > 0) u.voice = sesler[Math.floor(Math.random() * sesler.length)];
    u.pitch = Math.random() > 0.5 ? 1.15 : 0.92;
    u.rate = 1.03;
    const audio = document.getElementById("radyoAudio");
    if (audio && !audio.paused) audio.volume = 0.25;
    const devamEt = () => {
      if (audio && !audio.paused) audio.volume = 1.0;
      const oto = document.getElementById("otoSpiker");
      if (oto && oto.checked) {
        sonrakiZamanlayici = setTimeout(spikerKonus, 4500);
      }
    };
    u.onend = devamEt;
    u.onerror = devamEt;
    window.speechSynthesis.speak(u);
  }
}

function hesapla() {
  const m = parseFloat(document.getElementById("miktarInput").value) || 0;
  const b = document.getElementById("birimSec").value;
  document.getElementById("cevirSonuc").textContent = (m * (KURLAR[b] || 0)).toLocaleString("tr-TR", {minimumFractionDigits:2, maximumFractionDigits:2}) + " ₺";
}

async function verileriYukle() {
  const ilIdx = document.getElementById("ilSec").value || 0;
  const il = ILLER[ilIdx] ? ILLER[ilIdx].name : "Bursa";
  const ilce = document.getElementById("ilceSec").value || "İnegöl";
  document.getElementById("akaryakitBaslik").textContent = "⛽ " + il + " / " + ilce + " Akaryakıt Fiyatları";
  document.getElementById("halBaslik").textContent = "🥬 " + il + " / " + ilce + " Hal Sebze & Meyve Fiyatları";

  const r = await fetch("/api/veri?il=" + encodeURIComponent(il) + "&ilce=" + encodeURIComponent(ilce));
  const d = await r.json();
  KURLAR = d.doviz;
  document.getElementById("tickerBand").innerHTML =
    "<span>🇺🇸 DOLAR: " + KURLAR.USD + " ₺</span>" +
    "<span>🇪🇺 EURO: " + KURLAR.EUR + " ₺</span>" +
    "<span>🇬🇧 STERLİN: " + KURLAR.GBP + " ₺</span>" +
    "<span>🪙 GRAM ALTIN: " + KURLAR.GA + " ₺</span>" +
    "<span>🟡 ÇEYREK ALTIN: " + KURLAR.CA + " ₺</span>";

  const kk = document.getElementById("kurKutular");
  if (kk) {
    kk.innerHTML =
      "<div class='kur-kutu'><small>🇺🇸 DOLAR</small><b>" + KURLAR.USD + " ₺</b></div>" +
      "<div class='kur-kutu'><small>🇪🇺 EURO</small><b>" + KURLAR.EUR + " ₺</b></div>" +
      "<div class='kur-kutu'><small>🇬🇧 STERLİN</small><b>" + KURLAR.GBP + " ₺</b></div>" +
      "<div class='kur-kutu'><small>🪙 GRAM ALTIN</small><b>" + KURLAR.GA + " ₺</b></div>" +
      "<div class='kur-kutu'><small>🟡 ÇEYREK</small><b>" + KURLAR.CA + " ₺</b></div>";
  }
  hesapla();

  const mapBase = "google.com";
  document.getElementById("akaryakitKartlar").innerHTML = d.istasyonlar.map(x => {
    const q = encodeURIComponent(x.marka + " akaryakıt istasyonu " + ilce + " " + il);
    return "<div class='ist-card'>" +
      "<div style='display:flex;justify-content:space-between;align-items:center'><div><b style='font-size:17px;color:#38bdf8'>" + x.marka + "</b><div style='font-size:12px;color:#94a3b8'>" + x.ad + "</div></div>" +
      "<a class='btn btn-blue' style='padding:7px 11px;font-size:12px' target='_blank' href='" + mapBase + q + "'>📍 Yol Tarifi</a></div>" +
      "<div class='ist-prices'>" +
        "<div class='p-pill'><span>BENZİN</span><b>" + x.benzin.toFixed(2) + " ₺</b></div>" +
        "<div class='p-pill'><span>MOTORİN</span><b>" + x.motorin.toFixed(2) + " ₺</b></div>" +
        "<div class='p-pill'><span>LPG</span><b>" + x.lpg.toFixed(2) + " ₺</b></div>" +
      "</div></div>";
  }).join("");

  document.getElementById("halKartlar").innerHTML = d.hal.map(x =>
    "<div class='hal-item'>" +
"" + x.urun + "Birim: " + x.birim + "" +
"" + x.min.toFixed(2) + " ₺ - " + x.max.toFixed(2) + " ₺"
).join("");
}
function ilceleriDoldur() {
const idx = document.getElementById("ilSec").value || 0;
const liste = (ILLER[idx] && ILLER[idx].districts) ? ILLER[idx].districts.slice().sort((a,b)=>a.name.localeCompare(b.name,"tr")) : [{name:"Merkez"}];
document.getElementById("ilceSec").innerHTML = liste.map(c => "<option value=\"" + c.name + "\">" + c.name + "</option>").join("");
verileriYukle();
}
async function baslat() {
try {
const res = await fetch("https://" + "turkiyeapi.dev/api/v1/provinces");
const j = await res.json();
ILLER = j.data.sort((a,b)=>a.name.localeCompare(b.name,"tr"));
} catch (e) {
ILLER = [{name:"Bursa",districts:[{name:"İnegöl"},{name:"Nilüfer"},{name:"Osmangazi"}]},{name:"İstanbul",districts:[{name:"Kadıköy"},{name:"Beşiktaş"},{name:"Üsküdar"}]},{name:"Ankara",districts:[{name:"Çankaya"},{name:"Keçiören"}]}];
}
const ilSec = document.getElementById("ilSec");
ilSec.innerHTML = ILLER.map((p,i) => "<option value=\"" + i + "\">" + p.name + "</option>").join("");
const bursaIdx = ILLER.findIndex(p => p.name === "Bursa");
if (bursaIdx >= 0) ilSec.value = bursaIdx;
ilceleriDoldur();
if (bursaIdx >= 0) {
document.getElementById("ilceSec").value = "İnegöl";
verileriYukle();
}
ilSec.addEventListener("change", ilceleriDoldur);
document.getElementById("ilceSec").addEventListener("change", verileriYukle);
document.getElementById("miktarInput").addEventListener("input", hesapla);
document.getElementById("birimSec").addEventListener("change", hesapla);
const audio = document.getElementById("radyoAudio");
const rBtn = document.getElementById("radyoBtn");
const DIREKT_URL = [
"powerapp.com.tr",
"powerapp.com.tr",
"powerapp.com.tr",
"radyofenomen.com",
"radyofenomen.com",
"streamtheworld.com",
"streamtheworld.com",
"streamtheworld.com",
"streamtheworld.com",
"turkhosted.com",
"showradyo.com.tr"
];
let yedekDenendi = false;
function radyoCal() {
const id = parseInt(document.getElementById("radyoSec").value) || 0;
yedekDenendi = false;
rBtn.textContent = "⏳ Bağlanıyor...";
audio.src = DIREKT_URL[id];
audio.play().then(() => { rBtn.textContent = "⏸ Durdur"; }).catch(() => {
audio.src = "/radyo?id=" + id + "&t=" + Date.now();
audio.play().then(() => { rBtn.textContent = "⏸ Durdur"; }).catch(() => { rBtn.textContent = "▶ Çal"; });
});
}
audio.onerror = () => {
const id = parseInt(document.getElementById("radyoSec").value) || 0;
if (!yedekDenendi) {
yedekDenendi = true;
audio.src = "/radyo?id=" + id + "&t=" + Date.now();
audio.play().then(() => { rBtn.textContent = "⏸ Durdur"; }).catch(() => { rBtn.textContent = "▶ Çal"; });
}
};
rBtn.addEventListener("click", () => {
if (audio.paused) { radyoCal(); spikerKonus(); }
else { audio.pause(); rBtn.textContent = "▶ Çal"; }
});
document.getElementById("radyoSec").addEventListener("change", () => { radyoCal(); });
document.getElementById("spikerBtn").addEventListener("click", spikerKonus);
let ilkDokunus = false;
document.addEventListener("pointerdown", () => {
if (!ilkDokunus) {
ilkDokunus = true;
if (document.getElementById("otoSpiker").checked) spikerKonus();
}
}, { once: true });
}
(function(){
const MEYVELER = [
{ikon:"🍎", renk:"#ef4444"},{ikon:"🍌", renk:"#facc15"},{ikon:"🍊", renk:"#f97316"},
{ikon:"🍉", renk:"#22c55e"},{ikon:"🍇", renk:"#a855f7"},{ikon:"🍓", renk:"#fb7185"},
{ikon:"🍋", renk:"#fde047"},{ikon:"🍒", renk:"#e11d48"}
];
function patlamaSesi(){
try{
const ctx = new (window.AudioContext || window.webkitAudioContext)();
const o = ctx.createOscillator(), g = ctx.createGain();
o.type = "triangle";
o.frequency.setValueAtTime(320, ctx.currentTime);
o.frequency.exponentialRampToValueAtTime(55, ctx.currentTime + 0.14);
g.gain.setValueAtTime(0.25, ctx.currentTime);
g.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.15);
o.connect(g); g.connect(ctx.destination);
o.start(); o.stop(ctx.currentTime + 0.15);
}catch(e){}
}
function patlat(x, y, renk){
patlamaSesi();
for(let i=0;i<18;i++){
const p = document.createElement("div");
p.className = "parcacik";
p.style.left = x + "px"; p.style.top = y + "px";
p.style.background = renk; p.style.boxShadow = "0 0 10px " + renk;
document.body.appendChild(p);
const aci = (Math.PI * 2 * i) / 18, hiz = 45 + Math.random() * 65;
p.animate([{transform:"translate(0,0) scale(1.2)",opacity:1},{transform:translate(${Math.cos(aci)*hiz}px,${Math.sin(aci)*hiz}px) scale(0.1),opacity:0}],{duration:520,easing:"ease-out"}).onfinish = () => p.remove();
}
}
setInterval(() => {
const m = MEYVELER[Math.floor(Math.random()*MEYVELER.length)];
const el = document.createElement("div");
el.className = "meyve-item"; el.textContent = m.ikon;
el.style.left = (4 + Math.random()*90) + "vw";
document.body.appendChild(el);
const anim = el.animate([{transform:"translateY(0) rotate(0deg)"},{transform:translateY(${window.innerHeight+100}px) rotate(${Math.random()>0.5?360:-360}deg)}],{duration:5500+Math.random()*3500,easing:"linear"});
anim.onfinish = () => el.remove();
el.addEventListener("pointerdown", (ev) => {
ev.stopPropagation();
const r = el.getBoundingClientRect();
patlat(r.left + r.width/2, r.top + r.height/2, m.renk);
el.remove();
});
}, 1300);
})();
if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js").catch(()=>{});
baslat();


"""
if __name__ == "__main__":
    print(f"Sunucu {PORT} portunda baslatildi...")
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
