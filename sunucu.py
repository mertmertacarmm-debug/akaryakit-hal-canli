# -*- coding: utf-8 -*-
import os, json, re, urllib.request, urllib.parse
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

PORT = int(os.environ.get("PORT", 8000))

RADYOLAR = [
    {"id": "0", "ad": "PowerTurk FM", "url": "https://" + "listen." + "powerapp.com.tr/powerturk/mpeg/icecast.audio"},
    {"id": "1", "ad": "Power Pop", "url": "https://" + "listen." + "powerapp.com.tr/powerpop/mpeg/icecast.audio"},
    {"id": "2", "ad": "Power FM", "url": "https://" + "listen." + "powerapp.com.tr/powerfm/mpeg/icecast.audio"},
    {"id": "3", "ad": "Radyo Fenomen", "url": "https://" + "listen." + "https://radyofenomen.com"},
    {"id": "4", "ad": "Fenomen Turk", "url": "https://" + "listen." + "https://radyofenomen.com"},
    {"id": "5", "ad": "Super FM", "url": "https://" + "playerservices." + "https://streamtheworld.com"},
    {"id": "6", "ad": "JoyTurk", "url": "https://" + "playerservices." + "https://streamtheworld.com"},
    {"id": "7", "ad": "Metro FM", "url": "https://" + "playerservices." + "https://streamtheworld.com"},
    {"id": "8", "ad": "Virgin Radio", "url": "https://" + "playerservices." + "https://streamtheworld.com"},
    {"id": "9", "ad": "Best FM", "url": "https://" + "bestfm." + "https://turkhosted.com"},
    {"id": "10", "ad": "Show Radyo", "url": "https://" + "windows." + "showradyo.com.tr/;stream.mp3"}
]
ILLER_TAM = {
  "Adana": ["Aladağ","Ceyhan","Çukurova","Feke","İmamoğlu","Karaisalı","Karataş","Kozan","Pozantı","Saimbeyli","Sarıçam","Seyhan","Tufanbeyli","Yumurtalık","Yüreğir"],
  "Adıyaman": ["Besni","Çelikhan","Gerger","Gölbaşı","Kahta","Merkez","Samsat","Sincik","Tut"],
  "Afyonkarahisar": ["Başmakçı","Bayat","Bolvadin","Çay","Çobanlar","Dazkırı","Dinar","Emirdağ","Evciler","Hocalar","İhsaniye","İscehisar","Kızılören","Merkez","Sandıklı","Sinanpaşa","Sultandağı","Şuhut"],
  "Ağrı": ["Diyadin","Doğubayazıt","Eleşkirt","Hamur","Merkez","Patnos","Taşlıçay","Tutak"],
  "Aksaray": ["Ağaçören","Eskil","Gülağaç","Güzelyurt","Merkez","Ortaköy","Sarıyahşi","Sultanhanı"],
  "Amasya": ["Göynücek","Gümüşhacıköy","Hamamözü","Merkez","Merzifon","Suluova","Taşova"],
  "Ankara": ["Akyurt","Altındağ","Ayaş","Bala","Beypazarı","Çamlıdere","Çankaya","Çubuk","Elmadağ","Etimesgut","Evren","Gölbaşı","Güdül","Haymana","Kahramankazan","Kalecik","Keçiören","Kızılcahamam","Mamak","Nallıhan","Polatlı","Pursaklar","Sincan","Şereflikoçhisar","Yenimahalle"],
  "Antalya": ["Akseki","Aksu","Alanya","Demre","Döşemealtı","Elmalı","Finike","Gazipaşa","Gündoğmuş","İbradı","Kaş","Kemer","Kepez","Konyaaltı","Korkuteli","Kumluca","Manavgat","Muratpaşa","Serik"],
  "Ardahan": ["Çıldır","Damal","Göle","Hanak","Merkez","Posof"],
  "Artvin": ["Ardanuç","Arhavi","Borçka","Hopa","Kemalpaşa","Merkez","Murgul","Şavşat","Yusufeli"],
  "Aydın": ["Bozdoğan","Buharkent","Çine","Didim","Efeler","Germencik","İncirliova","Karacasu","Karpuzlu","Koçarlı","Köşk","Kuşadası","Kuyucak","Nazilli","Söke","Sultanhisar","Yenipazar"],
  "Balıkesir": ["Altıeylül","Ayvalık","Balya","Bandırma","Bigadiç","Burhaniye","Dursunbey","Edremit","Erdek","Gömeç","Gönen","Havran","İvrindi","Karesi","Kepsut","Manyas","Marmara","Savaştepe","Sındırgı","Susurluk"],
  "Bartın": ["Amasra","Kurucaşile","Merkez","Ulus"],
  "Batman": ["Beşiri","Gercüş","Hasankeyf","Kozluk","Merkez","Sason"],
  "Bayburt": ["Aydıntepe","Demirözü","Merkez"],
  "Bilecik": ["Bozüyük","Gölpazarı","İnhisar","Merkez","Osmaneli","Pazaryeri","Söğüt","Yenipazar"],
  "Bingöl": ["Adaklı","Genç","Karlıova","Kiğı","Merkez","Solhan","Yayladere","Yedisu"],
  "Bitlis": ["Adilcevaz","Ahlat","Güroymak","Hizan","Merkez","Mutki","Tatvan"],
  "Bolu": ["Dörtdivan","Gerede","Göynük","Kıbrıscık","Mengen","Merkez","Mudurnu","Seben","Yeniçağa"],
  "Burdur": ["Ağlasun","Altınyayla","Bucak","Çavdır","Çeltikçi","Gölhisar","Karamanlı","Kemer","Merkez","Tefenni","Yeşilova"],
  "Bursa": ["Büyükorhan","Gemlik","Gürsu","Harmancık","İnegöl","İznik","Karacabey","Keles","Kestel","Mudanya","Mustafakemalpaşa","Nilüfer","Orhaneli","Orhangazi","Osmangazi","Yenişehir","Yıldırım"],
  "Çanakkale": ["Ayvacık","Bayramiç","Biga","Bozcaada","Çan","Eceabat","Ezine","Gelibolu","Gökçeada","Lapseki","Merkez","Yenice"],
  "Çankırı": ["Atkaracalar","Bayramören","Çerkeş","Eldivan","Ilgaz","Kızılırmak","Korgun","Kurşunlu","Merkez","Orta","Şabanözü","Yapraklı"],
  "Çorum": ["Alaca","Bayat","Boğazkale","Dodurga","İskilip","Kargı","Laçin","Mecitözü","Merkez","Oğuzlar","Ortaköy","Osmancık","Sungurlu","Uğurludağ"],
  "Denizli": ["Acıpayam","Babadağ","Baklan","Bekilli","Beyağaç","Bozkurt","Buldan","Çal","Çameli","Çardak","Çivril","Güney","Honaz","Kale","Merkezefendi","Pamukkale","Sarayköy","Serinhisar","Tavas"],
  "Diyarbakır": ["Bağlar","Bismil","Çermik","Çınar","Çüngüş","Dicle","Eğil","Ergani","Hani","Hazro","Kayapınar","Kocaköy","Kulp","Lice","Silvan","Sur","Yenişehir"],
  "Düzce": ["Akçakoca","Cumayeri","Çilimli","Gölyaka","Gümüşova","Kaynaşlı","Merkez","Yığılca"],
  "Edirne": ["Enez","Havsa","İpsala","Keşan","Lalapaşa","Meriç","Merkez","Süloğlu","Uzunköprü"],
  "Elazığ": ["Ağın","Alacakaya","Arıcak","Baskil","Karakoçan","Keban","Kovancılar","Maden","Merkez","Palu","Sivrice"],
  "Erzincan": ["Çayırlı","İliç","Kemah","Kemaliye","Merkez","Otlukbeli","Refahiye","Tercan","Üzümlü"],
  "Erzurum": ["Aşkale","Aziziye","Çat","Hınıs","Horasan","İspir","Karaçoban","Karayazı","Köprüköy","Narman","Oltu","Olur","Palandöken","Pasinler","Pazaryolu","Şenkaya","Tekman","Tortum","Uzundere","Yakutiye"],
  "Eskişehir": ["Alpu","Beylikova","Çifteler","Günyüzü","Han","İnönü","Mahmudiye","Mihalgazi","Mihalıççık","Odunpazarı","Sarıcakaya","Seyitgazi","Sivrihisar","Tepebaşı"],
  "Gaziantep": ["Araban","İslahiye","Karkamış","Nizip","Nurdağı","Oğuzeli","Şahinbey","Şehitkamil","Yavuzeli"],
  "Giresun": ["Alucra","Bulancak","Çamoluk","Çanakçı","Dereli","Doğankent","Espiye","Eynesil","Görele","Güce","Keşap","Merkez","Piraziz","Şebinkarahisar","Tirebolu","Yağlıdere"],
  "Gümüşhane": ["Kelkit","Köse","Kürtün","Merkez","Şiran","Torul"],
  "Hakkari": ["Çukurca","Derecik","Merkez","Şemdinli","Yüksekova"],
  "Hatay": ["Altınözü","Antakya","Arsuz","Belen","Defne","Dörtyol","Erzin","Hassa","İskenderun","Kırıkhan","Kumlu","Payas","Reyhanlı","Samandağ","Yayladağı"],
  "Iğdır": ["Aralık","Karakoyunlu","Merkez","Tuzluca"],
  "Isparta": ["Aksu","Atabey","Eğirdir","Gelendost","Gönen","Keçiborlu","Merkez","Senirkent","Sütçüler","Şarkikaraağaç","Uluborlu","Yalvaç","Yenişarbademli"],
  "İstanbul": ["Adalar","Arnavutköy","Ataşehir","Avcılar","Bağcılar","Bahçelievler","Bakırköy","Başakşehir","Bayrampaşa","Beşiktaş","Beykoz","Beylikdüzü","Beyoğlu","Büyükçekmece","Çatalca","Çekmeköy","Esenler","Esenyurt","Eyüpsultan","Fatih","Gaziosmanpaşa","Güngören","Kadıköy","Kağıthane","Kartal","Küçükçekmece","Maltepe","Pendik","Sancaktepe","Sarıyer","Silivri","Sultanbeyli","Sultangazi","Şile","Şişli","Tuzla","Ümraniye","Üsküdar","Zeytinburnu"],
  "İzmir": ["Aliağa","Balçova","Bayındır","Bayraklı","Bergama","Beydağ","Bornova","Buca","Çeşme","Çiğli","Dikili","Foça","Gaziemir","Güzelbahçe","Karabağlar","Karaburun","Karşıyaka","Kemalpaşa","Kınık","Kiraz","Konak","Menderes","Menemen","Narlıdere","Ödemiş","Seferihisar","Selçuk","Tire","Torbalı","Urla"],
  "Kahramanmaraş": ["Afşin","Andırın","Çağlayancerit","Dulkadiroğlu","Ekinözü","Elbistan","Göksun","Nurhak","Onikişubat","Pazarcık","Türkoğlu"],
  "Karabük": ["Eflani","Eskipazar","Merkez","Ovacık","Safranbolu","Yenice"],
  "Karaman": ["Ayrancı","Başyayla","Ermenek","Kazımkarabekir","Merkez","Sarıveliler"],
  "Kars": ["Akyaka","Arpaçay","Digor","Kağızman","Merkez","Sarıkamış","Selim","Susuz"],
  "Kastamonu": ["Abana","Ağlı","Araç","Azdavay","Bozkurt","Cide","Çatalzeytin","Daday","Devrekani","Doğanyurt","Hanönü","İhsangazi","İnebolu","Küre","Merkez","Pınarbaşı","Seydiler","Şenpazar","Taşköprü","Tosya"],
  "Kayseri": ["Akkışla","Bünyan","Develi","Felahiye","Hacılar","İncesu","Kocasinan","Melikgazi","Özvatan","Pınarbaşı","Sarıoğlan","Sarız","Talas","Tomarza","Yahyalı","Yeşilhisar"],
  "Kırıkkale": ["Bahşılı","Balışeyh","Çelebi","Delice","Karakeçili","Keskin","Merkez","Sulakyurt","Yahşihan"],
  "Kırklareli": ["Babaeski","Demirköy","Kofçaz","Lüleburgaz","Merkez","Pehlivanköy","Pınarhisar","Vize"],
  "Kırşehir": ["Akçakent","Akpınar","Boztepe","Çiçekdağı","Kaman","Merkez","Mucur"],
  "Kilis": ["Elbeyli","Merkez","Musabeyli","Polateli"],
  "Kocaeli": ["Başiskele","Çayırova","Darıca","Derince","Dilovası","Gebze","Gölcük","İzmit","Kandıra","Karamürsel","Kartepe","Körfez"],
  "Konya": ["Ahırlı","Akören","Akşehir","Altınekin","Beyşehir","Bozkır","Cihanbeyli","Çeltik","Çumra","Derbent","Derebucak","Doğanhisar","Emirgazi","Ereğli","Güneysınır","Hadim","Halkapınar","Hüyük","Ilgın","Kadınhanı","Karapınar","Karatay","Kulu","Meram","Sarayönü","Selçuklu","Seydişehir","Taşkent","Tuzlukçu","Yalıhüyük","Yunak"],
  "Kütahya": ["Altıntaş","Aslanapa","Çavdarhisar","Domaniç","Dumlupınar","Emet","Gediz","Hisarcık","Merkez","Pazarlar","Simav","Şaphane","Tavşanlı"],
  "Malatya": ["Akçadağ","Arapgir","Arguvan","Battalgazi","Darende","Doğanşehir","Doğanyol","Hekimhan","Kale","Kuluncak","Pütürge","Yazıhan","Yeşilyurt"],
  "Manisa": ["Ahmetli","Akhisar","Alaşehir","Demirci","Gölmarmara","Gördes","Kırkağaç","Köprübaşı","Kula","Salihli","Sarıgöl","Saruhanlı","Selendi","Soma","Şehzadeler","Turgutlu","Yunusemre"],
  "Mardin": ["Artuklu","Dargeçit","Derik","Kızıltepe","Mazıdağı","Midyat","Nusaybin","Ömerli","Savur","Yeşilli"],
  "Mersin": ["Akdeniz","Anamur","Aydıncık","Bozyazı","Çamlıyayla","Erdemli","Gülnar","Mezitli","Mut","Silifke","Tarsus","Toroslar","Yenişehir"],
  "Muğla": ["Bodrum","Dalaman","Datça","Fethiye","Kavaklıdere","Köyceğiz","Marmaris","Menteşe","Milas","Ortaca","Seydikemer","Ula","Yatağan"],
  "Muş": ["Bulanık","Hasköy","Korkut","Malazgirt","Merkez","Varto"],
  "Nevşehir": ["Acıgöl","Avanos","Derinkuyu","Gülşehir","Hacıbektaş","Kozaklı","Merkez","Ürgüp"],
  "Niğde": ["Altunhisar","Bor","Çamardı","Çiftlik","Merkez","Ulukışla"],
  "Ordu": ["Akkuş","Altınordu","Aybastı","Çamaş","Çatalpazar","Çaybaşı","Fatsa","Gölköy","Gülyalı","Gürgentepe","İkizce","Kabadüz","Kabataş","Korgan","Kumru","Mesudiye","Perşembe","Ulubey","Ünye"],
  "Osmaniye": ["Bahçe","Düziçi","Hasanbeyli","Kadirli","Merkez","Sumbas","Toprakkale"],
  "Rize": ["Ardeşen","Çamlıhemşin","Çayeli","Derepazarı","Fındıklı","Güneysu","Hemşin","İkizdere","İyidere","Kalkandere","Merkez","Pazar"],
  "Sakarya": ["Adapazarı","Akyazı","Arifiye","Erenler","Ferizli","Geyve","Hendek","Karapürçek","Karasu","Kaynarca","Kocaali","Pamukova","Sapanca","Serdivan","Söğütlü","Taraklı"],
  "Samsun": ["19 Mayıs","Alaçam","Asarcık","Atakum","Ayvacık","Bafra","Canik","Çarşamba","Havza","İlkadım","Kavak","Ladik","Salıpazarı","Tekkeköy","Terme","Vezirköprü","Yakakent"],
  "Siirt": ["Baykan","Eruh","Kurtalan","Merkez","Pervari","Şirvan","Tillo"],
  "Sinop": ["Ayancık","Boyabat","Dikmen","Durağan","Erfelek","Gerze","Merkez","Saraydüzü","Türkeli"],
  "Sivas": ["Akıncılar","Altınyayla","Divriği","Doğanşar","Gemerek","Gölova","Gürün","Hafik","İmranlı","Kangal","Koyulhisar","Merkez","Suşehri","Şarkışla","Ulaş","Yıldızeli","Zara"],
  "Şanlıurfa": ["Akçakale","Birecik","Bozova","Ceylanpınar","Eyyübiye","Halfeti","Haliliye","Harran","Hilvan","Siverek","Suruç","Viranşehir"],
  "Şırnak": ["Beytüşşebap","Cizre","Güçlükonak","İdil","Merkez","Silopi","Uludere"],
  "Tekirdağ": ["Çerkezköy","Çorlu","Ergene","Hayrabolu","Kapaklı","Malkara","Marmaraereğlisi","Muratlı","Saray","Süleymanpaşa","Şarköy"],
  "Tokat": ["Almus","Artova","Başçiftlik","Erbaa","Merkez","Niksar","Pazar","Reşadiye","Sulusaray","Turhal","Yeşilyurt","Zile"],
  "Trabzon": ["Akçaabat","Araklı","Arsin","Beşikdüzü","Çarşıbaşı","Çaykara","Dernekpazarı","Düzköy","Hayrat","Köprübaşı","Maçka","Of","Ortahisar","Sürmene","Şalpazarı","Tonya","Vakfıkebir","Yomra"],
  "Tunceli": ["Çemişgezek","Hozat","Mazgirt","Merkez","Nazımiye","Ovacık","Pertek","Pülümür"],
  "Uşak": ["Banaz","Eşme","Karahallı","Merkez","Sivaslı","Ulubey"],
  "Van": ["Bahçesaray","Başkale","Çaldıran","Çatak","Edremit","Erciş","Gevaş","Gürpınar","İpekyolu","Muradiye","Özalp","Saray","Tuşba"],
  "Yalova": ["Altınova","Armutlu","Çınarcık","Çiftlikköy","Merkez","Termal"],
  "Yozgat": ["Akdağmadeni","Aydıncık","Boğazlıyan","Çandır","Çayıralan","Çekerek","Kadışehri","Merkez","Saraykent","Sarıkaya","Sorgun","Şefaatli","Yenifakılı","Yerköy"],
  "Zonguldak": ["Alaplı","Çaycuma","Devrek","Ereğli","Gökçebey","Kilimli","Kozlu","Merkez"]
}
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
        elif yol == "/urun-img":
            ad = qs.get("ad", ["elma"])[0]
            renkler = {
                "domates": ("#dc2626", "#7f1d1d", "🍅"),
                "salatalik": ("#16a34a", "#14532d", "🥒"),
                "biber": ("#22c55e", "#166534", "🫑"),
                "patates": ("#d97706", "#78350f", "🥔"),
                "sogan": ("#a855f7", "#581c87", "🧅"),
                "elma": ("#ef4444", "#991b1b", "🍎"),
                "muz": ("#eab308", "#854d0e", "🍌"),
                "portakal": ("#f97316", "#9a3412", "🍊")
            }
            c1, c2, emo = renkler.get(ad, ("#10b981", "#064e3b", "🥬"))
            svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="{c1}"/><stop offset="100%" stop-color="{c2}"/></linearGradient></defs><rect width="120" height="120" rx="24" fill="url(#g)"/><text x="60" y="78" font-size="64" text-anchor="middle">{emo}</text></svg>'
            self.gonder(svg, "image/svg+xml")
        elif yol == "/spiker-ses":
            metin = qs.get("metin", ["Merhaba"])[0][:180]
            q = urllib.parse.quote(metin)
            host = "translate." + "googleapis.com"
            yol_param = "/translate_tts?ie=UTF-8&tl=tr&client=tw-ob&q=" + q
            tts_url = "https://" + host + yol_param
            try:
                req = urllib.request.Request(tts_url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
                with urllib.request.urlopen(req, timeout=8) as r:
                    veri = r.read()
                self.gonder(veri, "audio/mpeg")
            except Exception:
                self.gonder(b"", "audio/mpeg", 204)
        elif yol == "/api/iller":
            self.gonder(json.dumps(ILLER_TAM, ensure_ascii=False), "application/json; charset=utf-8")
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
body{margin:0;background:radial-gradient(circle at 20% 0%,#064e3b 0%,#0f172a 45%,#020617 100%);color:#f8fafc;padding:0 245px 125px}
.ticker{background:linear-gradient(90deg,#059669,#d97706,#0284c7);padding:10px 0;overflow:hidden;white-space:nowrap;position:sticky;top:0;z-index:100;box-shadow:0 4px 20px rgba(0,0,0,0.5)}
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
.card{background:rgba(15,23,42,0.78);backdrop-filter:blur(12px);border:1px solid rgba(251,191,36,0.35);border-radius:24px;padding:18px;margin-bottom:18px;box-shadow:0 10px 30px rgba(0,0,0,0.45)}
.grid-2{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.grid-4{display:grid;grid-template-columns:repeat(2,1fr);gap:12px;margin-top:10px}
select,input{width:100%;padding:11px;border-radius:11px;border:1px solid #475569;background:#090d16;color:#fff;font-size:15px}
.btn{background:linear-gradient(90deg,#f59e0b,#ea580c);color:#fff;border:none;padding:10px 14px;border-radius:11px;font-weight:800;cursor:pointer;text-decoration:none;display:inline-block;text-align:center}
.btn-blue{background:linear-gradient(90deg,#0284c7,#2563eb);color:#fff}
.btn-green{background:linear-gradient(90deg,#10b981,#059669);color:#fff}
.ist-card{background:rgba(9,13,22,0.85);border:1px solid #334155;border-top:3px solid #f59e0b;border-left:none;border-radius:18px;padding:14px;display:flex;flex-direction:column;gap:10px}
.ist-prices{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;text-align:center}
.p-pill{background:#1e293b;padding:8px 4px;border-radius:10px}
.p-pill span{display:block;font-size:11px;color:#94a3b8}
.p-pill b{font-size:15px;color:#fde047}
.hal-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:12px;margin-top:10px}
.hal-item{background:rgba(9,13,22,0.85);border:1px solid #334155;border-bottom:3px solid #10b981;border-left:none;border-radius:18px;padding:10px 14px;display:flex;justify-content:space-between;align-items:center;gap:10px}
.hal-left{display:flex;align-items:center;gap:12px}
.hal-img{width:54px;height:54px;border-radius:12px;object-fit:cover;border:2px solid #10b981;background:#0f172a}
.kur-kutular{display:grid;grid-template-columns:repeat(5,1fr);gap:10px;margin-bottom:14px}.kur-kutu{background:linear-gradient(145deg,#1e1b4b,#0f172a);border:1px solid rgba(250,204,21,0.4);border-radius:14px;padding:12px 8px;text-align:center;cursor:pointer}.kur-kutu:hover{border-color:#fde047}.kur-kutu small{display:block;color:#cbd5e1;font-size:11px;font-weight:800;margin-bottom:4px}.kur-kutu b{color:#fde047;font-size:16px}.hizli-btn-row{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:10px}.hizli-btn{background:#1e293b;color:#fde047;border:1px solid #475569;padding:5px 11px;border-radius:8px;font-size:12px;font-weight:800;cursor:pointer}.hizli-btn:hover{background:#f59e0b;color:#000}.doviz-box{display:grid;grid-template-columns:1fr 1fr auto 1.4fr;gap:10px;align-items:center;background:#090d16;padding:14px;border-radius:14px;border:1px solid #334155}
.alt-panel{position:fixed;bottom:0;left:0;right:0;z-index:110;display:grid;grid-template-columns:1fr 1fr 1fr;background:#0f172a;border-top:2px solid #f59e0b}@media(max-width:1050px){.alt-panel{grid-template-columns:1fr}}.alt-ad-bar{background:linear-gradient(135deg,#064e3b,#0f172a);border-right:1px solid #334155;padding:10px 14px;display:flex;flex-direction:column;justify-content:space-between;gap:6px;text-align:center}.radyo-bar{background:linear-gradient(135deg,#0f172a,#172554);border-right:1px solid #334155;padding:10px 14px;display:flex;flex-direction:column;gap:6px}.spiker-bar{background:linear-gradient(135deg,#1e1b4b,#311042);padding:10px 14px;display:flex;flex-direction:column;gap:6px}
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
    <h3 style="margin:0 0 12px;color:#fde047">Canlı Döviz & Altın Piyasası + Çevirici</h3><div class="kur-kutular" id="kurKutular"></div><div class="hizli-btn-row"><span style="font-size:12px;color:#94a3b8;align-self:center">Hızlı Miktar:</span><button type="button" class="hizli-btn" onclick="miktarSet(1)">1</button><button type="button" class="hizli-btn" onclick="miktarSet(10)">10</button><button type="button" class="hizli-btn" onclick="miktarSet(100)">100</button><button type="button" class="hizli-btn" onclick="miktarSet(500)">500</button><button type="button" class="hizli-btn" onclick="miktarSet(1000)">1.000</button></div><div class="doviz-box"><input type="number" id="miktarInput" value="100" min="0" step="any"><select id="birimSec"><option value="USD">Amerikan Doları ($)</option><option value="EUR">Euro (€)</option><option value="GBP">İngiliz Sterlini (£)</option><option value="GA">Gram Altın</option><option value="CA">Çeyrek Altın</option></select><button type="button" id="yonBtn" class="btn btn-blue" style="padding:10px 12px;font-size:14px">TL / Döviz</button><div id="cevirSonuc" style="background:linear-gradient(90deg,#059669,#10b981);border-radius:11px;padding:11px;font-weight:900;color:#fff;text-align:center;font-size:17px">0,00 TL</div></div></div></div><div class="alt-panel"><div class="radyo-bar"><div style="display:flex;align-items:center;justify-content:space-between;gap:6px"><span style="font-weight:800;color:#38bdf8;font-size:13px">📻 CANLI RADYO</span><div style="display:flex;align-items:center;gap:4px"><span style="font-size:11px;color:#7dd3fc">🔊</span><input type="range" id="radyoVol" min="0" max="100" value="80" style="width:75px;padding:0;cursor:pointer"><span id="radyoVolTxt" style="font-size:11px;color:#fde047;width:30px">%80</span></div></div><div style="display:flex;align-items:center;gap:6px"><select id="radyoSec" style="flex:1;padding:6px;font-size:12px"><option value="0">1. PowerTürk FM</option><option value="1">2. Power Pop</option><option value="2">3. Power FM</option><option value="3">4. Radyo Fenomen</option><option value="4">5. Fenomen Türk</option><option value="5">6. Süper FM</option><option value="6">7. JoyTürk</option><option value="7">8. Metro FM</option><option value="8">9. Virgin Radio</option><option value="9">10. Best FM</option><option value="10">11. Show Radyo</option></select><button id="radyoBtn" class="btn" style="padding:6px 10px;font-size:12px">▶ Çal</button></div><div id="radyoDurum" style="font-size:11px;color:#94a3b8;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">Kanal seçip Çal butonuna basın</div></div><div class="alt-ad-bar"><div style="display:flex;align-items:center;justify-content:space-between"><span style="background:#f59e0b;color:#000;font-size:10px;font-weight:900;padding:2px 6px;border-radius:4px">📢 ALT REKLAM ALANI</span><span style="font-size:11px;color:#6ee7b7;font-weight:700">0530 728 91 16</span></div><div style="font-size:12px;color:#f8fafc;font-weight:700">Markanız burada 7/24 tüm sürücülere ulaşsın!</div><a class="btn btn-green" style="padding:6px 10px;font-size:12px;width:100%" target="_blank" id="wpAlt">📲 WhatsApp ile Hemen Kirala</a></div><div class="spiker-bar"><div style="display:flex;align-items:center;justify-content:space-between;gap:6px"><span style="font-weight:800;color:#f472b6;font-size:13px">🎙️ ESPRİLİ SPİKER</span><div style="display:flex;align-items:center;gap:4px"><span style="font-size:11px;color:#f9a8d4">🔊</span><input type="range" id="spikerVol" min="0" max="100" value="100" style="width:75px;padding:0;cursor:pointer"><span id="spikerVolTxt" style="font-size:11px;color:#fde047;width:32px">%100</span></div></div><div style="display:flex;align-items:center;gap:5px;flex-wrap:wrap"><button id="spikerBtn" class="btn btn-blue" style="padding:6px 9px;font-size:11px">Yeni Anons</button><button id="sesDegisBtn" class="btn" style="padding:6px 9px;font-size:11px;background:linear-gradient(90deg,#8b5cf6,#ec4899)">🎭 Kadın Spiker</button><label style="font-size:11px;display:flex;align-items:center;gap:3px;cursor:pointer"><input type="checkbox" id="otoSpiker" checked style="width:auto"> Oto</label></div><div id="anonsAlani" style="font-size:11px;color:#fde047;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">Spiker hazır (Ses değiştirmek için butona basın)</div></div><audio id="radyoAudio"></audio></div><script>
const WP_BASE = "https://wa.me";
for (let i = 1; i <= 6; i++) {
  const el = document.getElementById("wp" + i);
  const wpAlt = document.getElementById("wpAlt"); if (wpAlt) wpAlt.href = WP_BASE + encodeURIComponent("Merhaba, alt panel reklam alanını kiralamak istiyorum."); if (el) el.href = WP_BASE + encodeURIComponent("Merhaba, " + i + " numarali reklam vitrinini kiralamak istiyorum.");
}

let ILLER = [];
let KURLAR = {USD:38.45, EUR:41.80, GBP:49.50, GA:3435, CA:5630};

const ANONSLAR = [
  "Arabayla adres ararken müziğin sesini kısınca yolu daha iyi göreceğini sanan insanlar, yalnız değilsiniz!",
  "Buzdolabının kapağını açıp hiçbir şey almadan kapatan, beş dakika sonra bir şey değişmiş gibi tekrar açanlara selam olsun!",
  "Kumandanın pili bitince tuşlara daha sert basınca çalışacağını sanan gizli bilim insanları buradaysa ses versin!",
  "Asansör çağırma düğmesine bir kere basmak yetmiyormuş gibi beş kere arka arkaya basınca asansörün turboya geçeceğini sananlar!",
  "Çayın altını kapatıp beş dakika sonra kendi kendine demlendi mi diye kapağını açıp bakan annelerimiz baş tacımızdır!",
  "Telefonu kulağıyla omzu arasına sıkıştırıp konuşurken bir yandan telefonu evde arayan efsanelere selam olsun!",
  "Yolda ayağı taşa takılınca hiçbir şey olmamış gibi arkasına dönüp taşa ters ters bakan gururlu insanlar!",
  "Karanlık odadan çıkarken ışığı kapattıktan sonra canavar kovalıyormuş gibi yatağa koşarak zıplayanlar hala aramızda!",
  "Sıcak çaya üflemek yetmiyormuş gibi soğuk dondurmaya da alışkanlıktan üfleyenler, beyniniz şu an mola vermiş!",
  "Poşetlerin hepsini tek seferde taşımak için parmaklarını morartıp ikinci turu asla kabul etmeyen inatçı kahramanlar!",
  "Doktor iğne yaparken bakmazsam acımaz deyip kafasını duvara çeviren cesur yürekler, biz de yakıt tabelasına bakmıyoruz!",
  "Yemeğin tadına bakmadan önce alışkanlıktan tuz dökenler, sizin bu özgüveniniz ülke ekonomisini bile kurtarır!",
  "Alarmı sabah yediye kurup altı elli sekizde uyanınca kalan iki dakikayı altın madeni bulmuş gibi değerlendirenler!",
  "Evden çıkarken ocağı kapattım mı diye üç kere geri dönüp kontrol edenler, bu yayın sizin için!",
  "Yeni alınan telefonun ekran jelatinini çizilmesin diye iki yıl çıkarmayıp bulanık ekrana bakan tasarruf kralları!",
  "Şampuan şişesi bitince içine su doldurup çalkalayarak üç hafta daha kullanan ekonomik dehalara selam olsun!",
  "Kalabalıkta tanıdık birine el sallayıp onun başkasına salladığını fark edince elini saçına götüren kıvrak zekalar!",
  "Mağazada kıyafet denerken aynada kendine bakıp ben bunu kesin giyerim diyerek alıp etiketiyle dolapta bekletenler!",
  "Gecenin üçünde uyanıp saate baktıktan sonra daha dört saatim varmış diye sevinenlerin mutluluğu paha biçilemez!",
  "Karpuza vurup hiçbir şey anlamadığı halde uzman gibi kafasını sallayarak bunu alalım diyen babalar!",
  "Arabayı park ettikten sonra geri dönüp kapılar kilitlenmiş mi diye kapı kolunu asılan garanticiler!",
  "Televizyon karşısında uyuyakalıp kumandayı elinden almaya çalışınca ben izliyordum diyen efsaneler!",
  "Fırının kapağını açıp sıcak hava yüzüne vurunca gözlüğü buharlananlara geçmiş olsun dileklerimizle!",
  "İnternet yavaşlayınca modemi kapatıp on saniye bekleyince bütün fiber kabloların tamir olduğunu sananlar!",
  "Mesaj yazarken silip silip tekrar yazan ama sonunda sadece tamam yazıp gönderen sabır taşları!",
  "Aynen kanka aynen, benzin kesin ucuzlamıştır aynen! Ben şok, ben iptal, ben vefat, doktor yok mu lü lü lüü yetişin!",
  "Kardeşim helikopter! Pompa rakamları pervane gibi dönüyor, başım döndü düşüyorum, doktor yok mu doktooor lü lü lüü!",
  "Abi yapma yanarız! Çeyrek altın yine alev almış, stüdyoya itfaiye çağırın, yetişin doktooor lü lü lüü!",
  "Yemin ediyorum sinirlerim bozuldu, gülüyorum ama sinirden gülüyorum, şu kura bakın, doktor yok mu lü lü lüü!",
  "Bana bir şeyler oluyor, gözlerim kararıyor, cüzdanım kalp krizi geçiriyor, doktor yok mu doktooor lü lü lüü!",
  "Olay yeri inceleme gelsin, maaşım pompa başında faili meçhul şekilde kayboldu, imdat doktor yok mu lü lü lüü!",
  "Arkadaşlar sakin olun panik yok derken ben bayıldım bile, kolonya dökün yüzüme, lü lü lüü yetişin!",
  "Bu nasıl bir fiyat tarifesi ya, resmen şaka gibi, kamera nerede el sallayayım, doktor yok mu lü lü lüü!",
  "Eyvah eyvah stüdyoya dev gibi bir hamam böceği girdi, terlik getirin, doktor yok mu doktooor, lü lü lüü yetişin!",
  "Aman Allah'ım kulağımın dibinden vız diye bir sivrisinek geçti, bayılıyorum, doktor yok mu doktooor, lü lü lüü yetişin!",
  "Depo kapağını bir açtım içinden örümcek çıktı, tansiyonum sıfıra indi, doktor yok mu doktooor, lü lü lüü yetişin!",
  "Uğur böceği parmağıma kondu, dilek tuttum benzin ucuzlasın diye, böcek bile kalpten gitti, doktor yok mu doktooor!",
  "Gece sivrisinek vızıltısından uyuyamayanlar, benzin fiyatını görünce daha çok uykunuz kaçacak, lü lü lüü yetişin!",
  "Karıncalar bile yazdan kışa hazırlık yapıyor, biz hala pompa başında hesap yapıyoruz, yetişin doktooor!",
  "Cırcır böceği sabaha kadar ötüyor ama bizim cüzdanın ağlaması kadar ses çıkaramıyor, doktor yok mu doktooor!",
  "Arı soksa bu kadar acıtmazdı şu motorin rakamları, kolonya getirin bayılıyorum, lü lü lüü yetişin!",
  "Ateş böceği karanlıkta parlıyor ama bizim depo ibresi kırmızı yanıp sönüyor, doktor yok mu doktooor!",
  "Halden aldığım marulun içinden tırtıl çıktı, o bile fiyatları görünce kendini yaprağa sardı, lü lü lüü yetişin!",
  "Hamam böceği nükleer patlamadan bile sağ çıkar diyorlar ama şu altın kurunu görse kalpten gider, doktooor!",
  "Kelebeğin ömrü bir günmüş, bizim maaşın ömrü pompa başında beş saniye sürüyor, doktor yok mu doktooor, lü lü lüü yetişin!",
  "Çekirge bir sıçrar iki sıçrar, üçüncüde radar cezasına yakalanır, dikkat edin arkadaşlar!",
  "Yusufçuk böceği helikopter gibi havada asılı kaldı, trafik polisinden daha iyi denetim yapıyor!",
  "Ağustos böceği bütün yaz şarkı söyledi, kışın bizim radyoyu açıp ısınmaya çalışıyor!",
  "Sinek ilacı sıktım sinek bana dönüp bu kur artışıyla zaten yaşayamayız dedi, doktor yok mu doktooor, lü lü lüü yetişin!",
  "Peygamber devesi bile benzin tabelasını görünce ellerini açıp dua etmeye başladı, yetişin doktooor!",
  "Tespih böceği korkunca top gibi yuvarlanıyor, biz de ekstreyi görünce koltukta yuvarlanıyoruz, lü lü lüü yetişin!",
  "Kulağakaçan böceği duydum da cüzdana kaçan zam böceğini ilk defa bu sene gördüm, doktor yok mu doktooor!",
  "Bal arısı çiçek çiçek geziyor, bizim sürücüler kuruş kuruş ucuz istasyon arıyor!",
  "Bok böceği bile yuvarladığı topa bizden daha çok sahip çıkıyor, emeğe saygı arkadaşlar!",
  "Uğur böceği uç uç böceğim dedik, böcek doğruca döviz bürosunun camına yapıştı, doktor yok mu doktooor, lü lü lüü yetişin!",
  "Sivrisinek tam ısıracakken kanımda sadece çay ve stres olduğunu anlayıp özür dileyerek uçtu!",
  "Tarantula görsem bu kadar korkmazdım şu çeyrek altın rakamından, nabzım duruyor, doktor yok mu doktooor, lü lü lüü yetişin!",
  "Kırkayak ayakkabı almaya gitse iflas ederdi, iyi ki bizim arabanın sadece dört lastiği var!",
  "Guguk kuşu saati bile saat başı çıkıp fiyatları görünce içeri kaçıyor, lü lü lüü yetişin!",
  "Haldeki domatesin üstünde gezen minik böcek bile organik sertifikası istedi, doktor yok mu doktooor!",
  "Mayıs böceği camdan içeri daldı, stüdyoda panik var, su getirin bayılıyorum, lü lü lüü yetişin!",
  "Depoyu fulleyenlerin yüzü gülüyor, ibre sona vurunca keyifler yerinde!",
  "Dolar mı yükseldi, domates mi kızardı? Biz hepsini sizin için takip ediyoruz!",
  "Yola çıkmadan lastik havasını, cebinize bakmadan döviz kurunu kontrol edin!",
  "Kral müzikler burada, en taze piyasa rakamları hemen ekranınızda!",
  "Emniyet kemerinizi takın, hız sınırını aşmayın, keyfinize bakın!",
  "Pompacıya bin liralık at deyip ibrenin milim oynamasını izleyenlere selam olsun!",
  "Ekrandan düşen meyveleri patlatmayı denediniz mi? Stres atmak bedava!"
];

let havuz = [];
let sonSecilenler = [];
function siradakiAnons() {
  if (havuz.length === 0) {
    havuz = ANONSLAR.map((_, i) => i).filter(i => !sonSecilenler.includes(i));
    if (havuz.length === 0) havuz = ANONSLAR.map((_, i) => i);
    for (let i = havuz.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      const tmp = havuz[i]; havuz[i] = havuz[j]; havuz[j] = tmp;
    }
  }
  const secilen = havuz.pop();
  sonSecilenler.push(secilen);
  if (sonSecilenler.length > 20) sonSecilenler.shift();
  return ANONSLAR[secilen];
}

let sonrakiTimer = null;
let emniyetTimer = null;
let anonsKilit = false;
const spikerAudio = new Audio();
let kullaniciSes = 0.80;
let spikerSes = 1.0;

function sesYumusakGecis(hedefOran) {
  const audio = document.getElementById("radyoAudio");
  if (!audio || audio.paused) return;
  const hedef = kullaniciSes * hedefOran;
  clearInterval(window._sesTimer);
  window._sesTimer = setInterval(() => {
    const fark = hedef - audio.volume;
    if (Math.abs(fark) < 0.03) {
      audio.volume = Math.max(0, Math.min(1, hedef));
      clearInterval(window._sesTimer);
    } else {
      audio.volume = Math.max(0, Math.min(1, audio.volume + fark * 0.25));
    }
  }, 50);
}

function spikerKonus(zorla) {
  if (anonsKilit && !zorla) return;
  anonsKilit = true;
  clearTimeout(sonrakiTimer);
  clearTimeout(emniyetTimer);
  spikerAudio.pause();
  spikerAudio.onended = null;
  spikerAudio.onerror = null;

  const cumle = siradakiAnons();
  const alan = document.getElementById("anonsAlani");
  const mod = SES_MODLARI[sesModu % SES_MODLARI.length];
  if (alan) alan.textContent = "[" + mod.ad + "] " + cumle;
  sesYumusakGecis(0.35);

  spikerAudio.src = "/spiker-ses?metin=" + encodeURIComponent(cumle) + "&t=" + Date.now();
  const isErkek = (sesModu % 2 === 1);
  if ("preservesPitch" in spikerAudio) spikerAudio.preservesPitch = false;
  if ("mozPreservesPitch" in spikerAudio) spikerAudio.mozPreservesPitch = false;
  if ("webkitPreservesPitch" in spikerAudio) spikerAudio.webkitPreservesPitch = false;
  spikerAudio.volume = spikerSes;
  spikerAudio.playbackRate = isErkek ? 0.91 : 1.03;

  const bitir = () => {
    anonsKilit = false;
    clearTimeout(emniyetTimer);
    sesYumusakGecis(1.0);
    clearTimeout(sonrakiTimer);
    const oto = document.getElementById("otoSpiker");
    if (oto && oto.checked) sonrakiTimer = setTimeout(() => spikerKonus(false), 3000);
  };
  emniyetTimer = setTimeout(bitir, 14000);
  spikerAudio.onended = bitir;
  spikerAudio.onerror = bitir;
  spikerAudio.play().catch(bitir);
}

let tersCeviri = false;
function miktarSet(v) {
  const inp = document.getElementById("miktarInput");
  if (inp) { inp.value = v; hesapla(); }
}
function hesapla() {
  const m = parseFloat(document.getElementById("miktarInput").value) || 0;
  const b = document.getElementById("birimSec").value;
  const kur = KURLAR[b] || 1;
  const out = document.getElementById("cevirSonuc");
  if (!tersCeviri) {
    out.textContent = (m * kur).toLocaleString("tr-TR", {minimumFractionDigits:2, maximumFractionDigits:2}) + " TL";
  } else {
    const sembol = {USD:" $", EUR:" EUR", GBP:" GBP", GA:" Gr", CA:" Ceyrek"}[b] || "";
    out.textContent = (m / kur).toLocaleString("tr-TR", {minimumFractionDigits:2, maximumFractionDigits:2}) + sembol;
  }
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

  const tb = document.getElementById("tickerBand");
  tb.textContent = "🇺🇸 DOLAR: " + KURLAR.USD + " ₺   |   🇪🇺 EURO: " + KURLAR.EUR + " ₺   |   🇬🇧 STERLİN: " + KURLAR.GBP + " ₺   |   🪙 GRAM ALTIN: " + KURLAR.GA + " ₺   |   🟡 ÇEYREK ALTIN: " + KURLAR.CA + " ₺";

  const kk = document.getElementById("kurKutular");
  if (kk) {
    kk.textContent = "";
    [["🇺🇸 DOLAR", KURLAR.USD], ["🇪🇺 EURO", KURLAR.EUR], ["🇬🇧 STERLİN", KURLAR.GBP], ["🪙 GRAM", KURLAR.GA], ["🟡 ÇEYREK", KURLAR.CA]].forEach(item => {
      const box = document.createElement("div"); box.className = "kur-kutu";
      const sm = document.createElement("small"); sm.textContent = item[0];
      const b = document.createElement("b"); b.textContent = item[1] + " ₺";
      box.appendChild(sm); box.appendChild(b); kk.appendChild(box);
    });
  }
  hesapla();

  const ak = document.getElementById("akaryakitKartlar");
  ak.textContent = "";
  const mapBase = "https://" + "https://google.com";
  d.istasyonlar.forEach(x => {
    const card = document.createElement("div"); card.className = "ist-card";
    const top = document.createElement("div"); top.style.cssText = "display:flex;justify-content:space-between;align-items:center";
    const info = document.createElement("div");
    const mTitle = document.createElement("b"); mTitle.style.cssText = "font-size:17px;color:#38bdf8"; mTitle.textContent = x.marka;
    const sub = document.createElement("div"); sub.style.cssText = "font-size:12px;color:#94a3b8"; sub.textContent = x.ad;
    info.appendChild(mTitle); info.appendChild(sub);
    const link = document.createElement("a"); link.className = "btn btn-blue"; link.style.cssText = "padding:7px 11px;font-size:12px"; link.target = "_blank";
    link.href = mapBase + encodeURIComponent(x.marka + " akaryakit istasyonu " + ilce + " " + il);
    link.textContent = "📍 Yol Tarifi";
    top.appendChild(info); top.appendChild(link);

    const prices = document.createElement("div"); prices.className = "ist-prices";
    [["BENZİN", x.benzin], ["MOTORİN", x.motorin], ["LPG", x.lpg]].forEach(p => {
      const pill = document.createElement("div"); pill.className = "p-pill";
      const sp = document.createElement("span"); sp.textContent = p[0];
      const pr = document.createElement("b"); pr.textContent = p[1].toFixed(2) + " ₺";
      pill.appendChild(sp); pill.appendChild(pr); prices.appendChild(pill);
    });
    card.appendChild(top); card.appendChild(prices); ak.appendChild(card);
  });

  const hk = document.getElementById("halKartlar");
  hk.textContent = "";
  const IKON_MAP = {
    "Domates": ["🍅", "linear-gradient(135deg,#ef4444,#991b1b)"],
    "Salatalık": ["🥒", "linear-gradient(135deg,#22c55e,#14532d)"],
    "Biber": ["🫑", "linear-gradient(135deg,#10b981,#065f46)"],
    "Patates": ["🥔", "linear-gradient(135deg,#f59e0b,#92400e)"],
    "Soğan": ["🧅", "linear-gradient(135deg,#a855f7,#581c87)"],
    "Elma": ["🍎", "linear-gradient(135deg,#f43f5e,#881337)"],
    "Muz": ["🍌", "linear-gradient(135deg,#eab308,#854d0e)"],
    "Portakal": ["🍊", "linear-gradient(135deg,#f97316,#9a3412)"]
  };
  d.hal.forEach(x => {
    const item = document.createElement("div"); item.className = "hal-item";
    const left = document.createElement("div"); left.className = "hal-left";
    let ik = "🥬", bg = "linear-gradient(135deg,#10b981,#064e3b)";
    Object.keys(IKON_MAP).forEach(k => { if (x.urun.includes(k)) { ik = IKON_MAP[k][0]; bg = IKON_MAP[k][1]; } });
    const badge = document.createElement("div");
    badge.style.cssText = "width:54px;height:54px;border-radius:14px;display:flex;align-items:center;justify-content:center;font-size:32px;background:" + bg + ";border:2px solid rgba(255,255,255,0.25);flex-shrink:0";
    badge.textContent = ik;
    const txt = document.createElement("div");
    const uName = document.createElement("b"); uName.style.fontSize = "15px"; uName.textContent = x.urun;
    const uBirim = document.createElement("div"); uBirim.style.cssText = "font-size:11px;color:#94a3b8"; uBirim.textContent = "Birim: " + x.birim;
    txt.appendChild(uName); txt.appendChild(uBirim);
    left.appendChild(badge); left.appendChild(txt);

    const right = document.createElement("div"); right.style.textAlign = "right";
    const mn = document.createElement("span"); mn.style.cssText = "color:#38bdf8;font-weight:700"; mn.textContent = x.min.toFixed(2) + " ₺ - ";
    const mx = document.createElement("b"); mx.style.cssText = "color:#34d399;font-size:16px"; mx.textContent = x.max.toFixed(2) + " ₺";
    right.appendChild(mn); right.appendChild(mx);
    item.appendChild(left); item.appendChild(right); hk.appendChild(item);
  });
}

function ilceleriDoldur() {
  const idx = document.getElementById("ilSec").value || 0;
  const liste = (ILLER[idx] && ILLER[idx].districts) ? ILLER[idx].districts.slice().sort((a,b)=>a.name.localeCompare(b.name,"tr")) : [{name:"Merkez"}];
  const ilceSec = document.getElementById("ilceSec");
  ilceSec.textContent = "";
  liste.forEach(c => {
    const opt = document.createElement("option"); opt.value = c.name; opt.textContent = c.name;
    ilceSec.appendChild(opt);
  });
  verileriYukle();
}
async function baslat() {
  try {
    const res = await fetch("/api/iller");
    const obj = await res.json();
    ILLER = Object.keys(obj).sort((a,b)=>a.localeCompare(b,"tr")).map(ad => ({
      name: ad,
      districts: obj[ad].map(ilceAd => ({name: ilceAd}))
    }));
  } catch (e) {
    ILLER = [{name:"Bursa",districts:[{name:"İnegöl"},{name:"Nilüfer"},{name:"Osmangazi"}]}];
  }
  const ilSec = document.getElementById("ilSec");
  ilSec.textContent = "";
  ILLER.forEach((p, i) => {
    const opt = document.createElement("option"); opt.value = i; opt.textContent = p.name;
    ilSec.appendChild(opt);
  });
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
  document.getElementById("birimSec").addEventListener("change", hesapla); const yb = document.getElementById("yonBtn"); if(yb){ yb.addEventListener("click", () => { tersCeviri = !tersCeviri; yb.textContent = tersCeviri ? "Ters: TL -> Doviz" : "Normal: Doviz -> TL"; hesapla(); }); } 

  const audio = document.getElementById("radyoAudio");
  const rBtn = document.getElementById("radyoBtn");
  const DIREKT_URL = [
    "https://" + "https://powerapp.com.tr/powerturk/mpeg/icecast.audio",
    "https://" + "https://powerapp.com.tr/powerpop/mpeg/icecast.audio",
    "https://" + "https://powerapp.com.tr/powerfm/mpeg/icecast.audio",
    "https://" + "https://radyofenomen.com",
    "https://" + "https://radyofenomen.com",
    "https://" + "https://streamtheworld.com",
    "https://" + "https://streamtheworld.com",
    "https://" + "https://streamtheworld.com",
    "https://" + "https://streamtheworld.com",
    "https://" + "https://turkhosted.com",
    "https://" + "https://showradyo.com.tr/;stream.mp3"
  ];
  const sv = document.getElementById("spikerVol"); const st = document.getElementById("spikerVolTxt"); if(sv){ sv.addEventListener("input", () => { spikerSes = parseInt(sv.value)/100; if(st) st.textContent = "%" + sv.value; spikerAudio.volume = spikerSes; }); } const vs = document.getElementById("radyoVol"); const vt = document.getElementById("radyoVolTxt"); if(vs){ vs.addEventListener("input", () => { kullaniciSes = parseInt(vs.value)/100; if(vt) vt.textContent = "%" + vs.value; if(!audio.paused) audio.volume = kullaniciSes; }); } const rDurum = document.getElementById("radyoDurum");
  function radyoCal() {
    const sel = document.getElementById("radyoSec");
    const id = parseInt(sel.value) || 0;
    const ad = sel.options[sel.selectedIndex].text;
    rBtn.textContent = "⏳ Bağlanıyor...";
    if (rDurum) rDurum.textContent = "📡 " + ad + " yayınına bağlanılıyor...";
    audio.src = DIREKT_URL[id];
    audio.volume = kullaniciSes;
    audio.play().then(() => {
      rBtn.textContent = "⏸ Radyoyu Durdur";
      if (rDurum) rDurum.textContent = "🎶 Şu an çalıyor: " + ad;
    }).catch(() => {
      audio.src = "/radyo?id=" + id + "&t=" + Date.now();
      audio.play().then(() => {
        rBtn.textContent = "⏸ Radyoyu Durdur";
        if (rDurum) rDurum.textContent = "🎶 Şu an çalıyor (Proxy): " + ad;
      }).catch(() => {
        rBtn.textContent = "▶ Radyoyu Çal";
        if (rDurum) rDurum.textContent = "⚠️ Bu kanal şu an yanıt vermiyor, başka kanal seçin.";
      });
    });
  }
  rBtn.addEventListener("click", () => {
    if (audio.paused) radyoCal();
    else {
      audio.pause();
      rBtn.textContent = "▶ Radyoyu Çal";
      if (rDurum) rDurum.textContent = "⏹ Radyo durduruldu";
    }
  });
  document.getElementById("radyoSec").addEventListener("change", () => { radyoCal(); });
  document.getElementById("spikerBtn").addEventListener("click", () => spikerKonus(true));

  function sesModuDegistir() {
    sesModu++;
    const mod = SES_MODLARI[sesModu % SES_MODLARI.length];
    const sdBtn = document.getElementById("sesDegisBtn");
    if (sdBtn) sdBtn.textContent = "🎭 " + mod.ad;
    spikerKonus(true);
  }
  const sdBtn = document.getElementById("sesDegisBtn");
  if (sdBtn) sdBtn.addEventListener("click", sesModuDegistir);
  

  let ilkDokunus = false;
  document.addEventListener("pointerdown", () => {
    if (!ilkDokunus) {
      ilkDokunus = true;
      if (document.getElementById("otoSpiker").checked) spikerKonus(true);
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
      p.animate([{transform:"translate(0,0) scale(1.2)",opacity:1},{transform:`translate(${Math.cos(aci)*hiz}px,${Math.sin(aci)*hiz}px) scale(0.1)`,opacity:0}],{duration:520,easing:"ease-out"}).onfinish = () => p.remove();
    }
  }
  setInterval(() => {
    const m = MEYVELER[Math.floor(Math.random()*MEYVELER.length)];
    const el = document.createElement("div");
    el.className = "meyve-item"; el.textContent = m.ikon;
    el.style.left = (4 + Math.random()*90) + "vw";
    document.body.appendChild(el);
    const anim = el.animate([{transform:"translateY(0) rotate(0deg)"},{transform:`translateY(${window.innerHeight+100}px) rotate(${Math.random()>0.5?360:-360}deg)`}],{duration:5500+Math.random()*3500,easing:"linear"});
    anim.onfinish = () => el.remove();
    el.addEventListener("pointerdown", (ev) => {
      ev.stopPropagation();
      const r = el.getBoundingClientRect();
      patlat(r.left + r.width/2, r.top + r.height/2, m.renk);
      el.remove();
    });
  }, 2200);
})();

if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js").catch(()=>{});
baslat();
</script>
</body>
</html>"""

if __name__ == "__main__":
    print(f"Sunucu {PORT} portunda baslatildi...")
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()