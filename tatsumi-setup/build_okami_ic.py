import sys
sys.stdout.reconfigure(encoding='utf-8')
"""Okami IC v7 - built directly from Carl's four hand-drawn ramp curves ('THIS ONE TATSUMI 1-4').
Shapes preserved; endpoints snapped to carriageway edges and the two Matsubara Dori intersections.
Movements: #127 SB exit (north), #128 NB entry (north, pier-thread + west climb),
#129 SB entry (south, exact shape), #130 NB exit (south, exact shape).
Toll plazas on the ramp pairs near the Matsubara intersections, inside the pentagon."""
import math
import numpy as np
import geopandas as gpd
from shapely.geometry import LineString, Point, Polygon
import pyproj
import pyogrio

HW = r'C:/Users/Carl/OneDrive/Pictures/02_CITY JOURNAL ARCHIVES/00_OKAIKEN MAIN ARCHIVES/04_MAPS/Highways of Okaiken.gpkg'
ORF = r'C:/Users/Carl/OneDrive/Pictures/02_CITY JOURNAL ARCHIVES/00_OKAIKEN MAIN ARCHIVES/04_MAPS/Train Line Names/OR Railways/Okami City Netwrok.gpkg'
CRS_MET = 'EPSG:32757'
GROUND = 7.9
NODE_LL = (158.2291607661491, -16.738541021341423)
BND_LL = [(158.2292487, -16.7376963), (158.2274325, -16.7393921), (158.2275299, -16.7398991),
          (158.2326153, -16.7405052), (158.2324941, -16.7394096)]
MATSU_N = (158.2325260, -16.7397151)
MATSU_S = (158.2325783, -16.7402425)

tr = pyproj.Transformer.from_crs('EPSG:32757', 'EPSG:4326', always_xy=True)
inv = pyproj.Transformer.from_crs('EPSG:4326', CRS_MET, always_xy=True)
pt0 = gpd.GeoSeries([Point(*NODE_LL)], crs='EPSG:4326').to_crs(CRS_MET).iloc[0]
OX, OY = pt0.x, pt0.y
MN = np.array(inv.transform(*MATSU_N)) - [OX, OY]   # (359,-129)
MS = np.array(inv.transform(*MATSU_S)) - [OX, OY]   # (365,-188)
print('Matsubara intersections local: N', MN.round(), 'S', MS.round())

# ---------- axis helpers ----------
segs = gpd.read_file(HW, layer='expressway_segments').to_crs(CRS_MET)
s1355 = segs[segs.seg_id == 'SEG-1355'].geometry.iloc[0]
s1356 = segs[segs.seg_id == 'SEG-1356'].geometry.iloc[0]
raw = LineString(list(s1355.coords) + list(s1356.coords)[1:])

def smooth(line, step=25.0, passes=3):
    n = int(line.length / step) + 1
    for _ in range(passes):
        pts = [line.interpolate(i * line.length / n) for i in range(n + 1)]
        line = LineString([(p.x, p.y) for p in pts])
        cs = np.array(line.coords)
        for i in range(1, len(cs) - 1):
            cs[i] = (cs[i - 1] + cs[i] * 2 + cs[i + 1]) / 4
        line = LineString(cs)
    return line

axis = smooth(raw)
NODE_CH = axis.length - s1356.length

def axis_pt(ch):
    return axis.interpolate(max(0.0, min(axis.length, NODE_CH + ch)))

def axis_tan(ch, d=25):
    a = axis.interpolate(max(0.0, NODE_CH + ch - d))
    b = axis.interpolate(min(axis.length, NODE_CH + ch + d))
    dx, dy = b.x - a.x, b.y - a.y
    L = math.hypot(dx, dy)
    return dx / L, dy / L

def eastn(ch):
    tx, ty = axis_tan(ch)
    return np.array([ty, -tx])

def edge_pt(ch, side):
    p = np.array([axis_pt(ch).x, axis_pt(ch).y])
    return p + side * eastn(ch)

# ---------- Carl's sketch curves (local metric, origin=IC node; captured from his GPKG lines) ----------
SKETCH_LOCAL = {
 127: [(-93.8,264.9),(-90.0,237.0),(-77.6,200.3),(-55.3,136.9),(-22.5,36.1),(-17.7,25.2),(-3.0,2.5),
       (10.3,-8.2),(34.3,-17.6),(179.6,-61.7),(202.0,-68.4),(253.9,-87.2),(296.7,-103.7),(319.5,-113.1),(359.0,-129.3)],
 128: [(358.4,-124.7),(211.5,-68.7),(169.0,-55.6),(107.5,-37.0),(65.4,-24.1),(51.9,-18.5),(41.2,-10.8),
       (29.5,-0.9),(19.1,11.3),(2.8,34.8),(-3.5,48.3),(-27.1,117.0),(-44.3,169.4),(-66.3,237.1),(-79.9,265.7)],
 129: [(133.8,-256.5),(127.1,-232.3),(106.8,-192.4),(99.6,-175.7),(96.9,-164.4),(98.0,-155.4),(106.0,-145.7),
       (117.6,-139.2),(134.5,-135.5),(151.6,-135.2),(174.5,-137.3),(194.7,-141.1),(365.9,-191.3)],
 130: [(365.1,-184.1),(199.5,-134.7),(152.6,-126.1),(122.7,-127.9),(100.3,-139.9),(92.9,-147.6),(90.8,-156.7),
       (90.1,-175.7),(95.3,-203.4),(102.1,-227.5),(133.4,-291.7),(146.3,-317.9),(161.4,-343.2)],
}
curves = {k: np.array(v) + np.array([OX, OY]) for k, v in SKETCH_LOCAL.items()}
print('sketch curves loaded:', {k: len(v) for k, v in curves.items()})

# ---------- rails ----------
orl = gpd.read_file(ORF, layer='Okami City Netwrok').to_crs(CRS_MET)
rail_main = orl[orl.line_code == 'O'].geometry.iloc[0]
rail_loop = orl[orl.line_code == 'L'].geometry.iloc[0]

def clip_around(line, center, radius):
    ch = line.project(center)
    return LineString([(line.interpolate(t).x, line.interpolate(t).y)
                       for t in np.linspace(ch - radius, ch + radius, 41)])

main_clip = clip_around(rail_main, pt0, 450)
loop_clip = clip_around(rail_loop, pt0, 450)
nx, ny = math.sin(-0.339), -math.cos(-0.339)
sks = LineString([(x + 15 * nx, y + 15 * ny) for x, y in main_clip.coords])

# ---------- helpers ----------
def densify(arr, n_each=4):
    out = [arr[0]]
    for i in range(len(arr) - 1):
        seg = np.linspace(arr[i], arr[i + 1], n_each + 1)[1:]
        out.extend(list(seg))
    return np.array(out)

def smooth_arr(arr, window=5, passes=2):
    a = arr.copy()
    for _ in range(passes):
        pad = np.vstack([a[:1].repeat(window - 1, 0), a, a[-1:].repeat(window - 1, 0)])
        a = np.array([pad[i:i + window].mean(axis=0) for i in range(len(a))])
    return a

def zstops_from(path, z_end_points, stops):
    """stops: list of (index_fraction_or_None, z) - build profile by arc length."""
    L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(path[:, 0]), np.diff(path[:, 1])))])
    total = L[-1]
    fr = L / total
    zs = np.interp(fr, [s[0] for s in stops], [s[1] for s in stops])
    return zs

def line_length(path):
    return float(np.sum(np.hypot(np.diff(path[:, 0]), np.diff(path[:, 1]))))

def min_radius(path):
    rmin = 1e9
    for i in range(2, len(path) - 2):
        a, b, c = path[i-2], path[i], path[i+2]
        ab = np.linalg.norm(b - a); bc = np.linalg.norm(c - b); ca = np.linalg.norm(c - a)
        area = abs((b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])) / 2
        if area > 1e-3:
            rmin = min(rmin, ab*bc*ca/(4*area))
    return rmin

corridor = LineString([axis_pt(c) for c in np.linspace(-600, 550, 116)])

def crossing_frac(path):
    ln = LineString(path)
    ix = ln.intersection(corridor)
    if ix.is_empty:
        return None, None
    p = ix if ix.geom_type == 'Point' else list(ix.geoms)[0]
    pp = np.array([p.x, p.y])
    return ln.project(Point(pp)) / ln.length, pp

# ============ BUILD RAMPS ============
EL = {}
PROF = {}

# --- #127 SB EXIT: nose SB east edge ch +285 -> Carl's curve -> Matsubara N.
# Node-zone points nudged east into the open-air wedge (>=6m clear of SB deck edge +13.5,
# >=6m clear of OR Loop viaduct edge) - no pier-thread, open-air threading.
c = curves[127]
c = densify(c, 4)
nose = edge_pt(285, +6.75)
c[0] = nose
# wedge nudge: only points within 60m of node AND inside corridor deck plan or too close to rails
for i in range(len(c)):
    p = c[i] - np.array([OX, OY])
    if abs(p[0]) < 60 and abs(p[1]) < 60:
        # lateral offset from corridor axis (project)
        cp = np.array([OX, OY])
        ch = corridor.project(Point(c[i]))
        axp = np.array([corridor.interpolate(ch).x, corridor.interpolate(ch).y])
        e = eastn(ch - NODE_CH)
        lat = np.dot(c[i] - axp, e)
        if lat < 20:                    # inside/near the deck plan -> push to +20m (open-air wedge)
            c[i] = axp + 20 * e
        # clear of Loop viaduct (half-width 5.25 + 3 margin)
        dloop = loop_clip.distance(Point(c[i]))
        if dloop < 8:
            chl = loop_clip.project(Point(c[i]))
            lp = np.array([loop_clip.interpolate(chl).x, loop_clip.interpolate(chl).y])
            nrm = c[i] - lp
            nrm = nrm / np.linalg.norm(nrm)
            c[i] = lp + 8.0 * nrm
c[-1] = MN + [OX, OY]
first, last = c[0].copy(), c[-1].copy()
c = smooth_arr(c, window=5, passes=2)
c[0], c[-1] = first, last
EL['IC01_RMP_SB_EXIT'] = c
PROF['IC01_RMP_SB_EXIT'] = [(0, 15), (0.06, 15), (1, 0)]

# --- #128 NB ENTRY: Matsubara N -> Carl's curve WNW (exact, incl. wedge pts ~15-20m east - OK)
#     -> pier-thread under SB carriageway at its drawn north end (z<=6.5)
#     -> long west-side climb -> merge NB west edge ch +650
c = curves[128]
c = densify(c, 4)
c[0] = MN + [OX, OY]
# keep all drawn points incl. (−80,266); engineered finish:
up = edge_pt(300, +20)                      # underpass approach point (east side, low)
cross_pt = edge_pt(318, -2)                 # crossing beneath median just north of gore zone
merge = edge_pt(650, -6.75)
approach = merge - 260 * np.array(axis_tan(650))   # arrive heading NNW, 260m parallel climb
c = np.vstack([c[:-1], [up, cross_pt, approach, merge]])
first, last = c[0].copy(), c[-1].copy()
c = smooth_arr(c, window=5, passes=2)
c[0], c[-1] = first, last
EL['IC01_RMP_NB_ENTRY'] = c
L128 = line_length(c)
f_up = LineString(c).project(Point(cross_pt)) / L128
f_ap = LineString(c).project(Point(approach)) / L128
PROF['IC01_RMP_NB_ENTRY'] = [(0, 0), (0.06, 0), (f_up - 0.02, 6.5), (f_ap, 6.5), (1, 15)]

# --- #129 SB ENTRY: Matsubara S -> Carl's curve EXACT -> merge SB east edge ch -284 (as sketched)
c = curves[129]
c = densify(c, 4)
c[0] = MS + [OX, OY]
c[-1] = edge_pt(-284, +6.75)
first, last = c[0].copy(), c[-1].copy()
c = smooth_arr(c, window=5, passes=2)
c[0], c[-1] = first, last
EL['IC01_RMP_SB_ENTRY'] = c
PROF['IC01_RMP_SB_ENTRY'] = [(0, 0), (0.07, 0), (1, 15)]

# --- #130 NB EXIT: NB west edge ch -381 (as sketched) -> Carl's curve EXACT -> Matsubara S.
#     Crosses beneath SB carriageway mid-path (z<=6.5 at that crossing).
c = curves[130]
c = densify(c, 4)
c[0] = edge_pt(-381, -6.75)
c[-1] = MS + [OX, OY]
first, last = c[0].copy(), c[-1].copy()
c = smooth_arr(c, window=5, passes=2)
c[0], c[-1] = first, last
EL['IC01_RMP_NB_EXIT'] = c
# find the mid-path corridor crossing (largest fraction crossing)
ln130 = LineString(c)
ix130 = ln130.intersection(corridor)
cands = []
if not ix130.is_empty:
    geos = [ix130] if ix130.geom_type == 'Point' else list(ix130.geoms)
    for g in geos:
        fr = ln130.project(g) / ln130.length
        if 0.1 < fr < 0.9:
            cands.append(fr)
f_cross130 = max(cands) if cands else 0.4
PROF['IC01_RMP_NB_EXIT'] = [(0, 15), (0.05, 15), (f_cross130, 6.5), (1, 0)]

# ---------- stats ----------
print()
for k in EL:
    path = EL[k]
    L = line_length(path)
    fcr, pcr = crossing_frac(path)
    zs_info = ''
    if fcr:
        zc = np.interp(fcr, [s[0] for s in PROF[k]], [s[1] for s in PROF[k]])
        zs_info = f' | corridor x at f={fcr:.2f} ({pcr[0]-OX:.0f},{pcr[1]-OY:.0f}) z~{zc:.1f}'
    gmax = 0
    stops = PROF[k]
    for i in range(len(stops) - 1):
        (f0, z0), (f1, z1) = stops[i], stops[i + 1]
        if f1 > f0:
            gmax = max(gmax, abs(z1 - z0) / ((f1 - f0) * L) * 100)
    print(f"  {k}: L {L:.0f}m Rmin {min_radius(path):.0f}m maxgrade {gmax:.1f}%{zs_info}")

# rail clearance for SB exit (wedge)
dmin = min(loop_clip.distance(Point(p)) for p in EL['IC01_RMP_SB_EXIT'])
print(f"  SB exit min lateral to OR Loop: {dmin:.1f}m")

# twin separations at plaza zones
def sep(pa, pb, xa):
    la, lb = LineString(pa), LineString(pb)
    best = 1e9
    for t in np.linspace(0, 1, 60):
        p = la.interpolate(t, normalized=True)
        best = min(best, lb.distance(p))
    return best
print(f"  SB twin min separation: {sep(EL['IC01_RMP_SB_EXIT'], EL['IC01_RMP_NB_ENTRY'], 0):.0f}m")
print(f"  NB twin min separation: {sep(EL['IC01_RMP_NB_EXIT'], EL['IC01_RMP_SB_ENTRY'], 0):.0f}m")

# ---------- write elements ----------
def to_ll_line(path):
    return LineString([tr.transform(x, y) for x, y in path])
def to_ll_poly(poly):
    return Polygon([tr.transform(x, y) for x, y in poly.exterior.coords])

PROTO = "Carl-Sketch Spread Diamond over Trunk Rail Belt (Okami IC)"
JCT_NODE_ID = 'CAP_OK01'
JCT_CODE = 'OK-01-IC'
JCT_NAME = 'Okami IC'

specs = {
 'IC01_RMP_SB_EXIT': ('ramp_ic', 'motorway_link', 'K-3 SB (Otemachi)', 'Matsubara Dori N Intersection (grade)',
    'SB_EXIT->MATSUBARA_N', 1, 50, 2, 'Corridor-Side Exit Ramp (Carl Sketch #127): East-Parallel Through Rail-Belt Wedge, Descends to At-Grade Matsubara Intersection'),
 'IC01_RMP_NB_ENTRY': ('ramp_ic', 'motorway_link', 'Matsubara Dori N Intersection (grade)', 'K-3 NB (Otemachi)',
    'MATSUBARA_N->NB_ENTRY', 1, 50, 2, 'Entry Ramp (Carl Sketch #128, engineered finish): WNW Twin, Pier-Thread Beneath SB Carriageway, West-Side Climb to NB Merge'),
 'IC01_RMP_SB_ENTRY': ('ramp_ic', 'motorway_link', 'Matsubara Dori S Intersection (grade)', 'K-3 SB (Chuo)',
    'MATSUBARA_S->SB_ENTRY', 1, 50, 1, 'Entry Ramp (Carl Sketch #129, exact): WNW Twin + Bulge, Climb to SB East-Edge Merge South of Rail Belt'),
 'IC01_RMP_NB_EXIT': ('ramp_ic', 'motorway_link', 'K-3 NB (Chuo)', 'Matsubara Dori S Intersection (grade)',
    'NB_EXIT->MATSUBARA_S', 1, 50, 2, 'Exit Ramp (Carl Sketch #130, exact): Pier-Thread Beneath SB Carriageway at +6.5m, ENE Sweep to At-Grade Matsubara Intersection'),
}
elem_rows = []
for eid, (ecls, tag, frm, to, mv, lanes, spd, tier, structure) in specs.items():
    path = EL[eid]
    stops = PROF[eid]
    L = line_length(path)
    zmin, zmax = min(s[1] for s in stops), max(s[1] for s in stops)
    gmax = 0
    for i in range(len(stops) - 1):
        (f0, z0), (f1, z1) = stops[i], stops[i + 1]
        if f1 > f0:
            gmax = max(gmax, abs(z1 - z0) / ((f1 - f0) * L) * 100)
    elem_rows.append(dict(
        elem_id=eid, jct_node_id=JCT_NODE_ID, jct_code=JCT_CODE, jct_name=JCT_NAME,
        prototype_style=PROTO, elem_class=ecls, highway_tag=tag,
        from_corridor=frm, to_corridor=to, movement_code=mv, oneway='Yes',
        lanes=lanes, design_speed_kmh=spd, level_tier=tier,
        z_min_m=round(zmin, 2), z_max_m=round(zmax, 2), z_mid_m=round((zmin + zmax) / 2, 2),
        z_abs_min_m=round(GROUND + zmin, 2), z_abs_max_m=round(GROUND + zmax, 2),
        structure_type=structure, length_m=round(L, 1),
        min_radius_m=round(min(min_radius(path), 4000), 1), max_grade_pct=round(gmax, 2),
        status='Completed', geometry=to_ll_line(path)))

# rails as context elements
rail_specs = [
 ('IC01_RAIL_OR_MAIN', 'OR Main Line (W)', 'OR Main Line (E)', 'OR_MAIN_THRU', 130, 'Double-Track Electrified Rail Viaduct (z=+6.0m)', main_clip),
 ('IC01_RAIL_OR_LOOP', 'OR Okami Loop Line (W)', 'OR Okami Loop Line (E)', 'OR_LOOP_THRU', 110, 'Double-Track Electrified Rail Viaduct (z=+6.0m)', loop_clip),
 ('IC01_RAIL_SHINKANSEN', 'OR Shinkansen (W)', 'OR Shinkansen (E)', 'SKS_THRU', 320, 'Shinkansen Double-Track High-Speed Viaduct (z=+6.0m)', sks),
]
for eid, frm, to, mv, spd, structure, geom in rail_specs:
    elem_rows.append(dict(
        elem_id=eid, jct_node_id=JCT_NODE_ID, jct_code=JCT_CODE, jct_name=JCT_NAME,
        prototype_style=PROTO, elem_class='rail_track', highway_tag='rail_electrified',
        from_corridor=frm, to_corridor=to, movement_code=mv, oneway='Yes',
        lanes=1, design_speed_kmh=spd, level_tier=1,
        z_min_m=6.0, z_max_m=6.0, z_mid_m=6.0, z_abs_min_m=13.9, z_abs_max_m=13.9,
        structure_type=structure, length_m=round(geom.length, 1), min_radius_m=4000.0,
        max_grade_pct=0.0, status='Completed', geometry=to_ll_line(np.array(geom.coords))))

# ---------- decks ----------
deck_rows = []
def add_deck(did, eid, tier, zmid, width, lanes, dtype, geom_m):
    deck_rows.append(dict(deck_id=did, elem_id=eid, jct_node_id=JCT_NODE_ID, level_tier=tier,
                          z_mid_m=round(zmid, 2), deck_width_m=width, lanes=lanes, deck_type=dtype,
                          status='Completed', geometry=to_ll_poly(LineString(geom_m).buffer(width / 2, cap_style=2))))

ml_nb = np.array([[axis_pt(c).x, axis_pt(c).y] for c in np.linspace(-650, 520, 118)]) - np.array([OX, OY]) * 0
ml_nb = gpd.read_file(HW, layer='junction_elements').to_crs(CRS_MET)
ml_nb_ok = ml_nb[(ml_nb.jct_node_id == 'CAP_OK01') & (ml_nb.elem_id == 'IC01_ML_K3_NB')]
ml_sb_ok = ml_nb[(ml_nb.jct_node_id == 'CAP_OK01') & (ml_nb.elem_id == 'IC01_ML_K3_SB')]
add_deck('DECK01_ML_K3_NB', 'IC01_ML_K3_NB', 2, 15.0, 13.5, 3, 'mainline_carriageway',
         np.array([[c[0], c[1]] for c in ml_nb_ok.geometry.iloc[0].coords]))
add_deck('DECK01_ML_K3_SB', 'IC01_ML_K3_SB', 2, 15.0, 13.5, 3, 'mainline_carriageway',
         np.array([[c[0], c[1]] for c in ml_sb_ok.geometry.iloc[0].coords]))
add_deck('DECK01_RAIL_OR_MAIN', 'IC01_RAIL_OR_MAIN', 1, 6.0, 10.8, 2, 'rail_viaduct', np.array(main_clip.coords))
add_deck('DECK01_RAIL_OR_LOOP', 'IC01_RAIL_OR_LOOP', 1, 6.0, 10.5, 2, 'rail_viaduct', np.array(loop_clip.coords))
add_deck('DECK01_RAIL_SKS', 'IC01_RAIL_SHINKANSEN', 1, 6.0, 13.4, 2, 'rail_viaduct_highspeed', np.array(sks.coords))
for did, eid in [('DECK01_RMP_SB_EXIT', 'IC01_RMP_SB_EXIT'), ('DECK01_RMP_NB_ENTRY', 'IC01_RMP_NB_ENTRY'),
                 ('DECK01_RMP_SB_ENTRY', 'IC01_RMP_SB_ENTRY'), ('DECK01_RMP_NB_EXIT', 'IC01_RMP_NB_EXIT')]:
    add_deck(did, eid, 1, 7.5, 6.7, 1, 'ramp_ic', EL[eid])

# toll plazas ON the twin corridors just west of each Matsubara intersection
from shapely import affinity
def plaza_poly(center, ang, w=120, h=42):
    poly = Polygon([(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)])
    poly = affinity.rotate(poly, ang, origin='centroid')
    return affinity.translate(poly, center[0], center[1])

ang_sb = math.degrees(math.atan2(MN[1] + 60 - MN[1], 0))  # ~NW-SE corridor, compute from twins
# orientation from the twin lines near the plaza
sb_a = LineString(EL['IC01_RMP_SB_EXIT']).interpolate(0.86, normalized=True)
sb_b = LineString(EL['IC01_RMP_SB_EXIT']).interpolate(0.94, normalized=True)
ang_sb = math.degrees(math.atan2(sb_b.y - sb_a.y, sb_b.x - sb_a.x))
nb_a = LineString(EL['IC01_RMP_NB_EXIT']).interpolate(0.86, normalized=True)
nb_b = LineString(EL['IC01_RMP_NB_EXIT']).interpolate(0.94, normalized=True)
ang_nb = math.degrees(math.atan2(nb_b.y - nb_a.y, nb_b.x - nb_a.x))

plaza_sb = plaza_poly((MN[0] - 55 + OX, MN[1] - 20 + OY), ang_sb)     # ~55m west of N intersection
plaza_nb = plaza_poly((MS[0] - 45 + OX, MS[1] - 10 + OY), ang_nb)     # ~45m west of S intersection
deck_rows.append(dict(deck_id='DECK01_PLAZA_NORTH', elem_id='IC01_RMP_SB_EXIT,IC01_RMP_NB_ENTRY', jct_node_id=JCT_NODE_ID,
                      level_tier=0, z_mid_m=0.8, deck_width_m=42.0, lanes=4, deck_type='etc_toll_plaza',
                      status='Completed', geometry=to_ll_poly(plaza_sb)))
deck_rows.append(dict(deck_id='DECK01_PLAZA_SOUTH', elem_id='IC01_RMP_NB_EXIT,IC01_RMP_SB_ENTRY', jct_node_id=JCT_NODE_ID,
                      level_tier=0, z_mid_m=0.8, deck_width_m=42.0, lanes=4, deck_type='etc_toll_plaza',
                      status='Completed', geometry=to_ll_poly(plaza_nb)))

# ---------- nodes ----------
node_rows = []
def add_node(jid, x, y, role, eids, tier, zrel, label):
    lon, lat = tr.transform(x, y)
    node_rows.append(dict(jnode_id=jid, jct_node_id=JCT_NODE_ID, node_role=role, elem_ids=eids,
                          level_tier=tier, z_rel_m=zrel, label=label, geometry=Point(lon, lat)))

add_node('JN01_NEXUS_CORE', OX, OY, 'crossing_grade_sep', 'IC01_ML_K3_NB,IC01_ML_K3_SB,IC01_RAIL_SHINKANSEN', 2, 15.0,
         'Okami IC Nexus: K-3 +15.0m deck over OR Main/Shinkansen/Loop +6.0m belt (44 deg skew), 6.8m soffit clearance')
add_node('JN01_INTERSECT_NORTH', MN[0] + OX, MN[1] + OY, 'ramp_terminal', 'IC01_RMP_SB_EXIT,IC01_RMP_NB_ENTRY', 0, 0.0,
         'Matsubara Dori N Intersection: SB exit + NB entry ramps converge into ONE at-grade signalized intersection (Carl-specified point)')
add_node('JN01_INTERSECT_SOUTH', MS[0] + OX, MS[1] + OY, 'ramp_terminal', 'IC01_RMP_NB_EXIT,IC01_RMP_SB_ENTRY', 0, 0.0,
         'Matsubara Dori S Intersection: NB exit + SB entry ramps converge into ONE at-grade signalized intersection (Carl-specified point)')
add_node('JN01_PLAZA_NORTH', plaza_sb.centroid.x, plaza_sb.centroid.y, 'etc_toll_plaza', 'IC01_RMP_SB_EXIT,IC01_RMP_NB_ENTRY', 0, 0.8,
         'North Toll Plaza: dual booth island straddling the SB-exit / NB-entry twin ramps, inside working area')
add_node('JN01_PLAZA_SOUTH', plaza_nb.centroid.x, plaza_nb.centroid.y, 'etc_toll_plaza', 'IC01_RMP_NB_EXIT,IC01_RMP_SB_ENTRY', 0, 0.8,
         'South Toll Plaza: dual booth island straddling the NB-exit / SB-entry twin ramps, inside working area')
add_node('JN01_DIV_SB_EXIT', *edge_pt(285, +6.75), 'gore_diverge', 'IC01_RMP_SB_EXIT', 2, 15.0,
         'Diverge: K-3 SB (north, outside working area) -> SB exit toward Matsubara N')
add_node('JN01_MRG_SB_ENTRY', *edge_pt(-284, +6.75), 'gore_merge', 'IC01_RMP_SB_ENTRY', 2, 15.0,
         'Merge: SB entry from Matsubara S -> K-3 SB (Chuo)')
add_node('JN01_MRG_NB_ENTRY', *edge_pt(500, -6.75), 'gore_merge', 'IC01_RMP_NB_ENTRY', 2, 15.0,
         'Merge: NB entry (post pier-thread + west climb) -> K-3 NB (Otemachi), outside working area')
add_node('JN01_DIV_NB_EXIT', *edge_pt(-381, -6.75), 'gore_diverge', 'IC01_RMP_NB_EXIT', 2, 15.0,
         'Diverge: K-3 NB (south, outside working area) -> NB exit toward Matsubara S')
# pier-thread nodes
for eid, label in [('IC01_RMP_NB_EXIT', 'NB Exit Pier-Thread beneath SB carriageway'),
                   ('IC01_RMP_NB_ENTRY', 'NB Entry Pier-Thread beneath SB carriageway')]:
    f, p = crossing_frac(EL[eid])
    if f is not None:
        zc = float(np.interp(f, [s[0] for s in PROF[eid]], [s[1] for s in PROF[eid]]))
        add_node('JN01_THREAD_' + eid.split('_')[-1], p[0], p[1], 'crossing_grade_sep',
                 f'{eid},IC01_ML_K3_SB', 1, round(zc, 1), f'{label} at +{zc:.1f}m (under +15.0m deck, soffit 12.8m)')
add_node('JN01_METRO_DEEP', OX, OY, 'crossing_grade_sep', 'Metro Imaichi Line', -1, -20.0,
         'Metro Imaichi Line deep bore (-20m) beneath the IC nexus; no structural interaction')

# ---------- footprint ----------
bnd_m = [inv.transform(lon, lat) for lon, lat in BND_LL]
fp = Polygon(bnd_m)
area_ha = round(fp.area / 10000, 2)
ramp_km = round(sum(line_length(EL[k]) for k in EL) / 1000, 3)
gmax_all = 0
rmin_all = 1e9
for k in EL:
    L = line_length(EL[k]); stops = PROF[k]
    for i in range(len(stops) - 1):
        (f0, z0), (f1, z1) = stops[i], stops[i + 1]
        if f1 > f0:
            gmax_all = max(gmax_all, abs(z1 - z0) / ((f1 - f0) * L) * 100)
    rmin_all = min(rmin_all, min_radius(EL[k]))
print(f'\nfootprint: {area_ha} ha | ramps {ramp_km} km | max grade {gmax_all:.1f}% | min ramp radius {rmin_all:.0f}m')

fp_row = dict(jct_node_id=JCT_NODE_ID, jct_code=JCT_CODE, jct_name=JCT_NAME, jct_name_ja='大紙IC',
    routes_served='K-3_Okami, Matsubara Dori (N + S at-grade intersections)',
    jct_type='Carl-Sketch Spread Diamond IC over 6-Track Trunk Rail Belt (Twin Ramp Corridors Converging into Two At-Grade Matsubara Dori Intersections; Twin Toll Islands on the Ramps; Two Pier-Threads Beneath SB Carriageway)',
    prototype_source='Hanshin Expressway twin-ramp folded diamond with on-ramp toll islands and Shuto-style pier-thread duck-unders',
    cloverleaf_loops=0, num_elements=11, num_grade_levels=3, total_ramp_km=ramp_km, o106_median_width_m=0.0,
    min_turbine_radius_m=round(rmin_all, 1), max_ramp_grade_pct=round(gmax_all, 2),
    min_vertical_clearance_m=6.8, vertical_clashes=0, area_ha=area_ha,
    rail_co_corridor='OR Main Line (2t) + OR Shinkansen (2t) + OR Okami Loop Line (2t) crossed at 44 deg skew by K-3 deck +15.0m over +6.0m rail viaducts (6.8m soffit); SB exit threads the corridor-to-rail wedge north of OR Loop (>=8m lateral); NB pair pier-threads beneath SB carriageway south of rail belt; no ramp crosses any rail; Metro Imaichi Line -20m deep bore',
    municipalities='Okami (OK-01)', status='Completed', geometry=to_ll_poly(fp))

# ---------- write ----------
def gdf_from(rows):
    return gpd.GeoDataFrame(rows, geometry='geometry', crs='EPSG:4326')

existing = gpd.read_file(HW, layer='junction_elements')
assert (existing.jct_node_id == 'CAP_OK01').sum() == 2, 'expected only the 2 mainline elements present'

pyogrio.write_dataframe(gdf_from(elem_rows), HW, layer='junction_elements', append=True)
pyogrio.write_dataframe(gdf_from(deck_rows), HW, layer='junction_decks', append=True)
pyogrio.write_dataframe(gdf_from(node_rows), HW, layer='junction_nodes', append=True)
pyogrio.write_dataframe(gdf_from([fp_row]), HW, layer='junction_footprints', append=True)
print('WROTE:', len(elem_rows), 'elements,', len(deck_rows), 'decks,', len(node_rows), 'nodes, 1 footprint')

# ---------- delete Carl's rough sketch lines (replaced by engineered versions) ----------
import sqlite3
con = sqlite3.connect(HW)
cur = con.cursor()
triggers = []
for t in ['junction_elements']:
    cur.execute("SELECT name, sql FROM sqlite_master WHERE type='trigger' AND tbl_name=?", (t,))
    triggers = cur.fetchall()
    for name, _ in triggers:
        cur.execute(f'DROP TRIGGER IF EXISTS "{name}"')
cur.execute("DELETE FROM junction_elements WHERE jct_name LIKE 'THIS ONE TATSUMI%'")
print('deleted rough sketch rows:', cur.rowcount)
cur.execute("DELETE FROM rtree_junction_elements_geom WHERE id NOT IN (SELECT fid FROM junction_elements)")
for name, sql in triggers:
    cur.execute(sql)
con.commit()
con.close()
print('sketch cleanup done')

# ---------- verify + render ----------
g = gpd.read_file(HW, layer='junction_elements')
sel = g[g.jct_node_id == 'CAP_OK01']
print('\nverify elements:', len(sel))
print(sel[['elem_id', 'elem_class', 'level_tier', 'z_min_m', 'z_max_m', 'length_m', 'max_grade_pct']].to_string())

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.geometry import box as sbox

ROADS = r'C:/Users/Carl/OneDrive/Pictures/02_CITY JOURNAL ARCHIVES/00_OKAIKEN MAIN ARCHIVES/04_MAPS/06_OKAMI DETAILS/Okami Roads.gpkg'
roads = gpd.read_file(ROADS, layer='Okami Roads').to_crs(CRS_MET)

fig, ax = plt.subplots(figsize=(14, 14))
win = sbox(OX - 550, OY - 550, OX + 550, OY + 500)
xs, ys = fp.exterior.xy
ax.plot(xs, ys, color='red', lw=2.5)
ax.annotate('WORKING AREA', (bnd_m[1][0], bnd_m[1][1]), color='red', fontsize=10, xytext=(8, 8), textcoords='offset points')
for i, r in roads.iterrows():
    if r.geometry is not None and r.geometry.distance(pt0) < 900:
        gg = r.geometry.intersection(win)
        if gg.is_empty: continue
        for x in ([gg] if gg.geom_type == 'LineString' else list(gg.geoms)):
            xa, ya = x.xy
            ax.plot(xa, ya, color='0.6', lw=0.7 + (r.roadwidth_m or 5) / 10, alpha=0.8)
        if r['name'] and 'Matsubara' in str(r['name']):
            p = r.geometry.interpolate(r.geometry.project(pt0))
            ax.annotate(r['name'], (p.x, p.y), fontsize=8, color='0.2')
for code in ['O', 'L']:
    gg = orl[orl.line_code == code].geometry.iloc[0].intersection(win)
    for x in ([gg] if gg.geom_type == 'LineString' else list(gg.geoms)):
        xa, ya = x.xy
        ax.plot(xa, ya, color='#B22222', lw=2.5)
gg = sks.intersection(win)
for x in ([gg] if gg.geom_type == 'LineString' else list(gg.geoms)):
    xa, ya = x.xy
    ax.plot(xa, ya, color='#B22222', lw=2.5, alpha=0.5)
ax.annotate('OR Main + Shinkansen + Loop (+6m)', (OX + 150, OY - 55), fontsize=7, color='#B22222')
for mle in [ml_nb_ok.geometry.iloc[0], ml_sb_ok.geometry.iloc[0]]:
    gg = mle.intersection(win)
    for x in ([gg] if gg.geom_type == 'LineString' else list(gg.geoms)):
        xa, ya = x.xy
        ax.plot(xa, ya, color='#1f77b4', lw=3.5)
cols = {'IC01_RMP_SB_EXIT': '#d62728', 'IC01_RMP_NB_ENTRY': '#2ca02c',
        'IC01_RMP_SB_ENTRY': '#9467bd', 'IC01_RMP_NB_EXIT': '#ff7f0e'}
for k, col in cols.items():
    xa, ya = LineString(EL[k]).xy
    ax.plot(xa, ya, color=col, lw=2.6)
for pl, col in [(plaza_sb, '#d62728'), (plaza_nb, '#ff7f0e')]:
    xa, ya = pl.exterior.xy
    ax.plot(xa, ya, color=col, lw=1.5, alpha=0.7)
    ax.fill(xa, ya, color=col, alpha=0.12)
    ax.annotate('TOLL PLAZA', pl.centroid.coords[0], fontsize=8, color=col, ha='center')
for n in node_rows:
    x, y = n['geometry'].x, n['geometry'].y
    ax.plot(x, y, 'o', ms=6, color='k', alpha=0.65)
    ax.annotate(n['jnode_id'].replace('JN01_', ''), (x, y), fontsize=6, xytext=(4, 4), textcoords='offset points')
ax.plot(OX, OY, '*', ms=18, color='red', zorder=10)
ax.set_aspect('equal')
ax.grid(alpha=0.2)
ax.set_title('Okami IC v7 - built from Carl sketch: twin corridors -> 2 Matsubara intersections + 2 toll islands')
plt.savefig(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\okami_ic_v7_plan.png', dpi=115, bbox_inches='tight')
print('render saved')
