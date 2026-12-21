import json, io

LOG = 'B:/02_GIT CONNECTED/wiki/expressways_push_log.json'
REPUSH = [
    # Batch D (Toyozawa 2)
    'M-82 Expressway', 'M-83 Expressway', 'M-133 Expressway', 'K-11 Expressway',
    'K-33 Expressway', 'K-34 Expressway', 'K-3 Expressway (Toyozawa)',
    # Batch E (Ishijima)
    'K-7 Expressway', 'M-26 Expressway', 'O-31 Expressway', 'O-32 Expressway',
    'O-33 Expressway', 'O-33X Expressway', 'O-34 Expressway', 'O-36 Expressway',
    'O-38 Expressway',
    # Batch J (Yagikoshu 2)
    'O-65 Expressway', 'O-66 Expressway', 'O-67 Expressway', 'O-68 Expressway',
    'O-69 Expressway', 'O-70 Expressway', 'O-73 Expressway', 'O-74 Expressway',
    'O-180 Expressway',
    # Batch K (islands)
    'O-20 Expressway', 'O-20S Expressway', 'O-20T Expressway', 'O-42 Expressway',
    'O-47 Expressway',
    # Seto-Suzuka attribution fix
    'O-1 Expressway',
]

with io.open(LOG, encoding='utf-8') as f:
    st = json.load(f)
done = set(st.get('done', []))
removed = [t for t in REPUSH if t in done]
st['done'] = sorted(done - set(REPUSH))
st.pop('failed', None)
with io.open(LOG, 'w', encoding='utf-8') as f:
    json.dump(st, f)
print(f'Cleared {len(removed)} titles from push log; {len(st["done"])} remain as done.')
print('Re-run push_expressways.py to re-push the cleared set.')
