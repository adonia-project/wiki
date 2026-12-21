import geopandas as gpd
import sys, re
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')

# LIVE wiki data from talod.miraheze.org — line codes match GP directly
wiki_stations = [
    # Asahi Line (A)
    ('A',1,'Hozumi-Oiwake (A)'),('A',2,'Minami-Hozumi-Oiwake (A)'),('A',3,'Hon-Kitahama'),('A',4,'Hiyori-cho (A)'),
    ('A',5,'Koen-Minami (A)'),('A',6,'Asahimachi Chuo (A)'),('A',7,'Mugishima-guchi'),('A',8,'Nagashima-Honcho (A)'),
    ('A',9,'Tamashima Kitaguchi (A)'),('A',10,'Iroha (A)'),('A',11,'Tomita (A)'),('A',12,'Asahijima'),
    ('A',13,'Kairyugawa'),('A',14,'Takagawa (A)'),('A',15,'Isaniwa'),('A',16,'Shigemachi (A)'),
    ('A',17,'Asakayama'),('A',18,'Tatsumi (A)'),('A',19,'Tanabe'),('A',20,'Tobe Honmachi'),
    ('A',21,'Tobe Kaigan (A)'),
    # Chuo Line (C)
    ('C',1,'Koi'),('C',2,'Yama-cho'),('C',3,'Ishite'),('C',4,'Mon-machi'),('C',5,'Kairyu-machi'),
    ('C',6,'Kokou'),('C',7,'Rinjou'),('C',8,'Kinsuta-cho (C)'),('C',9,'Tanabata'),('C',10,'Yamagata'),
    ('C',11,'Sakaki'),('C',12,'Shimabara'),('C',13,'Ajisai-machi (C)'),('C',14,'Inoko-machi (C)'),
    ('C',15,'Yonezawa'),('C',16,'Asahimachi Chuo (C)'),('C',17,'National Diet of Okaiken - East'),
    ('C',18,'Okami Chuo (C)'),('C',19,'Komorebi'),('C',20,'City Hall (C)'),('C',21,'Chuo Nagashima'),
    ('C',22,'Hamakura (C)'),('C',23,'Iwa'),('C',24,'Settsu'),('C',25,'Shiokaze-machi (C)'),('C',26,'Nagatacho (C)'),
    # Nanboku Line (B)
    ('B',1,'Kume Chuo'),('B',2,'Gotenyama'),('B',3,'Kume Gakuin-mae'),('B',4,'Hanamaki Koen'),
    ('B',5,'Koga'),('B',6,'Tedori Chuo (B)'),('B',7,'Kita Tedori'),('B',8,'Saki'),
    ('B',9,'Hamagawa'),('B',10,'National Stadium'),('B',11,'Hino (B)'),('B',12,'Kasuganohara (B)'),
    ('B',13,'Tokachi'),('B',14,'Koen-Minami (B)'),('B',15,'Otemachi (B)'),('B',16,'Naiki Mon'),
    ('B',17,'Aoyama Yagura (B)'),('B',18,'Aoyama (B)'),('B',19,'Nanboku Nagashima'),('B',20,'Suminoe (B)'),
    ('B',21,'Chikanada'),('B',22,'Tokushige (B)'),('B',23,'Kasumi'),('B',24,'Kitanada'),
    # Miyoshi Line (M)
    ('M',1,'Yuyama Chuo'),('M',2,'Higashi-Yuyama'),('M',3,'Nishi-Sugisawa'),('M',4,'Hon-Sugisawa'),
    ('M',5,'Sakura'),('M',6,'Iwaida'),('M',7,'Kanda Park'),('M',8,'Kandacho'),
    ('M',9,'Tatara'),('M',10,'Mizusawa'),('M',11,'Kawabata-kyo (M)'),('M',12,'Misake'),
    ('M',13,'Nishi-Kamiya'),('M',14,'Kamiya-cho (M)'),('M',15,'Hozumi-Oiwake (M)'),('M',16,'Sakaemachi'),
    ('M',17,'Aoi (Gakushuin-mae) (M)'),('M',18,'Tsubaki'),('M',19,'Otemachi (M)'),('M',20,'Okami Chuo (M)'),
    ('M',21,'Mugishima'),('M',22,'Miyoshi-Nagashima'),('M',23,'Motomachi'),('M',24,'Honmyoji (M)'),
    ('M',25,'Taisho'),('M',26,'Tama Center (M)'),('M',27,'Sozenji'),('M',28,'Yugawara (M)'),
    ('M',29,'Tokuyama Hondori (M)'),('M',30,'Minami-Rokumanji (M)'),('M',31,'Rokumanji (M)'),
    ('M',32,'Fukaebashi (M)'),('M',33,'Komyoike'),('M',34,'Tsukimiyama'),('M',35,'Otori'),
    ('M',36,'Iyonada'),('M',37,'Nanko-guchi'),('M',38,'Takasago'),('M',39,'Tobe Kaigan (M)'),
    ('M',40,'Koizumi'),('M',41,'Nishi-Masaki'),('M',42,'Masaki'),('M',43,'Okada'),
    # Tedorigawa Line (D)
    ('D',1,'Nami-cho'),('D',2,'Hineno'),('D',3,'Amahashi'),('D',4,'Hamada-machi (D)'),('D',5,'Kiso'),
    ('D',6,'Hana'),('D',7,'Minami'),('D',8,'Kagemoto'),('D',9,'Amadera'),('D',10,'Kogarashi'),
    ('D',11,'Fukushima'),('D',12,'Byakudou-cho (D)'),('D',13,'Kachidoki (D)'),('D',14,'Nagisa-Cho (D)'),
    ('D',15,'Iroha (D)'),('D',16,'Kuroshio'),('D',17,'Honmyoji (D)'),('D',18,'Shiba Park (D)'),
    ('D',19,'Renge'),('D',20,'Koe-Tamade (D)'),('D',21,'Tamashima'),('D',22,'Tokushige (D)'),
    ('D',23,'Minato'),('D',24,'Naka'),('D',25,'Nagatacho (D)'),('D',26,'Kumori'),('D',27,'Ushio-machi'),
    ('D',28,'Mizumachi (D)'),('D',29,'Amatsumara-machi (D)'),('D',30,'Eikou-cho (D)'),('D',31,'Yurumi-cho'),
    ('D',32,'Asuka-machi'),('D',33,'Tamashima-machi'),('D',34,'Mura-machi'),('D',35,'Shunbun-machi'),
    ('D',36,'Karasaki'),('D',37,'Hon-Karasaki'),
    # Tozai Line (T)
    ('T',1,'Takanoko'),('T',2,'Ishioka'),('T',3,'Otsuki'),('T',4,'Higashi Takanoko'),('T',5,'Sakuragi'),
    ('T',6,'Yokogahara'),('T',7,'Takanohara'),('T',8,'Kosaki'),('T',9,'Akano'),('T',10,'Nishi Kashiwa'),
    ('T',11,'Kashiwa Honmachi'),('T',12,'Takenotsuka'),('T',13,'Hanami'),('T',14,'Matsuno'),
    ('T',15,'Mikura'),('T',16,'Okaichi'),('T',17,'Nishioka'),('T',18,'Nishi Kanaya'),('T',19,'Futaguchi (T)'),
    ('T',20,'Minami Uonuma'),('T',21,'Uonumacho'),('T',22,'Hon-Uonuma'),('T',23,'Uonuma Sanchome'),
    ('T',24,'Minami Misake'),('T',25,'Kamiya Gochome'),('T',26,'Kamiya-cho (T)'),('T',27,'Hozumi-Oiwake (T)'),
    ('T',28,'Minami-Hozumi-Oiwake (T)'),('T',29,'Matsubaraguchi'),('T',30,'Matsubayashi'),('T',31,'Hiiragi-cho (T)'),
    ('T',32,'Kasuga'),('T',33,'Kasuganohara (T)'),('T',34,'Itobashi'),('T',35,'Kayabashi'),
    ('T',36,'Inoko-machi (T)'),('T',37,'Minami Nagashima (Spa World Mae)'),('T',38,'Kusanaga (T)'),
    ('T',39,'Omi (T)'),('T',40,'Nagisa-cho (T)'),('T',41,'Tomita (T)'),('T',42,'Kawasaki'),
    ('T',43,'Ikuno'),('T',44,'Bandaimachi (T)'),('T',45,'Yuki Daigaku (T)'),('T',46,'Yogo'),
    ('T',47,'Hatano'),('T',48,'Tokuyama Hondori (T)'),('T',49,'Minami-Rokumanji (T)'),('T',50,'Rokumanji (T)'),
    ('T',51,'Fukaebashi (T)'),('T',52,'Otori'),('T',53,'Minami Otori'),('T',54,'Atsuta'),
    ('T',55,'Tatsumi (T)'),('T',56,'Higashi Shigemachi (T)'),('T',57,'Minami Okami (T)'),('T',58,'Tobeguchi'),
    ('T',59,'Satomura'),('T',60,'Sekiya'),('T',61,'Amano'),('T',62,'Yatomura'),('T',63,'Kawaei'),
    ('T',64,'Hojo Daigaku-mae'),
    # Tokuyama Line (K)
    ('K',1,'Tokai'),('K',2,'Makoya'),('K',3,'Mitani'),('K',4,'Teruo (K)'),('K',5,'Hagoromo'),
    ('K',6,'Hanazono (K)'),('K',7,'Yamabe (K)'),('K',8,'Hokuto'),('K',9,'Imamura'),('K',10,'Hamakura (K)'),
    ('K',11,'Suminoe (K)'),('K',12,'Yugawara (K)'),('K',13,'Tamade'),('K',14,'Uramachi (K)'),
    ('K',15,'Kuninushi (K)'),('K',16,'Shigemachi (K)'),('K',17,'Higashi Shigemachi (K)'),('K',18,'Tobe-gawa'),
    ('K',19,'Tobe-yama'),('K',20,'Tobe-cho'),('K',21,'Hikari-cho'),
    # Imaichi Line (I)
    ('I',1,'Okami-Tobu Airport (Terminal 1)'),('I',2,'Okami-Tobu Airport (Terminal 2)'),('I',3,'Kuchinashi-machi'),
    ('I',4,'Mizu-cho (I)'),('I',5,'Amatsumara-machi (I)'),('I',6,'Kaikou-cho'),('I',7,'Sugamo-onsen'),
    ('I',8,'Kurama-machi'),('I',9,'Sugamo'),('I',10,'Shiga'),('I',11,'Kami-cho'),('I',12,'Hanazono (I)'),
    ('I',13,'Kita-mon'),('I',14,'Geshi'),('I',15,'National Diet of Okaiken - West'),('I',16,'Asahimachi Chuo (I)'),
    ('I',17,'Saiki'),('I',18,'Kawabata Mon'),('I',19,'Kusanaga (I)'),('I',20,'Mashita'),
    ('I',21,'Kachidoki (I)'),('I',22,'Asahi Nishi Park'),('I',23,'Minami-Sasame'),
    # Hitotsubashi Line (H)
    ('H',1,'Kifune'),('H',2,'Hojo'),('H',3,'Kumori-cho'),('H',4,'Garyu-machi'),('H',5,'Yodo'),
    ('H',6,'Seiryou'),('H',7,'Byakudou-machi (H)'),('H',8,'Tengai'),('H',9,'Gokuraku'),('H',10,'Hamada-machi (H)'),
    ('H',11,'Tamai'),('H',12,'Gunma'),('H',13,'Kinsuta-cho (H)'),('H',14,'Fuyo'),('H',15,'Yanagimoto'),
    ('H',16,'Inoko'),('H',17,'Yama'),('H',18,'Mokkou-machi (H)'),('H',19,'Sazanami'),('H',20,'Hino (H)'),
    ('H',21,'Beni'),('H',22,'Byakudou-machi (H)'),('H',24,'Hiyori-cho (H)'),('H',25,'Aoi (Gakushuin-mae) (H)'),
    ('H',26,'Nami'),('H',27,'Teruo (H)'),('H',28,'Higashi Sanno (H)'),('H',29,'Uguisu'),
    ('H',30,'Amadera-machi (H)'),('H',31,'Shin-cho'),('H',32,'Eikou-cho (H)'),('H',33,'Hana-cho (H)'),
    ('H',34,'Shirakawa-machi'),('H',35,'Karako-cho'),('H',36,'Hotaru-machi'),('H',37,'Takahama'),
    # Nagata Line (N)
    ('N',1,'Toji-cho'),('N',2,'Arashiyama-cho'),('N',3,'Asakaze-machi'),('N',4,'Iwagami'),('N',5,'Shippou-machi'),
    ('N',6,'Mitsu-Minato'),('N',7,'Hana-cho (N)'),('N',8,'Hiryu-bashi'),('N',9,'Amatsumara-machi (N)'),
    ('N',10,'Iwakura'),('N',11,'Kashi (N)'),('N',12,'Asuka-jima'),('N',13,'Higan'),('N',14,'Tochigi'),
    ('N',15,'Shiokaze-machi (N)'),('N',16,'Hikari'),('N',17,'Tokushige (N)'),('N',18,'Rokumanji (N)'),
    ('N',19,'Yamada'),('N',20,'Aigawa'),('N',21,'Higashi-Yamada'),('N',22,'Kuninushi (N)'),
    ('N',23,'Takagawa (N)'),('N',24,'Kagura'),('N',25,'Minami-Sasame (N)'),('N',26,'Shou (N)'),
    ('N',27,'Byakudou-cho (N)'),('N',28,'Byakudou-cho (N)'),('N',29,'Mokkou-machi (N)'),('N',30,'Nagata'),
    ('N',31,'Suzuran'),('N',32,'Hamakaze'),('N',33,'Asuka-yama'),('N',34,'Habu'),('N',35,'Houjou-machi'),
    ('N',36,'Shigenobu'),('N',37,'Suzuran-cho'),('N',38,'Komorebi-machi'),
    # Shitayanagi Line (S)
    ('S',1,'Kita'),('S',2,'Konishi'),('S',3,'Nakamizu'),('S',4,'Kita-Tatara'),('S',5,'Sogo-taiikukan-mae'),
    ('S',6,'Imaichi-Nishi'),('S',7,'Imaichi-Meimon'),('S',8,'Shikimi'),('S',9,'Amadera-machi (S)'),
    ('S',10,'Kurama-machi (S)'),('S',11,'Kashi'),('S',12,'Tenmaya'),('S',13,'Yamabe (S)'),
    ('S',14,'Aoyama Yagura (S)'),('S',15,'Okami Chuo (S)'),('S',16,'Nagashima-Honcho (S)'),
    ('S',17,'Tamashima Kitaguchi (S)'),('S',18,'Omi (S)'),('S',19,'Kachidoki (S)'),('S',20,'Byakudou-cho (S)'),
    ('S',21,'Shou (S)'),('S',22,'Zenrin'),('S',23,'Nakamori'),('S',24,'Katsura'),('S',25,'Shimo'),
    ('S',26,'Dai'),('S',27,'Kitano'),('S',28,'Terao'),('S',29,'Byakudou-machi (S)'),('S',30,'Noto'),
    ('S',31,'Mito'),('S',32,'Kawauchi'),('S',33,'Koe-machi'),('S',34,'Seidou-machi'),('S',35,'Kaido-cho'),
    # Tokushige Line (G)
    ('G',1,'Tedori Chuo'),('G',2,'Tedori Hasaki'),('G',3,'Matsubara-Senri'),('G',4,'Minami Oka'),
    ('G',5,'Oka Bancho'),('G',6,'Kanaya'),('G',7,'Futaguchi'),('G',8,'Ibigawa'),('G',9,'Nishi Uonuma'),
    ('G',10,'Kajiya Machi'),('G',11,'Kawabata-kyo'),('G',12,'Akitetsu-Tokai'),('G',13,'Hokuei'),
    ('G',14,'Tedori Meimon'),('G',15,'Sanno'),('G',16,'Higashi Sanno'),('G',17,'Hinode'),
    ('G',18,'Kami-cho'),('G',19,'Kawanakajima'),('G',20,'Yamabe'),('G',21,'Aoyama'),('G',22,'City Hall'),
    ('G',23,'Nagashima Park'),('G',24,'Shiba Park'),('G',25,'Tama Center'),('G',26,'Uwagome'),
    ('G',27,'Bandaimachi'),('G',28,'Takagawa (G)'),('G',29,'Minami Isaniwa'),('G',30,'Minami Okami (G)'),
    ('G',31,'Harado'),('G',32,'Hashida'),('G',33,'Kawagiri'),('G',34,'Ozai'),('G',35,'Tobe Museum'),
    # Nanko Port Town Line (P)
    ('P',1,'Minato-misaki'),('P',2,'Nagata-cho (P)'),('P',3,'Funa-hashi'),('P',4,'Funamachi'),
    ('P',5,'Kitanada (P)'),('P',6,'Kaisui-bashi'),('P',7,'Hokko-machi'),('P',8,'Shio-machi'),('P',9,'Iyonada (P)'),
]

# Build lookup: (line_code, sequence) -> wiki_name
wiki_lookup = {}
for line_code, seq, name in wiki_stations:
    wiki_lookup[(line_code, seq)] = name

# Apply to GeoPackage
changes = 0
already_correct = 0
no_wiki = 0

for idx, row in metro.iterrows():
    lc = str(row.get('line_code', '')).strip()
    seq = row.get('sequence', None)
    if seq is None or str(seq) == 'nan':
        continue
    seq = int(seq)
    
    current_name = str(row.get('name_en', '')).strip()
    key = (lc, seq)
    
    if key in wiki_lookup:
        wiki_name = wiki_lookup[key]
        if current_name != wiki_name:
            print(f"  FIX: {lc}{seq:02d}  '{current_name}' -> '{wiki_name}'")
            metro.at[idx, 'name_en'] = wiki_name
            changes += 1
        else:
            already_correct += 1
    else:
        no_wiki += 1

print(f"\n  Changed: {changes}")
print(f"  Already correct: {already_correct}")
print(f"  No wiki data (new stations): {no_wiki}")
print(f"  Total wiki stations: {len(wiki_lookup)}")

metro.to_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg', driver='GPKG')
print(f"  Saved")
