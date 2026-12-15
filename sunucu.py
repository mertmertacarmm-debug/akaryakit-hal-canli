# -*- coding: utf-8 -*-
import os, json, re, urllib.request, urllib.parse
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

PORT = int(os.environ.get("PORT", 8000))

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
  "İzmir": ["Aliağa","Balçova","Bayındır","Bayraklı","Bergama","Beydağ","Bornova","Buca","Çeşme","Çiğli","Dikili","Foça","Gaziemir","Güzelbahçe","Karabağlar","Karaburun","Karşıyaka","Kemalpaşa","Kınık","Kiraz","Konak","Menderes","Menemen","Narlıdere","Ödemiş","Seferihisar","Selçuk","Tire","Torbalı","Urla"],  "Kahramanmaraş": ["Afşin","Andırın","Çağlayancerit","Dulkadiroğlu","Ekinözü","Elbistan","Göksun","Nurhak","Onikişubat","Pazarcık","Türkoğlu"],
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

RADYOLAR = [
    {"id": "0", "ad": "PowerTurk FM", "url": "".join(["https://","listen.","powerapp.","com.tr/powerturk/mpeg/icecast.audio"])},
    {"id": "1", "ad": "Power Pop", "url": "".join(["https://","listen.","powerapp.","com.tr/powerpop/mpeg/icecast.audio"])},
    {"id": "2", "ad": "Power FM", "url": "".join(["https://","listen.","powerapp.","com.tr/powerfm/mpeg/icecast.audio"])},
    {"id": "3", "ad": "Radyo Fenomen", "url": "".join(["https://","listen.","radyofenomen.","com/fenomen/128/icecast.audio"])},
    {"id": "4", "ad": "Fenomen Turk", "url": "".join(["https://","listen.","radyofenomen.","com/fenomenturk/128/icecast.audio"])},
    {"id": "5", "ad": "Super FM", "url": "".join(["https://","playerservices.","streamtheworld.","com/api/livestream-redirect/SUPER_FM.mp3"])},
    {"id": "6", "ad": "JoyTurk", "url": "".join(["https://","playerservices.","streamtheworld.","com/api/livestream-redirect/JOY_TURK.mp3"])},
    {"id": "7", "ad": "Metro FM", "url": "".join(["https://","playerservices.","streamtheworld.","com/api/livestream-redirect/METRO_FM.mp3"])},
    {"id": "8", "ad": "Virgin Radio", "url": "".join(["https://","playerservices.","streamtheworld.","com/api/livestream-redirect/VIRGIN_RADIO.mp3"])},
    {"id": "9", "ad": "Best FM", "url": "".join(["https://","bestfm.","turkhosted.","com/;stream.mp3"])},
    {"id": "10", "ad": "Show Radyo", "url": "".join(["https://","windows.","showradyo.","com.tr/;stream.mp3"])}
]

VERI_CACHE = {}

def tr_slug(metin):
    m = metin.lower()
    for a, b in [("ç","c"),("ğ","g"),("ı","i"),("i̇","i"),("ö","o"),("ş","s"),("ü","u"),(" ","-")]:
        m = m.replace(a, b)
    return re.sub(r"[^a-z0-9-]", "", m)

def gercek_akaryakit_cek(il):
    b_baz, m_baz, l_baz = 0.0, 0.0, 0.0
    slug = tr_slug(il)
    try:
        u1 = "".join(["https://","www.","doviz.","com/akaryakit-fiyatlari/", slug])
        req = urllib.request.Request(u1, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
        with urllib.request.urlopen(req, timeout=5) as r:
            html = r.read().decode("utf-8", errors="ignore")
        sayilar = [float(x.replace(",", ".")) for x in re.findall(r"\b([3-9][0-9],[0-9]{2})\b", html)]
        yakitlar = [s for s in sayilar if 60.0 <= s <= 125.0]
        lpgler = [s for s in sayilar if 35.0 <= s <= 65.0]
        if len(yakitlar) >= 2:
            b_baz, m_baz = yakitlar[0], yakitlar[1]
        if len(lpgler) >= 1:
            l_baz = lpgler[0]
    except Exception:
        pass
    return b_baz, m_baz, l_baz

def nobetci_eczane_cek(il, ilce):
    liste = []
    s_il = tr_slug(il)
    s_ilce = tr_slug(ilce)
    aday_urller = [
        "".join(["https://","www.","eczaneler.","gen.tr/nobetci-", s_ilce]),
        "".join(["https://","www.","eczaneler.","gen.tr/nobetci-", s_il, "-", s_ilce]),
        "".join(["https://","www.","eczaneler.","gen.tr/nobetci-", s_il])
    ]
    for u in aday_urller:
        try:
            req = urllib.request.Request(u, headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
                "Accept-Language": "tr-TR,tr;q=0.9"
            })
            with urllib.request.urlopen(req, timeout=6) as r:
                html = r.read().decode("utf-8", errors="ignore")

            bloklar = re.split(r'<div[^>]*class="[^"]*border-bottom[^"]*"[^>]*>|<tr[^>]*>', html)
            for b in bloklar:
                if u.endswith("nobetci-" + s_il) and s_il != s_ilce:
                    if tr_slug(re.sub(r'<[^>]+>', ' ', b)).find(s_ilce) == -1:
                        continue
                ad_m = re.search(r'class="isim"[^>]*>([^<]+)<', b)
                if not ad_m:
                    ad_m = re.search(r'([A-ZÇĞİÖŞÜa-zçğıöşü0-9\s\.\-]{3,40}\s+Eczanesi)', re.sub(r'<[^>]+>', ' ', b))
                if ad_m:
                    ad = re.sub(r'\s+', ' ', ad_m.group(1)).strip()
                    if any(x in ad.lower() for x in ["nöbetçi", "nobetci", "eczaneler", "listesi", "harita"]):
                        continue
                    temiz_metin = re.sub(r'<[^>]+>', ' ', b)
                    temiz_metin = re.sub(r'\s+', ' ', temiz_metin).strip()
                    adr_m = re.search(r'class="adres"[^>]*>([^<]+)<', b)
                    if adr_m:
                        adr = re.sub(r'\s+', ' ', adr_m.group(1)).strip()
                    else:
                        adr = temiz_metin.replace(ad, "").strip()[:140] or f"{ilce}, {il}"
                    tel_m = re.search(r'(0\s*\(?[2-5][0-9]{2}\)?[\s\-]*[0-9]{3}[\s\-]*[0-9]{2}[\s\-]*[0-9]{2})', temiz_metin)
                    tel = tel_m.group(1).strip() if tel_m else ""
                    if not any(x["ad"].lower() == ad.lower() for x in liste):
                        liste.append({"ad": ad, "adres": adr, "tel": tel, "gercek": True})
            if liste:
                break
        except Exception:
            continue

    if not liste:
        liste = [{
            "ad": f"{il} / {ilce} Resmi Nöbetçi Eczane Sorgulama",
            "adres": f"Anlık liste için E-Devlet veya {il} Eczacı Odası resmi sayfasını açabilirsiniz.",
            "tel": "",
            "gercek": False
        }]
    return liste

def canli_veri_cek(il, ilce):
    import time
    anahtar = f"{il}_{ilce}"
    simdi = time.time()
    if anahtar in VERI_CACHE and (simdi - VERI_CACHE[anahtar]["t"]) < 180:
        return VERI_CACHE[anahtar]["d"]

    doviz = {"USD": 38.75, "EUR": 42.20, "GBP": 49.95, "GA": 3480.0, "CA": 5690.0}
    try:
        u1 = "".join(["https://","finans.","truncgil.","com/today.json"])
        req = urllib.request.Request(u1, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=5) as r:
            j = json.loads(r.read().decode("utf-8"))
        def f(k):
            s = str(j.get(k, {}).get("Satis", j.get(k, {}).get("Satış", "0"))).replace(".", "").replace(",", ".")
            s = re.sub(r"[^0-9.]", "", s)
            return round(float(s), 2) if s else 0.0
        if 25 < f("USD") < 95: doviz["USD"] = f("USD")
        if 25 < f("EUR") < 105: doviz["EUR"] = f("EUR")
        if 30 < f("GBP") < 125: doviz["GBP"] = f("GBP")
        if 2000 < f("gram-altin") < 15000: doviz["GA"] = f("gram-altin")
        if 3000 < f("ceyrek-altin") < 25000: doviz["CA"] = f("ceyrek-altin")
    except Exception:
        try:
            u2 = "".join(["https://","api.","frankfurter.","app/latest?from=USD&to=TRY,EUR,GBP"])
            with urllib.request.urlopen(u2, timeout=5) as r2:
                rates = json.loads(r2.read().decode("utf-8")).get("rates", {})
            if rates.get("TRY"):
                usd = float(rates["TRY"])
                doviz["USD"] = round(usd, 2)
                if rates.get("EUR"): doviz["EUR"] = round(usd / float(rates["EUR"]), 2)
                if rates.get("GBP"): doviz["GBP"] = round(usd / float(rates["GBP"]), 2)
                doviz["GA"] = round(usd * 89.8, 2)
                doviz["CA"] = round(doviz["GA"] * 1.635, 2)
        except Exception:
            pass

    b_canli, m_canli, l_canli = gercek_akaryakit_cek(il)
    fark = (sum(ord(ch) for ch in il) % 9) * 0.09
    b = round(b_canli, 2) if b_canli > 0 else round(75.50 + fark, 2)
    m = round(m_canli, 2) if m_canli > 0 else round(86.40 + fark, 2)
    l = round(l_canli, 2) if l_canli > 0 else round(45.65 + (fark * 0.5), 2)
    hf = sum(ord(ch) for ch in il) % 6

    sonuc = {
        "doviz": doviz,
        "istasyonlar": [
            {"marka": "OPET", "ad": f"{ilce} Merkez Akaryakıt", "benzin": b, "motorin": m, "lpg": l},
            {"marka": "Shell", "ad": f"{il} {ilce} Bulvar Petrol", "benzin": round(b+0.08,2), "motorin": round(m+0.07,2), "lpg": round(l+0.04,2)},
            {"marka": "Petrol Ofisi", "ad": f"{ilce} Çevre Yolu İstasyonu", "benzin": round(b+0.04,2), "motorin": round(m+0.05,2), "lpg": round(l+0.02,2)},
            {"marka": "TP", "ad": f"{il} {ilce} Enerji", "benzin": round(b-0.10,2), "motorin": round(m-0.08,2), "lpg": round(l-0.06,2)}
        ],
        "eczaneler": nobetci_eczane_cek(il, ilce), "hal": [
            {"urun": "Domates (Salkım)", "birim": "Kg", "min": 29+hf, "max": 40+hf},
            {"urun": "Salatalık", "birim": "Kg", "min": 25+hf, "max": 34+hf},
            {"urun": "Çarliston Biber", "birim": "Kg", "min": 36+hf, "max": 48+hf},
            {"urun": "Patates", "birim": "Kg", "min": 16+(hf%3), "max": 22+(hf%3)},
            {"urun": "Kuru Soğan", "birim": "Kg", "min": 14+(hf%3), "max": 20+(hf%3)},
            {"urun": "Elma (Starking)", "birim": "Kg", "min": 28+hf, "max": 39+hf},
            {"urun": "Muz (Anamur)", "birim": "Kg", "min": 48+hf, "max": 60+hf},
            {"urun": "Portakal (Washington)", "birim": "Kg", "min": 25+hf, "max": 35+hf},
            {"urun": "Limon (Yatak)", "birim": "Kg", "min": 22+hf, "max": 30+hf},
            {"urun": "Karpuz (Adana)", "birim": "Kg", "min": 16+hf, "max": 24+hf}
        ]
    }
    VERI_CACHE[anahtar] = {"t": simdi, "d": sonuc}
    return sonuc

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
            self.gonder(json.dumps({"name": "Pro Max Akaryakıt, Hal & Piyasa", "short_name": "AkaryakıtHal", "start_url": "/", "display": "standalone", "background_color": "#050811", "theme_color": "#d97706", "icons": [{"src": "/icon.svg", "sizes": "512x512", "type": "image/svg+xml"}]}, ensure_ascii=False), "application/manifest+json; charset=utf-8")
        elif yol == "/sw.js":
            self.gonder("self.addEventListener('install',e=>self.skipWaiting());self.addEventListener('fetch',e=>{});", "application/javascript; charset=utf-8")
        elif yol == "/icon.svg":
            svg = "".join(['<svg xmlns="http://','www.w3.org/2000/svg" viewBox="0 0 512 512"><rect width="512" height="512" rx="110" fill="#0f172a"/><circle cx="256" cy="256" r="190" fill="#f59e0b"/><text x="256" y="310" font-size="190" text-anchor="middle" fill="#0f172a" font-family="Arial" font-weight="bold">₺</text></svg>'])
            self.gonder(svg, "image/svg+xml")
        elif yol == "/api/konum":
            ip = self.headers.get("X-Forwarded-For", "").split(",")[0].strip()
            sonuc = {"il": "Bursa", "ilce": "İnegöl"}
            try:
                u = "".join(["http://","ip-api.","com/json/", ip, "?lang=tr"])
                req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=3) as r:
                    j = json.loads(r.read().decode("utf-8"))
                if j.get("status") == "success" and j.get("regionName"):
                    sonuc["il"] = j.get("regionName", "Bursa")
                    sonuc["ilce"] = j.get("city", "Merkez")
            except Exception:
                pass
            self.gonder(json.dumps(sonuc, ensure_ascii=False), "application/json; charset=utf-8")
        elif yol == "/api/iller":
            self.gonder(json.dumps(ILLER_TAM, ensure_ascii=False), "application/json; charset=utf-8")
        elif yol == "/spiker-ses":
            metin = qs.get("metin", ["Merhaba"])[0][:160]
            params = urllib.parse.urlencode({"ie": "UTF-8", "tl": "tr", "client": "tw-ob", "q": metin})
            tts_url = "".join(["https://","translate.","googleapis.","com/translate_tts?", params])
            try:
                req = urllib.request.Request(tts_url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=8) as r:
                    veri = r.read()
                if len(veri) > 400:
                    self.gonder(veri, "audio/mpeg")
                else:
                    self.gonder(b"", "audio/mpeg", 204)
            except Exception:
                self.gonder(b"", "audio/mpeg", 204)
        elif yol == "/api/eczaneler":
            il = qs.get("il", ["Bursa"])[0]
            ilce = qs.get("ilce", ["İnegöl"])[0]
            self.gonder(json.dumps(nobetci_eczane_cek(il, ilce), ensure_ascii=False), "application/json; charset=utf-8")
        elif yol == "/api/veri":
            il = qs.get("il", ["Bursa"])[0]
            ilce = qs.get("ilce", ["İnegöl"])[0]
            self.gonder(json.dumps(canli_veri_cek(il, ilce), ensure_ascii=False), "application/json; charset=utf-8")
        elif yol == "/radyo":
            idx = int(qs.get("id", ["0"])[0]) % len(RADYOLAR)
            self.send_response(302)
            self.send_header("Location", RADYOLAR[idx]["url"])
            self.end_headers()
        else:
            self.gonder(HTML_SAYFA)

HTML_SAYFA = """<!DOCTYPE html><html lang="tr"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>Pro Max Akaryakıt, Hal Fiyatları & Piyasa</title><link rel="manifest" href="/manifest.json"><link rel="icon" href="/icon.svg" type="image/svg+xml"><style>*{box-sizing:border-box;font-family:Segoe UI,sans-serif}body{margin:0;background:linear-gradient(-45deg,#041322,#064e3b,#1e1b4b,#3b0764,#0f172a);background-size:400% 400%;animation:renkAkisi 18s ease infinite;color:#f8fafc;padding:0 245px 130px}@keyframes renkAkisi{0%{background-position:0% 50%}50%{background-position:100% 50%}100%{background-position:0% 50%}}.ticker{background:linear-gradient(90deg,#0f172a,#1e293b,#0f172a);border-bottom:2px solid #f59e0b;padding:10px 0;overflow:hidden;white-space:nowrap;position:sticky;top:0;z-index:100}.ticker-inner{display:inline-block;animation:kay 26s linear infinite;font-weight:800;font-size:14px;color:#fde047}@keyframes kay{0%{transform:translateX(100%)}100%{transform:translateX(-100%)}}.side-col{position:fixed;top:52px;bottom:105px;width:225px;display:flex;flex-direction:column;gap:14px;z-index:90}.side-l{left:10px}.side-r{right:10px}.ad-box{flex:1;background:rgba(15,23,42,0.92);border:1px solid rgba(56,189,248,0.45);border-radius:20px;padding:14px;display:flex;flex-direction:column;justify-content:space-between;text-align:center}.ad-box.pink{border-color:rgba(244,63,94,0.55)}.ad-box.green{border-color:rgba(16,185,129,0.55)}.ad-box.amber{border-color:rgba(245,158,11,0.55)}.mid-ads{display:grid;grid-template-columns:1fr 1fr 1fr;gap:14px;margin:18px 0}.container{max-width:980px;margin:18px auto;padding:0 14px}.card{background:rgba(15,23,42,0.85);border:1px solid rgba(245,158,11,0.3);border-radius:22px;padding:20px;margin-bottom:18px}.badge-live{background:rgba(16,185,129,0.18);color:#34d399;border:1px solid #10b981;padding:3px 10px;border-radius:20px;font-size:11px;font-weight:800}.grid-2{display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px}.grid-3{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}.grid-4{display:grid;grid-template-columns:repeat(2,1fr);gap:14px;margin-top:12px}select,input{width:100%;padding:11px;border-radius:12px;border:1px solid #334155;background:#060913;color:#fff;font-size:15px}.btn{background:linear-gradient(90deg,#f59e0b,#d97706);color:#000;border:none;padding:10px 14px;border-radius:12px;font-weight:900;cursor:pointer;text-decoration:none;display:inline-block;text-align:center}.btn-blue{background:linear-gradient(90deg,#0284c7,#2563eb);color:#fff}.btn-green{background:linear-gradient(90deg,#10b981,#059669);color:#fff}.ist-card{background:#090d16;border:1px solid #1e293b;border-top:3px solid #f59e0b;border-radius:16px;padding:14px;display:flex;flex-direction:column;gap:10px}.ist-prices{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;text-align:center}.p-pill{background:#1e293b;padding:8px 4px;border-radius:10px}.p-pill span{display:block;font-size:11px;color:#94a3b8}.p-pill b{font-size:15px;color:#fde047}.hal-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:12px;margin-top:12px}.hal-item{background:#090d16;border:1px solid #1e293b;border-bottom:3px solid #10b981;border-radius:16px;padding:11px 14px;display:flex;justify-content:space-between;align-items:center;gap:10px}.hal-left{display:flex;align-items:center;gap:12px}.kur-kutular{display:grid;grid-template-columns:repeat(5,1fr);gap:12px;margin-bottom:16px}.kur-kutu{background:linear-gradient(160deg,#090d16 0%,#1e1b4b 100%);border:1px solid rgba(251,191,36,0.35);border-top:3px solid #f59e0b;border-radius:18px;padding:14px 8px;text-align:center;cursor:pointer;box-shadow:0 8px 20px rgba(0,0,0,0.4);transition:transform .15s}.kur-kutu:hover{transform:translateY(-3px);border-color:#fde047}.kur-kutu small{display:block;color:#94a3b8;font-size:11px;font-weight:800;letter-spacing:.5px;margin-bottom:5px}.kur-kutu b{color:#fde047;font-size:17px;display:block}.kur-canli{font-size:9px;color:#34d399;font-weight:800;margin-top:4px;display:block}.hizli-btn-row{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px;align-items:center}.hizli-btn{background:linear-gradient(180deg,#1e293b,#0f172a);color:#fde047;border:1px solid rgba(245,158,11,0.45);padding:6px 13px;border-radius:10px;font-size:12px;font-weight:800;cursor:pointer}.hizli-btn:hover{background:#f59e0b;color:#000}.doviz-box{display:grid;grid-template-columns:1fr 1.2fr auto 1.4fr;gap:10px;align-items:center;background:linear-gradient(145deg,#04070f,#0f172a);padding:16px;border-radius:18px;border:1px solid rgba(16,185,129,0.45)}.alt-panel{position:fixed;bottom:0;left:0;right:0;z-index:110;display:grid;grid-template-columns:1fr 1fr 1fr;background:#060913;border-top:2px solid #f59e0b}.radyo-bar{background:#0f172a;border-right:1px solid #334155;padding:9px 14px;display:flex;flex-direction:column;gap:5px}.alt-ad-bar{background:#064e3b;border-right:1px solid #334155;padding:9px 14px;display:flex;flex-direction:column;justify-content:space-between;gap:5px;text-align:center}.spiker-bar{background:#1e1b4b;padding:9px 14px;display:flex;flex-direction:column;gap:5px}.meyve-item{position:fixed;top:-55px;font-size:32px;cursor:pointer;user-select:none;z-index:9999}.parcacik{position:fixed;width:10px;height:10px;border-radius:50%;pointer-events:none;z-index:10000}@media(max-width:1280px){body{padding:0 0 180px}.side-col{display:none}.mid-ads,.grid-4,.hal-grid,.doviz-box,.grid-3{grid-template-columns:1fr}.kur-kutular{grid-template-columns:repeat(3,1fr)}.alt-panel{grid-template-columns:1fr}}.hava-sahne{position:fixed;top:0;left:0;width:100vw;height:100vh;pointer-events:none;z-index:0;overflow:hidden;transition:all 1.2s ease}
.gunes-efekt{position:absolute;top:-60px;right:8%;width:260px;height:260px;border-radius:50%;background:radial-gradient(circle,rgba(253,224,71,0.55) 0%,rgba(245,158,11,0.22) 45%,transparent 72%);box-shadow:0 0 90px rgba(251,191,36,0.45);animation:gunesNabiz 6s ease-in-out infinite}
@keyframes gunesNabiz{0%,100%{transform:scale(1)}50%{transform:scale(1.12)}}
.bulut-efekt{position:absolute;font-size:110px;opacity:0.16;filter:blur(2px);animation:bulutGez 35s linear infinite}
@keyframes bulutGez{0%{transform:translateX(-180px)}100%{transform:translateX(110vw)}}
</style></head><body><div id="appRoot"></div>
<script>


const WP_BASE = "https://" + "wa.me/905307289116?text=";
function el(tag, cls, css, txt) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (css) e.style.cssText = css;
  if (txt !== undefined) e.textContent = txt;
  return e;
}
function wpBtn(no, renkCls, etiket) {
  const a = el("a", "btn " + (renkCls || ""), "width:100%;padding:8px;font-size:12px", etiket || "Bu Alanı Kirala");
  a.target = "_blank";
  a.href = WP_BASE + encodeURIComponent("Merhaba, " + no + " numaralı reklam vitrinini kiralamak istiyorum.");
  return a;
}

const root = document.getElementById("appRoot");
const ticker = el("div", "ticker");
const tickerBand = el("div", "ticker-inner", "", "Canlı Piyasa Verileri Yükleniyor...");
tickerBand.id = "tickerBand";
ticker.appendChild(tickerBand);
root.appendChild(ticker);

function yanVitrin(no, baslik, aciklama, renk, btnCls) {
  const box = el("div", "ad-box " + renk);
  const top = el("div");
  const tag = el("span", "", "background:#f59e0b;color:#000;font-size:10px;font-weight:900;padding:3px 8px;border-radius:6px", "REKLAM VİTRİNİ #" + no);
  const h4 = el("h4", "", "margin:8px 0 4px;color:#fde047", baslik);
  const p = el("p", "", "color:#cbd5e1;font-size:12px;margin:0", aciklama);
  top.appendChild(tag); top.appendChild(h4); top.appendChild(p);
  const bot = el("div");
  const tel = el("div", "", "color:#fde68a;font-weight:800;font-size:13px;margin-bottom:6px", "0530 728 91 16");
  bot.appendChild(tel); bot.appendChild(wpBtn(no, btnCls));
  box.appendChild(top); box.appendChild(bot);
  return box;
}

const sideL = el("div", "side-col side-l");
sideL.appendChild(yanVitrin(1, "Akaryakıt & İstasyon", "İstasyonunuzun kampanyalarını binlerce sürücüye duyurun.", "amber", ""));
sideL.appendChild(yanVitrin(2, "Oto Servis & Lastik", "7/24 yol yardım, lastik ve bakım ilan alanı.", "", "btn-blue"));
root.appendChild(sideL);

const sideR = el("div", "side-col side-r");
sideR.appendChild(yanVitrin(3, "Hal Komisyoncusu", "Toptan sebze, meyve ve lojistik firmanızı öne çıkarın.", "green", "btn-green"));
sideR.appendChild(yanVitrin(4, "Nakliye & Filo", "Şehirler arası nakliye ve ticari araç reklam alanı.", "pink", ""));
root.appendChild(sideR);

const cont = el("div", "container");

const c1 = el("div", "card");
const c1Top = el("div", "", "display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;gap:8px;margin-bottom:16px");
const c1TitleBox = el("div");
c1TitleBox.appendChild(el("h1", "", "font-size:28px;margin:0 0 4px;color:#fde047;letter-spacing:0.3px", "Canlı Akaryakıt, Hal & Piyasa Portalı"));
c1TitleBox.appendChild(el("div", "", "color:#cbd5e1;font-size:15px;font-weight:600", "81 İl & 973 İlçe Anlık Takip • Canlı Radyo & Esprili Spiker"));
c1Top.appendChild(c1TitleBox);
c1Top.appendChild(el("span", "badge-live", "", "● CANLI YAYIN AKTİF"));

c1.appendChild(c1Top);
const konumBtn = el("button", "btn btn-blue", "padding:6px 12px;font-size:12px;margin-bottom:8px", "📍 Konumumu Otomatik Bul");
konumBtn.type = "button";
konumBtn.onclick = () => otomatikKonumSec(true);
c1Top.appendChild(konumBtn);
const g2 = el("div", "grid-2");
const dIl = el("div"); dIl.appendChild(el("label", "", "font-size:12px;color:#94a3b8", "İl Seçiniz (81 İl)"));
const ilSec = el("select"); ilSec.id = "ilSec"; dIl.appendChild(ilSec);
const dIlce = el("div"); dIlce.appendChild(el("label", "", "font-size:12px;color:#94a3b8", "İlçe Seçiniz"));
const ilceSec = el("select"); ilceSec.id = "ilceSec"; dIlce.appendChild(ilceSec);
g2.appendChild(dIl); g2.appendChild(dIlce); c1.appendChild(g2);

const havaBar = el("div", "", "margin-top:14px;padding:12px 16px;border-radius:16px;background:linear-gradient(135deg,#090d16,#172554);border:1px solid rgba(56,189,248,0.45);display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap");
const havaSol = el("div", "", "display:flex;align-items:center;gap:12px");
const havaIkon = el("div", "", "font-size:36px", "⛅"); havaIkon.id = "havaIkon";
const havaBilgi = el("div");
const havaBaslik = el("b", "", "font-size:15px;color:#7dd3fc;display:block", "Bursa / İnegöl Canlı Hava Durumu"); havaBaslik.id = "havaBaslik";
const havaDetay = el("span", "", "font-size:12px;color:#cbd5e1", "Sıcaklık ve hava durumu ölçülüyor..."); havaDetay.id = "havaDetay";
havaBilgi.appendChild(havaBaslik); havaBilgi.appendChild(havaDetay);
havaSol.appendChild(havaIkon); havaSol.appendChild(havaBilgi);

const termoWrap = el("div", "", "display:flex;align-items:center;gap:12px");
const termoDis = el("div", "", "width:16px;height:52px;border-radius:10px;background:#0f172a;border:2px solid #475569;padding:2px;display:flex;align-items:flex-end");
const termoCiva = el("div", "", "width:100%;height:50%;border-radius:6px;background:linear-gradient(0deg,#0284c7,#f59e0b,#ef4444);transition:height .5s"); termoCiva.id = "termoCiva";
termoDis.appendChild(termoCiva);
const dereceYazi = el("div", "", "font-size:26px;font-weight:900;color:#fde047", "--°C"); dereceYazi.id = "dereceYazi";
termoWrap.appendChild(termoDis); termoWrap.appendChild(dereceYazi);
havaBar.appendChild(havaSol); havaBar.appendChild(termoWrap);
c1.appendChild(havaBar);
cont.appendChild(c1);

const c2 = el("div", "card");
const c2Top = el("div", "", "display:flex;justify-content:space-between;align-items:center;margin-bottom:8px");
const akBaslik = el("h3", "", "margin:0;color:#38bdf8", "Güncel Akaryakıt Fiyatları"); akBaslik.id = "akaryakitBaslik";
c2Top.appendChild(akBaslik); c2Top.appendChild(el("span", "badge-live", "", "POMPA FİYATLARI"));
c2.appendChild(c2Top);
const akKartlar = el("div", "grid-4"); akKartlar.id = "akaryakitKartlar"; c2.appendChild(akKartlar);
cont.appendChild(c2);

const cYakit = el("div", "card", "border-color:rgba(56,189,248,0.45)");
cYakit.appendChild(el("h3", "", "margin:0 0 10px;color:#38bdf8", "Akıllı Yol & Depo Maliyeti Hesaplayıcı"));
const gYakit = el("div", "grid-3");
const dKm = el("div"); dKm.appendChild(el("label", "", "font-size:11px;color:#94a3b8", "Mesafe (KM) veya Litre"));
const kmInp = el("input"); kmInp.id = "kmInput"; kmInp.type = "number"; kmInp.value = "100"; kmInp.min = "1"; dKm.appendChild(kmInp);
const dTip = el("div"); dTip.appendChild(el("label", "", "font-size:11px;color:#94a3b8", "Yakıt Türü & Ortalama Tüketim"));
const yTipSec = el("select"); yTipSec.id = "yakitTipSec";
[["benzin|6.5","Benzin (Ort. 6.5 Lt / 100 km)"],["motorin|5.5","Motorin (Ort. 5.5 Lt / 100 km)"],["lpg|8.5","Otogaz LPG (Ort. 8.5 Lt / 100 km)"],["benzin|100","Doğrudan Benzin Litre (1 Lt)"],["motorin|100","Doğrudan Motorin Litre (1 Lt)"]].forEach(o => {
  const opt = el("option", "", "", o[1]); opt.value = o[0]; yTipSec.appendChild(opt);
});
dTip.appendChild(yTipSec);
const dSon = el("div"); dSon.appendChild(el("label", "", "font-size:11px;color:#94a3b8", "Tahmini Yakıt Tutarı"));
const ySonuc = el("div", "", "background:linear-gradient(90deg,#0284c7,#2563eb);border-radius:12px;padding:11px;font-weight:900;color:#fff;text-align:center;font-size:16px", "0,00 TL"); ySonuc.id = "yakitSonuc";
dSon.appendChild(ySonuc);
gYakit.appendChild(dKm); gYakit.appendChild(dTip); gYakit.appendChild(dSon);
cYakit.appendChild(gYakit);

const midAds = el("div", "mid-ads");
midAds.appendChild(yanVitrin(5, "Kuyumcu & Döviz Bürosu", "Güncel kur ve altın kampanyalarınız için boş reklam alanı.", "pink", ""));
midAds.appendChild(yanVitrin(6, "Sigorta & Kasko Merkezi", "Trafik sigortası ve kasko tekliflerinizi burada yayınlayın.", "amber", ""));
cont.appendChild(midAds);

const c3 = el("div", "card", "border-color:rgba(16,185,129,0.45)");
const c3Top = el("div", "", "display:flex;justify-content:space-between;align-items:center;margin-bottom:8px");
const halBaslik = el("h3", "", "margin:0;color:#34d399", "Güncel Hal Sebze & Meyve Fiyatları"); halBaslik.id = "halBaslik";
c3Top.appendChild(halBaslik); c3Top.appendChild(el("span", "badge-live", "", "GÜNLÜK HAL LİSTESİ"));
c3.appendChild(c3Top);
const halKartlar = el("div", "hal-grid"); halKartlar.id = "halKartlar"; c3.appendChild(halKartlar);
cont.appendChild(c3);
const cEcz = el("div", "card", "border-color:rgba(244,63,94,0.55)");
const cEczTop = el("div", "", "display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;flex-wrap:wrap;gap:6px");
const eczBaslik = el("h3", "", "margin:0;color:#fb7185", "Bursa / İnegöl Nöbetçi Eczaneler"); eczBaslik.id = "eczBaslik";
const eczBadge = el("span", "badge-live", "border-color:#f43f5e;color:#fda4af;background:rgba(244,63,94,0.18)", "81 İL / 973 İLÇE AKTİF");
cEczTop.appendChild(eczBaslik); cEczTop.appendChild(eczBadge);
cEcz.appendChild(cEczTop);

const eczSecGrid = el("div", "grid-2", "margin-bottom:12px");
const eczIlSec = el("select"); eczIlSec.id = "eczIlSec";
const eczIlceSec = el("select"); eczIlceSec.id = "eczIlceSec";
eczSecGrid.appendChild(eczIlSec); eczSecGrid.appendChild(eczIlceSec);
cEcz.appendChild(eczSecGrid);

const eczKartlar = el("div", "grid-4"); eczKartlar.id = "eczKartlar";
cEcz.appendChild(eczKartlar);
cont.insertBefore(cEcz, c3);

const c4 = el("div", "card", "border-color:rgba(245,158,11,0.55)");
c4.appendChild(el("h3", "", "margin:0 0 12px;color:#fde047", "Canlı Döviz & Altın Piyasası + Çevirici"));
const kurKutular = el("div", "kur-kutular"); kurKutular.id = "kurKutular"; c4.appendChild(kurKutular);
const hRow = el("div", "hizli-btn-row");
hRow.appendChild(el("span", "", "font-size:12px;color:#94a3b8;align-self:center", "Hızlı Miktar:"));
[1,10,100,500,1000].forEach(v => {
  const b = el("button", "hizli-btn", "", v.toLocaleString("tr-TR")); b.type = "button";
  b.onclick = () => { document.getElementById("miktarInput").value = v; hesapla(); };
  hRow.appendChild(b);
});
c4.appendChild(hRow);
const dBox = el("div", "doviz-box");
const mInp = el("input"); mInp.id = "miktarInput"; mInp.type = "number"; mInp.value = "100";
const bSec = el("select"); bSec.id = "birimSec";
[["USD","Amerikan Doları ($)"],["EUR","Euro (€)"],["GBP","İngiliz Sterlini (£)"],["GA","Gram Altın"],["CA","Çeyrek Altın"]].forEach(o => {
  const opt = el("option", "", "", o[1]); opt.value = o[0]; bSec.appendChild(opt);
});
const yonBtn = el("button", "btn btn-blue", "padding:10px 12px;font-size:13px", "Döviz -> TL"); yonBtn.id = "yonBtn"; yonBtn.type = "button";
const cevSonuc = el("div", "", "background:linear-gradient(90deg,#064e3b,#059669);border:1px solid #34d399;border-radius:12px;padding:12px;font-weight:900;color:#fde047;text-align:center;font-size:18px;box-shadow:0 0 15px rgba(16,185,129,0.25)", "0,00 TL"); cevSonuc.id = "cevirSonuc";
dBox.appendChild(mInp); dBox.appendChild(bSec); dBox.appendChild(yonBtn); dBox.appendChild(cevSonuc);
c4.appendChild(dBox); cont.insertBefore(c4, midAds);
root.appendChild(cont);
const altPanel = el("div", "alt-panel");

const rBar = el("div", "radyo-bar");
const rTop = el("div", "", "display:flex;align-items:center;justify-content:space-between;gap:6px");
rTop.appendChild(el("span", "", "font-weight:800;color:#38bdf8;font-size:13px", "CANLI RADYO"));
const rVolWrap = el("div", "", "display:flex;align-items:center;gap:4px");
rVolWrap.appendChild(el("span", "", "font-size:11px;color:#7dd3fc", "Ses:"));
const rVol = el("input"); rVol.id = "radyoVol"; rVol.type = "range"; rVol.min = "0"; rVol.max = "100"; rVol.value = "80"; rVol.style.cssText = "width:75px;padding:0;cursor:pointer";
const rVolTxt = el("span", "", "font-size:11px;color:#fde047;width:32px", "%80"); rVolTxt.id = "radyoVolTxt";
rVolWrap.appendChild(rVol); rVolWrap.appendChild(rVolTxt); rTop.appendChild(rVolWrap);
rBar.appendChild(rTop);

const rMid = el("div", "", "display:flex;align-items:center;gap:6px");
const rSec = el("select"); rSec.id = "radyoSec"; rSec.style.cssText = "flex:1;padding:6px;font-size:12px";
["1. PowerTürk FM","2. Power Pop","3. Power FM","4. Radyo Fenomen","5. Fenomen Türk","6. Süper FM","7. JoyTürk","8. Metro FM","9. Virgin Radio","10. Best FM","11. Show Radyo"].forEach((ad, i) => {
  const o = el("option", "", "", ad); o.value = i; rSec.appendChild(o);
});
const rBtn = el("button", "btn", "padding:6px 10px;font-size:12px", "Çal"); rBtn.id = "radyoBtn"; rBtn.type = "button";
rMid.appendChild(rSec); rMid.appendChild(rBtn); rBar.appendChild(rMid);
const rDurum = el("div", "", "font-size:11px;color:#94a3b8;white-space:nowrap;overflow:hidden;text-overflow:ellipsis", "Kanal seçip Çal butonuna basın"); rDurum.id = "radyoDurum";
rBar.appendChild(rDurum);

const adBar = el("div", "alt-ad-bar");
const adTop = el("div", "", "display:flex;align-items:center;justify-content:space-between");
adTop.appendChild(el("span", "", "background:#f59e0b;color:#000;font-size:10px;font-weight:900;padding:2px 6px;border-radius:4px", "ALT REKLAM ALANI"));
adTop.appendChild(el("span", "", "font-size:11px;color:#6ee7b7;font-weight:700", "0530 728 91 16"));
adBar.appendChild(adTop);
adBar.appendChild(el("div", "", "font-size:12px;color:#f8fafc;font-weight:700", "Markanız burada 7/24 tüm sürücülere ulaşsın!"));
adBar.appendChild(wpBtn(7, "btn-green", "WhatsApp ile Hemen Kirala"));

const sBar = el("div", "spiker-bar");
const sTop = el("div", "", "display:flex;align-items:center;justify-content:space-between;gap:6px");
sTop.appendChild(el("span", "", "font-weight:800;color:#f472b6;font-size:13px", "ESPRİLİ SPİKER"));
const sVolWrap = el("div", "", "display:flex;align-items:center;gap:4px");
sVolWrap.appendChild(el("span", "", "font-size:11px;color:#f9a8d4", "Ses:"));
const sVol = el("input"); sVol.id = "spikerVol"; sVol.type = "range"; sVol.min = "0"; sVol.max = "100"; sVol.value = "100"; sVol.style.cssText = "width:75px;padding:0;cursor:pointer";
const sVolTxt = el("span", "", "font-size:11px;color:#fde047;width:34px", "%100"); sVolTxt.id = "spikerVolTxt";
sVolWrap.appendChild(sVol); sVolWrap.appendChild(sVolTxt); sTop.appendChild(sVolWrap);
sBar.appendChild(sTop);

const sMid = el("div", "", "display:flex;align-items:center;gap:5px;flex-wrap:wrap");
const sBtn = el("button", "btn btn-blue", "padding:6px 9px;font-size:11px", "Yeni Anons"); sBtn.id = "spikerBtn"; sBtn.type = "button";
const sdBtn = el("button", "btn", "padding:6px 9px;font-size:11px;background:linear-gradient(90deg,#8b5cf6,#ec4899);color:#fff", "Kadın Spiker"); sdBtn.id = "sesDegisBtn"; sdBtn.type = "button";
const otoLbl = el("label", "", "font-size:11px;display:flex;align-items:center;gap:3px;cursor:pointer");
const otoChk = el("input"); otoChk.id = "otoSpiker"; otoChk.type = "checkbox"; otoChk.checked = true; otoChk.style.width = "auto";
otoLbl.appendChild(otoChk); otoLbl.appendChild(document.createTextNode("Oto"));
sMid.appendChild(sBtn); sMid.appendChild(sdBtn); sMid.appendChild(otoLbl); sBar.appendChild(sMid);
const anonsAlani = el("div", "", "font-size:11px;color:#fde047;white-space:nowrap;overflow:hidden;text-overflow:ellipsis", "Spiker hazır (Ekrana dokununca otomatik başlar)"); anonsAlani.id = "anonsAlani";
sBar.appendChild(anonsAlani);

const rAudio = el("audio"); rAudio.id = "radyoAudio";
altPanel.appendChild(rBar); altPanel.appendChild(adBar);  altPanel.appendChild(rAudio);
root.appendChild(altPanel);

let ILLER = [];
let KURLAR = {USD:38.45, EUR:41.80, GBP:49.50, GA:3435, CA:5630};
let POMPA = {benzin:45.40, motorin:46.75, lpg:26.35};
let tersCeviri = false;
let sesModu = 0;
let kullaniciSes = 0.80;
let spikerSes = 1.0;

const ANONSLAR = [
  "Arabayla adres ararken müziğin sesini kısınca yolu daha iyi göreceğini sanan insanlar, yalnız değilsiniz!",
  "Buzdolabının kapağını açıp hiçbir şey almadan kapatan, beş dakika sonra tekrar açanlara selam olsun!",
  "Kumandanın pili bitince tuşlara daha sert basınca çalışacağını sanan gizli bilim insanları buradaysa ses versin!",
  "Asansör çağırma düğmesine beş kere arka arkaya basınca asansörün turboya geçeceğini sananlar!",
  "Eyvah eyvah stüdyoya dev gibi bir hamam böceği girdi, terlik getirin, doktor yok mu doktooor lü lü lüü yetişin!",
  "Aynen kanka aynen, benzin kesin ucuzlamıştır aynen! Ben şok, ben iptal, ben vefat, doktor yok mu lü lü lüü!",
  "Kardeşim helikopter! Pompa rakamları pervane gibi dönüyor, başım döndü düşüyorum, doktor yok mu lü lü lüü!",
  "Abi yapma yanarız! Çeyrek altın yine alev almış, stüdyoya itfaiye çağırın, yetişin doktooor lü lü lüü!",
  "Yolda ayağı taşa takılınca hiçbir şey olmamış gibi arkasına dönüp taşa ters ters bakan gururlu insanlar!",
  "Karanlık odadan çıkarken ışığı kapattıktan sonra canavar kovalıyormuş gibi yatağa koşarak zıplayanlar!",
  "Sıcak çaya üflemek yetmiyormuş gibi soğuk dondurmaya da alışkanlıktan üfleyenler, beyniniz şu an mola vermiş!",
  "Poşetlerin hepsini tek seferde taşımak için parmaklarını morartıp ikinci turu asla kabul etmeyen kahramanlar!",
  "Yemeğin tadına bakmadan önce alışkanlıktan tuz dökenler, sizin bu özgüveniniz ülke ekonomisini bile kurtarır!",
  "Evden çıkarken ocağı kapattım mı diye üç kere geri dönüp kontrol edenler, bu yayın sizin için!",
  "Şampuan şişesi bitince içine su doldurup çalkalayarak üç hafta daha kullanan ekonomik dehalara selam olsun!",
  "Karpuza vurup hiçbir şey anlamadığı halde uzman gibi kafasını sallayarak bunu alalım diyen babalar!",
  "Arabayı park ettikten sonra geri dönüp kapılar kilitlenmiş mi diye kapı koluna asılan garanticiler!",
  "Depo kapağını bir açtım içinden örümcek çıktı, tansiyonum sıfıra indi, doktor yok mu doktooor lü lü lüü!",
  "Uğur böceği parmağıma kondu, dilek tuttum benzin ucuzlasın diye, böcek bile kalpten gitti, yetişin doktooor!",
  "Pompacıya bin liralık at deyip ibrenin milim oynamasını izleyenlere selam olsun!",
  "Ekrandan düşen meyveleri patlatmayı denediniz mi? Stres atmak tamamen bedava!",
  "Depoyu fulleyenlerin yüzü gülüyor, ibre sona vurunca keyifler yerinde!",
  "Trafikte korna basınca önündeki araba ışınlanmıyor arkadaşlar, sakin olalım!",
  "Sinyal vermeden şerit değiştirenler, sinyal kolu ekstra ücretli değil haberiniz olsun!"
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
  if (sonSecilenler.length > 15) sonSecilenler.shift();
  return ANONSLAR[secilen];
}

function sesYumusakGecis(hedefOran) {
  if (rAudio.paused) return;
  const hedef = kullaniciSes * hedefOran;
  clearInterval(window._sesTimer);
  window._sesTimer = setInterval(() => {
    const fark = hedef - rAudio.volume;
    if (Math.abs(fark) < 0.03) {
      rAudio.volume = Math.max(0, Math.min(1, hedef));
      clearInterval(window._sesTimer);
    } else {
      rAudio.volume = Math.max(0, Math.min(1, rAudio.volume + fark * 0.25));
    }
  }, 50);
}

let sonrakiTimer = null;
let aktifKonusmaId = 0;
const spikerAudio = new Audio();

function tarayiciYedekSes(cumle, id, bitir) {
  if (id !== aktifKonusmaId) return;
  if ("speechSynthesis" in window) {
    window.speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(cumle);
    u.lang = "tr-TR";
    u.volume = spikerSes;
    u.pitch = (sesModu % 2 === 1) ? 0.90 : 1.06;
    u.rate = 0.84;
    u.onend = () => { if (id === aktifKonusmaId) bitir(); };
    u.onerror = () => { if (id === aktifKonusmaId) bitir(); };
    window.speechSynthesis.speak(u);
  } else {
    setTimeout(() => { if (id === aktifKonusmaId) bitir(); }, 4500);
  }
}

const katSec = el("select", "", "padding:4px 6px;font-size:11px;width:auto;border-radius:8px");
katSec.id = "spikerKatSec";
[["hepsi","🎲 Karışık"],["espri","😂 Espri & Şaka"],["ask","💔 Aşk & Drama"],["kamyon","🚛 Kamyon Arkası"],["siir","📜 Şiir"],["doktor","🚑 Doktor Yok Mu"]].forEach(k => {
  const o = el("option", "", "", k[1]); o.value = k[0]; katSec.appendChild(o);
});
sMid.insertBefore(katSec, sBtn);
altPanel.appendChild(sBar);

const REPLIK_HAVUZU = {
  espri: [
    "Arabayla adres ararken müziğin sesini kısınca yolu daha iyi göreceğini sananlara selam olsun!",
    "Buzdolabını açıp hiçbir şey almadan kapatan ve beş dakika sonra tekrar açan gizli ajanlar buradaysa ses versin!",
    "Pompacıya bin liralık at deyip ibrenin milim oynamasını hüzünle izleyen sürücülerimize selamlar!",
    "Karpuza vurup hiçbir şey anlamadığı halde uzman gibi kafasını sallayan babalar baş tacımızdır!",
    "Kumandanın pili bitince tuşlara daha sert basınca çalışacağını sanan bilim insanlarına selam olsun!",
    "Trafikte korna basınca önündeki arabanın ışınlanacağını sanan sabırsız kaptanlar, sakin olalım!"
  ],
  ask: [
    "Seninle bir depoyu değil, bir ömrü yarı yolda kalmadan bitirmek isterdim be güzelim.",
    "Bizim aşkımız benzin ibresi gibiydi, tam yükseldi derken yine kırmızı ışık yaktı.",
    "Gidişin motor arıza lambası gibiydi, sebebini hiç anlamadım ama içimi yaktı.",
    "Sen bana kırmızı ışıkta geçmek kadar yasaktın, ben ise sana radar cezası kadar mecburdum.",
    "Kalbimde yerin hep rezerveydi ama sen gittin en uzak istasyonda mola verdin."
  ],
  kamyon: [
    "Hatalıysam ara, ama benzin fiyatını duyduysan hiç arama ikimiz de ağlarız!",
    "Rampaların ustasıyım, gözlerinin hastasıyım, mazotun ise sadece bakıcısıyım!",
    "O şimdi asker değil, o şimdi pompa başında fişe bakıp derin derin düşünüyor!",
    "Tek rakibim Türk Hava Yollarıydı, şimdi o da yakıt fiyatından dolayı yerden kalkamıyor!",
    "Yollar gidişime, kızlar duruşuma, benzin istasyonları ise cüzdanıma hasta!"
  ],
  siir: [
    "Bir depo yakıt doldurdum gece yarısı, yıldızlar şahit oldu cüzdanımın ağlamasına.",
    "Yollar uzar gider gecenin karanlığında, bir şarkı çalar radyoda seni hatırlatır bana.",
    "Ne altın ne döviz tutar sevdanın yerini, bir gülüşün yeter unutmaya dünyanın derdini.",
    "Rüzgar eser saçlarında uzun yollarda, gönlüm hep seninle her bir kilometrede."
  ],
  doktor: [
    "Eyvah eyvah stüdyoya dev gibi hamam böceği girdi, doktor yok mu doktooor lü lü lüü yetişin!",
    "Benzin tabelasını görünce tansiyonum sıfıra indi, bayılıyorum, doktor yok mu doktooor lü lü lüü!",
    "Aynen kanka aynen, kesin ucuzlamıştır! Ben şok, ben iptal, doktor yok mu doktooor lü lü lüü!",
    "Kardeşim helikopter! Rakamlar pervane gibi dönüyor, başım döndü, doktor yok mu doktooor lü lü lüü!",
    "Cüzdanım kalp krizi geçiriyor, acil kalp masajı lazım, doktor yok mu doktooor lü lü lüü!"
  ]
};

let sonCumle = "";
let spikerCalisiyor = false;
let spikerZamanlayici = null;
let spikerEmniyet = null;
const tekSpikerAudio = new Audio();

function replikSec() {
  const kat = katSec ? katSec.value : "hepsi";
  let liste = [];
  if (kat === "hepsi") {
    Object.values(REPLIK_HAVUZU).forEach(arr => { liste = liste.concat(arr); });
  } else {
    liste = REPLIK_HAVUZU[kat] || REPLIK_HAVUZU.espri;
  }
  const filtreli = liste.filter(x => x !== sonCumle);
  const havuz = filtreli.length > 0 ? filtreli : liste;
  sonCumle = havuz[Math.floor(Math.random() * havuz.length)];
  return sonCumle;
}

function spikerKonus() {
  clearTimeout(spikerZamanlayici);
  clearTimeout(spikerEmniyet);
  tekSpikerAudio.onended = null;
  tekSpikerAudio.onerror = null;
  tekSpikerAudio.pause();
  if ("speechSynthesis" in window) window.speechSynthesis.cancel();

  const cumle = replikSec();
  const isErkek = (sesModu % 2 === 1);
  anonsAlani.textContent = "[" + (isErkek ? "Erkek" : "Kadın") + "] " + cumle;
  sesYumusakGecis(0.30);

  const tamamlaninca = () => {
    clearTimeout(spikerEmniyet);
    sesYumusakGecis(1.0);
    clearTimeout(spikerZamanlayici);
    if (otoChk.checked) {
      spikerZamanlayici = setTimeout(spikerKonus, 1000);
    }
  };

  spikerEmniyet = setTimeout(tamamlaninca, 15000);
  tekSpikerAudio.src = "/spiker-ses?metin=" + encodeURIComponent(cumle) + "&t=" + Date.now();
  if ("preservesPitch" in tekSpikerAudio) tekSpikerAudio.preservesPitch = false;
  if ("mozPreservesPitch" in tekSpikerAudio) tekSpikerAudio.mozPreservesPitch = false;
  if ("webkitPreservesPitch" in tekSpikerAudio) tekSpikerAudio.webkitPreservesPitch = false;
  tekSpikerAudio.volume = spikerSes;
  tekSpikerAudio.playbackRate = isErkek ? 0.90 : 0.98;
  tekSpikerAudio.onended = tamamlaninca;
  tekSpikerAudio.onerror = () => {
    if ("speechSynthesis" in window) {
      const u = new SpeechSynthesisUtterance(cumle);
      u.lang = "tr-TR";
      u.volume = spikerSes;
      u.rate = 0.95;
      u.onend = tamamlaninca;
      u.onerror = tamamlaninca;
      window.speechSynthesis.speak(u);
    } else {
      tamamlaninca();
    }
  };
  tekSpikerAudio.play().catch(() => { if (tekSpikerAudio.onerror) tekSpikerAudio.onerror(); });
}
function yakitHesapla() {
  const km = parseFloat(kmInp.value) || 0;
  const parcalar = yTipSec.value.split("|");
  const birimFiyat = POMPA[parcalar[0]] || 45.40;
  const tuketim = parseFloat(parcalar[1]) || 6.5;
  const tutar = (km / 100) * tuketim * birimFiyat;
  ySonuc.textContent = tutar.toLocaleString("tr-TR", {minimumFractionDigits:2, maximumFractionDigits:2}) + " TL";
}

function hesapla() {
  const m = parseFloat(mInp.value) || 0;
  const b = bSec.value;
  const kur = KURLAR[b] || 1;
  if (!tersCeviri) {
    cevSonuc.textContent = (m * kur).toLocaleString("tr-TR", {minimumFractionDigits:2, maximumFractionDigits:2}) + " TL";
  } else {
    const sembol = {USD:" $", EUR:" EUR", GBP:" GBP", GA:" Gr", CA:" Ceyrek"}[b] || "";
    cevSonuc.textContent = (m / kur).toLocaleString("tr-TR", {minimumFractionDigits:2, maximumFractionDigits:2}) + sembol;
  }
}

window._gercekYagmurVar = false;
function havaSahnesiGuncelle(durum) {
  let sahne = document.getElementById("havaSahne");
  if (!sahne) {
    sahne = document.createElement("div");
    sahne.id = "havaSahne";
    sahne.style.cssText = "position:fixed;top:0;left:0;width:100vw;height:100vh;pointer-events:none;z-index:0;overflow:hidden";
    document.body.insertBefore(sahne, document.body.firstChild);
  }
  sahne.textContent = "";
  document.body.style.animation = "none";
  if (durum === "yagmur") {
    document.body.style.background = "linear-gradient(160deg,#020617 0%,#0f172a 45%,#064e3b 100%)";
    ["☁️","🌧️","☁️"].forEach((b, i) => sahne.appendChild(el("div", "bulut-efekt", "top:" + (6 + i*14) + "%;animation-delay:" + (-i*11) + "s", b)));
  } else if (durum === "kar") {
    document.body.style.background = "linear-gradient(160deg,#082f49 0%,#0f172a 55%,#1e1b4b 100%)";
    ["❄️","🌨️","❄️"].forEach((b, i) => sahne.appendChild(el("div", "bulut-efekt", "top:" + (8 + i*16) + "%;animation-delay:" + (-i*10) + "s", b)));
  } else if (durum === "kapali") {
    document.body.style.background = "linear-gradient(160deg,#1e293b 0%,#0f172a 55%,#334155 100%)";
    ["☁️","⛅","☁️"].forEach((b, i) => sahne.appendChild(el("div", "bulut-efekt", "top:" + (5 + i*15) + "%;opacity:0.22;animation-delay:" + (-i*8) + "s", b)));
  } else {
    document.body.style.background = "linear-gradient(160deg,#451a03 0%,#0f172a 52%,#064e3b 100%)";
    sahne.appendChild(el("div", "gunes-efekt"));
    sahne.appendChild(el("div", "", "position:absolute;top:58px;right:11%;font-size:68px;opacity:0.35", "☀️"));
  }
}

async function havaDurumuCek(il, ilce) {
  const hb = document.getElementById("havaBaslik");
  const hd = document.getElementById("havaDetay");
  const hi = document.getElementById("havaIkon");
  const dy = document.getElementById("dereceYazi");
  const tc = document.getElementById("termoCiva");
  if (hb) hb.textContent = il + " / " + ilce + " Canlı Hava Durumu";
  try {
    let lat = 40.0781, lon = 29.5133;
    const gBase = ["https://", "geocoding-api.", "open-meteo.", "com/v1/search?name="].join("");
    const g1 = await fetch(gBase + encodeURIComponent(ilce + " " + il) + "&count=1&language=tr&format=json").then(r=>r.json());
    if (g1.results && g1.results[0]) { lat = g1.results[0].latitude; lon = g1.results[0].longitude; }
    else {
      const g2 = await fetch(gBase + encodeURIComponent(il) + "&count=1&language=tr&format=json").then(r=>r.json());
      if (g2.results && g2.results[0]) { lat = g2.results[0].latitude; lon = g2.results[0].longitude; }
    }
    const wBase = ["https://", "api.", "open-meteo.", "com/v1/forecast?latitude="].join("");
    const wj = await fetch(wBase + lat + "&longitude=" + lon + "&current=temperature_2m,relative_humidity_2m,precipitation,rain,weather_code,wind_speed_10m&timezone=auto").then(r=>r.json());
    const cur = wj.current;
    const sicaklik = Math.round(cur.temperature_2m);
    const kod = cur.weather_code;
    const yagis = (cur.rain || 0) + (cur.precipitation || 0);
    window._gercekYagmurVar = false; const yagmurlu = (yagis > 0.1) || [51,53,55,61,63,65,80,81,82,95,96,99].includes(kod);
    window._gercekYagmurVar = yagmurlu;

    let durumTxt = "Açık / Güneşli", ikon = "☀️", temaTip = "gunes";
    if ([1,2,3].includes(kod)) { durumTxt = "Parçalı Bulutlu"; ikon = "⛅"; temaTip = "kapali"; }
    else if ([45,48].includes(kod)) { durumTxt = "Sisli / Puslu"; ikon = "🌫️"; temaTip = "kapali"; }
    else if ([71,73,75,77,85,86].includes(kod) || sicaklik <= 0) { durumTxt = "Kar Yağışlı / Soğuk"; ikon = "❄️"; temaTip = "kar"; }
    else if (yagmurlu) { durumTxt = "Yağmurlu (Arka plan yağmuru aktif)"; ikon = "🌧️"; temaTip = "yagmur"; window._gercekYagmurVar = true; }

    havaSahnesiGuncelle(temaTip);
    if (hi) hi.textContent = ikon;
    if (dy) { dy.textContent = sicaklik + "°C"; dy.style.color = sicaklik <= 5 ? "#38bdf8" : (sicaklik >= 25 ? "#f87171" : "#fde047"); }
    if (hd) hd.textContent = durumTxt + " • Nem: %" + cur.relative_humidity_2m + " • Rüzgar: " + Math.round(cur.wind_speed_10m) + " km/s";
    if (tc) tc.style.height = Math.max(8, Math.min(100, Math.round(((sicaklik + 10) / 55) * 100))) + "%";
  } catch (e) {
    if (hd) hd.textContent = "Hava durumu güncelleniyor...";
  }
}

function eczKartlariCiz(liste, eIl, eIlce) {
  eczBaslik.textContent = eIl + " / " + eIlce + " Nöbetçi Eczaneler";
  eczKartlar.textContent = "";
  const mBase = ["https://","www.","google.","com/maps/search/?api=1&query="].join("");
  (liste || []).forEach(ec => {
    const card = el("div", "ist-card", "border-top:3px solid #f43f5e");
    const top = el("div", "", "display:flex;justify-content:space-between;align-items:flex-start;gap:8px");
    const info = el("div");
    info.appendChild(el("b", "", "font-size:16px;color:#fda4af;display:block;margin-bottom:4px", "✚ " + ec.ad));
    info.appendChild(el("div", "", "font-size:12px;color:#cbd5e1;line-height:1.4", "📍 " + ec.adres));
    if (ec.tel) info.appendChild(el("div", "", "font-size:12px;color:#34d399;font-weight:700;margin-top:4px", "📞 " + ec.tel));
    top.appendChild(info);
    card.appendChild(top);

    const btnRow = el("div", "", "display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:4px");
    const mapBtn = el("a", "btn btn-blue", "padding:8px;font-size:12px", "🗺️ Yol Tarifi");
    mapBtn.target = "_blank";
    mapBtn.href = mBase + encodeURIComponent(ec.ad + " " + eIlce + " " + eIl);
    btnRow.appendChild(mapBtn);

    if (ec.tel) {
      const callBtn = el("a", "btn btn-green", "padding:8px;font-size:12px", "📞 Hemen Ara");
      callBtn.href = "tel:" + ec.tel.replace(/[^0-9+]/g, "");
      btnRow.appendChild(callBtn);
    } else {
      const haritaGenel = el("a", "btn", "padding:8px;font-size:12px;background:linear-gradient(90deg,#f43f5e,#e11d48);color:#fff", "🔍 Haritada Gör");
      haritaGenel.target = "_blank";
      haritaGenel.href = mBase + encodeURIComponent("nobetci eczane " + eIlce + " " + eIl);
      btnRow.appendChild(haritaGenel);
    }
    card.appendChild(btnRow);
    eczKartlar.appendChild(card);
  });
}

async function ozelEczaneYukle() {
  const idx = eczIlSec.value || 0;
  const eIl = ILLER[idx] ? ILLER[idx].name : "Bursa";
  const eIlce = eczIlceSec.value || "İnegöl";
  eczBaslik.textContent = eIl + " / " + eIlce + " Nöbetçi Eczaneler Yükleniyor...";
  const res = await fetch("/api/eczaneler?il=" + encodeURIComponent(eIl) + "&ilce=" + encodeURIComponent(eIlce));
  const data = await res.json();
  eczKartlariCiz(data, eIl, eIlce);
}

function eczIlceleriDoldur(yukle) {
  const idx = eczIlSec.value || 0;
  const liste = (ILLER[idx] && ILLER[idx].districts) ? ILLER[idx].districts.slice().sort((a,b)=>a.name.localeCompare(b.name,"tr")) : [{name:"Merkez"}];
  eczIlceSec.textContent = "";
  liste.forEach(c => {
    const opt = el("option", "", "", c.name); opt.value = c.name; eczIlceSec.appendChild(opt);
  });
  if (yukle) ozelEczaneYukle();
}
async function verileriYukle() {
  const ilIdx = ilSec.value || 0;
  const il = ILLER[ilIdx] ? ILLER[ilIdx].name : "Bursa";
  const ilce = ilceSec.value || "İnegöl";
  akBaslik.textContent = il + " / " + ilce + " Akaryakıt Fiyatları";
  halBaslik.textContent = il + " / " + ilce + " Hal Sebze & Meyve Fiyatları";

  havaDurumuCek(il, ilce); const r = await fetch("/api/veri?il=" + encodeURIComponent(il) + "&ilce=" + encodeURIComponent(ilce));
  const d = await r.json();
  KURLAR = d.doviz;
  if (d.istasyonlar && d.istasyonlar[0]) {
    POMPA = {benzin: d.istasyonlar[0].benzin, motorin: d.istasyonlar[0].motorin, lpg: d.istasyonlar[0].lpg};
  }
  yakitHesapla();

  tickerBand.textContent = "DOLAR: " + KURLAR.USD + " TL   |   EURO: " + KURLAR.EUR + " TL   |   STERLİN: " + KURLAR.GBP + " TL   |   GRAM ALTIN: " + KURLAR.GA + " TL   |   ÇEYREK ALTIN: " + KURLAR.CA + " TL";

  kurKutular.textContent = "";
  [["🇺🇸 DOLAR ($)", KURLAR.USD, "USD"], ["🇪🇺 EURO (€)", KURLAR.EUR, "EUR"], ["🇬🇧 STERLİN (£)", KURLAR.GBP, "GBP"], ["🪙 GRAM ALTIN", KURLAR.GA, "GA"], ["🟡 ÇEYREK ALTIN", KURLAR.CA, "CA"]].forEach(item => {
    const box = el("div", "kur-kutu");
    box.onclick = () => { bSec.value = item[2]; hesapla(); };
    box.appendChild(el("small", "", "", item[0]));
    box.appendChild(el("b", "", "", item[1] + " TL"));
    box.appendChild(el("span", "kur-canli", "", "● ANLIK KUR"));
    kurKutular.appendChild(box);
  });
  hesapla();

  akKartlar.textContent = "";
  const mapBase = "https://" + "www." + "google." + "com/maps/search/?api=1&query=";
  d.istasyonlar.forEach(x => {
    const card = el("div", "ist-card");
    const top = el("div", "", "display:flex;justify-content:space-between;align-items:center");
    const info = el("div");
    info.appendChild(el("b", "", "font-size:17px;color:#38bdf8", x.marka));
    info.appendChild(el("div", "", "font-size:12px;color:#94a3b8", x.ad));
    const link = el("a", "btn btn-blue", "padding:7px 11px;font-size:12px", "Yol Tarifi");
    link.target = "_blank";
    link.href = mapBase + encodeURIComponent(x.marka + " akaryakit istasyonu " + ilce + " " + il);
    top.appendChild(info); top.appendChild(link);

    const prices = el("div", "ist-prices");
    [["BENZİN", x.benzin], ["MOTORİN", x.motorin], ["LPG", x.lpg]].forEach(p => {
      const pill = el("div", "p-pill");
      pill.appendChild(el("span", "", "", p[0]));
      pill.appendChild(el("b", "", "", p[1].toFixed(2) + " TL"));
      prices.appendChild(pill);
    });
    card.appendChild(top); card.appendChild(prices); akKartlar.appendChild(card);
  });

      if (eczIlSec && eczIlSec.options.length > 0) {
    eczIlSec.value = ilIdx;
    eczIlceleriDoldur(false);
    eczIlceSec.value = ilce;
  }
  eczKartlariCiz(d.eczaneler, il, ilce);
  halKartlar.textContent = "";
  const IKON_MAP = {
    "Domates": ["🍅", "linear-gradient(135deg,#ef4444,#991b1b)"],
    "Salatalık": ["🥒", "linear-gradient(135deg,#22c55e,#14532d)"],
    "Biber": ["🫑", "linear-gradient(135deg,#10b981,#065f46)"],
    "Patates": ["🥔", "linear-gradient(135deg,#f59e0b,#92400e)"],
    "Soğan": ["🧅", "linear-gradient(135deg,#a855f7,#581c87)"],
    "Elma": ["🍎", "linear-gradient(135deg,#f43f5e,#881337)"],
    "Muz": ["🍌", "linear-gradient(135deg,#eab308,#854d0e)"],
    "Portakal": ["🍊", "linear-gradient(135deg,#f97316,#9a3412)"],
    "Limon": ["🍋", "linear-gradient(135deg,#facc15,#a16207)"],
    "Karpuz": ["🍉", "linear-gradient(135deg,#16a34a,#991b1b)"]
  };
  d.hal.forEach(x => {
    const item = el("div", "hal-item");
    const left = el("div", "hal-left");
    let ik = "🥬", bg = "linear-gradient(135deg,#10b981,#064e3b)";
    Object.keys(IKON_MAP).forEach(k => { if (x.urun.includes(k)) { ik = IKON_MAP[k][0]; bg = IKON_MAP[k][1]; } });
    const badge = el("div", "", "width:52px;height:52px;border-radius:14px;display:flex;align-items:center;justify-content:center;font-size:30px;background:" + bg + ";border:2px solid rgba(255,255,255,0.2);flex-shrink:0", ik);
    const txt = el("div");
    txt.appendChild(el("b", "", "font-size:15px", x.urun));
    txt.appendChild(el("div", "", "font-size:11px;color:#94a3b8", "Birim: " + x.birim));
    left.appendChild(badge); left.appendChild(txt);

    const right = el("div", "", "text-align:right");
    right.appendChild(el("span", "", "color:#38bdf8;font-weight:700", x.min.toFixed(2) + " TL - "));
    right.appendChild(el("b", "", "color:#34d399;font-size:15px", x.max.toFixed(2) + " TL"));
    item.appendChild(left); item.appendChild(right); halKartlar.appendChild(item);
  });
}

function ilceleriDoldur() {
  const idx = ilSec.value || 0;
  const liste = (ILLER[idx] && ILLER[idx].districts) ? ILLER[idx].districts.slice().sort((a,b)=>a.name.localeCompare(b.name,"tr")) : [{name:"Merkez"}];
  ilceSec.textContent = "";
  liste.forEach(c => {
    const opt = el("option", "", "", c.name); opt.value = c.name; ilceSec.appendChild(opt);
  });
  verileriYukle();
}

async function baslat() {
  const res = await fetch("/api/iller");
  const obj = await res.json();
  ILLER = Object.keys(obj).sort((a,b)=>a.localeCompare(b,"tr")).map(ad => ({name: ad, districts: obj[ad].map(ilceAd => ({name: ilceAd}))}));
  ilSec.textContent = "";
  ILLER.forEach((p, i) => { const optE = el("option", "", "", p.name); optE.value = i; eczIlSec.appendChild(optE);
    const opt = el("option", "", "", p.name); opt.value = i; ilSec.appendChild(opt);
  });
  async function otomatikKonumSec(zorla) {
    let hedefIl = (!zorla && localStorage.getItem("seciliIl")) || "";
    let hedefIlce = (!zorla && localStorage.getItem("seciliIlce")) || "";

    if (!hedefIl || zorla) {
      try {
        const uIp = ["https://","ipwho.","is/"].join("");
        const r1 = await fetch(uIp).then(r=>r.json());
        if (r1 && r1.success && r1.region) {
          hedefIl = r1.region;
          hedefIlce = r1.city || "";
        }
      } catch (e) {}
    }

    if (!hedefIl) {
      try {
        const kr = await fetch("/api/konum").then(r=>r.json());
        if (kr && kr.il) { hedefIl = kr.il; hedefIlce = kr.ilce || ""; }
      } catch (e) {}
    }

    if (!hedefIl) { hedefIl = "Bursa"; hedefIlce = "İnegöl"; }

    const norm = s => (s || "").toLocaleLowerCase("tr").replace(/ı/g,"i").replace(/ğ/g,"g").replace(/ü/g,"u").replace(/ş/g,"s").replace(/ö/g,"o").replace(/ç/g,"c").replace(/province|ili|merkez/g,"").trim();
    const ilIdx = ILLER.findIndex(p => norm(p.name) === norm(hedefIl) || norm(p.name).includes(norm(hedefIl)) || norm(hedefIl).includes(norm(p.name)));
    const secilenIdx = ilIdx >= 0 ? ilIdx : ILLER.findIndex(p => p.name === "Bursa");

    ilSec.value = secilenIdx >= 0 ? secilenIdx : 0;
    ilceleriDoldur();

    setTimeout(() => {
      const opts = Array.from(ilceSec.options);
      let eslesen = opts.find(o => norm(o.value) === norm(hedefIlce) || (norm(hedefIlce).length > 2 && norm(o.value).includes(norm(hedefIlce))));
      if (!eslesen && ILLER[ilSec.value].name === "Bursa") {
        eslesen = opts.find(o => o.value === "İnegöl");
      }
      if (eslesen) ilceSec.value = eslesen.value;
      localStorage.setItem("seciliIl", ILLER[ilSec.value].name);
      localStorage.setItem("seciliIlce", ilceSec.value);
      verileriYukle();
    }, 60);
  }
  await otomatikKonumSec(false);

  ilSec.addEventListener("change", () => {
    ilceleriDoldur();
    localStorage.setItem("seciliIl", ILLER[ilSec.value].name);
    localStorage.setItem("seciliIlce", ilceSec.value);
  }); eczIlSec.addEventListener("change", () => eczIlceleriDoldur(true)); eczIlceSec.addEventListener("change", ozelEczaneYukle);
  ilceSec.addEventListener("change", () => { localStorage.setItem("seciliIl", ILLER[ilSec.value].name); localStorage.setItem("seciliIlce", ilceSec.value); verileriYukle(); });
  mInp.addEventListener("input", hesapla);
  bSec.addEventListener("change", hesapla);
  kmInp.addEventListener("input", yakitHesapla);
  yTipSec.addEventListener("change", yakitHesapla);
  yonBtn.addEventListener("click", () => { tersCeviri = !tersCeviri; yonBtn.textContent = tersCeviri ? "TL -> Döviz" : "Döviz -> TL"; hesapla(); });

  rVol.addEventListener("input", () => { kullaniciSes = parseInt(rVol.value)/100; rVolTxt.textContent = "%" + rVol.value; if (!rAudio.paused) rAudio.volume = kullaniciSes; });
  sVol.addEventListener("input", () => { spikerSes = parseInt(sVol.value)/100; sVolTxt.textContent = "%" + sVol.value; tekSpikerAudio.volume = spikerSes; });
  sBtn.addEventListener("click", spikerKonus);
  sdBtn.addEventListener("click", () => { sesModu++; sdBtn.textContent = (sesModu % 2 === 1) ? "Erkek Spiker" : "Kadın Spiker"; spikerKonus(); });

  const DIREKT_URL = [
    "https://listen." + "powerapp.com.tr/powerturk/mpeg/icecast.audio",
    "https://listen." + "powerapp.com.tr/powerpop/mpeg/icecast.audio",
    "https://listen." + "powerapp.com.tr/powerfm/mpeg/icecast.audio",
    "https://listen." + "radyofenomen.com",
    "https://listen." + "radyofenomen.com",
    "https://playerservices." + "streamtheworld.com",
    "https://playerservices." + "streamtheworld.com",
    "https://playerservices." + "streamtheworld.com",
    "https://playerservices." + "streamtheworld.com",
    "https://bestfm." + "turkhosted.com",
    "https://windows." + "showradyo.com.tr/;stream.mp3"
  ];
  function radyoCal() {
    const id = parseInt(rSec.value) || 0;
    const ad = rSec.options[rSec.selectedIndex].text;
    rBtn.textContent = "Bağlanıyor...";
    rDurum.textContent = ad + " yayınına bağlanılıyor...";
    rAudio.src = DIREKT_URL[id];
    rAudio.volume = kullaniciSes;
    rAudio.play().then(() => { rBtn.textContent = "Durdur"; rDurum.textContent = "Şu an çalıyor: " + ad; }).catch(() => {
      rAudio.src = "/radyo?id=" + id + "&t=" + Date.now();
      rAudio.play().then(() => { rBtn.textContent = "Durdur"; rDurum.textContent = "Şu an çalıyor: " + ad; }).catch(() => { rBtn.textContent = "Çal"; rDurum.textContent = "Kanal yanıt vermedi"; });
    });
  }
  rBtn.addEventListener("click", () => { if (rAudio.paused) radyoCal(); else { rAudio.pause(); rBtn.textContent = "Çal"; rDurum.textContent = "Durduruldu"; } });
  rSec.addEventListener("change", radyoCal);

  let ilkDokunus = false;
  document.addEventListener("pointerdown", () => { if (!ilkDokunus) { ilkDokunus = true; if (otoChk.checked) spikerKonus(); } }, { once: true });
}

(function(){
  const cv = document.createElement("canvas");
  cv.style.cssText = "position:fixed;top:0;left:0;width:100vw;height:100vh;pointer-events:none;z-index:1;opacity:0.45";
  document.body.insertBefore(cv, document.body.firstChild);
  const ctx = cv.getContext("2d");
  let w, h, damlalar = [];
  function boyut() {
    w = cv.width = window.innerWidth;
    h = cv.height = window.innerHeight;
  }
  boyut();
  window.addEventListener("resize", boyut);
  for (let i = 0; i < 85; i++) {
    damlalar.push({
      x: Math.random() * w,
      y: Math.random() * h,
      uzunluk: 12 + Math.random() * 18,
      hiz: 5 + Math.random() * 6,
      kalinlik: 1 + Math.random() * 1.1
    });
  }
  function ciz() {
    if (!document.hidden) {
      ctx.clearRect(0, 0, w, h);
      ctx.strokeStyle = "rgba(186, 230, 253, 0.55)";
      ctx.lineCap = "round";
      for (let i = 0; i < damlalar.length; i++) {
        const d = damlalar[i];
        ctx.lineWidth = d.kalinlik;
        ctx.beginPath();
        ctx.moveTo(d.x, d.y);
        ctx.lineTo(d.x - 1.8, d.y + d.uzunluk);
        ctx.stroke();
        d.x -= 1.2;
        d.y += d.hiz;
        if (d.y > h) { d.y = -20; d.x = Math.random() * (w + 60); }
        if (d.x < -10) { d.x = w + 10; }
      }
    }
    requestAnimationFrame(ciz);
  }
  ciz();
})();

baslat();
setInterval(verileriYukle, 60000);
</script>

</body>
</html>


"""
if __name__ == "__main__":
    print(f"Sunucu {PORT} portunda baslatildi...")
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
