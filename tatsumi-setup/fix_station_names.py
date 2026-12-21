import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
conn = sqlite3.connect(path)
cursor = conn.cursor()

# Drop spatial triggers
cursor.execute("SELECT name FROM sqlite_master WHERE type='trigger'")
triggers = cursor.fetchall()
for t in triggers:
    cursor.execute(f"DROP TRIGGER IF EXISTS [{t[0]}]")
print(f"Dropped {len(triggers)} triggers")

changes = [
    # (line_code, sequence, new_name_en, new_name_jp, description)
    ('B', 24, 'Kitanada', '喜多灘', 'B24: hiragana -> kanji'),
    ('G', 30, 'Minami Okami (G)', '南大紙', 'G30: 天満 -> 南大紙'),
    ('H', 28, 'Higashi Sanno (H)', '東山王', 'H28: 通町 -> 東山王'),
    ('S', 17, 'Tamashima Kitaguchi (S)', '玉島北口', 'S17: 緩み -> 玉島北口'),
    ('K', 17, 'Higashi Shigemachi (K)', '東重町', 'K17: 漣町 -> 東重町'),
    ('N', 20, 'Aigawa', '相川', 'N20: 合沢 -> 相川'),
    ('D', 3, 'Amahashi', '天橋', 'D03: Tenkyo/天鏡 -> Amahashi/天橋'),
    ('S', 12, 'Tenmaya', '天満屋', 'S12: Tenkyo-cho/天鏡町 -> Tenmaya/天満屋'),
    ('D', 30, 'Eikou-cho (D)', '栄光町', 'D30: 橋 -> 栄光町'),
    ('H', 24, 'Hiyori-cho (H)', '日和町', 'H24: 詩吟 -> 日和町'),
    ('S', 16, 'Nagashima-Honcho (S)', '長嶋本町', 'S16: 陸奥 -> 長嶋本町'),
    ('S', 14, 'Aoyama Yagura (S)', '青山櫓', 'S14: 竜出 -> 青山櫓'),
    ('S', 15, 'Okami Chuo (S)', '大紙中央', 'S15: 春風町 -> 大紙中央'),
    # Byakudou stations: 白檀町 -> 百道
    ('H', 22, 'Byakudou-machi (H)', '百道町', 'H22: 白檀町 -> 百道町'),
    ('N', 28, 'Byakudou-cho (N)', '百道町', 'N28: 白檀町 -> 百道町'),
    ('S', 20, 'Byakudou-cho (S)', '百道町', 'S20: 白檀町 -> 百道町'),
    ('S', 29, 'Byakudou-machi (S)', '百道町', 'S29: 白檀町 -> 百道町'),
]

print("\n=== APPLYING CHANGES ===")
for lc, seq, new_en, new_jp, desc in changes:
    cursor.execute(
        "UPDATE [00_OKAMI METRO STATIOND] SET name_en = ?, name_jp = ? WHERE line_code = ? AND sequence = ?",
        (new_en, new_jp, lc, seq)
    )
    affected = cursor.rowcount
    print(f"  {desc} ({affected} rows)")

conn.commit()

# Verify
print("\n=== VERIFICATION ===")
for lc, seq, new_en, new_jp, desc in changes:
    cursor.execute(
        "SELECT line_code, sequence, name_en, name_jp FROM [00_OKAMI METRO STATIOND] WHERE line_code = ? AND sequence = ?",
        (lc, seq)
    )
    row = cursor.fetchone()
    if row:
        match = 'OK' if row[2] == new_en and row[3] == new_jp else 'FAIL'
        print(f"  {row[0]} s{int(row[1]):02d}  {row[2]:35s}  {row[3]:10s}  {match}")

conn.close()
print("\nGIS fixed!")
