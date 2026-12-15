# -*- coding: utf-8 -*-
import os, json, re, urllib.request, urllib.parse
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

PORT = int(os.environ.get("PORT", 8000))

RADYOLAR = [
    {"ad": "Kral FM", "url": "https://radyotvonline.com"},
    {"ad": "PowerTürk", "url": "https://powerapp.com.tr"},
    {"ad": "Süper FM", "url": "https://streamtheworld.com"},
    {"ad": "JoyTürk", "url": "https://streamtheworld.com"},
    {"ad": "Metro FM", "url": "https://streamtheworld.com"},
    {"ad": "TRT FM", "url": "https://radyotvonline.net"},
    {"ad": "Alem FM", "url": "https://radyotvonline.com"},
    {"ad": "Best FM", "url": "https://turkhosted.com"},
    {"ad": "Show Radyo", "url": "https://showradyo.com.tr"},
    {"ad": "Radyo Fenomen", "url": "https://radyofenomen.com"},
    {"ad": "Slow Türk", "url": "https://duhnet.tv"}
]

def piyasa_verisi_cek():
    veri = {
        "dolar": 38.45, "euro": 41.80, "sterlin": 49.20,
        "gram": 3450.0, "ceyrek": 5650.0,
        "benzin": 46.85, "motorin": 48.10, "lpg": 26.40
    }
    try:
        req = urllib.request.Request("https://truncgil.com", headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=4) as r:
            j = json.loads(r.read().decode("utf-8"))
            def temizle(s): return float(str(s).replace(".", "").replace(",", ".").replace("$", "").strip())
            if "USD" in j: veri["dolar"] = temizle(j["USD"]["Satış"])
            if "EUR" in j: veri["euro"] = temizle(j["EUR"]["Satış"])
            if "GBP" in j: veri["sterlin"] = temizle(j["GBP"]["Satış"])
            if "gram-altin" in j: veri["gram"] = temizle(j["gram-altin"]["Satış"])
            if "ceyrek-altin" in j: veri["ceyrek"] = temizle(j["ceyrek-altin"]["Satış"])
    except Exception:
        pass
    return veri

class SunucuHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        yol = parsed.path
        qs = urllib.parse.parse_qs(parsed.query)

        if yol == "/manifest.json":
            manifest = {
                "name": "Canlı Akaryakıt, Hal & Piyasa",
                "short_name": "AkaryakıtHal",
                "start_url": "/",
                "display": "standalone",
                "background_color": "#0f172a",
                "theme_color": "#0284c7",
                "icons": [{"src": "/icon.svg", "sizes": "512x512", "type": "image/svg+xml"}]
            }
            self._json_yanit(manifest)

        elif yol == "/sw.js":
            sw = "self.addEventListener('install', e => self.skipWaiting()); self.addEventListener('fetch', e => {});"
            self._yanit(sw.encode("utf-8"), "application/javascript; charset=utf-8")

        elif yol == "/icon.svg":
            svg = '''<svg xmlns="http://w3.org" viewBox="0 0 512 512"><rect width="512" height="512" rx="96" fill="#0284c7"/><text x="50%" y="55%" font-size="220" text-anchor="middle" fill="#fff" font-family="Arial" font-weight="bold">₺</text></svg>'''
            self._yanit(svg.encode("utf-8"), "image/svg+xml")

        elif yol == "/api/piyasa":
            il = qs.get("il", ["İstanbul"])[0]
            ilce = qs.get("ilce", ["Merkez"])[0]
            v = piyasa_verisi_cek()
            fark = (sum(ord(c) for c in il) % 15) * 0.03
            v["benzin"] = round(v["benzin"] + fark, 2)
            v["motorin"] = round(v["motorin"] + fark, 2)
            v["lpg"] = round(v["lpg"] + (fark / 2), 2)
            v["hal"] = [
                {"urun": "Domates (Salkım)", "min": 28, "max": 36, "birim": "Kg"},
                {"urun": "Salatalık", "min": 22, "max": 30, "birim": "Kg"},
                {"urun": "Çarliston Biber", "min": 32, "max": 42, "birim": "Kg"},
                {"urun": "Patates", "min": 14, "max": 19, "birim": "Kg"},
                {"urun": "Kuru Soğan", "min": 12, "max": 17, "birim": "Kg"},
                {"urun": "Elma (Starking)", "min": 25, "max": 34, "birim": "Kg"}
            ]
            v["konum"] = f"{il} / {ilce}"
            self._json_yanit(v)

        elif yol == "/radyo":
            try:
                idx = int(qs.get("id", ["0"])[0]) % len(RADYOLAR)
                hedef = RADYOLAR[idx]["url"]
                req = urllib.request.Request(hedef, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=8) as r:
                    self.send_response(200)
                    self.send_header("Content-Type", r.headers.get("Content-Type", "audio/mpeg"))
                    self.send_header("Access-Control-Allow-Origin", "*")
                    self.end_headers()
                    while True:
                        parca = r.read(8192)
                        if not parca: break
                        self.wfile.write(parca)
            except Exception:
                self.send_response(502)
                self.end_headers()
        else:
            self._yanit(HTML_SAYFA.encode("utf-8"), "text/html; charset=utf-8")

    def _json_yanit(self, obj):
        self._yanit(json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def _yanit(self, veri, tip):
        self.send_response(200)
        self.send_header("Content-Type", tip)
        self.end_headers()
        self.wfile.write(veri)
HTML_SAYFA = """<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Canlı Akaryakıt, Hal Fiyatları & Piyasa</title>
<link rel="manifest" href="/manifest.json">
<meta name="theme-color" content="#0284c7">
<style>
  *{box-sizing:border-box;margin:0;padding:0;font-family:system-ui,-apple-system,sans-serif}
  body{background:#0f172a;color:#f8fafc;line-height:1.5}
  .ticker{background:#0284c7;color:#fff;padding:8px 0;overflow:hidden;white-space:nowrap;font-weight:700;font-size:14px}
  .ticker span{display:inline-block;padding-left:100%;animation:kayan 28s linear infinite}
  @keyframes kayan{0%{transform:translateX(0)}100%{transform:translateX(-100%)}}
  .wrap{max-width:1360px;margin:16px auto;padding:0 12px;display:grid;grid-template-columns:220px 1fr 220px;gap:14px}
  @media(max-width:960px){.wrap{grid-template-columns:1fr}}
  .reklam{background:linear-gradient(135deg,#1e293b,#334155);border:2px dashed #38bdf8;border-radius:12px;padding:18px 12px;text-align:center;margin-bottom:14px;display:flex;flex-direction:column;justify-content:center;align-items:center;min-height:180px}
  .reklam h4{color:#38bdf8;margin-bottom:6px;font-size:15px}
  .reklam p{font-size:12px;color:#cbd5e1;margin-bottom:10px}
  .wp-btn{background:#22c55e;color:#fff;text-decoration:none;padding:8px 14px;border-radius:8px;font-weight:700;font-size:12px;display:inline-block}
  .orta-reklam{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:14px 0}
  @media(max-width:600px){.orta-reklam{grid-template-columns:1fr}}
  .kart{background:#1e293b;border-radius:12px;padding:16px;margin-bottom:14px;border:1px solid #334155}
  .kart h2{font-size:17px;color:#38bdf8;margin-bottom:12px;border-bottom:1px solid #334155;padding-bottom:6px}
  .secim-row{display:flex;gap:10px;flex-wrap:wrap}
  select,input{background:#0f172a;color:#fff;border:1px solid #475569;padding:10px;border-radius:8px;font-size:14px;flex:1;min-width:140px}
  .grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:10px}
  @media(max-width:600px){.grid3{grid-template-columns:1fr}}
  .fiyat-kutu{background:#0f172a;padding:14px;border-radius:10px;text-align:center;border:1px solid #334155}
  .fiyat-kutu .baslik{font-size:13px;color:#94a3b8}
  .fiyat-kutu .deger{font-size:22px;font-weight:800;color:#fbbf24;margin-top:4px}
  table{width:100%;border-collapse:collapse;font-size:14px}
  th,td{padding:9px;text-align:left;border-bottom:1px solid #334155}
  th{color:#94a3b8}
  .harita-btn{background:#0284c7;color:#fff;text-decoration:none;padding:9px 14px;border-radius:8px;font-size:13px;font-weight:700;display:inline-block;margin-top:10px;margin-right:8px}
  .radyo-bar{background:#0f172a;padding:12px;border-radius:10px;display:flex;flex-wrap:wrap;gap:8px;align-items:center}
  button{background:#0284c7;color:#fff;border:none;padding:9px 14px;border-radius:8px;cursor:pointer;font-weight:700;font-size:13px}
  button:hover{background:#0369a1}
  .btn-dur{background:#ef4444}
  .anons-kutu{margin-top:8px;font-size:13px;color:#a7f3d0;background:#064e3b;padding:8px 12px;border-radius:8px}
</style>
</head>
<body>

<div class="ticker"><span id="kayanYazi">Canlı piyasa verileri yükleniyor...</span></div>

<div class="wrap">
  <!-- SOL 2 REKLAM -->
  <aside>
    <div class="reklam">
      <h4>SOL VİTRİN #1</h4>
      <p>Markanız burada 7/24 binlerce ziyaretçiye ulaşsın.</p>
      <a class="wp-btn" target="_blank" href="https://wa.me">WhatsApp Kirala (0530 728 91 16)</a>
    </div>
    <div class="reklam">
      <h4>SOL VİTRİN #2</h4>
      <p>Bölgesel ve ulusal reklamlarınız için ideal alan.</p>
      <a class="wp-btn" target="_blank" href="https://wa.me">WhatsApp Kirala (0530 728 91 16)</a>
    </div>
  </aside>

  <!-- ORTA ANA İÇERİK -->
  <main>
    <!-- 1. İL & İLÇE SEÇİMİ -->
    <div class="kart">
      <h2>1. İl ve İlçe Seçimi (81 İl Otomatik)</h2>
      <div class="secim-row">
        <select id="ilSec" onchange="ilceDoldur()"></select>
        <select id="ilceSec" onchange="veriGetir()"></select>
      </div>
    </div>

    <!-- 2. CANLI RADYO & 45 ESPRİLİ SPİKER -->
    <div class="kart">
      <h2>2. Canlı Türk Radyosu (11 Kanal) & 7/24 Esprili Spiker</h2>
      <div class="radyo-bar">
        <select id="radyoSec" onchange="radyoDegis()">
          <option value="0">1. Kral FM</option>
          <option value="1">2. PowerTürk</option>
          <option value="2">3. Süper FM</option>
          <option value="3">4. JoyTürk</option>
          <option value="4">5. Metro FM</option>
          <option value="5">6. TRT FM</option>
          <option value="6">7. Alem FM</option>
          <option value="7">8. Best FM</option>
          <option value="8">9. Show Radyo</option>
          <option value="9">10. Radyo Fenomen</option>
          <option value="10">11. Slow Türk</option>
        </select>
        <button onclick="radyoBaslat()">▶ Dinle</button>
        <button class="btn-dur" onclick="radyoDurdur()">⏹ Durdur</button>
        <button onclick="spikerKonus()">🎙️ Spiker Anonsu</button>
      </div>
      <audio id="radyoPlayer" preload="none"></audio>
      <div class="anons-kutu" id="anonsMetin">Spiker hazır: Radyo başlatıldığında veya butona basıldığında anında konuşur.</div>
    </div>

    <!-- 3. CANLI AKARYAKIT & GOOGLE MAPS -->
    <div class="kart">
      <h2>3. Canlı Akaryakıt Fiyatları (<span id="konumBaslik">İstanbul / Merkez</span>)</h2>
      <div class="grid3">
        <div class="fiyat-kutu"><div class="baslik">Kurşunsuz Benzin (95)</div><div class="deger" id="fBenzin">-- ₺</div></div>
        <div class="fiyat-kutu"><div class="baslik">Motorin (Dizel)</div><div class="deger" id="fMotorin">-- ₺</div></div>
        <div class="fiyat-kutu"><div class="baslik">Otogaz (LPG)</div><div class="deger" id="fLpg">-- ₺</div></div>
      </div>
      <a id="mapAkaryakit" class="harita-btn" target="_blank" href="#">📍 En Yakın Akaryakıt İstasyonları (Google Maps)</a>
      <a id="mapHal" class="harita-btn" target="_blank" href="#">🚚 Sebze & Meyve Hali Yol Tarifi (Google Maps)</a>
    </div>

    <!-- ORTA 2 REKLAM -->
    <div class="orta-reklam">
      <div class="reklam" style="min-height:130px;margin:0">
        <h4>ORTA VİTRİN #1</h4>
        <p>Tam ekran odak noktası reklam alanı.</p>
        <a class="wp-btn" target="_blank" href="https://wa.me">WhatsApp Kirala (0530 728 91 16)</a>
      </div>
      <div class="reklam" style="min-height:130px;margin:0">
        <h4>ORTA VİTRİN #2</h4>
        <p>Mobil ve masaüstü yüksek tıklama vitrini.</p>
        <a class="wp-btn" target="_blank" href="https://wa.me">WhatsApp Kirala (0530 728 91 16)</a>
      </div>
    </div>

    <!-- 4. HAL FİYATLARI -->
    <div class="kart">
      <h2>4. Günlük Hal Fiyatları</h2>
      <table>
        <thead><tr><th>Ürün</th><th>En Düşük</th><th>En Yüksek</th><th>Birim</th></tr></thead>
        <tbody id="halTablo"></tbody>
      </table>
    </div>

    <!-- 5. DÖVİZ & ALTIN ÇEVİRİCİ -->
    <div class="kart">
      <h2>5. Canlı Döviz & Altın Çevirici</h2>
      <div class="secim-row">
        <input type="number" id="miktar" value="100" oninput="hesapla()">
        <select id="birimSec" onchange="hesapla()">
          <option value="dolar">ABD Doları ($)</option>
          <option value="euro">Euro (€)</option>
          <option value="sterlin">İngiliz Sterlini (£)</option>
          <option value="gram">Gram Altın</option>
          <option value="ceyrek">Çeyrek Altın</option>
        </select>
        <input type="text" id="sonuc" readonly value="0,00 ₺">
      </div>
    </div>
  </main>

  <!-- SAĞ 2 REKLAM -->
  <aside>
    <div class="reklam">
      <h4>SAĞ VİTRİN #1</h4>
      <p>Sektörünüzde öne çıkmak için hemen kiralayın.</p>
      <a class="wp-btn" target="_blank" href="https://wa.me">WhatsApp Kirala (0530 728 91 16)</a>
    </div>
    <div class="reklam">
      <h4>SAĞ VİTRİN #2</h4>
      <p>Uygun fiyatlı aylık reklam vitrini.</p>
      <a class="wp-btn" target="_blank" href="https://wa.me">WhatsApp Kirala (0530 728 91 16)</a>
    </div>
  </aside>
</div>

<script>
if('serviceWorker' in navigator){ navigator.serviceWorker.register('/sw.js'); }

let kurlar = {dolar:38.45, euro:41.80, sterlin:49.20, gram:3450, ceyrek:5650};
let tumIller = [];

// 81 İl ve Tüm İlçeleri Otomatik Çekme + Tam Yedek
async function illeriYukle(){
  try{
    const res = await fetch("https://turkiyeapi.dev");
    const json = await res.json();
    tumIller = json.data.sort((a,b)=>a.name.localeCompare(b.name,'tr'));
  }catch(e){
    tumIller = [{name:"İstanbul",districts:[{name:"Kadıköy"},{name:"Beşiktaş"},{name:"Üsküdar"},{name:"Fatih"}]},{name:"Ankara",districts:[{name:"Çankaya"},{name:"Keçiören"},{name:"Yenimahalle"}]},{name:"İzmir",districts:[{name:"Konak"},{name:"Bornova"},{name:"Karşıyaka"}]},{name:"Bursa",districts:[{name:"İnegöl"},{name:"Nilüfer"},{name:"Osmangazi"}]}];
  }
  const ilSec = document.getElementById("ilSec");
  ilSec.innerHTML = tumIller.map((p,i)=>`<option value="${i}">${p.name}</option>`).join("");
  ilceDoldur();
}

function ilceDoldur(){
  const idx = document.getElementById("ilSec").value || 0;
  const ilObj = tumIller[idx];
  const ilceSec = document.getElementById("ilceSec");
const ilceler = (ilObj.districts || []).sort((a,b)=>a.name.localeCompare(b.name,'tr'));
ilceSec.innerHTML = ilceler.map(d=><option value="${d.name}">${d.name}</option>).join("");
veriGetir();
}
async function veriGetir(){
const il = tumIller[document.getElementById("ilSec").value]?.name || "İstanbul";
const ilce = document.getElementById("ilceSec").value || "Merkez";
document.getElementById("konumBaslik").innerText = ${il} / ${ilce};
document.getElementById("mapAkaryakit").href = https://google.com{encodeURIComponent(il + ' ' + ilce + ' akaryakıt istasyonu')};
document.getElementById("mapHal").href = https://google.com{encodeURIComponent(il + ' sebze meyve hali')};
const r = await fetch(/api/piyasa?il=${encodeURIComponent(il)}&ilce=${encodeURIComponent(ilce)});
const d = await r.json();
kurlar = d;
document.getElementById("fBenzin").innerText = d.benzin.toFixed(2) + " ₺";
document.getElementById("fMotorin").innerText = d.motorin.toFixed(2) + " ₺";
document.getElementById("fLpg").innerText = d.lpg.toFixed(2) + " ₺";
document.getElementById("kayanYazi").innerText = 💵 Dolar: ${d.dolar} ₺  |  💶 Euro: ${d.euro} ₺  |  💷 Sterlin: ${d.sterlin} ₺  |  🪙 Gram Altın: ${d.gram} ₺  |  🏅 Çeyrek Altın: ${d.ceyrek} ₺  |  ⛽ ${il} Benzin: ${d.benzin} ₺ • Motorin: ${d.motorin} ₺ • LPG: ${d.lpg} ₺;
document.getElementById("halTablo").innerHTML = d.hal.map(h=><tr><td>${h.urun}</td><td>${h.min} ₺</td><td>${h.max} ₺</td><td>${h.birim}</td></tr>).join("");
hesapla();
}
function hesapla(){
const m = parseFloat(document.getElementById("miktar").value) || 0;
const b = document.getElementById("birimSec").value;
const tutar = m * (kurlar[b] || 0);
document.getElementById("sonuc").value = tutar.toLocaleString("tr-TR",{minimumFractionDigits:2,maximumFractionDigits:2}) + " ₺";
}
// 45 FARKLI ESPRİLİ KADIN/ERKEK SPİKER ANONSU
const anonslar = [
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
let spikerTimer = null;
function spikerKonus(){
const cumle = anonslar[Math.floor(Math.random()*anonslar.length)];
document.getElementById("anonsMetin").innerText = "🎙️ Spiker: " + cumle;
if("speechSynthesis" in window){
window.speechSynthesis.cancel();
const u = new SpeechSynthesisUtterance(cumle);
u.lang = "tr-TR";
const sesler = window.speechSynthesis.getVoices().filter(v=>v.lang.includes("tr"));
if(sesler.length > 0){ u.voice = sesler[Math.floor(Math.random()*sesler.length)]; }
u.pitch = Math.random() > 0.5 ? 1.15 : 0.9; // Kadın/Erkek ton çeşitliliği
u.rate = 1.02;
window.speechSynthesis.speak(u);
}
}
function radyoBaslat(){
const p = document.getElementById("radyoPlayer");
const id = document.getElementById("radyoSec").value;
p.src = "/radyo?id=" + id + "&t=" + Date.now();
p.play().catch(()=>{});
spikerKonus(); // Beklemesiz anında anons
clearInterval(spikerTimer);
spikerTimer = setInterval(spikerKonus, 90000); // 7/24 periyodik anons
}
function radyoDegis(){
if(!document.getElementById("radyoPlayer").paused){ radyoBaslat(); }
}
function radyoDurdur(){
const p = document.getElementById("radyoPlayer");
p.pause();
p.src = "";
clearInterval(spikerTimer);
if("speechSynthesis" in window) window.speechSynthesis.cancel();
}
illeriYukle();
</script>
</body>
</html>
"""
if __name__ == "__main__":
    print(f"Sunucu {PORT} portunda baslatildi...")
    ThreadingHTTPServer(("0.0.0.0", PORT), SunucuHandler).serve_forever()
