"""PC-10547. Monthly precipitation of every data set as a mean over the basin of each of the 14 lakes (test O7).

Run: python 01c_basin_precipitation.py RAW_DIR OUT_DIR      (about 15 seconds)

RAW_DIR holds the files fetched by 01b_download_precipitation.sh. Writes to OUT_DIR
  basin_precipitation_monthly.csv.gz   all data sets that we pass on, except CRU TS
  basin_precipitation_cru.csv.gz       CRU TS, in its own file because of its licence (ODbL, share alike)
  basin_precipitation_gauges.csv       number of rain gauges in and next to every basin
and to RAW_DIR basin_precipitation_jra.csv.gz, if JRA-3Q was fetched (input of 04_precipitation.py, not passed on), and basin_polygons_check.csv.

Basins: National Hydrometric Network Basin Polygons of the Water Survey of Canada, border points closer than 100 m to the line left out, Canada Albers map.
A grid cell is a box around its grid point. Its limits lie half way to the next point. The weight of a cell is the area of the part inside the basin.
Cells without data are left out.
"""
import gzip
import io
import json
import re
import sys
from calendar import monthrange
from datetime import datetime, timedelta
from pathlib import Path

import h5py
import numpy as np
import pandas as pd
import shapefile
import shapely
from pyproj import CRS, Transformer
from scipy.io import netcdf_file
from shapely.geometry import shape

STATIONS = ("06HB002", "06KC003", "06LA001", "06MA006", "07LE002", "07RD001", "07SB010", "07TA001", "08AA008", "10JA002", "10JC003", "10PB001", "10PC005", "10RA001")   # the lakes of the main test
FIRST, LAST = 1979, 2020
WEST, EAST, SOUTH, NORTH = -143.0, -92.0, 54.0, 71.5
PERIODS = {"2002_2010": (2002, 2010), "2012_2020": (2012, 2020)}


def dods(path):
    """Arrays of a binary OPeNDAP answer. The text part lists types and sizes, then each array follows with its length twice and big-endian numbers."""
    raw = Path(path).read_bytes()
    head, body = raw.split(b"\nData:\n", 1)
    out, at = {}, 0
    for kind, name, size in re.findall(r"(Float32|Float64|Int32)\s+(\S+?)((?:\[[^\]]*\])+);", head.decode()):
        shape_ = [int(s) for s in re.findall(r"=\s*(\d+)\]", size)]
        n = int(np.prod(shape_))
        assert int.from_bytes(body[at:at + 4], "big") == n == int.from_bytes(body[at + 4:at + 8], "big")
        t = np.dtype({"Float32": ">f4", "Float64": ">f8", "Int32": ">i4"}[kind])
        out.setdefault(name, np.frombuffer(body, t, n, at + 8).reshape(shape_).astype(t.newbyteorder("=")))
        at += 8 + n * t.itemsize
    assert at == len(body), path
    return out


def days(ym):
    return np.array([monthrange(*k)[1] for k in ym], float)[:, None, None]


def east_west(lon):
    return (np.asarray(lon, float) + 180) % 360 - 180


def cut(lat, lon, values, ym):
    """Region and years of this study, longitudes from -180 to 180 and rising."""
    lon, ym = east_west(lon), np.asarray(ym)
    j = np.flatnonzero((lon > WEST) & (lon < EAST))
    j = j[np.argsort(lon[j])]
    i, t = np.flatnonzero((lat > SOUTH) & (lat < NORTH)), np.flatnonzero((ym[:, 0] >= FIRST) & (ym[:, 0] <= LAST))
    v = np.asarray(values[t.min():t.max() + 1], float)[t - t.min()][:, i][:, :, j]
    return np.asarray(lat, float)[i], lon[j], np.where(np.abs(v) > 1e15, np.nan, v), [tuple(int(a) for a in k) for k in ym[t]]


# ---------------------------------------------------------------- readers, each returns lat, lon, mm per month, list of (year, month)
def era5(raw):
    parts, ym = [], []
    for y in range(FIRST, LAST + 1):
        d = dods(raw / "era5" / ("era5_tp_%d.dods" % y))
        ym += [(int(u) // 1000000, int(u) // 10000 % 100) for u in d["utc_date"]]
        parts.append(d["TP"])
    lat, lon, v, ym = cut(d["latitude"], d["longitude"], np.concatenate(parts), ym)
    return lat, lon, 1000 * v * days(ym), ym                                                          # metres per day


def merra2(raw):
    parts, time = [], []
    for f in sorted((raw / "merra2_region").glob("merra2_pr_*.dods"), key=lambda f: int(f.stem.split("_")[2])):
        if int(f.stem.split("_")[2]) >= 480:
            d = dods(f)
            parts.append(d["pr"])
            time += list(d["time"])
    ym = [(t.year, t.month) for t in (datetime(1900, 1, 1) + timedelta(days=float(x)) for x in time)]
    lat, lon, v, ym = cut(d["lat"], d["lon"], np.concatenate(parts), ym)
    return lat, lon, 86400 * v * days(ym), ym                                                         # kg per m2 and second


def power(raw):
    cell = {}
    for f in sorted((raw / "power").glob("power_PRECTOTCORR_*.json")):
        d = json.loads(f.read_text())
        assert d["parameters"]["PRECTOTCORR"]["units"] == "mm/day"
        for g in d["features"]:
            cell[tuple(g["geometry"]["coordinates"][:2])] = g["properties"]["parameter"]["PRECTOTCORR"]
    lon, lat = (np.array(sorted({k[i] for k in cell})) for i in (0, 1))
    keys = sorted(k for k in next(iter(cell.values())) if k[4:] != "13")
    v = np.array([[[cell[(x, y)][k] for x in lon] for y in lat] for k in keys])
    ym = [(int(k[:4]), int(k[4:])) for k in keys]
    lat, lon, v, ym = cut(lat, lon, np.where(v < 0, np.nan, v), ym)
    return lat, lon, v * days(ym), ym


def jra3q(raw):
    parts, ym = [], []
    for y in range(FIRST, LAST + 1):
        for m in range(1, 13):
            d = dods(raw / "jra3q" / ("jra3q_tprate_%d%02d.dods" % (y, m)))
            assert int(d["utc_date_int"][0]) // 10000 == 100 * y + m
            parts.append(d["tprate1have-sfc-fc-gauss-mn"])
            ym.append((y, m))
    lat, lon, v, ym = cut(d["lat"], d["lon"], np.concatenate(parts), ym)
    return lat, lon, 86400 * v * days(ym), ym


def psl(name, variable, unit, seconds):
    """NOAA PSL files. unit: factor from the file to mm per day."""
    def read(raw):
        with h5py.File(raw / "psl" / name) as d:
            start = datetime(1800, 1, 1)
            ym = [(t.year, t.month) for t in (start + timedelta(seconds=float(x) * seconds) for x in d["time"][:])]
            lat, lon, v, ym = cut(d["lat"][:], d["lon"][:], d[variable], ym)
        return lat, lon, (unit * days(ym) if unit else 1.0) * v, ym
    return read


def gpcc(folder, variable):
    def read(raw):
        parts, ym = [], []
        for f in sorted((raw / folder).glob("*.nc.gz")):
            data = gzip.open(f).read()
            if data[:3] == b"CDF":
                d = netcdf_file(io.BytesIO(data), mmap=False)
                get, unit = (lambda k: d.variables[k][:]), d.variables["time"].units.decode()
            else:
                d = h5py.File(io.BytesIO(data))
                get, unit = (lambda k: d[k][:]), d["time"].attrs["units"].decode()
            scale, start = re.match(r"(\w+) since (\d+-\d+-\d+)", unit).groups()
            start = datetime(*map(int, start.split("-")))
            here = [start + timedelta(**{scale: float(x)}) for x in get("time")]
            v = np.asarray(get(variable), float)
            lat, lon, v, k = cut(get("lat"), get("lon"), np.where(v < -999, np.nan, v), [(t.year, t.month) for t in here]) if any(t.year >= FIRST for t in here) else (None,) * 4
            if k:
                parts.append(v)
                ym += k
        return lat, lon, np.concatenate(parts), ym
    return read


def cru(kind):
    """Text grids, 360 rows from south to north and 720 columns of 8 characters, tenths of mm. kind stn: number of stations used for the cell."""
    def read(raw):
        lat, lon = np.arange(-89.75, 90, 0.5), np.arange(-179.75, 180, 0.5)
        i, j = np.flatnonzero((lat > SOUTH) & (lat < NORTH)), np.flatnonzero((lon > WEST) & (lon < EAST))
        parts, ym = [], []
        for f in sorted((raw / "cru").glob("cru_ts4.10.*.pre.%s.gz" % kind)):
            a = np.frombuffer(gzip.open(f).read(), np.uint8).reshape(-1, 360, 5761)[:, i][:, :, :5760].reshape(-1, len(i), 720, 8)[:, :, j]
            parts.append(np.ascontiguousarray(a).view("S8")[..., 0].astype(int))
            first = int(f.name.split(".")[2])
            ym += [(first + k // 12, k % 12 + 1) for k in range(len(a))]
        v, keep = np.concatenate(parts).astype(float), np.array([y >= FIRST for y, _ in ym])
        v = np.where(v == -999, np.nan, v * (0.1 if kind == "dat" else 1))[keep]
        return lat[i], lon[j], v, [k for k, u in zip(ym, keep) if u]
    return read


SOURCES = {"GPCC V2022": gpcc("gpcc10", "precip"), "CRU TS 4.10": cru("dat"), "PREC/L": psl("precl.precip.mon.mean.0.5x0.5.nc", "precip", 1.0, 3600),
           "GPCP v2.3": psl("gpcp.precip.mon.mean.nc", "precip", 1.0, 86400), "ERA5": era5, "MERRA-2 not corrected": merra2, "MERRA-2 corrected": power,
           "JRA-3Q": jra3q, "NCEP/DOE": psl("ncep2.prate.sfc.mon.mean.nc", "prate", 86400.0, 3600), "GPCC V2025": gpcc("gpcc2025", "precip")}
GAUGES = {"GPCC V2022": gpcc("gpcc10", "numgauge"), "GPCC V2025": gpcc("gpcc2025", "gauge"), "PREC/L": psl("precl.number_gauges.0.5x0.5.nc", "precip", None, 3600)}


# ---------------------------------------------------------------- overlap of cells and basins
class Basins:
    def __init__(self, raw):
        self.shape, rows = {}, []
        for f in sorted((raw / "wsc" / "shp").glob("*_DrainageBasin_*.shp")):
            r = shapefile.Reader(str(f), encoding="utf-8")
            crs = CRS.from_wkt(f.with_suffix(".prj").read_text())
            for k, rec in enumerate(r.iterRecords()):
                if rec["StationNum"] in STATIONS:
                    g = shape(r.shape(k).__geo_interface__)
                    g = g if g.is_valid else shapely.make_valid(g)
                    s = g.simplify(100)
                    self.shape[rec["StationNum"]] = s = s if s.is_valid else s.buffer(0)
                    rows.append(dict(id=rec["StationNum"], file=f.stem, version=str(rec["Version"]).split(" / ")[0], polygon_km2=g.area / 1e6, used_km2=s.area / 1e6))
        assert sorted(self.shape) == sorted(STATIONS)
        self.shape, self.check = {i: self.shape[i] for i in STATIONS}, pd.DataFrame(rows).sort_values("id")
        self.map = Transformer.from_crs("EPSG:4326", crs, always_xy=True)

    @staticmethod
    def limits(c):
        m = (c[1:] + c[:-1]) / 2
        return np.concatenate([[1.5 * c[0] - 0.5 * c[1]], m, [1.5 * c[-1] - 0.5 * c[-2]]])

    def weights(self, lat, lon):
        """km2 of every cell inside every basin: dictionary id -> array lat x lon. The upper and lower side of a cell is a curve on the map, so it gets 21 points."""
        a, b = self.limits(lat), self.limits(lon)
        i, j = np.meshgrid(np.arange(len(lat)), np.arange(len(lon)), indexing="ij")
        i, j, s = i.ravel(), j.ravel(), np.linspace(0, 1, 21)
        x = b[j][:, None] + (b[j + 1] - b[j])[:, None] * s
        px = np.concatenate([x, x[:, ::-1], x[:, :1]], 1)
        py = np.concatenate([np.repeat(a[i][:, None], 21, 1), np.repeat(a[i + 1][:, None], 21, 1), a[i][:, None]], 1)
        cell = shapely.polygons(np.stack(self.map.transform(px, py), -1))
        out = {}
        for k, g in self.shape.items():
            shapely.prepare(g)
            hit = np.flatnonzero(shapely.intersects(g, cell))
            w = np.zeros(len(cell))
            w[hit] = shapely.area(shapely.intersection(g, cell[hit])) / 1e6
            out[k] = w.reshape(len(lat), len(lon))
        return out


def basin_means(v, w):
    """Mean of v (time x lat x lon) with weights w, and the share of the basin that has data."""
    i, j = np.nonzero(w)
    u, k = v[:, i, j], w[i, j]
    ok = np.isfinite(u)
    return np.where(ok, u, 0) @ k / (ok @ k), ok @ k / k.sum()


def ring(m):
    """Cells of a mask and their eight neighbours."""
    p = np.pad(m, 1)
    return np.any([np.roll(p, (a, b), (0, 1)) for a in (-1, 0, 1) for b in (-1, 0, 1)], axis=0)[1:-1, 1:-1]


def main(raw, out):
    basins, tables, cover = Basins(raw), [], []
    basins.check.to_csv(raw / "basin_polygons_check.csv", index=False, float_format="%.4f")
    for source, read in SOURCES.items():
        if source.startswith("JRA") and not (raw / source.replace("-", "").lower()).exists():
            continue
        lat, lon, v, ym = read(raw)
        n = len(ym)
        assert ym == [(ym[0][0] + k // 12, k % 12 + 1) for k in range(n)] and ym[-1] == (LAST, 12), (source, ym[0], ym[-1], n)
        year, month = np.array(ym).T
        for i, w in basins.weights(lat, lon).items():
            m, share = basin_means(v, w)
            tables.append(pd.DataFrame(dict(id=i, source=source, year=year, month=month, mm=m)))
            cover.append(dict(source=source, id=i, first_year=ym[0][0], cells=int((w > 0).sum()), step_lat=abs(np.diff(lat)).mean(), step_lon=np.diff(lon).mean(),
                              cells_cover_the_basin=w.sum() * 1e6 / basins.shape[i].area, lowest_share_of_the_basin_with_data=share.min(), mm_per_year_1993_2020=m[year >= 1993].sum() / 28))
        print(source, ym[0], ym[-1], v.shape, "mm per year", [round(c["mm_per_year_1993_2020"]) for c in cover[-14:]], flush=True)
    t = pd.concat(tables)
    assert t.mm.notna().all() and (t.mm >= 0).all()
    cru_, jra = t.source.str.startswith("CRU"), t.source.str.startswith("JRA")
    for path, part in ((out / "basin_precipitation_monthly.csv.gz", t[~cru_ & ~jra]), (out / "basin_precipitation_cru.csv.gz", t[cru_]), (raw / "basin_precipitation_jra.csv.gz", t[jra])):
        if len(part):
            part.to_csv(path, index=False, float_format="%.2f", compression=dict(method="gzip", compresslevel=9, mtime=0))
    pd.DataFrame(cover).to_csv(raw / "basin_precipitation_coverage.csv", index=False, float_format="%.4f")
    # number of gauges, all on the same 1 degree cells
    rows = []
    for source, read in GAUGES.items():
        lat, lon, v, ym = read(raw)
        v, year = np.nan_to_num(v), np.array(ym)[:, 0]
        if abs(np.diff(lat)).mean() < 0.75:
            assert abs(max(lat) % 1 - 0.75) < 0.01 or abs(max(lat) % 1 - 0.25) < 0.01
            la, lo = np.floor(lat), np.floor(lon)
            ula, ulo = np.unique(la)[::-1], np.unique(lo)
            v = np.stack([np.stack([v[:, la == a][:, :, lo == b].sum((1, 2)) for b in ulo], -1) for a in ula], 1)
            lat, lon = ula + 0.5, ulo + 0.5
        for i, w in basins.weights(lat, lon).items():
            row = dict(source=source, id=i, cells_in=int((w > 0).sum()))
            for name, m in (("in", w > 0), ("in_or_next", ring(w > 0))):
                c = v[:, m].sum(1)
                for p, (a, b) in PERIODS.items():
                    u = (year >= a) & (year <= b)
                    row["gauges_%s_%s" % (name, p)], row["share_of_months_with_a_gauge_%s_%s" % (name, p)] = c[u].mean(), (c[u] > 0).mean()
                    if name == "in":
                        # share of the basin that lies in cells with a gauge in at least one month
                        row["share_of_area_in_cells_with_a_gauge_" + p] = w[(v[u] > 0).any(0)].sum() / w.sum()
                if name == "in":
                    row["months_with_a_gauge_in_1993_to_2020"] = int((c[(year >= 1993) & (year <= 2020)] > 0).sum())
            rows.append(row)
    # CRU TS gives the number of stations within reach of a cell. Cells without any station hold the long-term mean
    lat, lon, v, ym = cru("stn")(raw)
    year = np.array(ym)[:, 0]
    for i, w in basins.weights(lat, lon).items():
        rows.append(dict(source="CRU TS 4.10", id=i, cells_in=int((w > 0).sum()), **{"share_of_area_and_months_without_a_station_in_reach_" + p: basin_means((v[(year >= a) & (year <= b)] == 0).astype(float), w)[0].mean() for p, (a, b) in PERIODS.items()}))
    pd.DataFrame(rows).to_csv(out / "basin_precipitation_gauges.csv", index=False, float_format="%.3f")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
