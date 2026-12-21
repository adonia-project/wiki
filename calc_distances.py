import pandas as pd
import math

df25 = pd.read_csv(r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Geography\map_data\municipality_csv\OK-25.csv')
df26 = pd.read_csv(r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Geography\map_data\municipality_csv\OK-26.csv')
df27 = pd.read_csv(r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Geography\map_data\municipality_csv\OK-27.csv')

points = {
    'Toyozawa': (164.25098, -20.49836),
    'Isshinji': (164.6447, -20.62366),
    'Mito': (164.42267, -20.85327),
    'Sanda': (164.65635, -20.55663),
    'Minatojima': (164.13186, -19.31109),
    'Osaki': (164.3329, -19.9816)
}

print("=== Coordinates and Distances from Toyozawa ===")
for name, (lon, lat) in points.items():
    dx = (lon - points['Toyozawa'][0]) * 104 # approx km per deg lon at 20S
    dy = (lat - points['Toyozawa'][1]) * 111 # approx km per deg lat
    dist = math.sqrt(dx*dx + dy*dy)
    print(f"{name:<12}: lon={lon:>9.5f}, lat={lat:>9.5f} | dx={dx:>6.1f}km, dy={dy:>6.1f}km | dist={dist:>5.1f}km")

print("\n=== Distances between each other ===")
for p1 in ['Toyozawa', 'Isshinji', 'Mito', 'Sanda', 'Minatojima']:
    for p2 in ['Toyozawa', 'Isshinji', 'Mito', 'Sanda', 'Minatojima']:
        if p1 < p2:
            lon1, lat1 = points[p1]
            lon2, lat2 = points[p2]
            dx = (lon2 - lon1) * 104
            dy = (lat2 - lat1) * 111
            dist = math.sqrt(dx*dx + dy*dy)
            print(f"{p1} <-> {p2}: {dist:.1f} km")
