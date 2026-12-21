import json

with open('metro_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

line_order = ['M', 'T', 'A', 'C', 'B', 'K', 'N', 'I', 'S', 'D', 'H', 'G', 'P']

line_names = {
    'M': 'Miyoshi Line',
    'T': 'Tozai Line (Okami)',
    'A': 'Asahi Line',
    'C': 'Chūō Line (Okami)',
    'B': 'Nanboku Line (Okami)',
    'K': 'Tokuyama Line',
    'N': 'Nagata Line',
    'I': 'Imaichi Line',
    'S': 'Shitayanagi Line',
    'D': 'Tedorigawa Line',
    'H': 'Hitotsubashi Line',
    'G': 'Tokushige Line',
    'P': 'Nankō Port Town Line',
}

output = []

# Calculate totals
total_s = sum(data[c]['stations'] for c in line_order)
total_l = sum(data[c]['length_km'] for c in line_order)
output.append(f'Total: {total_s} stations, {total_l} km')
output.append(f'Subway: {total_s - data["P"]["stations"]} stations, {total_l - data["P"]["length_km"]} km')
output.append('')

# Generate station tables for each line
for code in line_order:
    line = data[code]
    output.append(f"=== {line['name']} ===")
    output.append('')
    output.append('{| class="wikitable" style="margin:auto; text-align:center;"')
    output.append('|-')
    output.append('! #')
    output.append('! Station')
    output.append('! Sanese')
    output.append('! Ward')
    output.append('! Interchange')
    
    for station in line['station_list']:
        output.append('|-')
        output.append(f"| {station['seq']}")
        output.append(f"| style=\"text-align:left;\" | {station['name_en']}")
        output.append(f"| {station['name_jp']}")
        output.append(f"| {station['ward']}")
        
        if station['interchanges']:
            parts = []
            for ic in station['interchanges']:
                ic_line = ic['line']
                ic_name = ic['name']
                parts.append(f"{{{{OMSN|{ic_line}|00}}}} [[{ic_name} Station|{ic_name}]]")
            output.append(f'| style="text-align:left;" | ' + '<br />'.join(parts))
        else:
            output.append('|')
    
    output.append('|}')
    output.append('')

with open('station_tables.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(output))
