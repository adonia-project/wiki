import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
conn = sqlite3.connect(path)
cursor = conn.cursor()

# Revert B24 back to hiragana
cursor.execute("UPDATE [00_OKAMI METRO STATIOND] SET name_jp = 'きたなだ' WHERE line_code = 'B' AND sequence = 24")
print("B24: 喜多灘 -> きたなだ (reverted to hiragana, intentional)")

conn.commit()

# Verify
cursor.execute("SELECT line_code, sequence, name_en, name_jp FROM [00_OKAMI METRO STATIOND] WHERE line_code = 'B' AND sequence = 24")
row = cursor.fetchone()
print(f"  {row[0]} s{int(row[1]):02d}  {row[2]}  {row[3]}")

conn.close()
