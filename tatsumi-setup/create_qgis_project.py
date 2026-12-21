import sys, os
sys.path.insert(0, r'C:\OSGeo4W\apps\qgis\python')
sys.stdout.reconfigure(encoding='utf-8')

from qgis.core import (
    QgsApplication, QgsProject, QgsVectorLayer,
    QgsCoordinateReferenceSystem
)

# Initialize QGIS application (headless)
qgis_app = QgsApplication([], False)
qgis_app.initQgis()

# Base paths
maps = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS'
tln = maps + r'\Train Line Names'
non_or = tln + r'\Non OR Railways of Okaiken'
or_rail = tln + r'\OR Railways'
phys = maps + r'\OKAIKEN PHYSICAL MAP'
muni = maps + r'\00_MUNI FINAL'

# Create project
project = QgsProject.instance()
project.setCrs(QgsCoordinateReferenceSystem('EPSG:4326'))

# Helper to add vector layer
def add_layer(path, layer_name, layer_filter=None):
    if not os.path.exists(path):
        print(f"  SKIP (not found): {layer_name} - {path}")
        return None
    uri = path
    if layer_filter:
        uri = f"{path}|layername={layer_filter}"
    layer = QgsVectorLayer(uri, layer_name, 'ogr')
    if not layer.isValid():
        print(f"  SKIP (invalid): {layer_name}")
        return None
    project.addMapLayer(layer, False)
    print(f"  OK: {layer_name}")
    return layer

print("=== Adding layers ===")

# --- RIVERS ---
add_layer(phys + r'\OKAIKEN_RIVERS_NAMED.gpkg', 'Rivers (Named)')
add_layer(phys + r'\OKAIKEN_LAKES_NAMED.gpkg', 'Lakes (Named)')

# --- NATIONAL BOUNDARIES ---
add_layer(maps + r'\Okaiken_National_WGS84.gpkg', 'National Boundary')

# --- MUNICIPALITIES (all 48 prefectures) ---
muni_group = project.layerTreeRoot().addGroup('Municipalities')
for i in range(1, 49):
    if i == 25:
        # Skip OK-25-OEGSTGEEST variant, use OK-25
        pass
    fname = f'OK-{i:02d}.gpkg'
    fpath = os.path.join(muni, fname)
    if os.path.exists(fpath):
        layer = add_layer(fpath, f'Municipalities OK-{i:02d}')
        if layer:
            muni_group.addLayer(layer)

# --- TRAIN LINES ---
add_layer(tln + r'\Train Lines.gpkg', 'All Train Lines')
add_layer(non_or + r'\00_OKAMI METRO.gpkg', 'Metro Lines')
add_layer(non_or + r'\01_OKAMI PRIVATE RAILWAYS.gpkg', 'Private Railway Lines')
add_layer(non_or + r'\01_OKAMI PRIVATE RAILWAYS SMOOTHED.gpkg', 'Private Railway Lines (Smoothed)')

# --- STATIONS ---
add_layer(or_rail + r'\OR Stations v5c.gpkg', 'OR Stations')
add_layer(non_or + r'\00_OKAMI METRO STATIOND.gpkg', 'Metro Stations')
add_layer(non_or + r'\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', 'Private Railway Stations')

# --- SHINKANSEN ---
add_layer(tln + r'\Harujima Shinkansen Stations Snapped.gpkg', 'Shinkansen Stations')

# --- RIDERSHIP ---
add_layer(non_or + r'\OKAMI_STATION_RIDERSHIP_v8.gpkg', 'Station Ridership')

print("\n=== Saving project ===")

# Save project
output_path = maps + r'\Okami_Transit_Ridership_Map.qgz'
project.write(output_path)
print(f"Saved to: {output_path}")

# Cleanup
qgis_app.exitQgis()
print("Done.")
