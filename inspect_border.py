#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sqlite3

conn = sqlite3.connect(r"B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Geography\map_data\prefecture_borders\Okaiken_Prefectures_Table_ISO_OK-01.gpkg")
cur = conn.cursor()
cur.execute("SELECT * FROM [Okaiken_Prefectures_Table_ISO_OK-01] LIMIT 2")
print([d[0] for d in cur.description])
for row in cur.fetchall():
    print(row)
conn.close()
