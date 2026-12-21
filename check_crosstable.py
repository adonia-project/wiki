import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
c = open(r'B:\02_GIT CONNECTED\wiki\articles\G1 Climax 2026.mediawiki', encoding='utf-8').read()
i = c.find(';Block A (after Day 11')
j = c.find('=== Tournament headlines ===')
print(c[i:j])
