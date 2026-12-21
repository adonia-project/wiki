import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
import geopandas as gpd

base = r"B:\02_GIT CONNECTED\map\countries\Illypnia"
sv = gpd.read_file(base + r"\Illypnia — Svaneti\Illypnia — Svaneti.gpkg")
print("Svaneti layers loaded:", len(sv), "features")
print("Columns:", list(sv.columns))
print("CRS:", sv.crs)

# area (project to a metric CRS; try equal-area)
sv_m = sv.to_crs(6933)  # World Cylindrical Equal Area
area_km2 = sv_m.geometry.area.sum() / 1e6
print("Area: {:,.2f} km2".format(area_km2))
print("Bounds (lon/lat):", sv.total_bounds)

# neighbors via touching borders
import os, glob
neigh_files = glob.glob(base + r"\*\*.gpkg")
sv_diss = sv.dissolve()
sv_buf = sv_diss.buffer(0.005)  # ~500m tolerance in degrees
print("\nNeighbors:")
for f in sorted(neigh_files):
    name = os.path.basename(os.path.dirname(f)).replace("Illypnia — ", "")
    if name == "Svaneti":
        continue
    try:
        g = gpd.read_file(f)
        gd = g.dissolve()
        if gd.intersects(sv_buf.geometry.iloc[0]).iloc[0]:
            inter = gd.intersection(sv_buf.geometry.iloc[0]).geometry.length.sum()
            print("  {:15s} touches (border score {:.1f})".format(name, inter))
    except Exception as ex:
        print("  {:15s} error: {}".format(name, str(ex)[:60]))
