#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate Private Railway wiki articles for all 22 lines in the Okami area."""

import json
import math
import os
import re

# Paths
JSON_PATH = r"B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json"
OUTPUT_DIR = r"B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken"

# Load JSON data
with open(JSON_PATH, "r", encoding="utf-8") as f:
    data = json.load(f)

# Metro line mapping: JSON code -> (wiki letter code, line name)
# Based on individual wiki line articles' infoboxes ({{rcr|Okami Metro|X}} or {{Okami Metro color|X}})
# Note: JSON G = Tedorigawa Line (wiki T), JSON T = Tozai Line (wiki Z)
METRO_LINE_MAP = {
    "A": ("A", "Asahi Line"),
    "B": ("B", "Nanboku Line"),
    "C": ("C", "Chuo Line"),
    "D": ("D", "Tokushige Line"),
    "G": ("T", "Tedorigawa Line"),
    "H": ("H", "Hitotsubashi Line"),
    "I": ("I", "Imaichi Line"),
    "K": ("K", "Tokuyama Line"),
    "M": ("M", "Miyoshi Line"),
    "N": ("N", "Nagata Line"),
    "P": ("P", "Port Town Line"),
    "S": ("S", "Shitayanagi Line"),
    "T": ("Z", "Tozai Line"),
}

# Line configuration
LINE_CONFIG = [
    {"name": "Akitetsu Akita Line", "code": "AK", "operator": "Akitetsu", "japanese": "\u79cb\u7530\u7dda", "article": "Akitetsu Akita Line", "type": "Commuter rail", "color": "#E60012", "length": 85.0, "open": "1921", "major": True},
    {"name": "Akitetsu Naraha Line", "code": "AN", "operator": "Akitetsu", "japanese": "\u6962\u8449\u7dda", "article": "Akitetsu Naraha Line", "type": "Commuter rail", "color": "#009E25", "length": 62.0, "open": "1928", "major": False},
    {"name": "Akitetsu Yunohara Line", "code": "AY", "operator": "Akitetsu", "japanese": "\u6e6f\u91ce\u539f\u7dda", "article": "Akitetsu Yunohara Line", "type": "Commuter rail", "color": "#00A0DB", "length": 48.0, "open": "1932", "major": False},
    {"name": "Akitetsu Asahi Line Connector", "code": "AS", "operator": "Akitetsu", "japanese": "\u671d\u65e5\u7dda\u30b3\u30cd\u30af\u30bf", "article": "Akitetsu Asahi Line Connector", "type": "Commuter rail", "color": "#F08300", "length": 1.2, "open": "1971", "major": False},
    {"name": "Fukukyu Fukushima Line", "code": "FK", "operator": "Fukukyu", "japanese": "\u798f\u6025\u798f\u5cf6\u7dda", "article": "Fukukyu Fukushima Line", "type": "Commuter rail", "color": "#1C4587", "length": 78.0, "open": "1925", "major": True},
    {"name": "Fukukyu Tomioka Line", "code": "FT", "operator": "Fukukyu", "japanese": "\u798f\u6025\u5bcc\u5ca1\u7dda", "article": "Fukukyu Tomioka Line", "type": "Commuter rail", "color": "#2986CC", "length": 42.0, "open": "1938", "major": False},
    {"name": "Fukuden Fukushima Airport Line", "code": "DA", "operator": "Fukuden", "japanese": "\u798f\u96fb\u798f\u5cf6\u7a7a\u6e2f\u7dda", "article": "Fukuden Fukushima Airport Line", "type": "Airport rail link", "color": "#6AA84F", "length": 5.5, "open": "1994", "major": False},
    {"name": "Okaden Toyohama Line", "code": "OT", "operator": "Okaden", "japanese": "\u5ca1\u96fb\u8c4a\u6d5c\u7dda", "article": "Okaden Toyohama Line", "type": "Commuter rail", "color": "#E69138", "length": 72.0, "open": "1927", "major": True},
    {"name": "Okaden Okazaki Line", "code": "OO", "operator": "Okaden", "japanese": "\u5ca1\u96fb\u5ca1\u5d0e\u7dda", "article": "Okaden Okazaki Line", "type": "Commuter rail", "color": "#8E7CC3", "length": 55.0, "open": "1933", "major": False},
    {"name": "Sanshi Main Line", "code": "SM", "operator": "Sanshi", "japanese": "\u4e09\u5fd7\u672c\u7dda", "article": "Sanshi Main Line", "type": "Commuter rail", "color": "#006600", "length": 68.0, "open": "1923", "major": True},
    {"name": "Sanshi Mikami Line", "code": "SK", "operator": "Sanshi", "japanese": "\u4e09\u5fd7\u4e09\u4e0a\u7dda", "article": "Sanshi Mikami Line", "type": "Commuter rail", "color": "#009900", "length": 18.0, "open": "1941", "major": False},
    {"name": "Sugitetsu Main Line", "code": "SG", "operator": "Sugitetsu", "japanese": "\u6749\u9244\u672c\u7dda", "article": "Sugitetsu Main Line", "type": "Commuter rail", "color": "#B45F06", "length": 58.0, "open": "1926", "major": True},
    {"name": "Tokuden Main Line", "code": "TM", "operator": "Tokuden", "japanese": "\u5fb3\u96fb\u672c\u7dda", "article": "Tokuden Main Line", "type": "Commuter rail", "color": "#0078D7", "length": 82.0, "open": "1924", "major": True},
    {"name": "Tokuden Sakae Line", "code": "TS", "operator": "Tokuden", "japanese": "\u5fb3\u96fb\u6821\u7dda", "article": "Tokuden Sakae Line", "type": "Commuter rail", "color": "#00B0F0", "length": 22.0, "open": "1968", "major": False},
    {"name": "Tokuden Airport Express Line", "code": "TX", "operator": "Tokuden", "japanese": "\u5fb3\u96fb\u7a7a\u6e2f\u7279\u6025\u7dda", "article": "Tokuden Airport Express Line", "type": "Airport rail link", "color": "#0050A0", "length": 30.0, "open": "1998", "major": False},
    {"name": "Toukai Main Line", "code": "TK", "operator": "Toukai", "japanese": "\u6771\u6d77\u672c\u7dda", "article": "Toukai Main Line", "type": "Commuter rail", "color": "#CC0000", "length": 75.0, "open": "1922", "major": True},
    {"name": "Yometsu Main Line", "code": "YM", "operator": "Yometsu", "japanese": "\u4e88\u6ec5\u672c\u7dda", "article": "Yometsu Main Line", "type": "Commuter rail", "color": "#660099", "length": 80.0, "open": "1925", "major": True},
    {"name": "Yometetsu Hijikawa Line", "code": "YH", "operator": "Yometetsu", "japanese": "\u4e88\u660e\u9244\u571f\u6c5f\u7dda", "article": "Yometetsu Hijikawa Line", "type": "Commuter rail", "color": "#8B0000", "length": 52.0, "open": "1930", "major": False},
    {"name": "Matsubara Electric Railway", "code": "ME", "operator": "Matsubara Electric Railway", "japanese": "\u677e\u539f\u96fb\u6c17\u9244\u9053", "article": "Matsubara Electric Railway", "type": "Commuter rail", "color": "#FF6600", "length": 48.0, "open": "1929", "major": True},
    {"name": "Matsubara Electric Railway Senri Line", "code": "MS", "operator": "Matsubara Electric Railway", "japanese": "\u677e\u539f\u96fb\u6c17\u9244\u9053\u5343\u91cc\u7dda", "article": "Matsubara Electric Railway Senri Line", "type": "Commuter rail", "color": "#FF9900", "length": 28.0, "open": "1965", "major": False},
    {"name": "Gomyo Railway Dogo Line", "code": "GD", "operator": "Gomyo Railway", "japanese": "\u5fa1\u6bdb\u9244\u9053\u9053\u5f8c\u7dda", "article": "Gomyo Railway Dogo Line", "type": "Commuter rail", "color": "#999900", "length": 32.0, "open": "1935", "major": False},
    {"name": "Gomyo Railway Gomyo Line", "code": "GG", "operator": "Gomyo Railway", "japanese": "\u5fa1\u6bdb\u9244\u9053\u5fa1\u6bdb\u7dda", "article": "Gomyo Railway Gomyo Line", "type": "Commuter rail", "color": "#CCCC00", "length": 14.0, "open": "1947", "major": False},
]


def haversine(lat1, lon1, lat2, lon2):
    """Calculate great-circle distance in km."""
    R = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return round(R * c, 1)


def parse_transfers(hub_info):
    """Parse hub_info field to extract transfer information."""
    if not hub_info or hub_info.strip() == "":
        return ""
    
    transfers = []
    
    # Parse Metro transfers: "Metro: B15 Otemachi (B) 0.01km" or "Metro: T21 Uonumacho 0.33km"
    for m in re.finditer(r'Metro:\s+(\w+?)(\d+)\s+(.+?)(?:\s+\((\w+)\))?\s+([\d.]+)km', hub_info):
        json_code = m.group(4) if m.group(4) else m.group(1)
        metro_info = METRO_LINE_MAP.get(json_code)
        if metro_info:
            wiki_code, line_name = metro_info
            transfers.append("{{rint|okami|%s}} [[%s (Okami)|%s]]" % (wiki_code, line_name, line_name))
    
    # Parse OR transfers: "OR: Kagami-mori (OR Okami Loop Line) 0.44km"
    for m in re.finditer(r'OR:\s+(.+?)\s+\(OR\s+([^)]+)\)\s+([\d.]+)km', hub_info):
        or_line_name = m.group(2).strip()
        transfers.append("[[OR %s]]" % or_line_name)
    
    return "<br>".join(transfers)


def generate_article(config, line_data):
    """Generate a wiki article for a single line."""
    stations = line_data["stations"]
    code = config["code"]
    name = config["article"]
    operator = config["operator"]
    japanese = config["japanese"]
    color = config["color"]
    line_type = config["type"]
    length = config["length"]
    open_year = config["open"]
    is_major = config["major"]
    
    # Sort stations: first by sequence (seq > 0), then seq=0 stations by position
    seq_stations = sorted([s for s in stations if s.get("sequence", 0) > 0], key=lambda x: x["sequence"])
    zero_stations = [s for s in stations if s.get("sequence", 0) == 0]
    station_list = seq_stations + zero_stations
    
    station_count = len(station_list)
    
    # Assign codes to stations without codes
    code_idx = 1
    for s in station_list:
        if not s.get("code") or s["code"] == "":
            s["code"] = "%s%02d" % (code, code_idx)
        code_idx += 1
    
    # Get termini
    first_station = station_list[0]
    last_station = station_list[-1]
    start_name = first_station["name_en"]
    end_name = last_station["name_en"]
    start_code = first_station["code"]
    end_code = last_station["code"]
    
    # Build article
    lines = []
    
    # Short description
    lines.append("{{Short description|Private railway line in Okami, Okaiken}}")
    lines.append("")
    
    # Infobox
    lines.append("{{Infobox rail line")
    lines.append("| name              = %s" % name)
    lines.append("| native_name       = %s" % japanese)
    lines.append("| native_name_lang  = ja")
    lines.append("| color             = %s" % color)
    lines.append("| type              = [[%s]]" % line_type)
    lines.append("| system            = [[%s]]" % operator)
    lines.append("| status            = Operational")
    lines.append("| locale            = [[Okami]], [[Okaiken]]")
    lines.append("| start             = [[%s Station|%s]] (%s)" % (start_name, start_name, start_code))
    lines.append("| end               = [[%s Station|%s]] (%s)" % (end_name, end_name, end_code))
    lines.append("| stations          = %d" % station_count)
    lines.append("| open              = {{start date and age|%s|df=y}}" % open_year)
    lines.append("| owner             = [[%s]]" % operator)
    lines.append("| linelength        = {{cvt|%s|km|mi|abbr=on}}" % length)
    lines.append("| gauge             = {{RailGauge|sg|allk=on}}")
    lines.append("| electrification   = {{1500 V DC|conductor=y}} (Overhead catenary)")
    lines.append("}}")
    lines.append("")
    
    # Article body
    # Determine the romaji for nihongo template
    if name.endswith(" Line"):
        romaji = name[:-5] + "-sen"
    else:
        romaji = name

    # Determine appropriate description based on line size
    if is_major:
        corridor_desc = "one of the major private railway corridors in the Okami metropolitan area"
    else:
        corridor_desc = "a private railway line serving the Okami metropolitan area"

    lines.append("The {{nihongo|'''%s'''|%s|%s}} is a %s line in [[Okami]], [[Okaiken]], operated by [[%s]]. Spanning %s kilometers from [[%s Station|%s]] to [[%s Station|%s]], it serves as %s." % (name, japanese, romaji, line_type.lower(), operator, length, start_name, start_name, end_name, end_name, corridor_desc))
    lines.append("")
    
    if is_major:
        # History section
        lines.append("==History==")
        lines.append("")
        decade = open_year[:3] + "0s"
        lines.append("The %s was established in the %s as part of the rapid expansion of private railway networks serving the growing Okami metropolitan area. The line was built by [[%s]] to provide commuter rail services connecting suburban districts with the central city, complementing the [[Okaiken Railways|OR]] national network and the [[Okami Metro]] subway system." % (name, decade, operator))
        lines.append("")
        lines.append("The initial section opened in %s, with subsequent extensions completed over the following decades. The line was electrified with 1500 V DC overhead catenary from the outset, allowing for high-capacity commuter operations." % open_year)
        lines.append("")
        lines.append("In the post-war period, the line saw significant ridership growth as Okami's population expanded into the suburban corridors served by the route. Modernization programs in the 1990s and 2000s introduced new rolling stock, platform screen doors at major stations, and accessibility improvements.")
        lines.append("")
        
        # Rolling stock section
        lines.append("==Rolling Stock==")
        lines.append("")
        lines.append("The %s is operated by a fleet of commuter trains owned and maintained by [[%s]]. The current rolling stock consists of stainless-steel EMU sets with VVVF-controlled traction systems, providing service at all stations along the line." % (name, operator))
        lines.append("")
    else:
        # Brief history
        lines.append("==History==")
        lines.append("")
        lines.append("The %s opened in %s as part of [[%s]]'s network expansion in the Okami metropolitan area. The line was electrified with 1500 V DC overhead catenary and has been operated as a commuter rail service since its opening." % (name, open_year, operator))
        lines.append("")
    
    # Station list
    lines.append("==Station List==")
    lines.append("")
    lines.append("All stations are located in the [[Okami]] metropolitan area.")
    lines.append("")
    
    # Station table
    lines.append('{| class="wikitable" style="text-align:center; font-size:95%;"')
    lines.append('! rowspan="2" style="border-bottom:3px solid %s;" | No.' % color)
    lines.append('! rowspan="2" style="border-bottom:3px solid %s;" | Station Name' % color)
    lines.append('! rowspan="2" style="border-bottom:3px solid %s;" | Japanese' % color)
    lines.append('! colspan="2" style="border-bottom:3px solid %s;" | Distance (km)' % color)
    lines.append('! rowspan="2" style="border-bottom:3px solid %s;" | Transfers' % color)
    lines.append('! rowspan="2" style="border-bottom:3px solid %s;" | Location' % color)
    lines.append('! rowspan="2" style="border-bottom:3px solid %s;" | Coordinates' % color)
    lines.append("|-")
    lines.append('! style="border-bottom:3px solid %s;" | Between' % color)
    lines.append('! style="border-bottom:3px solid %s;" | Total' % color)
    
    # Station rows
    total_dist = 0.0
    prev_lat = None
    prev_lon = None
    
    for i, s in enumerate(station_list):
        # Calculate distance
        if i == 0:
            between_dist = "-"
            total_dist = 0.0
        elif prev_lat is not None and s.get("lat") is not None:
            between_dist = haversine(prev_lat, prev_lon, s["lat"], s["lon"])
            total_dist = round(total_dist + between_dist, 1)
        else:
            between_dist = "-"
        
        # Get transfers
        transfers = parse_transfers(s.get("hub_info"))
        
        # Get ward/location
        ward = s.get("ward") if s.get("ward") else "\u2014"
        
        # Japanese name
        jp_name = s.get("name_jp") if s.get("name_jp") else "\u2014"
        
        # Build row
        lines.append("|-")
        lines.append("| %s" % s["code"])
        lines.append("| [[%s Station|%s]]" % (s["name_en"], s["name_en"]))
        lines.append("| %s" % jp_name)
        lines.append("| %s" % between_dist)
        lines.append("| %s" % total_dist)
        lines.append("| %s" % transfers)
        lines.append("| %s" % ward)
        lines.append("| {{coord|%s|%s|display=inline}}" % (s["lat"], s["lon"]))
        
        prev_lat = s.get("lat")
        prev_lon = s.get("lon")
    
    lines.append("|}")
    lines.append("")
    
    # See also
    lines.append("==See also==")
    lines.append("")
    lines.append("* [[%s]]" % operator)
    lines.append("* [[Okami Metro]]")
    lines.append("* [[Okaiken Railways]]")
    lines.append("* [[Transport in Okaiken]]")
    lines.append("")
    
    # Categories
    lines.append("[[Category:Railway lines in Okaiken]]")
    lines.append("[[Category:Private railways in Okaiken]]")
    lines.append("[[Category:%s]]" % operator)
    lines.append("[[Category:Okaiken topics]]")
    lines.append("[[Category:Okaiken]]")
    
    return "\n".join(lines)


# Generate all articles
generated = 0
for config in LINE_CONFIG:
    line_name = config["name"]
    line_data = data["private"].get(line_name)
    
    if not line_data:
        print("WARNING: No data found for line: %s" % line_name)
        continue
    
    article = generate_article(config, line_data)
    output_path = os.path.join(OUTPUT_DIR, config["article"] + ".mediawiki")
    
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(article)
    
    generated += 1
    print("Generated: %s.mediawiki (%d stations)" % (config["article"], len(line_data["stations"])))

print("\nTotal articles generated: %d" % generated)
