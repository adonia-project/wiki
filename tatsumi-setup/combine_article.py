import os

base = os.path.dirname(os.path.abspath(__file__))
parent = os.path.dirname(base)
output_path = os.path.join(parent, 'articles', 'Okami Metro.mediawiki')

with open(os.path.join(base, 'article_header.txt'), 'r', encoding='utf-8') as f:
    header = f.read()

with open(os.path.join(base, 'station_tables.txt'), 'r', encoding='utf-8') as f:
    tables_raw = f.read()
# Skip first 3 lines (stats + empty line)
tables_lines = tables_raw.split('\n')
station_tables = '\n'.join(tables_lines[3:])

with open(os.path.join(base, 'article_footer.txt'), 'r', encoding='utf-8') as f:
    footer = f.read()

article = header + station_tables + footer

with open(output_path, 'w', encoding='utf-8') as f:
    f.write(article)

print(f"Article written to: {output_path}")
print(f"Article length: {len(article)} characters")
