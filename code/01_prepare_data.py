"""Turn the raw public files into the small tables used by the analysis.

Usage: python 01_prepare_data.py --glws DIR --zones DIR --hydat FILE.sqlite3 --hydrolakes FILE.zip --coast DIR --out ../data
DIR of --glws is the unpacked GLWS v1.1 archive, DIR of --zones the unpacked PANGAEA 888600 PERZONES archive, DIR of --coast the unpacked
Natural Earth archive ne_50m_coastline.zip (only for the map). FILE.zip is HydroLAKES_points_v10_shp.zip (only for the rivers).
"""
import argparse, glob, os, re, sqlite3, unicodedata, warnings, zipfile
import numpy as np, pandas as pd, shapefile, shapely
from pyproj import Transformer
from shapely.geometry import Point, shape
warnings.filterwarnings("ignore")
ap = argparse.ArgumentParser()
for a in ("--glws", "--zones", "--hydat", "--hydrolakes", "--coast", "--out"):
    ap.add_argument(a, required=True)
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
to_polar = Transformer.from_crs(4326, 3995, always_xy=True).transform

# permafrost zones. GRIDCODE 4 continuous, 3 discontinuous, 2 sporadic, 1 isolated
z = shapefile.Reader(glob.glob(a.zones + "/*PERZONES_5*.shp")[0], encoding="latin1")
geo = [shape(s.__geo_interface__) for s in z.iterShapes()]
geo = np.array([g if g.is_valid else shapely.make_valid(g) for g in geo], dtype=object)
code = np.array([r["GRIDCODE"] for r in z.iterRecords()])
tree = shapely.STRtree(geo)

def fractions(lon, lat, lake_km2=0.0):
    """Share of the land around a lake that lies in each zone. The GLWS shapefile holds only a small circle at the lake
    centre, so the surroundings are a disc of 1.5 times the equivalent lake radius plus 5 km. The lake itself is taken off
    the area of the disc, except where the zone map covers the lake as well."""
    r = 1500 * np.sqrt(lake_km2 / np.pi) + 5000 if lake_km2 else 20000
    d = Point(*to_polar(lon, lat)).buffer(r)
    k = tree.query(d, predicate="intersects")
    part = [sum(geo[j].intersection(d).area for j in k if code[j] == c) for c in (4, 3, 2, 1)]
    return [v / max(sum(part), d.area - lake_km2 * 1e6) for v in part]

def at_point(lon, lat):
    k = tree.query(Point(*to_polar(lon, lat)), predicate="within")
    return int(code[k[0]]) if len(k) else 0

# GLWS natural lakes
ts = glob.glob(a.glws + "/*time series*/Natural lakes")[0]
xy = pd.read_csv(glob.glob(a.glws + "/*coordinates*.csv")[0], encoding="latin1").set_index("LakeID")
sh = shapefile.Reader(glob.glob(a.glws + "/*shapefile*/*.shp")[0], encoding="latin1")
size = {r["LakeID"]: float(r["LakeArea"]) for r in sh.iterRecords()}
rows, meta = [], []
for f in sorted(glob.glob(ts + "/*/*.csv")):
    i = int(re.match(r"ID(\d+)", os.path.basename(f))[1])
    q = pd.read_csv(f, encoding="latin1")
    t = pd.to_datetime(q.Time.astype(int).astype(str), format="%Y%j")
    d = pd.DataFrame(dict(id=i, year=t.dt.year, month=t.dt.month, level=pd.to_numeric(q.Mean_Levels, errors="coerce"),
                          area=pd.to_numeric(q.Cleaned_Area, errors="coerce"))).dropna(subset=["level", "area"], how="all")
    la, lo = float(xy.latitude[i]), float(xy.longitude[i])
    fr, pt = [0, 0, 0, 0], 0
    if la >= 25 and i in size:
        fr, pt = fractions(lo, la, size[i]), at_point(lo, la)
    rows.append(d)
    meta.append([i, xy.LakeName[i], la, lo, size.get(i, np.nan), os.path.basename(os.path.dirname(f)), pt] + [round(v, 3) for v in fr])
g = pd.concat(rows)
g.round(4).to_csv(a.out + "/glws_natural_lakes_monthly.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
m = pd.DataFrame(meta, columns="id name lat lon area_km2 glws_type zone_point cont disc spor isol".split())
m.to_csv(a.out + "/glws_natural_lakes.csv", index=False)
print("GLWS lakes", len(m), "monthly rows", len(g))

# HYDAT lake gauges
db = sqlite3.connect(f"file:{a.hydat}?mode=ro", uri=True)
s = pd.read_sql("select STATION_NUMBER id, STATION_NAME name, PROV_TERR_STATE_LOC prov, HYD_STATUS status, LATITUDE lat, LONGITUDE lon from STATIONS", db)
s = s[s.lat >= 45]
lake = s.name.str.contains(r"\bLAKE\b|\bLAC\b|\(LAC", regex=True) & ~s.name.str.contains(r"\bRIVER\b|\bCREEK\b|\bRIVIERE\b|LAKE CHANNEL|CANAL|BROOK|STREAM|INFLOW", regex=True)
s = s[lake]
lv = pd.read_sql("select * from DLY_LEVELS where STATION_NUMBER in (%s)" % ",".join("'%s'" % i for i in s.id), db)
day = [c for c in lv.columns if re.fullmatch(r"LEVEL\d+", c)]
v = lv[day].apply(pd.to_numeric, errors="coerce")
h = pd.DataFrame(dict(id=lv.STATION_NUMBER, year=lv.YEAR.astype(int), month=lv.MONTH.astype(int), level=v.mean(axis=1), days=v.notna().sum(axis=1)))
h = h[h.days >= 10].sort_values(["id", "year", "month"])
reg = pd.read_sql("select STATION_NUMBER id, YEAR_FROM y0, YEAR_TO y1, REGULATED reg from STN_REGULATION", db)
s = s[s.id.isin(h.id)].copy()
s["regulated"] = s.id.map(lambda i: "/".join(sorted({"yes" if r else "no" for r in reg[reg.id == i].reg})) or "unknown")
fr = [fractions(lo, la) for la, lo in zip(s.lat, s.lon)]
for k, c in enumerate(("cont", "disc", "spor", "isol")):
    s[c] = [round(f[k], 3) for f in fr]
# a gauge belongs to a GLWS lake if the lake name is part of the station name and the gauge is close enough for the lake size
def words(t):
    t = unicodedata.normalize("NFKD", str(t)).encode("ascii", "ignore").decode().upper()
    return re.sub(r"[^A-Z ]", " ", t).split()
def glws_lake(name, lon, lat):
    w, best = words(re.split(r"\b(?:AT|NEAR|BELOW|ABOVE|BY)\b", name.upper())[0]), (0, 1e9)
    for r in m[(m.lat - lat).abs() < 4].itertuples():
        n = [x for x in words(r.name) if x not in ("LAKE", "LAC", "RESERVOIR")]
        if not n or r.name != r.name or not all(x in w for x in n):
            continue
        d = np.hypot((r.lat - lat) * 111.2, (r.lon - lon) * 111.2 * np.cos(np.radians(lat)))
        if d < 3 * np.sqrt(r.area_km2 / np.pi) + 15 and d < best[1]:
            best = (r.id, d)
    return best[0]
s["glws_id"] = [glws_lake(n, lo, la) for n, la, lo in zip(s.name, s.lat, s.lon)]
# gauges on the same lake: same drainage area, same lake name, chained by distances below 250 km
stem = [re.split(r"\s+(?:AT|NEAR|BELOW|ABOVE|A|AU|EASTERN|WESTERN|NORTHERN|SOUTHERN)\s", n)[0].strip() for n in s.name]
s["lake_key"] = [i[:2] + " " + n for i, n in zip(s.id, stem)]
for k, q in s.groupby("lake_key"):
    todo, part = list(q.index), 0
    while todo:
        grp, todo = [todo[0]], todo[1:]
        for j in grp:
            near = [t for t in todo if np.hypot((s.lat[t] - s.lat[j]) * 111.2, (s.lon[t] - s.lon[j]) * 111.2 * np.cos(np.radians(s.lat[j]))) < 250]
            grp += near
            todo = [t for t in todo if t not in near]
        if part:
            s.loc[grp, "lake_key"] = k + " %d" % (part + 1)
        part += 1
s.to_csv(a.out + "/hydat_lake_stations.csv", index=False)
h.round(4).to_csv(a.out + "/hydat_lake_levels_monthly.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
print("HYDAT lake stations", len(s), "monthly rows", len(h), "stations on GLWS lakes", (s.glws_id > 0).sum())

# HYDAT outflow: stations whose name says that they lie at the outlet of a lake or below a lake
o = pd.read_sql("select STATION_NUMBER id, STATION_NAME name, LATITUDE lat, LONGITUDE lon, DRAINAGE_AREA_GROSS basin_km2 from STATIONS where LATITUDE >= 50", db)
o = o[o.name.str.contains(r"\b(?:LAKES?|LAC)\b", regex=True) & o.name.str.contains(r"OUTLET|BELOW|DOWNSTREAM|EXIT|SORTIE|AVAL", regex=True)].copy()
o["regulated"] = o.id.map(lambda i: "/".join(sorted({"yes" if r else "no" for r in reg[reg.id == i].reg})) or "unknown")
fl = pd.read_sql("select * from DLY_FLOWS where STATION_NUMBER in (%s)" % ",".join("'%s'" % i for i in o.id), db)
v = fl[[c for c in fl.columns if re.fullmatch(r"FLOW\d+", c)]].apply(pd.to_numeric, errors="coerce")
flag = fl[[c for c in fl.columns if re.fullmatch(r"FLOW_SYMBOL\d+", c)]]
q = pd.DataFrame(dict(id=fl.STATION_NUMBER, year=fl.YEAR.astype(int), month=fl.MONTH.astype(int), flow=v.mean(axis=1), days=v.notna().sum(axis=1), ice_days=(flag == "B").sum(axis=1)))
q = q[q.days >= 20].sort_values(["id", "year", "month"])
o = o[o.id.isin(q.id)]
fr = [fractions(lo, la) for la, lo in zip(o.lat, o.lon)]
for k, c in enumerate(("cont", "disc", "spor", "isol")):
    o[c] = [round(f[k], 3) for f in fr]
o.to_csv(a.out + "/hydat_lake_outlets.csv", index=False)
q.round(4).to_csv(a.out + "/hydat_lake_outflow_monthly.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
print("HYDAT lake outlets", len(o), "monthly rows", len(q))

# daily level and flow at the natural outlets in permafrost, July to September since 2002 (first year with daily levels), days without ice flag.
# Three outlets have no level gauge. HYDAT states that their flow is computed from the level at another station on the same lake.
SAME_LAKE = {"06LA001": "06LA003", "08AA008": "08AA007", "10PB001": "10PB003"}


def daily(table, name, i):
    d = pd.read_sql("select * from %s where STATION_NUMBER = '%s' and YEAR >= 2002 and MONTH in (7, 8, 9)" % (table, i), db)
    n = np.arange(1, 32)
    t = pd.DataFrame(dict(year=np.repeat(d.YEAR.astype(int), 31), month=np.repeat(d.MONTH.astype(int), 31), day=np.tile(n, len(d))))
    t[name] = d[["%s%d" % (name.upper(), k) for k in n]].apply(pd.to_numeric, errors="coerce").to_numpy().ravel()
    ice = d[["%s_SYMBOL%d" % (name.upper(), k) for k in n]].to_numpy().ravel() == "B"
    return t[t[name].notna() & ~ice]


use = o[(o.regulated == "no") & (o.cont + o.disc > 0.5)].id
z = pd.concat([daily("DLY_FLOWS", "flow", i).merge(daily("DLY_LEVELS", "level", SAME_LAKE.get(i, i)), on=["year", "month", "day"]).assign(id=i) for i in use])
z = z[["id", "year", "month", "day", "level", "flow"]]
z.to_csv(a.out + "/hydat_lake_outlet_days.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
print("days with level and flow", len(z), "stations", z.id.nunique())

# HYDAT rivers: natural stations that are not lake outlets, as a measured water input for the lakes. Stations with complete summers
# (July to September) in at least 25 of the 28 years 1993 to 2020. Only these three months are kept for stations with little or no permafrost.
r = pd.read_sql("select STATION_NUMBER id, STATION_NAME name, LATITUDE lat, LONGITUDE lon, DRAINAGE_AREA_GROSS basin_km2 from STATIONS where LATITUDE >= 50", db)
r = r[r.id.isin(reg[reg.reg == 0].id) & ~r.id.isin(reg[reg.reg == 1].id) & ~r.id.isin(o.id)]
part = []
for k in range(0, len(r), 500):
    d = pd.read_sql("select * from DLY_FLOWS where YEAR between 1993 and 2020 and STATION_NUMBER in (%s)" % ",".join("'%s'" % i for i in r.id[k:k + 500]), db)
    v = d[[c for c in d.columns if re.fullmatch(r"FLOW\d+", c)]].apply(pd.to_numeric, errors="coerce")
    part.append(pd.DataFrame(dict(id=d.STATION_NUMBER, year=d.YEAR.astype(int), month=d.MONTH.astype(int), flow=v.mean(axis=1), days=v.notna().sum(axis=1))))
q = pd.concat(part)
q = q[q.days >= 20].sort_values(["id", "year", "month"]).drop(columns="days").round(4)
summer = q[q.month.isin((7, 8, 9)) & (q.flow > 0)].groupby(["id", "year"]).size()
full = (summer == 3).groupby("id").sum()
r = r[r.id.isin(full[full >= 25].index)].copy()
fr = [fractions(lo, la) for la, lo in zip(r.lat, r.lon)]
r["cont"], r["disc"] = [round(f[0], 3) for f in fr], [round(f[1], 3) for f in fr]


def lake_outlets(path):
    """Outlets (pour points) of all lakes of HydroLAKES north of 49.5 degrees in the Americas, with lake area and basin area in km2, straight from the dBase file."""
    want, part = ("Pour_lat", "Pour_long", "Lake_area", "Wshd_area"), []
    with zipfile.ZipFile(path) as pack, pack.open(next(n for n in pack.namelist() if n.endswith(".dbf"))) as f:
        head = f.read(32)
        left, start, size = (int.from_bytes(head[i:j], "little") for i, j in ((4, 8), (8, 10), (10, 12)))
        text, place, at = f.read(start - 32), {}, 1
        for k in range(0, len(text) - 1, 32):
            if text[k] == 13:
                break
            place[text[k:k + 11].split(b"\0")[0].decode()] = at, text[k + 16]
            at += text[k + 16]
        while left:
            n = min(left, 100000)
            row, left = np.frombuffer(f.read(size * n), "S1").reshape(n, size), left - n
            t = pd.DataFrame({c: row[:, place[c][0]:sum(place[c])].copy().view("S%d" % place[c][1]).ravel().astype(float) for c in want})
            part.append(t[(t.Pour_lat > 49.5) & (t.Pour_long < -50)])
    return pd.concat(part)


# Some of these stations lie at the outlet of a lake although their name does not say so: the outlet of a lake of at least 5 km2 is within 25 km, and its
# basin has 85 to 110 percent of the area of the basin of the station. The nearest such outlet is listed.
w, near = lake_outlets(a.hydrolakes), []
w = w[w.Lake_area >= 5].reset_index(drop=True)
for la, lo, km2 in zip(r.lat, r.lon, r.basin_km2):
    d = np.hypot((w.Pour_lat - la) * 111.2, (w.Pour_long - lo) * 111.2 * np.cos(np.radians(la)))
    k = d[(d < 25) & (w.Wshd_area / km2).between(0.85, 1.1)]
    near.append((round(k.min(), 1), round(w.Lake_area.iloc[d.index.get_loc(k.idxmin())], 1)) if len(k) else (np.nan, np.nan))
r["km_to_lake_outlet"], r["lake_km2"] = zip(*near)
print("rivers with a lake outlet within 5, 10 and 25 km", [(r.km_to_lake_outlet < v).sum() for v in (5, 10, 25)])
r.to_csv(a.out + "/hydat_rivers.csv", index=False)
q = q[q.id.isin(r.id) & (q.month.isin((7, 8, 9)) | q.id.isin(r.id[r.cont + r.disc > 0.5]))]
q.to_csv(a.out + "/hydat_rivers_monthly.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
print("HYDAT rivers", len(r), "in permafrost", (r.cont + r.disc > 0.5).sum(), "monthly rows", len(q))

# coastline of the map, Natural Earth 1:50 million, public domain
box = shapely.box(-145, 48, -55, 76)
cut = [shape(s.__geo_interface__).intersection(box) for s in shapefile.Reader(glob.glob(a.coast + "/*coastline.shp")[0]).iterShapes()]
line = [g.simplify(0.04) for c in cut for g in getattr(c, "geoms", [c]) if g.length > 0.6]
c = pd.concat([pd.DataFrame(np.round(np.array(g.coords), 2), columns=["lon", "lat"]).assign(line=k) for k, g in enumerate(line)])
c[["line", "lon", "lat"]].to_csv(a.out + "/coastline.csv", index=False)
print("coastline points", len(c))
