import geopandas as gpd
import sys, re
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')

# Wiki station data: (wiki_line_code, sequence, station_name)
# Wiki T = GP G, Wiki Z = GP T
wiki_stations = [
    # Asahi Line (A) = GP A
    ('A',1,'Hozumi-Oiwake'),('A',2,'Hon-Kitahama'),('A',3,'Hiyori-cho'),('A',4,'Koen-Minami'),
    ('A',5,'Asahimachi-chuo'),('A',6,'Mugishima-guchi'),('A',7,'Nagashima-Honcho'),('A',8,'Tamashima Kitaguchi'),
    ('A',9,'Iroha'),('A',10,'Tomita'),('A',11,'Asahijima'),('A',12,'Kairyugawa'),
    ('A',13,'Takagawa'),('A',14,'Isaniwa'),('A',15,'Shigemachi'),('A',16,'Asakayama'),
    ('A',17,'Tatsumi'),('A',18,'Tanabe'),('A',19,'Tobe Honmachi'),('A',20,'Tobe Kaigan'),
    # Chuo Line (C) = GP C
    ('C',1,'Okami Chuo'),
    # Nanboku Line (B) = GP B
    ('B',1,'Kume Chuo'),('B',2,'Gotenyama'),('B',3,'Kume Gakuin-mae'),('B',4,'Hanamaki Koen'),
    ('B',5,'Koga'),('B',6,'Tedori Chuo'),('B',7,'Kita Tedori'),('B',8,'Saki'),
    ('B',9,'Hamagawa'),('B',10,'National Stadium'),('B',11,'Hino'),('B',12,'Kasuganohara'),
    ('B',13,'Tokachi'),('B',14,'Kinoshita Park'),('B',15,'Otemachi'),('B',16,'Naiki Mon'),
    ('B',17,'Aoyama Yagura'),('B',18,'Aoyama'),('B',19,'Nanboku Nagashima'),('B',20,'Suminoe'),
    ('B',21,'Chikanada'),('B',22,'Tokushige'),('B',23,'Kasumi'),('B',24,'Kitanada'),
    # Miyoshi Line (M) = GP M
    ('M',1,'Yuyama Chuo'),('M',2,'Higashi-Yuyama'),('M',3,'Nishi-Sugisawa'),('M',4,'Hon-Sugisawa'),
    ('M',5,'Sakura'),('M',6,'Iwaida'),('M',7,'Kanda Park'),('M',8,'Kandacho'),
    ('M',9,'Tatara'),('M',10,'Mizusawa'),('M',11,'Kawabata-kyo'),('M',12,'Misake'),
    ('M',13,'Nishi-Kamiya'),('M',14,'Kamiya-cho'),('M',15,'Hozumi-Oiwake'),('M',16,'Sakaemachi'),
    ('M',17,'Aoi (Gakushuin-mae)'),('M',18,'Tsubaki'),('M',19,'Otemachi'),('M',20,'Okami Chuo'),
    ('M',21,'Mugishima'),('M',22,'Miyoshi-Nagashima'),('M',23,'Motomachi'),('M',24,'Honmyoji'),
    ('M',25,'Taisho'),('M',26,'Tama Center'),('M',27,'Sozenji'),('M',28,'Tamade'),
    ('M',29,'Tokuyama Hondori'),('M',30,'Rokumanji'),('M',31,'Fukaebashi'),('M',32,'Komyoike'),
    ('M',33,'Tsukimiyama'),('M',34,'Otori'),('M',35,'Iyonada'),('M',36,'Nanko-guchi'),
    ('M',37,'Takasago'),('M',38,'Tobe Kaigan'),('M',39,'Koizumi'),('M',40,'Nishi-Masaki'),
    ('M',41,'Masaki'),('M',42,'Okada'),
    # Tedorigawa Line (wiki T) = GP G
    ('G',1,'Tedori Chuo'),('G',2,'Tedori Hasaki'),('G',3,'Matsubara-Senri'),('G',4,'Minami Oka'),
    ('G',5,'Oka Bancho'),('G',6,'Kanaya'),('G',7,'Futaguchi'),('G',8,'Ibigawa'),
    ('G',9,'Nishi Uonuma'),('G',10,'Kajiya Machi'),('G',11,'Kawabata-kyo'),('G',12,'Akitetsu-Tokai'),
    ('G',13,'Hokuei'),('G',14,'Tedori Meimon'),('G',15,'Sanno'),('G',16,'Higashi Sanno'),
    ('G',17,'Hinode'),('G',18,'Motojima'),('G',19,'Sakuradori'),('G',20,'Aoyama'),
    ('G',21,'City Hall'),('G',22,'Nagashima Park'),('G',23,'Shiba Park'),('G',24,'Tama Center'),
    ('G',25,'Uwagome'),('G',26,'Bandaimachi'),('G',27,'Takagawa'),('G',28,'Minami Isaniwa'),
    ('G',29,'Minami-Okami'),('G',30,'Harado'),('G',31,'Hashida'),('G',32,'Kawagiri'),
    ('G',33,'Ozai'),('G',34,'Tobe Museum'),
    # Tozai Line (wiki Z) = GP T
    ('T',1,'Omoteyama'),('T',2,'Ishioka'),('T',3,'Otsuki'),('T',4,'Higashi Takanoko'),
    ('T',5,'Sakuragi'),('T',6,'Yokogahara'),('T',7,'Takanohara'),('T',8,'Kosaki'),
    ('T',9,'Akano'),('T',10,'Nishi Kashiwa'),('T',11,'Kashiwa Honmachi'),('T',12,'Takenotsuka'),
    ('T',13,'Hanami'),('T',14,'Matsuno'),('T',15,'Mikura'),('T',16,'Okaichi'),
    ('T',17,'Nishioka'),('T',18,'Nishi Kanaya'),('T',19,'Futaguchi'),('T',20,'Minami Uonuma'),
    ('T',21,'Uonumacho'),('T',22,'Hon-Uonuma'),('T',23,'Uonuma Sanchome'),('T',24,'Minami Misake'),
    ('T',25,'Kamiya Gochome'),('T',26,'Kamiya-cho'),('T',27,'Hozumi-Oiwake'),('T',28,'Matsubaraguchi'),
    ('T',29,'Matsubayashi'),('T',30,'Kasuga'),('T',31,'Kasuganohara'),('T',32,'Itobashi'),
    ('T',33,'Kayabashi'),('T',34,'Minami Nagashima (Spa World Mae)'),('T',35,'Kusanaga'),('T',36,'Omi'),
    ('T',37,'Shiraishi'),('T',38,'Tomita'),('T',39,'Kawasaki'),('T',40,'Ikuno'),
    ('T',41,'Bandaimachi'),('T',42,'Uramachi'),('T',43,'Yogo'),('T',44,'Hatano'),
    ('T',45,'Tokuyama Hondori'),('T',46,'Rokumanji'),('T',47,'Fukaebashi'),('T',48,'Sugimoto'),
    ('T',49,'Minami Otori'),('T',50,'Atsuta'),('T',51,'Tatsumi'),('T',52,'Higashi Shigemachi'),
    ('T',53,'Minami Okami'),('T',54,'Tobeguchi'),('T',55,'Satomura'),('T',56,'Sekiya'),
    ('T',57,'Amano'),('T',58,'Yatomura'),('T',59,'Kawaei'),('T',60,'Hojo Daigaku-mae'),
    # Tokuyama Line (K) = GP K
    ('K',1,'Tokai'),('K',2,'Makoya'),('K',3,'Mitani'),('K',3,'Teruo'),
    ('K',4,'Hagoromo'),('K',5,'Hanazono'),('K',6,'Yamabe'),('K',7,'Sakuradori'),
    ('K',8,'Imamura'),('K',9,'Hamakura'),('K',10,'Tashiro'),('K',11,'Suminoe'),
    ('K',12,'Yugawara'),('K',14,'Tamade'),('K',15,'Yuki University'),('K',16,'Uramachi'),
    # Shitayanagi Line (S) = GP S (partial)
    ('S',4,'Nakamizu'),('S',5,'Imaichi-Meimon'),
    # Imaichi Line (I) = GP I (partial)
    ('I',1,'Nishidori'),
]

# Build lookup: (gp_line_code, sequence) -> wiki_name
wiki_lookup = {}
for line_code, seq, name in wiki_stations:
    wiki_lookup[(line_code, seq)] = name

# Now go through the Metro GeoPackage and fix names
changes = 0
no_change = 0
no_wiki = 0

for idx, row in metro.iterrows():
    lc = str(row.get('line_code', '')).strip()
    seq = row.get('sequence', None)
    if seq is None or str(seq) == 'nan':
        continue
    seq = int(seq)
    
    current_name = str(row.get('name_en', '')).strip()
    # Strip line code suffix for comparison
    base_name = re.sub(r'\s*\([A-Z]{1,2}\)$', '', current_name)
    
    key = (lc, seq)
    if key in wiki_lookup:
        wiki_name = wiki_lookup[key]
        if base_name != wiki_name:
            print(f"  FIX: line={lc} seq={seq}  '{current_name}' -> '{wiki_name}'")
            metro.at[idx, 'name_en'] = wiki_name
            changes += 1
        else:
            no_change += 1
    else:
        no_wiki += 1

print(f"\n  Changed: {changes}")
print(f"  Already correct: {no_change}")
print(f"  No wiki data (new stations): {no_wiki}")

metro.to_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg', driver='GPKG')
print(f"  Saved")
