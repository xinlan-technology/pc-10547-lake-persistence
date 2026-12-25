"""Checks the main numbers of README.md with short code of its own. It reads only data/ and uses no other script of this package.

Run: python code/check_main_numbers.py > check_output.txt      (less than a minute, needs numpy and pandas)

The random series differ from those of the main scripts. A P value passes if it lies within 0.003 plus a quarter of the reported one, and a result of the
simple simulation of a slowdown if it lies within 0.3 of the reported factor. All other numbers must agree to the last digit shown."""
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
rng = np.random.default_rng(1)
failed = []


def check(text, reported, value, near=None):
    digits = len(str(reported).split(".")[1]) if "." in str(reported) else 0
    good = abs(value - float(reported)) <= (near or 0.5 * 10 ** -digits + 1e-9)
    failed.append(not good)
    print(f"{text:<104}{reported:>9}{value:>11.{digits + (digits > 0)}f}  {'PASS' if good else 'FAIL'}")


def p_check(text, reported, value):
    check("   one-sided P of it" if not text else text, reported, value, 0.003 + float(reported) / 4)


# ---------------------------------------------------------------- tools
def without_line(table):
    """Rows are lakes, columns are years. Removes a straight line from the measured years, then fills the gaps between them."""
    out = []
    for v in table.to_numpy(float):
        t, seen = np.arange(len(v)), np.isfinite(v)
        out.append(np.interp(t, t[seen], v[seen] - np.polyval(np.polyfit(t[seen], v[seen], 1), t[seen])))
    return np.array(out)


def memory(x, last, w=9):
    """Correlation of each year with the next one in the w years that end with column 'last'."""
    v = x[..., last - w + 1:last + 1]
    a, b = v[..., :-1] - v[..., :-1].mean(-1, keepdims=True), v[..., 1:] - v[..., 1:].mean(-1, keepdims=True)
    return (a * b).sum(-1) / np.sqrt((a * a).sum(-1) * (b * b).sum(-1))


def random_phases(x, n):
    """Records with the spectrum of the measured ones, so persistence never changes. All lakes get the same random phases."""
    f = np.fft.rfft((x - x.mean(1, keepdims=True)) / x.std(1, keepdims=True), axis=1)
    turn = np.exp(2j * np.pi * rng.random((n, 1, f.shape[1])))
    turn[..., 0] = 1
    if x.shape[1] % 2 == 0:
        turn[..., -1] = rng.choice([-1, 1], (n, 1))
    return np.fft.irfft(f * turn, x.shape[1], axis=2)


def rise(x, first=1993, last=2020):
    return memory(x, last - first) - memory(x, 2010 - first)


def chance(x, first=1993, last=2020, n=10000):
    return (np.sum([(rise(random_phases(x, 1000), first, last).mean(1) >= rise(x, first, last).mean()).sum() for _ in range(n // 1000)]) + 1) / (n + 1)


print(f"{'':<104}{'reported':>9}{'here':>11}")
# ---------------------------------------------------------------- outflow of the gauged lakes, July to September
station = pd.read_csv(DATA / "hydat_lake_outlets.csv", dtype={"id": str}).set_index("id")
flow = pd.read_csv(DATA / "hydat_lake_outflow_monthly.csv.gz", dtype={"id": str}).set_index(["id", "year", "month"]).flow.unstack()
frozen = station.index[(station.regulated == "no") & (station["cont"] + station.disc > 0.5)]


def summers(first, last):
    d = np.log(flow[[7, 8, 9]].where(flow[[7, 8, 9]] > 0)).dropna().mean(axis=1).unstack().reindex(columns=range(first, last + 1))
    return d[d.index.isin(frozen)]


y = summers(1993, 2020)
y = y[y.notna().sum(axis=1) >= 25]
x = without_line(y)
check("natural lake outlets in permafrost with at least 25 of 28 summers", 14, len(x))
check("mean lag-1 autocorrelation of 2012 to 2020 minus that of 2002 to 2010, 14 lakes", 0.41, rise(x).mean())
p_check("", 0.014, chance(x))
check("lakes that rise", 12, (rise(x) > 0).sum())
check("spread of 2012 to 2020 over spread of 2002 to 2010", 1.52, np.exp(np.log(x[:, 19:].std(1) / x[:, 9:18].std(1)).mean()))
longer = without_line(summers(1993, 2024).reindex(y.index))
check("the same rise until 2016 to 2024", 0.51, rise(longer, last=2024).mean())
p_check("", 0.003, chance(longer, last=2024))

# ---------------------------------------------------------------- does the water above the gauge drain more slowly in winter?
w = pd.concat([flow[12].rename_axis(["id", "winter"]).rename(index=lambda v: v + 1, level=1).rename(0), flow[[1, 2, 3, 4]].rename_axis(["id", "winter"])], axis=1).dropna()
w = np.log(w[(w > 0).all(axis=1)])
fall = (-(w @ np.array([-2, -1, 0, 1, 2])) / 10).unstack().reindex(y.index)                                                    # fall of ln outflow per month, December to April
before, after = fall.reindex(columns=range(2003, 2011)), fall.reindex(columns=range(2013, 2021))
timed = (before.notna().sum(axis=1) >= 5) & (after.notna().sum(axis=1) >= 5) & (before.median(axis=1) > 0.005) & (after.median(axis=1) > 0.005)
check("lakes whose winter fall can be compared", 11, timed.sum())
check("change of their drainage time from 2003 to 2010 to 2013 to 2020, percent", -10, 100 * np.expm1(np.log(before.median(axis=1) / after.median(axis=1))[timed].mean()))
check("rise of the autocorrelation in these lakes", 0.32, rise(x[timed]).mean())
p_check("", "0.050", chance(x[timed]))


def left(*periods):
    """Share of an October anomaly of the flow that is left in March, one slope for all lakes in each period. Lakes count by the spread of their October flows in both periods."""
    top, bottom = np.zeros(2), np.zeros(2)
    for i in y.index[timed]:
        d = pd.concat([flow.loc[i][10].rename(index=lambda v: v + 1), flow.loc[i][3]], axis=1)
        d = [v - v.mean(0) for v in (d.loc[a:b].dropna().to_numpy() for a, b in periods)]
        size = sum(v[:, 0].var() for v in d)
        top, bottom = top + [(v[:, 0] * v[:, 1]).sum() / size for v in d], bottom + [(v[:, 0] ** 2).sum() / size for v in d]
    return top / bottom


share = left((2003, 2010), (2013, 2020))
check("decay time of October anomalies, 2013 to 2020 over 2003 to 2010", 1.49, np.log(share[0]) / np.log(share[1]))

# ---------------------------------------------------------------- how much slower must the recovery be? A simple simulation
drain = fall.reindex(columns=range(1994, 2021)).median(axis=1)
time = (1 / drain.where(drain > 0.005)).pipe(lambda v: v.fillna(v.median())).to_numpy()                                         # months
spread = x[:, 9:18].std(1)


def slower(factor, date, n=1500, start=1933):
    """Linear reservoirs with random monthly input. At 'date' the outlet starts to carry less by 'factor', and the storage fills up. Returns the mean rise of every lake."""
    months = (2021 - start) * 12
    change = round((date - start) * 12)
    storage, out = np.zeros((n, len(time))), np.zeros((n, len(time), months))
    for m in range(months):
        t = time * (factor if m >= change else 1)
        keep, new, now = np.exp(-1 / t), rng.standard_normal((n, len(time))), storage / t
        out[..., m] = new + (now - new) * t * (1 - keep)
        storage = (new + (now - new) * keep) * t
    age = np.maximum(np.arange(months) + 0.5 - change, 0)
    mean = np.where(np.arange(months) >= change, 1 - (1 - 1 / factor) * np.exp(-age / (factor * time[:, None])), 1)              # mean outflow relative to before
    summer = np.array([[12 * (v - start) + k for k in (6, 7, 8)] for v in range(1993, 2021)])
    q = out[..., summer].mean(-1)
    t = np.arange(28) - 13.5
    flat = lambda v: v - v.mean(-1, keepdims=True) - (v @ t)[..., None] / (t @ t) * t
    size = spread / np.sqrt((flat(q)[..., 9:18].var(-1)).mean(0))                                                                 # the measured spread of 2002 to 2010
    q = np.log(mean[:, summer]).mean(-1) + q * size[:, None] / mean[:, summer].mean(-1)
    return rise(flat(q)).mean(0)


factors = [1.5, 2, 2.5, 3, 3.5]
needed14, needed11 = [], []
for date in (2010.5, 2011, 2011.5, 2012, 2012.5):
    r = np.array([slower(f, date) for f in factors])
    needed14.append(np.interp(rise(x).mean(), r.mean(1), factors))
    needed11.append(np.interp(rise(x[timed]).mean(), r[:, timed].mean(1), factors))
for name, v, reported in (("14 lakes", needed14, (2.0, 2.9)), ("11 lakes", needed11, (1.7, 2.5))):
    for end, value, number in zip(("smallest", "largest"), (min(v), max(v)), reported):
        check(f"factor needed for this rise, sudden change between July 2010 and July 2012, {name}, {end}", number, value, 0.3)

# ---------------------------------------------------------------- precipitation over the basins of the 14 lakes, October to September
rain = pd.concat([pd.read_csv(DATA / f, dtype={"id": str}) for f in ("basin_precipitation_monthly.csv.gz", "basin_precipitation_cru.csv.gz")])
rain = rain[rain.id.isin(y.index)]
for source, number, p in (("ERA5", 0.58, 0.001), ("MERRA-2 not corrected", 0.55, 0.004), ("PREC/L", "0.60", 0.051), ("CRU TS 4.10", 0.18, 0.18), ("GPCC V2022", -0.01, 0.53)):
    d = rain[rain.source == source].assign(water=lambda d: d.year + (d.month >= 10))
    z = without_line(d.groupby(["id", "water"]).mm.sum().unstack().reindex(columns=range(1993, 2021)))
    check(f"rise of the autocorrelation of the precipitation, {source}", number, rise(z).mean())
    p_check("", p, chance(z))


def driven(source):
    """The same reservoirs with constant drainage time, driven by precipitation. That of October to April enters in May and June."""
    d = rain[rain.source == source].pivot(index="id", columns=["year", "month"], values="mm").reindex(y.index)
    p = {k: d[k].to_numpy() for k in d.columns}
    first, storage, q = min(k[0] for k in p) + 1, 0, {}
    for v in range(first, 2021):
        snow = sum(p[v - 1, m] for m in (10, 11, 12)) + sum(p[v, m] for m in (1, 2, 3, 4))
        for m in range(1, 13):
            new = p[v, m] * (5 <= m <= 9) + snow * {5: 31 / 61, 6: 30 / 61}.get(m, 0)
            if v == first and m == 1:
                storage = time * sum(p[u, k] for u in range(first, 2021) for k in range(1, 13)) / (12 * (2021 - first))
            keep, now = np.exp(-1 / time), storage / time
            q[v, m] = new + (now - new) * time * (1 - keep)
            storage = (new + (now - new) * keep) * time
    return without_line(pd.DataFrame({v: (q[v, 7] + q[v, 8] + q[v, 9]) / 3 for v in range(1993, 2021)}, index=y.index).where(y.notna()))


for source, number in (("ERA5", 0.54), ("MERRA-2 not corrected", 0.47), ("MERRA-2 corrected", 0.41)):
    check(f"rise of model lakes with a constant drainage time, {source}", number, rise(driven(source)).mean())

# ---------------------------------------------------------------- the satellite database
lake = pd.read_csv(DATA / "glws_natural_lakes.csv").set_index("id")
level = pd.read_csv(DATA / "glws_natural_lakes_monthly.csv.gz").dropna(subset=["level"])
level = level[level.year.between(1993, 2020) & level.id.isin(lake.index[(lake.lat > 50) & (lake["cont"] + lake.disc > 0.5)])]
yearly = {}
for i, g in level.groupby("id"):
    if len(g) >= 20:
        both = np.column_stack([g.month.to_numpy()[:, None] == np.arange(1, 13), g.year + g.month / 12 - 2006]).astype(float)
        yearly[i] = pd.Series(g.level - both @ np.linalg.lstsq(both, g.level, rcond=None)[0]).groupby(g.year).mean()
s = pd.DataFrame(yearly).T.reindex(columns=range(1993, 2021))
s = s[s.notna().sum(axis=1) >= 27].interpolate(axis=1, limit_direction="both").to_numpy(float)
check("satellite lakes in permafrost with levels in at least 27 of 28 years", 144, len(s))
check("rise of their autocorrelation", 0.17, rise(s).mean())
p_check("", 0.006, chance(s, n=4000))

print("\nAllowed differences: P values 0.003 plus a quarter of the value, factors of the simple simulation 0.3. All other numbers must agree to the last digit shown.")
print(f"{sum(failed)} of {len(failed)} checks failed")
