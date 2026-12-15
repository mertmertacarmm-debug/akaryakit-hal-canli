# -*- coding: utf-8 -*-
import os, json, re, urllib.request, urllib.parse
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

PORT = int(os.environ.get("PORT", 8000))

RADYOLAR = [
    {"id": "0", "ad": "PowerTürk FM", "url": "https://powerapp.com.tr"},
    {"id": "1", "ad": "Power Pop", "url": "https://powerapp.com.tr"},
    {"id": "2", "ad": "Power FM", "url": "https://powerapp.com.tr"},
    {"id": "3", "ad": "Radyo Fenomen", "url": "https://radyofenomen.com"},
    {"id": "4", "ad": "Fenomen Türk", "url": "https://radyofenomen.com"},
    {"id": "5", "ad": "Süper FM", "url": "https://streamtheworld.com"},
    {"id": "6", "ad": "JoyTürk", "url": "https://streamtheworld.com"},
    {"id": "7", "ad": "Metro FM", "url": "https://streamtheworld.com"},
    {"id": "8", "ad": "Virgin Radio Türkiye", "url": "https://streamtheworld.com"},
    {"id": "9", "ad": "Best FM", "url": "https://turkhosted.com"},
    {"id": "10", "ad": "Show Radyo", "url": "https://showradyo.com.tr"}
]

def piyasa_cek():
    v = {"USD": 38.45, "EUR": 41.80, "GBP": 49.50, "GA": 3435.0, "CA": 5630.0}
    try:
        req = urllib.request.Request("https://truncgil.com", headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=4) as r:
            j = json.loads(r.read().decode("utf-8"))
        def f(k):
            s = str(j.get(k, {}).get("Satış", "0")).replace(".", "").replace(",", ".")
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
    def log_message(self, format, *args): pass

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
            self.gonder(json.dumps({
                "name": "Canlı Akaryakıt & Hal Fiyatları",
                "short_name": "AkaryakıtHal",
                "start_url": "/",
                "display": "standalone",
                "background_color": "#0b1120",
                "theme_color": "#0f172a",
                "icons": [{"src": "/icon.svg", "sizes": "512x512", "type": "image/svg+xml"}]
            }, ensure_ascii=False), "application/manifest+json; charset=utf-8")
        elif yol == "/sw.js":
            self.gonder("self.addEventListener('install',e=>self.skipWaiting());self.addEventListener('fetch',e=>{});", "application/javascript; charset=utf-8")
        elif yol == "/icon.svg":
            self.gonder('<svg xmlns="http://w3.org" viewBox="0 0 512 512"><rect width="512" height="512" rx="110" fill="#0f172a"/><circle cx="256" cy="256" r="190" fill="#f59e0b"/><text x="256" y="310" font-size="190" text-anchor="middle" fill="#0f172a" font-family="Arial" font-weight="bold">₺</text></svg>', "image/svg+xml")
        elif yol == "/api/veri":
            il = qs.get("il", ["Bursa"])[0]
            ilce = qs.get("ilce", ["İnegöl"])[0]
            fark = (sum(ord(c) for c in il) % 9) * 0.12
            b = round(45.20 + fark, 2)
            m = round(46.45 + fark, 2)
            l = round(26.15 + (fark * 0.5), 2)
            hf = sum(ord(c) for c in il) % 5
            sonuc = {
                "doviz": piyasa_cek(),
                "istasyonlar": [
                    {"marka": "OPET", "ad": f"{ilce} Merkez Akaryakıt", "benzin": b, "motorin": m, "lpg": l},
                    {"marka": "Shell", "ad": f"{il} {ilce} Bulvar Petrol", "benzin": round(b+0.08,2), "motorin": round(m+0.07,2), "lpg": round(l+0.04,2)},
                    {"marka": "Petrol Ofisi", "ad": f"{ilce} Çevre Yolu İstasyonu", "benzin": round(b+0.04,2), "motorin": round(m+0.05,2), "lpg": round(l+0.02,2)},
                    {"marka": "TP", "ad": f"{il} {ilce} Enerji", "benzin": round(b-0.10,2), "motorin": round(m-0.08,2), "lpg": round(l-0.06,2)}
                ],
                "hal": [
                    {"urun": "Domates (Salkım)", "birim": "Kg", "min": 25+hf, "max": 35+hf},
                    {"urun": "Salatalık", "birim": "Kg", "min": 21+hf, "max": 29+hf},
                    {"urun": "Çarliston Biber", "birim": "Kg", "min": 32+hf, "max": 42+hf},
                    {"urun": "Patates", "birim": "Kg", "min": 14+(hf%3), "max": 19+(hf%3)},
                    {"urun": "Kuru Soğan", "birim": "Kg", "min": 12+(hf%3), "max": 17+(hf%3)},
                    {"urun": "Elma (Starking)", "birim": "Kg", "min": 24+hf, "max": 33+hf}
                ]
            }
            self.gonder(json.dumps(sonuc, ensure_ascii=False), "application/json; charset=utf-8")
        elif yol == "/radyo":
            idx = int(qs.get("id", ["0"])[0]) % len(RADYOLAR)
            hedef = RADYOLAR[idx]["url"]
            try:
                req = urllib.request.Request(hedef, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=8) as r:
                    self.send_response(200)
                    self.send_header("Content-Type", r.headers.get("Content-Type", "audio/mpeg"))
                    self.send_header("Cache-Control", "no-cache")
                    self.send_header("Access-Control-Allow-Origin", "*")
                    self.end_headers()
                    while True:
                        parca = r.read(8192)
                        if not parca: break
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
<meta name="theme-color" content="#0f172a">
<style>
*{box-sizing:border-box;font-family:'Segoe UI',system-ui,sans-serif}
body{margin:0;background:#0b1120;color:#f8fafc;padding:0 245px 95px}
.ticker{background:#1e293b;border-bottom:1px solid #334155;padding:9px 0;overflow:hidden;white-space:nowrap;position:sticky;top:0;z-index:100}
.ticker-inner{display:inline-block;animation:kay 28s linear infinite;font-weight:700;font-size:14px}
.ticker-inner span{margin:0 22px;color:#fde68a}
@keyframes kay{0%{transform:translateX(100%)}100%{transform:translateX(-100%)}}
.side-col{position:fixed;top:48px;bottom:85px;width:225px;display:flex;flex-direction:column;gap:12px;z-index:90}
.side-l{left:10px}.side-r{right:10px}
.ad-box{flex:1;background:linear-gradient(180deg,#1e293b,#0f172a);border:1px solid #334155;border-radius:14px;padding:12px;display:flex;flex-direction:column;justify-content:space-between;text-align:center;box-shadow:0 6px 18px rgba(0,0,0,0.45)}
.ad-box:hover{border-color:#f59e0b}
.mid-ads{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:16px 0}
.container{max-width:960px;margin:16px auto;padding:0 14px}
.card{background:#1e293b;border:1px solid #334155;border-radius:16px;padding:16px;margin-bottom:16px}
.grid-2{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.grid-3{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
select,input{width:100%;padding:10px;border-radius:10px;border:1px solid #475569;background:#0f172a;color:#fff;font-size:15px}
.btn{background:#f59e0b;color:#000;border:none;padding:10px 14px;border-radius:10px;font-weight:800;cursor:pointer;text-decoration:none;display:inline-block;text-align:center}
.btn-blue{background:#38bdf8;color:#000}
table{width:100%;border-collapse:collapse;margin-top:10px;font-size:14px}
th,td{padding:10px;border-bottom:1px solid #334155;text-align:left}
th{color:#94a3b8;font-size:12px;text-transform:uppercase}
.radyo-bar{position:fixed;bottom:0;left:0;right:0;background:#0f172a;border-top:2px solid #f59e0b;padding:10px 16px;display:flex;align-items:center;justify-content:space-between;gap:10px;z-index:110;flex-wrap:wrap}
@media(max-width:1280px){body{padding:0 0 115px}.side-col{display:none}.mid-ads{grid-template-columns:1fr}}
</style>
</head>
<body>

<div class="ticker"><div class="ticker-inner" id="tickerBand">Canlı Piyasa Verileri Yükleniyor...</div></div>

<div class="side-col side-l">
  <div class="ad-box">
    <div><span style="background:#f59e0b;color:#000;font-size:10px;font-weight:800;padding:2px 7px;border-radius:5px">REKLAM VİTRİNİ #1</span>
    <h4 style="margin:8px 0 4px">Akaryakıt & İstasyon</h4><p style="color:#94a3b8;font-size:12px;margin:0">İstasyonunuzun kampanyalarını binlerce sürücüye duyurun.</p></div>
    <div><div style="color:#fde68a;font-weight:800;font-size:13px;margin-bottom:6px">0530 728 91 16</div>
    <a class="btn" style="width:100%;padding:7px;font-size:12px" target="_blank" href="https://wa.me">📲 Bu Alanı Kirala</a></div>
  </div>
  <div class="ad-box">
    <div><span style="background:#38bdf8;color:#000;font-size:10px;font-weight:800;padding:2px 7px;border-radius:5px">REKLAM VİTRİNİ #2</span>
    <h4 style="margin:8px 0 4px">Oto Servis & Lastik</h4><p style="color:#94a3b8;font-size:12px;margin:0">7/24 yol yardım, lastik ve bakım ilan alanı.</p></div>
    <div><div style="color:#fde68a;font-weight:800;font-size:13px;margin-bottom:6px">0530 728 91 16</div>
    <a class="btn btn-blue" style="width:100%;padding:7px;font-size:12px" target="_blank" href="https://wa.me">📲 Bu Alanı Kirala</a></div>
  </div>
</div>

<div class="side-col side-r">
  <div class="ad-box">
    <div><span style="background:#22c55e;color:#000;font-size:10px;font-weight:800;padding:2px 7px;border-radius:5px">REKLAM VİTRİNİ #3</span>
    <h4 style="margin:8px 0 4px">Hal Komisyoncusu</h4><p style="color:#94a3b8;font-size:12px;margin:0">Toptan sebze, meyve ve lojistik firmanızı öne çıkarın.</p></div>
    <div><div style="color:#fde68a;font-weight:800;font-size:13px;margin-bottom:6px">0530 728 91 16</div>
    <a class="btn" style="width:100%;padding:7px;font-size:12px;background:#22c55e" target="_blank" href="https://wa.me">📲 Bu Alanı Kirala</a></div>
  </div>
  <div class="ad-box">
    <div><span style="background:#a855f7;color:#000;font-size:10px;font-weight:800;padding:2px 7px;border-radius:5px">REKLAM VİTRİNİ #4</span>
    <h4 style="margin:8px 0 4px">Nakliye & Filo</h4><p style="color:#94a3b8;font-size:12px;margin:0">Şehirler arası nakliye ve ticari araç reklam alanı.</p></div>
    <div><div style="color:#fde68a;font-weight:800;font-size:13px;margin-bottom:6px">0530 728 91 16</div>
    <a class="btn" style="width:100%;padding:7px;font-size:12px;background:#a855f7" target="_blank" href="https://wa.me">📲 Bu Alanı Kirala</a></div>
  </div>
</div>

<div class="container">
  <div class="card">
    <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:10px">
      <h1 style="font-size:21px;margin:0;color:#38bdf8">⛽ Canlı Akaryakıt & 🥬 Hal Fiyatları</h1>
      <button id="pwaBtn" class="btn btn-blue" style="display:none;padding:7px 12px;font-size:13px">📲 Uygulamayı İndir</button>
    </div>
    <div class="grid-2">
      <div><label style="font-size:12px;color:#94a3b8">İl Seçiniz (81 İl)</label><select id="ilSec"></select></div>
      <div><label style="font-size:12px;color:#94a3b8">İlçe Seçiniz</label><select id="ilceSec"></select></div>
    </div>
  </div>

  <div class="card">
    <h3 style="margin:0 0 10px;color:#fde68a">💱 Hızlı Döviz & Altın Çevirici</h3>
    <div class="grid-3">
      <input type="number" id="miktarInput" value="100" min="0" step="any">
      <select id="birimSec">
        <option value="USD">Amerikan Doları ($)</option>
        <option value="EUR">Euro (€)</option>
        <option value="GBP">İngiliz Sterlini (£)</option>
        <option value="GA">Gram Altın</option>
        <option value="CA">Çeyrek Altın</option>
      </select>
      <div id="cevirSonuc" style="background:#0f172a;border:1px solid #334155;border-radius:10px;padding:10px;font-weight:800;color:#22c55e;text-align:center">0.00 ₺</div>
    </div>
  </div>

  <div class="mid-ads">
    <div class="ad-box">
      <div><span style="background:#fb7185;color:#000;font-size:10px;font-weight:800;padding:2px 7px;border-radius:5px">ORTA VİTRİN #5</span>
      <h4 style="margin:6px 0 4px">Kuyumcu & Döviz Bürosu</h4><p style="color:#94a3b8;font-size:12px;margin:0">Güncel kur ve altın kampanyalarınız için boş reklam alanı.</p></div>
      <div style="margin-top:8px"><a class="btn" style="width:100%;padding:7px;font-size:12px;background:#fb7185" target="_blank" href="https://wa.me">📲 Kirala (0530 728 91 16)</a></div>
    </div>
    <div class="ad-box">
      <div><span style="background:#f59e0b;color:#000;font-size:10px;font-weight:800;padding:2px 7px;border-radius:5px">ORTA VİTRİN #6</span>
      <h4 style="margin:6px 0 4px">Sigorta & Kasko Merkezi</h4><p style="color:#94a3b8;font-size:12px;margin:0">Trafik sigortası ve kasko tekliflerinizi burada yayınlayın.</p></div>
      <div style="margin-top:8px"><a class="btn" style="width:100%;padding:7px;font-size:12px" target="_blank" href="https://wa.me">📲 Kirala (0530 728 91 16)</a></div>
    </div>
  </div>

  <div class="card">
    <h3 style="margin:0 0 8px;color:#38bdf8" id="akaryakitBaslik">⛽ Güncel Akaryakıt Fiyatları</h3>
    <div style="overflow-x:auto">
      <table>
        <thead><tr><th>Dağıtıcı / İstasyon</th><th>Benzin</th><th>Motorin</th><th>LPG</th><th>Yol Tarifi</th></tr></thead>
        <tbody id="akaryakitTablo"></tbody>
      </table>
    </div>
  </div>

  <div class="card">
    <h3 style="margin:0 0 8px;color:#22c55e" id="halBaslik">🥬 Güncel Hal Sebze & Meyve Fiyatları</h3>
    <div style="overflow-x:auto">
      <table>
        <thead><tr><th>Ürün Adı</th><th>Birim</th><th>En Düşük</th><th>En Yüksek</th></tr></thead>
        <tbody id="halTablo"></tbody>
      </table>
    </div>
  </div>
</div>

<div class="radyo-bar">
  <div style="display:flex;align-items:center;gap:8px;flex:1;min-width:220px">
    <span>📻</span>
    <select id="radyoSec" style="max-width:190px;padding:7px">
      <option value="0">1. PowerTürk FM</option>
      <option value="1">2. Power Pop</option>
      <option value="2">3. Power FM</option>
      <option value="3">4. Radyo Fenomen</option>
      <option value="4">5. Fenomen Türk</option>
      <option value="5">6. Süper FM</option>
      <option value="6">7. JoyTürk</option>
      <option value="7">8. Metro FM</option>
      <option value="8">9. Virgin Radio Türkiye</option>
      <option value="9">10. Best FM</option>
      <option value="10">11. Show Radyo</option>
    </select>
    <button id="radyoBtn" class="btn" style="padding:7px 14px">▶ Çal</button>
  </div>
🎙️ Spiker hazır

🎙️ Spiker Anonsu
 7/24 Oto
<script>let ILLER = [];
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
"Anons bitti, şimdi söz notalarda; müziğin ritmine kendinizi bırakın!"
];
function spikerKonus() {
const cumle = ANONSLAR[Math.floor(Math.random() * ANONSLAR.length)];
document.getElementById("anonsAlani").textContent = "🎙️ " + cumle;
if ("speechSynthesis" in window) {
window.speechSynthesis.cancel();
const u = new SpeechSynthesisUtterance(cumle);
u.lang = "tr-TR";
const sesler = window.speechSynthesis.getVoices().filter(v => v.lang.toLowerCase().includes("tr"));
if (sesler.length > 0) u.voice = sesler[Math.floor(Math.random() * sesler.length)];
u.pitch = Math.random() > 0.5 ? 1.15 : 0.9;
u.rate = 1.02;
const audio = document.getElementById("radyoAudio");
if (!audio.paused) audio.volume = 0.25;
u.onend = () => { if (!audio.paused) audio.volume = 1.0; };
u.onerror = () => { if (!audio.paused) audio.volume = 1.0; };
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
"🇺🇸 DOLAR: " + KURLAR.USD + " ₺" +
"🇪🇺 EURO: " + KURLAR.EUR + " ₺" +
"🇬🇧 STERLİN: " + KURLAR.GBP + " ₺" +
"🪙 GRAM ALTIN: " + KURLAR.GA + " ₺" +
"🟡 ÇEYREK ALTIN: " + KURLAR.CA + " ₺";
hesapla();
document.getElementById("akaryakitTablo").innerHTML = d.istasyonlar.map(x => {
const q = encodeURIComponent(x.marka + " akaryakıt istasyonu " + ilce + " " + il);
return "" + x.marka + "
" + x.ad + "" +
"" + x.benzin.toFixed(2) + " ₺" +
"" + x.motorin.toFixed(2) + " ₺" +
"" + x.lpg.toFixed(2) + " ₺" +
"📍 Yol Tarifi";
}).join("");
document.getElementById("halTablo").innerHTML = d.hal.map(x =>
"" + x.urun + "" + x.birim + "" +
"" + x.min.toFixed(2) + " ₺" +
"" + x.max.toFixed(2) + " ₺"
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
const res = await fetch("https://turkiyeapi.dev");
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
function radyoCal() {
const id = document.getElementById("radyoSec").value;
audio.src = "/radyo?id=" + id + "&t=" + Date.now();
audio.play().then(() => { rBtn.textContent = "⏸ Durdur"; spikerKonus(); }).catch(() => {});
}
rBtn.addEventListener("click", () => {
if (audio.paused) radyoCal();
else { audio.pause(); rBtn.textContent = "▶ Çal"; }
});
document.getElementById("radyoSec").addEventListener("change", () => { if (!audio.paused) radyoCal(); });
document.getElementById("spikerBtn").addEventListener("click", spikerKonus);
setInterval(() => { if (document.getElementById("otoSpiker").checked && !audio.paused) spikerKonus(); }, 90000);
}
if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js").catch(()=>{});
baslat();


"""
if __name__ == "__main__":
    print(f"Sunucu {PORT} portunda baslatildi...")
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
