import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
c = open(r'B:\02_GIT CONNECTED\wiki\articles\G1 Climax 2026.mediawiki', encoding='utf-8').read()
i = c.find('=== Leg 3')
j = c.find('=== G1 Final ===')
print(c[i:j])
