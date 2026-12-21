"""Verify Block B round-robin pairings by elimination from booked results (Days 2, 4, 6, 8)."""
import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

wrestlers = ['KAZUKI', 'Jusuf', 'Taumafa', 'Takagi', 'Kuroki', 'Diallo', 'Tanaka', 'Reyes', 'Ishida', 'Ono']

booked = {
    # Round 1 (Day 2)
    'R1': [('KAZUKI','Tanaka'), ('Jusuf','Ishida'), ('Taumafa','Ono'), ('Takagi','Kuroki'), ('Diallo','Reyes')],
    # Round 2 (Day 4)
    'R2': [('Tanaka','Reyes'), ('Ishida','Diallo'), ('Taumafa','Kuroki'), ('KAZUKI','Ono'), ('Takagi','Jusuf')],
    # Round 3 (Day 6)
    'R3': [('Kuroki','Ishida'), ('Reyes','Ono'), ('Takagi','Tanaka'), ('Taumafa','Diallo'), ('KAZUKI','Jusuf')],
}

def pairs_complete(rounds):
    seen = set()
    for rd in rounds:
        for a, b in rd:
            key = tuple(sorted([a, b]))
            if key in seen:
                return f'DUPLICATE: {key}'
            seen.add(key)
    return seen

seen = pairs_complete(booked.values())
if isinstance(seen, str):
    print(seen); sys.exit(1)

all_pairs = {tuple(sorted([a, b])) for i, a in enumerate(wrestlers) for b in wrestlers[i+1:]}
remaining = all_pairs - seen
print(f'{len(seen)} pairs booked, {len(remaining)} remaining:')
for p in sorted(remaining):
    print(' ', p)
