import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
c = open(r'B:\02_GIT CONNECTED\wiki\articles\G1 Climax 2026 Day 5.mediawiki', encoding='utf-8').read()
i = c.find('{| class="wikitable"')
j = c.find('|}', i)
print(c[i:j+2])
