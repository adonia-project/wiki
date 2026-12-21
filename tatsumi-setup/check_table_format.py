import sys
sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\articles\Miyoshi Line.mediawiki', 'r', encoding='utf-8') as f:
    content = f.read()

# Find table start
idx = content.find('{|')
if idx != -1:
    print(f'Found table at char {idx}')
    print(repr(content[idx:idx+100]))
else:
    print('No {| found')
    
# Look for OMSN
idx = content.find('OMSN')
if idx != -1:
    print(f'\nFound OMSN at char {idx}')
    print(repr(content[max(0,idx-30):idx+80]))
else:
    print('No OMSN found')
