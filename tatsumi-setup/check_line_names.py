import json

with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Print all OR line names and codes
print("=== OR LINES ===")
for line_name, line_data in data.get('or', {}).items():
    print(f"  {line_name} (code={line_data.get('code')})")

# Print all private line names and codes
print("\n=== PRIVATE LINES ===")
for line_name, line_data in data.get('private', {}).items():
    print(f"  {line_name} (code={line_data.get('code')})")
