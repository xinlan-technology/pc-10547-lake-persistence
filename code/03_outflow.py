"""PC-10547. Outflow of gauged lakes: is the rise real, and do the lakes recover more slowly?

Run: python 03_outflow.py      (reads ../data, writes ../results, about 80 seconds on 6 cores, fixed seeds)

Water balance of a lake with area A, level h, outflow Q(h) and inflow I:   A dh/dt = I - Q.
A small anomaly of the level or of the outflow decays with the recovery time A / (dQ/dh). Two times are measured.
  own recovery time   A / (dQ/dh) of the gauged lake, from level and flow at its outlet. A drops out of the change between two periods.
  release time        of all water stored above the gauge: the lake, lakes upstream, wetlands and groundwater. In winter no rain or melt water
                      enters, so the outflow falls as this storage empties, and the release time is 1 / (-d ln Q / dt). For most of these lakes
                      it is much longer than the own recovery time. It sets the memory from one year to the next.

O1  rise of the autocorrelation of summer outflow, and the satellite lakes near the gauges
O2  own recovery time and release time, before and after 2010
O3  what slower recovery would do to the autocorrelation and to the year-to-year spread, for a change in one step and over 3, 5 or 10 years
O4  yearly water input, if the release time stayed the same
O5  the long record
O6  rivers without a lake outlet in their name as a measured water input
O8  the main test and the tests of the recovery with the years up to 2024
O9  comparison between lakes: release time and yearly autocorrelation, and the same lakes in the satellite database
"""
import importlib.util
import json
import os
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from itertools import permutations
from pathlib import Path

import numpy as np
import pandas as pd

sys.dont_write_bytecode = True
warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lakemem as L

DATA, RESULTS = HERE.parent / "data", HERE.parent / "results"
RESULTS.mkdir(exist_ok=True)
SEED, N_SIM, WINDOWS, W0 = 20261224, 4000, tuple(range(8, 16)), 9
YEARS, SUMMER, LONG_SUMMER = L.YEARS, (7, 8, 9), (6, 7, 8, 9, 10)
FIRST, SECOND = range(2003, 2011), range(2013, 2021)      # years, and winters named by the year of their January, inside the windows 2002 to 2010 and 2012 to 2020
FACTORS = (1, 1.18, 1.25, 1.5, 2, 3, 5, 10, 100)            # 1.18 is the upper 95 percent limit of the winter test (O2)
FLOOR = 0.005                                             # smallest usable fall of ln Q per month
WINTER = {"December to April": (12, 1, 2, 3, 4), "December to March": (12, 1, 2, 3), "January to April": (1, 2, 3, 4), "December to February": (12, 1, 2)}
# lake in the satellite database for outlets whose gauged lake is in it. Napaktulik Lake is listed there under its older name Takiyuak
SATELLITE_ID = {"06LA001": 247, "06MA006": 4878, "07LE002": 340, "07RD001": 338, "07TA001": 112, "10JC003": 8, "10PC005": 181}
SUMMARY, TABLES, curves = {}, {}, []

station = pd.read_csv(DATA / "hydat_lake_outlets.csv").set_index("id")
flow = pd.read_csv(DATA / "hydat_lake_outflow_monthly.csv.gz")
natural = station.regulated == "no"
frozen = station.cont + station.disc > 0.5
GROUPS = {"permafrost": natural & frozen, "little or no permafrost": natural & ~frozen}


def generator(k):
    return np.random.default_rng([SEED, k])


def mean_curve(x, w, estimator=L.ac1):
    return estimator(x, w).mean(-2)


def yearly_flow(months, first, last, need, log=True, flow=flow, mean_first=False, complete=True):
    """Yearly anomalies of the flow in the given months. The yearly value is the mean of the logarithms of the monthly flows, the mean of the monthly
    flows (log=False), or the logarithm of the mean flow (mean_first=True). Years with a missing month are gaps, unless complete is False."""
    d = flow[flow.month.isin(months) & flow.year.between(first, last) & ((flow.flow > 0) | (not log) | mean_first)].copy()
    if complete:
        d = d[d.groupby(["id", "year"]).month.transform("size") == len(months)]
    if mean_first:
        d = d.groupby(["id", "year"], as_index=False).flow.mean().assign(month=months[0])
        d = d[d.flow > 0]
    d["level"] = np.log(d.flow) if log else d.flow
    a = L.yearly_anomalies(d, years=np.arange(first, last + 1))
    return a[a.notna().sum(axis=1) >= need]


def choose(a, s):
    return a[s.reindex(a.index).to_numpy(bool)]


def largest_change(c, k=10):
    """Largest change over k years anywhere in the curve."""
    return (c[..., k:] - c[..., :-k]).max(-1)


def interval(v, rng, n=N_SIM):
    return np.quantile([v[rng.integers(0, len(v), len(v))].mean() for _ in range(n)], [0.025, 0.975])


def winter_rates(months, flow=flow, emptied=None):
    """Fall of ln Q per month, one value per lake and winter, and ln Q at the start of the winter. A winter in which the flow stops has no such value.
    It is left out, or it gets the value 'emptied'."""
    d = flow[flow.month.isin(months)].copy()
    d["winter"] = d.year + (d.month == 12)
    d["t"] = np.where(d.month == 12, 0, d.month)
    d = d[d.groupby(["id", "winter"]).t.transform("size") == len(months)]
    least = d.groupby(["id", "winter"]).flow.min()
    d = d[d.groupby(["id", "winter"]).flow.transform("min") > 0]
    d["q"] = np.log(d.flow)
    t = d.t - d.groupby(["id", "winter"]).t.transform("mean")
    rate = -(t * d.q).groupby([d.id, d.winter]).sum() / (t * t).groupby([d.id, d.winter]).sum()
    start = d[d.t == d.t.min()].set_index(["id", "winter"]).q
    if emptied is not None:
        rate = pd.concat([rate, pd.Series(float(emptied), least.index[least <= 0])])
    return rate.unstack(), start.unstack()


# the lakes of the main test: natural outlets in permafrost with at least 25 of 28 summers
LAKES = choose(yearly_flow(SUMMER, 1993, 2020, 25), GROUPS["permafrost"])
RATE = winter_rates(WINTER["December to April"])[0].reindex(LAKES.index)
median_rate = RATE.reindex(columns=range(1994, 2021)).median(axis=1)
RELEASE = 1 / median_rate.where(median_rate > FLOOR)       # release time in months, missing if the flow does not fall in winter
K0 = 2010 - YEARS[W0 - 1]                                  # position of the window that ends in 2010


# ---------------------------------------------------------------- O1
def o1_rise():
    rows, rng = [], generator(1)
    for label, months, log in (("logarithm of flow, July to September", SUMMER, True), ("flow, July to September", SUMMER, False),
                               ("logarithm of flow, June to October", LONG_SUMMER, True), ("logarithm of flow, whole year", tuple(range(1, 13)), True),
                               ("logarithm of the mean flow, July to September", SUMMER, True)):
        a = yearly_flow(months, 1993, 2020, 25, log, mean_first="mean flow" in label)
        for g, s in GROUPS.items():
            q = choose(a, s)
            x = L.standardise(L.fill(q))
            null = L.surrogate(x, rng, L.draws(x))
            for w in WINDOWS:
                ends = YEARS[w - 1:]
                each = L.ac1(x, w)
                c = each.mean(0)
                o, n = L.curve_stats(c, ends), np.concatenate([mean_curve(part, w) for part in np.array_split(null, 8)])
                ns = L.curve_stats(n, ends)
                single = each[:, -1] - each[:, list(ends).index(2010)]
                loo = (single.sum() - single) / (len(single) - 1)
                rows.append(dict(series=label, group=g, lakes=len(x), window=w, value_2010=c[ends == 2010][0], value_2020=c[-1], tau=o["tau"], fall=o["fall"], p_fall=L.p_upper(ns["fall"], o["fall"]),
                                 rise=o["rise"], p_rise=L.p_upper(ns["rise"], o["rise"]), p_rise_two_sided=L.p_upper(np.abs(ns["rise"]), abs(o["rise"])), p_tau_two_sided=L.p_upper(np.abs(ns["tau"]), abs(o["tau"]) - 1e-9), rise_2019=o["rise_2019"], p_rise_2019=L.p_upper(ns["rise_2019"], o["rise_2019"]),
                                 shift=o["shift"], p_shift=L.p_upper(ns["shift"], o["shift"]), largest_10_year_rise=largest_change(c), p_largest_10_year_rise=L.p_upper(largest_change(n), largest_change(c)),
                                 lakes_up=int((single > 0).sum()), rise_leave_one_out_min=loo.min(), rise_leave_one_out_max=loo.max()))
                if label.startswith("logarithm of flow, July"):
                    curves.extend(dict(series="outflow, " + g, lakes=len(x), window=w, end_year=int(y), ac1=v) for y, v in zip(ends, c))
                    if w == W0:
                        band = np.quantile(n - n[:, [list(ends).index(2010)]], [0.05, 0.95], axis=0) + c[ends == 2010][0]
                        for name, line in zip(("5 percent", "95 percent"), band):
                            curves.extend(dict(series="constant persistence from 2010, %s, %s" % (name, g), lakes=len(x), window=w, end_year=int(y), ac1=v) for y, v in zip(ends, line))
    # other choices of months, main window
    for label, months in (("July and August", (7, 8)), ("August and September", (8, 9)), ("July to October", (7, 8, 9, 10)), ("August to October", (8, 9, 10)), ("June to September", (6, 7, 8, 9))):
        q = choose(yearly_flow(months, 1993, 2020, 25), GROUPS["permafrost"])
        x = L.standardise(L.fill(q))
        each, null = L.ac1(x, W0), mean_curve(L.surrogate(x, rng, L.draws(x)), W0)
        rise = each[:, -1] - each[:, K0]
        rows.append(dict(series="logarithm of flow, " + label, group="permafrost", lakes=len(x), window=W0, value_2010=each[:, K0].mean(), value_2020=each[:, -1].mean(), rise=rise.mean(),
                         p_rise=L.p_upper(null[:, -1] - null[:, K0], rise.mean()), lakes_up=int((rise > 0).sum())))
    # the other common estimator, and the record without three stations that the independent check found doubtful:
    # Back River (the lake is a widening of the river), Thlewiaza River (gauge above the outlet), Dubawnt River (inside the basin of the Thelon station)
    doubtful = ["10RA001", "06HB002", "06KC003"]
    for k, (label, q, estimator) in enumerate((("one mean and one variance per window", LAKES, L.ac1_one_mean), ("without 10RA001", LAKES.drop("10RA001"), L.ac1), ("without 10RA001, 06HB002 and 06KC003", LAKES.drop(doubtful), L.ac1),
                                                ("without the two lakes with the largest rise, 10RA001 and 07TA001", LAKES.drop(["10RA001", "07TA001"]), L.ac1),
                                                ("summers with a missing month count too", choose(yearly_flow(SUMMER, 1993, 2020, 25, complete=False), GROUPS["permafrost"]), L.ac1))):
        x = L.standardise(L.fill(q))
        null = L.surrogate(x, generator((13, 14, 15, 17, 18)[k]), L.draws(x))
        for w in (WINDOWS if k == 0 else (W0,)):
            ends = list(YEARS[w - 1:])
            each, n = estimator(x, w), np.concatenate([mean_curve(part, w, estimator) for part in np.array_split(null, 8)])
            rise = each[:, -1] - each[:, ends.index(2010)]
            rows.append(dict(series="logarithm of flow, July to September, " + label, group="permafrost", lakes=len(x), window=w, value_2010=each[:, ends.index(2010)].mean(), value_2020=each[:, -1].mean(), rise=rise.mean(),
                             p_rise=L.p_upper(n[:, -1] - n[:, ends.index(2010)], rise.mean()), p_rise_two_sided=L.p_upper(np.abs(n[:, -1] - n[:, ends.index(2010)]), abs(rise.mean())), lakes_up=int((rise > 0).sum())))
    TABLES["o1_outflow_rise.csv"] = pd.DataFrame(rows)
    a = yearly_flow(SUMMER, 1993, 2020, 25)
    single = {}
    for g, s in GROUPS.items():
        ac = L.ac1(L.standardise(L.fill(choose(a, s))), W0)
        single[g] = ac[:, -1] - ac[:, K0]
    p, q = single["permafrost"], single["little or no permafrost"]
    rng = generator(11)
    diff = [p[rng.integers(0, len(p), len(p))].mean() - q[rng.integers(0, len(q), len(q))].mean() for _ in range(N_SIM)]
    SUMMARY["o1_difference_permafrost_minus_other"] = dict(value=p.mean() - q.mean(), low=np.quantile(diff, 0.025), high=np.quantile(diff, 0.975))
    r = np.corrcoef(L.fill(LAKES))
    SUMMARY["o1_effective_number_of_independent_lakes"] = len(r) ** 2 / (r ** 2).sum()
    # do the unobserved winters matter? The same lakes with the flow of all months and with the flow of the summer only
    for need in (25, 23, 21):
        year, summer = (choose(yearly_flow(m, 1993, 2020, need), GROUPS["permafrost"]) for m in (tuple(range(1, 13)), SUMMER))
        both = year.index.intersection(summer.index)
        SUMMARY["o1_whole_year_and_summer_in_the_same_lakes_with_%d_years" % need] = dict(lakes=len(both), rise_whole_year=rise_each(L.standardise(L.fill(year.loc[both]))).mean(), rise_summer=rise_each(L.standardise(L.fill(summer.loc[both]))).mean())


def rise_without_pairs(v, year):
    """Rise from 2010 to 2020 in 9-year windows if the two pairs of years that contain 'year' are dropped. One value per series."""
    out = []
    for start in (2012, 2002):
        k = np.isin(YEARS, range(start, start + W0))
        y = YEARS[k]
        keep = (y[:-1] != year) & (y[1:] != year)
        a, b = v[..., k][..., :-1][..., keep], v[..., k][..., 1:][..., keep]
        a, b = a - a.mean(-1, keepdims=True), b - b.mean(-1, keepdims=True)
        out.append((a * b).sum(-1) / np.sqrt((a * a).sum(-1) * (b * b).sum(-1)))
    return out[0] - out[1]


def o1_single_years():
    """Does the rise hang on one year? Every year from 2002 to 2020 is left out in turn, either filled like a gap (line between its neighbours, which adds persistence
    to the window) or without filling (the two pairs of years that contain it are dropped). P with constant persistence. If the pairs are dropped, they are dropped in the
    random series too. If the year is filled, P is given for random series without and with the same filling."""
    x, rows = L.standardise(L.fill(LAKES)), []
    null = np.array_split(L.surrogate(x, generator(15), 20000), 8)

    def filled(v, year):
        if not year:
            return v
        k, v = int(year) - YEARS[0], v.copy()
        v[..., k] = (v[..., k - 1] + v[..., k + 1]) / 2 if k + 1 < v.shape[-1] else v[..., k - 1]
        return v

    for year in (0, *YEARS[YEARS >= 2002]):
        z = L.standardise(L.fill(LAKES.mask(np.tile(YEARS == year, (len(LAKES), 1))))) if year else x
        for name, single, n in (("filled like a gap", rise_each(z), [rise_each(v).mean(1) for v in np.array_split(L.surrogate(z, generator(15), 20000), 8)]), ("its pairs of years dropped", rise_without_pairs(x, year), [rise_without_pairs(v, year).mean(1) for v in null]),
                                ("filled like a gap, in the random series too", rise_each(z), [rise_each(filled(v, year)).mean(1) for v in null])):
            rows.append(dict(year_left_out=int(year) if year else "none", treatment=name, rise=single.mean(), lakes_up=int((single > 0).sum()), lakes=len(x), p_one_sided=L.p_upper(np.concatenate(n), single.mean())))
    TABLES["o1_one_year_left_out.csv"] = pd.DataFrame(rows)


def o1_near_the_gauges():
    """Do the satellite lakes near the gauges follow the same weather as the outflow? Added after the results were known.
    The satellite lakes are the 144 lakes in permafrost of 02_analysis.py. P: the mean series of the satellite lakes gets random phases."""
    spec = importlib.util.spec_from_file_location("database", HERE / "02_analysis.py")
    A = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(A)
    level, place = A.SERIES["permafrost all"], A.lakes[A.GROUPS["permafrost all"] & A.used]
    q, there = L.standardise(L.fill(LAKES)), station.loc[LAKES.index]
    p, g = (np.radians(d[["lat", "lon"]].to_numpy()) for d in (there, place))
    km = 6371 * np.arccos(np.clip(np.sin(p[:, :1]) * np.sin(g[:, 0]) + np.cos(p[:, :1]) * np.cos(g[:, 0]) * np.cos(p[:, 1:] - g[:, 1]), -1, 1))
    early, late, dry = (np.isin(YEARS, range(*k)) for k in ((2002, 2011), (2012, 2021), (2013, 2016)))
    r = lambda u, v, k: np.corrcoef(u[k], v[k])[0, 1]
    out = {}
    for limit in (100, 200, 300, 500):
        near = (km < limit).any(0)
        u, v = level[near].mean(0), q.mean(0)
        n = L.surrogate(u[None], generator(16), 20000)[:, 0]
        z = level[near].copy()
        z[:, dry] = 0
        single = np.array([rise_each(level[k < limit]).mean() if (k < limit).any() else np.nan for k in km])
        ok = np.isfinite(single)
        match = lambda a, b: (L.standardise(a) * L.standardise(b)).mean(-1)
        out["within %d km of one of the outlets" % limit] = dict(satellite_lakes=int(near.sum()), r_of_the_mean_series_2012_to_2020=r(u, v, late), p_one_sided=L.p_upper(match(n[:, late], v[late]), r(u, v, late)),
                                                                 r_without_2020=r(u, v, late & (YEARS < 2020)), r_of_the_mean_series_2002_to_2010=r(u, v, early), rise=rise_each(level[near]).mean(), rise_with_2013_to_2015_set_to_the_mean=rise_each(z).mean(),
                                                                 outlets_with_such_lakes=int(ok.sum()), r_of_the_rises_outlet_by_outlet=np.corrcoef(single[ok], rise_each(q)[ok])[0, 1])
    SUMMARY["o1_satellite_lakes_near_the_gauges"] = out


# ---------------------------------------------------------------- O2
def own_recovery():
    """dh/dQ at the median summer flow q0, before and after 2010. Level = offset of the year + s x + c x^2 with x = ln(flow / q0), daily values of
    July to September without ice flag, flow between 0.4 and 2.5 q0, years with 20 days or more. The own recovery time is A s / q0.
    With one q0 for both periods only a change of the curve counts. The second version takes the median summer flow of each period, so it also
    contains the longer recovery at lower flow."""
    days = pd.read_csv(DATA / "hydat_lake_outlet_days.csv.gz")
    area = pd.read_csv(DATA / "glws_natural_lakes.csv").set_index("id").area_km2
    seen = pd.read_csv(DATA / "glws_natural_lakes_monthly.csv.gz")
    seen = seen[seen.month.isin(SUMMER)]
    rows = []
    for i in LAKES.index:
        q0 = flow[(flow.id == i) & flow.month.isin(SUMMER) & flow.year.between(1993, 2020)].flow.median()
        e = days[(days.id == i) & days.flow.between(0.4 * q0, 2.5 * q0)].copy()
        e["x"] = np.log(e.flow / q0)
        e["x2"] = e.x ** 2
        e = e[e.groupby("year").x.transform("size") >= 20]
        row, slopes = dict(id=i, median_summer_flow=q0), {}
        for name, years in (("2003_2010", FIRST), ("2013_2020", SECOND)):
            d = e[e.year.isin(years)]
            row["summers_" + name] = d.year.nunique()
            if d.year.nunique() >= 5:
                v = d[["level", "x", "x2"]] - d.groupby("year")[["level", "x", "x2"]].transform("mean")
                s, c = np.linalg.lstsq(v[["x", "x2"]].to_numpy(), v.level.to_numpy(), rcond=None)[0]
                row["rise_of_level_per_unit_ln_flow_" + name] = s
                here = flow[(flow.id == i) & flow.month.isin(SUMMER) & flow.year.isin(years)].flow.median()
                row["median_summer_flow_" + name], row["rise_of_level_per_unit_flow_at_this_flow_" + name] = here, (s + 2 * c * np.log(here / q0)) / here
                slopes[name] = np.median([np.polyfit(u.x, u.level, 1)[0] for _, u in d.groupby("year") if u.x.std() > 0.03])
        both = "rise_of_level_per_unit_ln_flow_2003_2010" in row and "rise_of_level_per_unit_ln_flow_2013_2020" in row
        row["change_of_own_recovery_time"] = row["rise_of_level_per_unit_ln_flow_2013_2020"] / row["rise_of_level_per_unit_ln_flow_2003_2010"] - 1 if both else np.nan
        row["the_same_from_median_yearly_slopes"] = slopes["2013_2020"] / slopes["2003_2010"] - 1 if both else np.nan
        row["change_of_own_recovery_time_at_the_flow_of_each_period"] = row["rise_of_level_per_unit_flow_at_this_flow_2013_2020"] / row["rise_of_level_per_unit_flow_at_this_flow_2003_2010"] - 1 if both else np.nan
        if i in SATELLITE_ID:
            j = SATELLITE_ID[i]
            row["lake_area_km2"] = area[j]
            s = row.get("rise_of_level_per_unit_ln_flow_2003_2010", row.get("rise_of_level_per_unit_ln_flow_2013_2020"))
            row["own_recovery_months"] = area[j] * 1e6 * s / q0 / (86400 * 365.25 / 12)
            u = seen[seen.id == j]
            row["change_of_lake_area"] = u[u.year.isin(SECOND)].area.mean() / u[u.year.isin(FIRST)].area.mean() - 1
        rows.append(row)
    t = pd.DataFrame(rows)
    for k, name in enumerate(("change_of_own_recovery_time", "the_same_from_median_yearly_slopes", "change_of_own_recovery_time_at_the_flow_of_each_period")):
        v = np.log1p(t[name].dropna().to_numpy())
        lo, hi = interval(v, generator(22 + k))
        SUMMARY["o2_" + ("own_recovery_time" if k == 0 else name)] = dict(lakes=len(v), change=np.expm1(v.mean()), low=np.expm1(lo), high=np.expm1(hi), median_change=np.expm1(np.median(v)), smallest=np.expm1(v.min()), largest=np.expm1(v.max()))
    SUMMARY["o2_own_recovery_time"].update(lakes_with_area=int(t.own_recovery_months.notna().sum()), months_min=t.own_recovery_months.min(), months_max=t.own_recovery_months.max(), months_median=t.own_recovery_months.median(),
                                           change_of_lake_area_min=t.change_of_lake_area.min(), change_of_lake_area_max=t.change_of_lake_area.max())
    return t


def change_of_time(rate, first, second, rng):
    """Mean over lakes of ln(release time after / before). Lakes need five winters in both periods and outflow that falls in winter.
    Two 95 percent intervals: lakes resampled (as planned), and lakes and winters resampled (wider, added later).
    The pooled change compares the sum of the rates of all lakes with data, so lakes with a hardly measurable fall carry little weight."""
    a, b = rate.reindex(columns=first), rate.reindex(columns=second)
    ok = (a.notna().sum(axis=1) >= 5) & (b.notna().sum(axis=1) >= 5)
    a, b = a[ok].median(axis=1), b[ok].median(axis=1)
    use = (a > FLOOR) & (b > FLOOR)
    v = np.log(a[use] / b[use])
    lo, hi = interval(v.to_numpy(), rng)
    f, g = (rate.loc[v.index].reindex(columns=c).to_numpy() for c in (first, second))
    both = np.concatenate([resampled_change(f, g, rng, 2000) for _ in range(10)])
    pool = lambda k: a.to_numpy()[k].sum(-1) / b.to_numpy()[k].sum(-1) - 1
    pick = rng.integers(0, len(a), (N_SIM, len(a)))
    return dict(lakes_with_data=int(ok.sum()), lakes=int(use.sum()), median_time_before=(1 / a[use]).median(), median_time_after=(1 / b[use]).median(), change=np.expm1(v.mean()), low=np.expm1(lo), high=np.expm1(hi),
                low_lakes_and_winters=np.expm1(np.nanquantile(both, 0.025)), high_lakes_and_winters=np.expm1(np.nanquantile(both, 0.975)), median_change=np.expm1(v.median()), lakes_slower=int((v > 0).sum()), pooled_change=pool(np.arange(len(a))), pooled_low=np.quantile(pool(pick), 0.025), pooled_high=np.quantile(pool(pick), 0.975)), v


def resampled_change(f, g, rng, n):
    """Mean ln(release time after / before) for n draws of lakes and winters. The winters of a period are common to all lakes, so they are drawn together."""
    i = rng.integers(0, len(f), (n, len(f), 1))
    c, d = (np.nanmedian(z[i, rng.integers(0, z.shape[1], (n, 1, z.shape[1]))], axis=2) for z in (f, g))
    return np.nanmean(np.where((c > FLOOR) & (d > FLOOR), np.log(np.maximum(c, FLOOR) / np.maximum(d, FLOOR)), np.nan), axis=1)


def o2_times():
    rows, single, rng = [], [], generator(2)
    a = yearly_flow(SUMMER, 1993, 2020, 25)
    periods = {"winters 2003 to 2010 against 2013 to 2020": (FIRST, SECOND), "winters 1993 to 2010 against 2011 to 2020": (range(1993, 2011), range(2011, 2021))}
    pooled = lambda top, bottom, pick: np.quantile(top[pick].sum(1) / bottom[pick].sum(1), [0.025, 0.975])
    for g, s in GROUPS.items():
        ids = choose(a, s).index
        for season, months in WINTER.items():
            rate, start = (v.reindex(ids) for v in winter_rates(months))
            for period, (first, second) in periods.items():
                is_main = (g, season, first) == ("permafrost", "December to April", FIRST)
                rows.append(dict(group=g, winter=season, comparison=period, correction="none", **change_of_time(rate, first, second, generator(21) if is_main else rng)[0]))
            # the same with the flow at the start of the winter held constant. 'change' is here minus the change of the fall per month, as a part of its median. It is not a change of the release time
            top, bottom, adjusted, who = [], [], [], []
            for i in ids:
                e = pd.DataFrame(dict(r=rate.loc[i], q=start.loc[i])).dropna()
                e = e[e.index.isin(list(FIRST) + list(SECOND))]
                late = (e.index > 2010).astype(float)
                if min(late.sum(), len(e) - late.sum()) < 5 or e.r.median() <= 0:
                    continue
                b = np.linalg.lstsq(np.column_stack([np.ones(len(e)), e.q - e.q.mean(), late]), e.r, rcond=None)[0]
                top.append(-b[2])
                bottom.append(e.r.median())
                adjusted.append((b[0], b[0] + b[2]))
                who.append(i)
            k, bottom = np.array(adjusted), np.array(bottom)
            single += [dict(group=g, winter=season, id=i, name=station.loc[i, "name"], fall_of_ln_flow_per_month_2003_2010=z[0], fall_of_ln_flow_per_month_2013_2020=z[1],
                            falls_by_more_than_the_limit_in_both_periods="yes" if min(z) > FLOOR else "no", falls_in_both_periods="yes" if min(z) > 0 else "no") for i, z in zip(who, k)]
            top, usual = np.array(top)[bottom > FLOOR], k[bottom > FLOOR]
            v = top / bottom[bottom > FLOOR]
            lo, hi = interval(v, rng)
            plo, phi = pooled(top, bottom[bottom > FLOOR], rng.integers(0, len(v), (N_SIM, len(v))))
            rows.append(dict(group=g, winter=season, comparison="winters 2003 to 2010 against 2013 to 2020", correction="same flow at the start of the winter", lakes_with_data=len(v), lakes=len(v), change=v.mean(), low=lo, high=hi,
                             median_change=np.median(v), lakes_slower=int((v > 0).sum()), pooled_change=top.sum() / bottom[bottom > FLOOR].sum(), pooled_low=plo, pooled_high=phi))
            # the same comparison as a change of the release time. It exists only in lakes whose adjusted flow falls in both periods.
            # The second version counts every fall above zero, because the first one leaves out a lake whose fitted fall after 2010 is small but above zero (added after a review)
            for note, least, z in (("", FLOOR, usual), (", any fall above zero", 0.0, k)):
                falls = (z > least).all(1)
                t = np.log(z[falls, 0] / z[falls, 1])
                lo, hi = interval(t, generator(27))
                rows.append(dict(group=g, winter=season, comparison="winters 2003 to 2010 against 2013 to 2020", correction="same flow at the start of the winter, lakes whose flow falls in both periods" + note, lakes_with_data=len(z), lakes=int(falls.sum()),
                                 change=np.expm1(t.mean()), low=np.expm1(lo), high=np.expm1(hi), median_change=np.expm1(np.median(t)), lakes_slower=int((t > 0).sum())))
            # straight-line trend of the fall per month over the whole record of each lake, per decade, with the opposite sign and relative to the median fall. It is not a trend of the release time
            long = [e for e in (rate.loc[i].dropna() for i in ids) if len(e) >= 30 and e.median() > FLOOR]
            top, bottom = np.array([-10 * np.polyfit(e.index - 2000.0, e, 1)[0] for e in long]), np.array([e.median() for e in long])
            v = top / bottom
            lo, hi = interval(v, rng)
            plo, phi = pooled(top, bottom, rng.integers(0, len(v), (N_SIM, len(v))))
            rows.append(dict(group=g, winter=season, comparison="trend per decade over the whole record", correction="none", lakes_with_data=len(v), lakes=len(v), change=v.mean(), low=lo, high=hi, median_change=np.median(v), lakes_slower=int((v > 0).sum()),
                             pooled_change=top.sum() / bottom.sum(), pooled_low=plo, pooled_high=phi))
    main, v = change_of_time(RATE, FIRST, SECOND, generator(21))
    # days with ice flag: their flow is estimated, and their share grew
    d = flow[flow.id.isin(LAKES.index) & flow.month.isin(WINTER["December to April"])].copy()
    d["winter"] = d.year + (d.month == 12)
    share = pd.DataFrame({name: d[d.winter.isin(years)].groupby("id")[["ice_days", "days"]].sum().pipe(lambda t: t.ice_days / t.days) for name, years in (("before", FIRST), ("after", SECOND))}).reindex(LAKES.index)
    stable, never = (share.after - share.before).abs() < 0.1, share.max(axis=1) == 0
    for name, s in (("lakes with a stable share of days with ice flag", stable), ("lakes without any day with ice flag", never)):
        rows.append(dict(group="permafrost, " + name, winter="December to April", comparison="winters 2003 to 2010 against 2013 to 2020", correction="none", **change_of_time(RATE[s], FIRST, SECOND, generator(24))[0]))
    rows.append(dict(group="permafrost", winter="December to April", comparison="winters 2003 to 2010 against 2016 to 2023", correction="none", **change_of_time(RATE, FIRST, range(2016, 2024), generator(25))[0]))
    # winters in which the flow stops have no logarithm and are left out above. Here they count as emptied storage, with an assumed fall of ln Q by 1, 3 or 5 per month
    for season, months in WINTER.items():
        for fall in (1, 3, 5):
            r = winter_rates(months, emptied=fall)[0].reindex(LAKES.index)
            rows.append(dict(group="permafrost", winter=season, comparison="winters 2003 to 2010 against 2013 to 2020", correction="winters without flow count as a fall of %d per month" % fall, **change_of_time(r, FIRST, SECOND, generator(26))[0]))
            if season == "December to April":
                rows.append(dict(group="permafrost, the lakes of the main comparison", winter=season, comparison="winters 2003 to 2010 against 2013 to 2020", correction="winters without flow count as a fall of %d per month" % fall,
                                 **change_of_time(r.loc[v.index], FIRST, SECOND, generator(26))[0]))
    least = d.groupby(["id", "winter"]).flow.agg(["size", "min"])
    dry = least[(least["size"] == 5) & (least["min"] <= 0)].reset_index()
    SUMMARY["o2_winters_without_flow"] = dict(stations=dry[dry.winter.isin(list(FIRST) + list(SECOND))].id.nunique(), before=dry.winter.isin(FIRST).sum(), after=dry.winter.isin(SECOND).sum())
    t = pd.DataFrame(rows)
    fall = (t.correction == "same flow at the start of the winter") | (t.comparison == "trend per decade over the whole record")
    t.insert(4, "quantity", np.where(fall, "minus the change of the fall per month, as a part of its median", "release time, after over before, minus 1"))
    TABLES["o2_release_time.csv"] = t
    TABLES["o2_same_starting_flow.csv"] = pd.DataFrame(single)
    # table of lakes
    x = L.standardise(L.fill(LAKES))
    ac = L.ac1(x, W0)
    lakes = station.loc[LAKES.index, ["name", "lat", "lon", "basin_km2", "cont", "disc"]].reset_index().merge(own_recovery(), on="id")
    for name, winters in (("release_months_2003_2010", FIRST), ("release_months_2013_2020", SECOND), ("release_months_1994_2020", range(1994, 2021))):
        r = RATE.reindex(columns=winters)
        lakes[name] = (1 / r.median(axis=1).where(r.median(axis=1) > FLOOR)).to_numpy()
    lakes["change_of_release_time"] = np.expm1(v.reindex(LAKES.index)).to_numpy()
    lakes["share_of_winter_days_with_ice_flag_2003_2010"], lakes["share_of_winter_days_with_ice_flag_2013_2020"] = share.before.to_numpy(), share.after.to_numpy()
    lakes["ac1_2010"], lakes["ac1_2020"] = ac[:, K0], ac[:, -1]
    lakes["complete_winters_2003_2010"], lakes["complete_winters_2013_2020"] = (RATE.reindex(columns=c).notna().sum(axis=1).to_numpy() for c in (FIRST, SECOND))
    TABLES["o2_lakes.csv"] = lakes
    # the rise in exactly the lakes whose release time could be measured in both periods
    here = LAKES.index.isin(v.index)
    null = mean_curve(L.surrogate(L.standardise(L.fill(LAKES[here])), generator(12), L.draws(LAKES[here])), W0)
    rise = (ac[here, -1] - ac[here, K0]).mean()
    SUMMARY["o2_r_of_the_rise_with_the_change_of_the_release_time"] = np.corrcoef(ac[here, -1] - ac[here, K0], v.reindex(LAKES.index[here]))[0, 1]
    SUMMARY["o2_lakes_without_release_time"] = dict(lakes=int((~here).sum()), rise=(ac[~here, -1] - ac[~here, K0]).mean())
    total = d[d.winter.isin(FIRST)][["ice_days", "days"]].sum(), d[d.winter.isin(SECOND)][["ice_days", "days"]].sum()
    SUMMARY["o2_release_time"] = dict(main, rise_in_these_lakes=rise, p_rise_in_these_lakes=L.p_upper(null[:, -1] - null[:, K0], rise), p_rise_in_these_lakes_two_sided=L.p_upper(np.abs(null[:, -1] - null[:, K0]), abs(rise)),
                                      share_of_winter_days_with_ice_flag_before=total[0].ice_days / total[0].days, share_of_winter_days_with_ice_flag_after=total[1].ice_days / total[1].days)
    # winters in which the flow of at least one month is above that of the month before, although it should fall all the time
    w = d[d.id.isin(v.index)].pivot_table(index=["id", "winter"], columns="month", values="flow")[list(WINTER["December to April"])].dropna()
    up, winter = (np.diff(w.to_numpy(), axis=1) > 0).any(axis=1), w.index.get_level_values("winter")
    SUMMARY["o2_share_of_winters_with_a_rise_from_month_to_month"] = {"before": up[winter.isin(FIRST)].mean(), "after": up[winter.isin(SECOND)].mean()}
    # mean winter fall for the figure
    f = flow[flow.id.isin(v.index) & flow.month.isin(WINTER["December to April"]) & (flow.flow > 0)].copy()
    f["winter"], f["t"] = f.year + (f.month == 12), np.where(f.month == 12, 0, f.month)
    f = f[f.groupby(["id", "winter"]).t.transform("size") == 5].sort_values(["id", "winter", "t"])
    f["q"] = np.log(f.flow)
    f["q"] -= f.groupby(["id", "winter"]).q.transform("first")
    f["period"] = np.select([f.winter.isin(FIRST), f.winter.isin(SECOND)], ["2003 to 2010", "2013 to 2020"], "")
    m = f[f.period != ""].groupby(["period", "id", "t"]).q.median().groupby(["period", "t"]).agg(["mean", "sem"]).reset_index()
    TABLES["o2_mean_winter_fall.csv"] = m.rename(columns=dict(t="months_after_december", mean="ln_flow_relative_to_december", sem="standard_error"))


def fitted_falls(e):
    """Fall of ln Q per month in the two periods at the mean flow at the start of the winter, as in o2_times. e: one row for each winter, r the fall and q ln Q of the first month."""
    late = (e.index > 2010).astype(float)
    b = np.linalg.lstsq(np.column_stack([np.ones(len(e)), e.q - e.q.mean(), late]), e.r, rcond=None)[0]
    return b[0], b[0] + b[2]


def o2_one_winter_left_out():
    """The comparison at the same starting flow if one winter of one lake is left out. Added in the last check: one winter of Great Bear Lake (2007) decides the sign for December to April.
    Every fitted fall above zero counts. The lake keeps its place with one winter less than the five of the rule. The interval comes from drawing lakes."""
    rows, rng = [], generator(28)
    for season, months in WINTER.items():
        rate, start = (v.reindex(LAKES.index) for v in winter_rates(months))
        e = {}
        for i in LAKES.index:
            d = pd.DataFrame(dict(r=rate.loc[i], q=start.loc[i])).dropna()
            d = d[d.index.isin(list(FIRST) + list(SECOND))]
            late = d.index > 2010
            if min(late.sum(), (~late).sum()) >= 5 and d.r.median() > 0:
                e[i] = d
        usual = {i: fitted_falls(d) for i, d in e.items()}
        for i, d in e.items():
            for winter in d.index:
                z = fitted_falls(d.drop(winter))
                k = np.array(list({**usual, i: z}.values()))
                k = k[(k > 0).all(1)]
                t = np.log(k[:, 0] / k[:, 1])
                lo, hi = np.quantile(t[rng.integers(0, len(t), (N_SIM, len(t)))].mean(1), [0.025, 0.975])
                rows.append(dict(months=season, id=i, name=station.loc[i, "name"], winter_left_out=winter, fall_of_ln_flow_per_month_in_this_winter=d.r[winter], fitted_fall_2003_2010=z[0], fitted_fall_2013_2020=z[1],
                                 lakes=len(t), change=np.expm1(t.mean()), low=np.expm1(lo), high=np.expm1(hi)))
    TABLES["o2_one_winter_left_out.csv"] = pd.DataFrame(rows)
    i, months = "10JC003", list(WINTER["December to April"])
    fall = winter_rates(months)[0].loc[i].dropna()
    d = flow[(flow.id == i) & flow.month.isin(months)]
    d = d[d.year + (d.month == 12) == fall.idxmin()].set_index("month")
    SUMMARY["o2_great_bear_lake"] = dict(complete_winters=len(fall), winters_with_rising_flow=(fall < 0).sum(), winter_with_rising_flow=fall.idxmin(), flow_in_december=d.flow[12], flow_in_april=d.flow[4],
                                         days_with_ice_flag=d.ice_days.sum(), days=d.days.sum(), median_fall_2003_2010=fall.reindex(FIRST).median(), median_fall_2013_2020=fall.reindex(SECOND).median(),
                                         winters_2013_to_2020=fall.reindex(SECOND).notna().sum(), of_these_with_falling_flow=(fall.reindex(SECOND) > 0).sum())


def o2_power():
    """Would the winter test see a slowdown? The real winters 1994 to 2020 are dealt at random to two groups of eight, the same for all lakes, and the
    rates of the second group are divided by a factor. Counted: data sets whose 95 percent interval lies above zero."""
    use = change_of_time(RATE, FIRST, SECOND, generator(21))[1].index
    r, rng = RATE.loc[use].reindex(columns=range(1994, 2021)).to_numpy(), generator(25)
    hits = dict.fromkeys((1, 1.25, 1.5, 2), 0)
    for _ in range(400):
        deal = rng.permutation(r.shape[1])[:16]
        for f in hits:
            hits[f] += np.nanquantile(resampled_change(r[:, deal[:8]], r[:, deal[8:]] / f, rng, 400), 0.025) > 0
    SUMMARY["o2_power_of_the_winter_test"] = {"slower by a factor of %s" % f: h / 400 for f, h in hits.items()}


def share_left(x, y, sd):
    """Share of an anomaly of x that is left in y: one slope for all lakes, with the own mean of every lake and the weight 1 / sd ** 2.
    x, y: draws x lakes x winters. Lakes with fewer than three winters do not count."""
    ok = np.isfinite(x) & np.isfinite(y)
    n = ok.sum(-1, keepdims=True)
    u, v = (np.where(ok, z - np.where(ok, z, 0).sum(-1, keepdims=True) / np.maximum(n, 1), 0) for z in (x, y))
    w = np.where(n >= 3, 1 / sd[..., None] ** 2, 0)
    return (w * u * v).sum((-1, -2)) / (w * u * u).sum((-1, -2))


def months_to_decay(share, months):
    return -months / np.log(np.clip(share, 1e-3, 0.999))


def monthly_outflow(k, root, factor, n, rng, winter=0.3):
    """Monthly outflow anomalies of linear reservoirs, draws x lakes x years x 12. The storage grows by 'factor' in January 2011.
    The input has a spread of 1 from May to October and of 'winter' from November to April."""
    spin, out = 30, np.zeros((n, len(k), len(YEARS), 12))
    q, size = np.zeros((n, len(k))), np.where(np.isin(np.arange(1, 13), range(5, 11)), 1.0, winter)
    for y in range(YEARS[0] - spin, YEARS[-1] + 1):
        keep = np.exp(-1 / (k * (factor if y >= 2011 else 1)))
        for m in range(12):
            q = keep * q + (1 - keep) * size[m] * rng.standard_normal((n, len(k))) @ root.T
            if y >= YEARS[0]:
                out[:, :, y - YEARS[0], m] = q
    return out


def o2_anomalies():
    """Decay of single anomalies, added after a checker had asked for it. The fall of the whole winter flow also depends on a steady inflow in winter,
    the decay of an anomaly does not. An October anomaly (in m3/s) of which the share s is left in March has the time 5 / -ln(s) months.
    Anomalies that live only for weeks make this time shorter."""
    main = list(change_of_time(RATE, FIRST, SECOND, generator(21))[1].index)
    winters = np.arange(1994, 2025)                                       # named by the year of their January
    table = flow[flow.id.isin(LAKES.index)].assign(winter=lambda d: d.year + (d.month >= 9)).pivot_table(index="id", columns=["month", "winter"], values="flow")
    rows, two = [], ["07TA001", "10RA001"]                                # Lac La Martre and Back River have October and March flows, but no release time in both periods
    cases = [("flow, lakes with a release time", main, False, k) for k in ((10, 3), (9, 3), (10, 2), (10, 4), (11, 3), (11, 4), (12, 3), (12, 4))]
    cases += [("flow, with Lac La Martre and Back River", main + two, False, (10, 3)), ("logarithm of the flow, lakes with a release time", main, True, (10, 3))]
    for version, ids, log, (a, b) in cases:
        get = lambda m: table[m].reindex(index=ids, columns=winters).pipe(lambda t: np.log(t.where(t > 0)) if log else t).to_numpy()
        x, y, wait = get(a), get(b), (b - a) % 12
        x = np.where(np.isfinite(y), x, np.nan)
        for first, second in ((range(2003, 2011), range(2013, 2021)), (range(1994, 2011), range(2011, 2021)), (range(2003, 2011), range(2016, 2024)), (range(1994, 2011), range(2011, 2024)), (range(2003, 2011), range(2017, 2025)),
                              (range(2003, 2011), (2013, 2017, 2018, 2019, 2020))):
            i = [np.flatnonzero(np.isin(winters, p)) for p in (first, second)]
            sd, rng = np.sqrt(sum(np.nanvar(x[:, j], axis=1) for j in i) / 2), generator(27)
            left = [share_left(x[None][..., j], y[None][..., j], sd[None])[0] for j in i]
            k = rng.integers(0, len(ids), (N_SIM, len(ids), 1))
            draw = [share_left(x[k, m], y[k, m], sd[k[..., 0]]) for m in (rng.choice(j, (N_SIM, 1, len(j))) for j in i)]
            t, u = ([months_to_decay(v, wait) for v in w] for w in (left, draw))
            r = u[1] / u[0]
            rows.append(dict(version=version, from_month=a, to_month=b, lakes=len(ids), comparison="winters %s against %s" % tuple("%d to %d" % (p[0], p[-1]) + (" without 2014 to 2016" if len(p) == 5 else "") for p in (first, second)),
                             share_left_before=left[0], share_left_after=left[1], months_before=t[0], months_after=t[1], factor=t[1] / t[0], low=np.nanquantile(r, 0.025), high=np.nanquantile(r, 0.975), share_of_draws_with_a_factor_of_2_or_more=(r >= 2).mean()))
    TABLES["o2_decay_of_anomalies.csv"] = pd.DataFrame(rows)
    # what the same measure gives for simulated lakes with a known change
    seen, ids = rows[0]["factor"], main
    x = L.standardise(L.fill(LAKES.loc[ids]))
    root, gaps, rows = common_root(x), LAKES.loc[ids].notna().to_numpy(), []
    for text, k in (("from the fall of the winter flow", RELEASE[ids].to_numpy()), ("4.2 months in every lake", np.full(len(ids), 4.2))):
        for winter in (0.3, 1.0):
            for f in (1, 1.5, 2, 3):
                q = monthly_outflow(k, root, f, 2000, generator(28), winter)
                a, b = q[:, :, :-1, 9], q[:, :, 1:, 2]                    # October, and March of the next year: winters 1994 to 2020
                i = [np.isin(np.arange(1994, 2021), p) for p in (FIRST, SECOND)]
                sd = np.sqrt(sum(a[..., j].var(-1) for j in i) / 2)
                t = [months_to_decay(share_left(a[..., j], b[..., j], sd), 5) for j in i]
                r, m = t[1] / t[0], mean_curve(L.standardise(treat(q[..., 6:9].mean(-1), gaps)), W0)
                together = np.mean([[np.corrcoef(u[j], v[j])[0, 1] for j in range(len(ids))] for u, v in zip(a[:200], b[:200])])
                rows.append(dict(release_time_before=text, spread_of_the_winter_input=winter, true_factor=f, median_estimate=np.median(r), estimate_5=np.quantile(r, 0.05), estimate_95=np.quantile(r, 0.95),
                                 share_with_an_estimate_as_high_as_observed=L.p_upper(r, seen), share_with_an_estimate_as_low_as_observed=L.p_upper(-r, -seen), mean_rise_of_the_yearly_autocorrelation=(m[:, -1] - m[:, K0]).mean(), mean_correlation_of_october_and_march=together))
    TABLES["o2_decay_simulated.csv"] = pd.DataFrame(rows)
    u, v = (table[m].reindex(index=ids, columns=winters[winters <= 2020]).to_numpy() for m in (10, 3))
    SUMMARY["o2_mean_correlation_of_october_and_march_flow_1994_to_2020"] = np.mean([np.corrcoef(a[k], b[k])[0, 1] for a, b, k in zip(u, v, np.isfinite(u) & np.isfinite(v))])


# ---------------------------------------------------------------- O3
def reservoirs(k, root, factor, n, rng, yearly_input, storage=False, years=YEARS, turn=2011, months=SUMMER, parts=False):
    """Linear reservoirs with release times k (months) and input without memory. From the time 'turn' on, k is multiplied by factor (2011 is January 1, 2011.5 July 1).
    storage False: the outlet carries less water per metre. Level h(t) = a h(t-1) + e, the outflow is h / factor.
    storage True:  area or storage grows. Level and outflow q(t) = a q(t-1) + (1 - a) e.
    Input: one random number per month, or one per year spread over May to September. Returns yearly means over the given months.
    These are deviations from the mean. How the mean itself adjusts is left to filling().
    parts True: the water that came in before and after the turn separately, so that the second part can be made larger afterwards."""
    spin = 30
    total = 12 * (len(years) + spin)
    month, year = np.arange(total) % 12 + 1, years[0] - spin + np.arange(total) // 12
    if yearly_input:
        e = np.repeat(np.einsum("ij,njt->nit", root, rng.standard_normal((n, len(k), total // 12))), 12, axis=2) * np.isin(month, (5, 6, 7, 8, 9))
    else:
        e = np.einsum("ij,njt->nit", root, rng.standard_normal((n, len(k), total)))
    late = year + (month - 1) / 12 >= turn - 1e-9
    keep = np.exp(-1 / (k[:, None] * np.where(late, factor, 1.0)))
    if storage:
        e = e * (1 - keep) / (1 - keep[:, :1])
    q, out = np.zeros((1 + parts, n, len(k))), np.zeros((1 + parts, n, len(k), len(years)))
    for i in range(total):
        q = keep[:, i] * q
        q[int(parts and late[i])] += e[:, :, i]
        if year[i] >= years[0] and month[i] in months:
            out[..., year[i] - years[0]] += q / len(months)
    return out if parts else out[0]


def filling(k, factor, years=YEARS, turn=2011, months=SUMMER):
    """ln of the mean outflow after the outlet suddenly carries only 1 / factor of the water per metre. The outflow drops at once and comes back while
    the storage fills up to its new mean. The mean input stays the same. Yearly means over the given months, one row per lake."""
    t = 12 * (np.asarray(years) - turn)[:, None] + np.asarray(months) - 0.5
    q = 1 - (1 - 1 / factor) * np.exp(-t / (k[:, None, None] * factor))
    return np.log(np.where(t > 0, q, 1.0).mean(-1))


def growing(k, root, factor, n, rng, yearly_input, storage, begin, end, years=YEARS, months=SUMMER):
    """The same reservoirs if the release time grows evenly from the beginning of the year 'begin' to the beginning of the year 'end', and is factor times as long from then on.
    Returns the yearly outflow (deviations from the mean) and ln of the mean outflow, which falls while the storage fills up."""
    spin = 30
    total = 12 * (len(years) + spin)
    month, year = np.arange(total) % 12 + 1, years[0] - spin + np.arange(total) // 12
    if yearly_input:
        e = np.repeat(np.einsum("ij,njt->nit", root, rng.standard_normal((n, len(k), total // 12))), 12, axis=2) * np.isin(month, (5, 6, 7, 8, 9))
    else:
        e = np.einsum("ij,njt->nit", root, rng.standard_normal((n, len(k), total)))
    longer = 1 + (factor - 1) * np.clip((year + (month - 0.5) / 12 - begin) / (end - begin), 0, 1)
    keep = np.exp(-1 / (k[:, None] * longer))
    if storage:
        e = e * (1 - keep) / (1 - keep[:, :1])
    q, out, stored, mean = np.zeros((n, len(k))), np.zeros((n, len(k), len(years))), k.copy(), np.zeros((len(k), len(years)))
    for i in range(total):
        q = keep[:, i] * q + e[:, :, i]
        full = k * longer[i]                                              # storage at which the outflow equals the mean input
        stored = full + (stored - full) * keep[:, i]
        if year[i] >= years[0] and month[i] in months:
            out[..., year[i] - years[0]] += q / (1 if storage else longer[i]) / len(months)
            mean[:, year[i] - years[0]] += stored / full / len(months)
    return out, np.log(mean)


def early_spread(out, gaps):
    """Yearly spread within 2002 to 2010 of simulated records, after the treatment of the data. Root mean square over the draws, one value per lake.
    The spread of the measured outflow in ln_outflow() is taken over the same nine years."""
    return np.sqrt(treat(out, gaps)[..., (YEARS >= 2002) & (YEARS <= 2010)].var(-1, ddof=1).mean(0))


def ln_outflow(deviation, ln_mean, scale):
    """ln of the outflow of an outlet that carries less water, in the units of the simulation. deviation: outflow minus its mean. ln_mean: ln of the mean outflow (0 before the change).
    scale: units of the simulation for a change of ln outflow by 1, one value per lake. A deviation counts relative to the mean outflow of its year, which is lower while the storage fills up."""
    return deviation / np.exp(ln_mean) + ln_mean * scale[:, None]


def treat(out, gaps):
    """The treatment of the data: straight line removed, the same gaps, filled by interpolation."""
    out = out.copy()
    t = np.arange(float(out.shape[-1]))
    for j, seen in enumerate(gaps):
        line = np.column_stack([np.ones(seen.sum()), t[seen]])
        z = out[:, j][:, seen]
        z = z - z @ np.linalg.pinv(line).T @ line.T
        out[:, j] = np.stack([np.interp(t, t[seen], v) for v in z])
    return out


def common_root(x):
    val, vec = np.linalg.eigh(np.corrcoef(x))
    return vec * np.sqrt(np.clip(val, 1e-9, None))


def ln_spread(x, without=()):
    """ln of the standard deviation of 2012 to 2020 over that of 2002 to 2010, for every lake."""
    first, last = np.isin(YEARS, range(2002, 2011)), np.isin(YEARS, [y for y in range(2012, 2021) if y not in without])
    return np.log(x[..., last].std(-1) / x[..., first].std(-1))


def needed(factors, rises, target):
    """Factor at which the mean rise reaches the target, by interpolation in the logarithm of the factor. Missing if it is never reached."""
    r = np.maximum.accumulate(np.asarray(rises, float))
    return np.exp(np.interp(target, r, np.log(np.asarray(factors, float)))) if r[-1] >= target else np.nan


def at_factor(factors, values, factor):
    """Value at a given factor, by interpolation in the logarithm of the factor."""
    return np.interp(np.log(factor), np.log(np.asarray(factors, float)), np.asarray(values, float)) if np.isfinite(factor) else np.nan


def o3_slowdown(yearly_input):
    x, gaps = L.standardise(L.fill(LAKES)), LAKES.notna().to_numpy()
    c = mean_curve(x, W0)
    rise, spread = c[-1] - c[K0], ln_spread(x)
    timed = LAKES.index.isin(change_of_time(RATE, FIRST, SECOND, generator(21))[1].index)      # the lakes whose release time could be measured
    each = L.ac1(x, W0)
    rise_timed = (each[timed, -1] - each[timed, K0]).mean()
    k = RELEASE.fillna(RELEASE.median()).to_numpy()
    rows, after = [], YEARS >= 2011
    size = LAKES.loc[:, 2002:2010].std(axis=1).to_numpy()                     # yearly spread of ln outflow before the change
    scale = early_spread(reservoirs(k, common_root(x), 1.0, N_SIM, generator(299 + 50 * yearly_input), yearly_input), gaps) / size
    for i, f in enumerate(FACTORS):
        less = reservoirs(k, common_root(x), f, N_SIM, generator(300 + i + 50 * yearly_input), yearly_input)
        more = reservoirs(k, common_root(x), f, N_SIM, generator(400 + i + 50 * yearly_input), yearly_input, storage=True)
        out = less * np.where(after, 1 / f, 1.0)
        full = ln_outflow(out, filling(k, f), scale)
        for quantity, cause, y in (("level", "outlet carries less", less), ("outflow", "outlet carries less", out), ("outflow", "outlet suddenly carries less, storage fills up first", full), ("level or outflow", "storage grows", more)):
            y = treat(y, gaps)
            single, s = L.ac1(y, W0), ln_spread(y).mean(1)
            m, some = single.mean(1), single[:, timed].mean(1)
            r, r11 = m[:, -1] - m[:, K0], some[:, -1] - some[:, K0]
            rows.append(dict(quantity=quantity, cause=cause, input="one number per year, May to September" if yearly_input else "one number per month", factor=f,
                             mean_rise=r.mean(), rise_5=np.quantile(r, 0.05), rise_95=np.quantile(r, 0.95), share_of_draws_with_at_least_the_observed_rise=L.p_upper(r, rise),
                             mean_spread_ratio=np.exp(s.mean()), spread_ratio_95=np.exp(np.quantile(s, 0.95)), share_of_draws_with_at_least_the_observed_spread_ratio=L.p_upper(s, spread.mean()),
                             mean_ac1_2010=m[:, K0].mean(), mean_ac1_2020=m[:, -1].mean(), mean_rise_in_the_lakes_with_a_release_time=r11.mean(),
                             share_of_draws_with_at_least_the_observed_rise_in_these_lakes=L.p_upper(r11, rise_timed)))
    TABLES["o3_slowdown.csv"] = pd.DataFrame(rows)
    # a sudden change of the outlet at other dates, and what it does to the outflow of the first summer
    kind, rows = rows[0]["input"], []
    for i, turn in enumerate((2010.5, 2011, 2011.5, 2012, 2012.5, 2013, 2013.5)):
        since = YEARS + 0.5 >= turn - 1e-9
        for f in (1, 1.18, 1.25, 1.5, 2, 2.5, 3, 4, 5, 10):
            less = reservoirs(k, common_root(x), f, 2000, generator(900 + i + 50 * yearly_input), yearly_input, turn=turn)
            fill = filling(k, f, turn=turn)
            y = treat(ln_outflow(less * np.where(since, 1 / f, 1.0), fill, scale), gaps)
            single, s = L.ac1(y, W0), ln_spread(y).mean(1)
            up = single[..., -1] - single[..., K0]
            r = up.mean(1)
            rows.append(dict(input=kind, change_on=turn, factor=f, mean_rise=r.mean(), share_of_draws_with_at_least_the_observed_rise=L.p_upper(r, rise), mean_rise_in_the_lakes_with_a_release_time=up[:, timed].mean(),
                             share_of_draws_with_at_least_the_observed_rise_in_these_lakes=L.p_upper(up[:, timed].mean(1), rise_timed),
                             mean_spread_ratio=np.exp(s.mean()), share_with_rise_and_spread=(np.sum((r >= rise) & (s >= spread.mean())) + 1) / (len(r) + 1),
                             change_of_the_outflow_in_the_first_summer=np.expm1(fill[:, since][:, 0].mean())))
    sudden = pd.DataFrame(rows)
    TABLES["o3_sudden_change.csv"] = sudden
    # factor needed for the observed rise, in all lakes and in the lakes with a measured release time
    rows, slow = [], TABLES["o3_slowdown.csv"]
    cases = [(cause, g) for (quantity, cause), g in slow.groupby(["quantity", "cause"], sort=False) if quantity != "level"] + [("sudden change on %s" % turn, g) for turn, g in sudden.groupby("change_on")]
    for cause, g in cases:
        rows.append(dict(input=kind, cause=cause, factor_needed_for_all_lakes=needed(g.factor, g.mean_rise, rise), spread_ratio_at_this_factor=at_factor(g.factor, g.mean_spread_ratio, needed(g.factor, g.mean_rise, rise)),
                         factor_needed_for_the_lakes_with_a_release_time=needed(g.factor, g.mean_rise_in_the_lakes_with_a_release_time, rise_timed),
                         factor_needed_for_half_the_rise_of_these_lakes=needed(g.factor, g.mean_rise_in_the_lakes_with_a_release_time, rise_timed / 2),
                         rise_at_a_factor_of_1_18_in_the_lakes_with_a_release_time=at_factor(g.factor, g.mean_rise_in_the_lakes_with_a_release_time, 1.18),
                         rise_at_a_factor_of_2=g[g.factor == 2].mean_rise.iloc[0], rise_at_a_factor_of_2_in_the_lakes_with_a_release_time=g[g.factor == 2].mean_rise_in_the_lakes_with_a_release_time.iloc[0],
                         rise_at_a_factor_of_1_5_in_the_lakes_with_a_release_time=g[g.factor == 1.5].mean_rise_in_the_lakes_with_a_release_time.iloc[0]))
    TABLES["o3_needed.csv"] = pd.DataFrame(rows)
    # the same if the size of the input may change as well: after 2010 the input is multiplied by 'larger'
    rows = []
    for i, f in enumerate((1, 1.5, 2, 3, 5, 10)):
        for j, cause in enumerate(("outlet carries less", "storage grows", "outlet suddenly carries less, storage fills up first")):
            early, late = reservoirs(k, common_root(x), f, N_SIM, generator(500 + i + 10 * j + 50 * yearly_input), yearly_input, storage=j == 1, parts=True)
            for larger in (1, 1.25, 1.5, 1.75, 2, 2.5, 3):
                y = treat(ln_outflow((early + larger * late) * np.where(after & (j != 1), 1 / f, 1.0), filling(k, f) if j == 2 else np.zeros((len(k), len(YEARS))), scale), gaps)
                m, s = mean_curve(y, W0), ln_spread(y).mean(1)
                r = m[:, -1] - m[:, K0]
                rows.append(dict(cause=cause, input=kind, factor=f, input_larger_by=larger,
                                 mean_rise=r.mean(), mean_spread_ratio=np.exp(s.mean()), share_with_at_least_the_observed_rise=L.p_upper(r, rise), share_with_at_least_the_observed_spread_ratio=L.p_upper(s, spread.mean()),
                                 share_with_both=(np.sum((r >= rise) & (s >= spread.mean())) + 1) / (len(r) + 1)))
    TABLES["o3_free_input.csv"] = pd.DataFrame(rows)
    calm = ln_spread(x, (2013, 2014, 2015))
    own = LAKES.where(LAKES.notna())
    own = np.log(own.loc[:, 2012:2020].std(axis=1, ddof=0) / own.loc[:, 2002:2010].std(axis=1, ddof=0))          # measured years only
    SUMMARY["o3_spread_with_measured_years_only"] = dict(spread_ratio=np.exp(own.mean()), lakes_with_larger_spread=int((own > 0).sum()))
    # outflow of single summers against the mean of 1993 to 2010, no trend removed. A sudden change of the outlet would show here
    d = flow[flow.id.isin(LAKES.index) & flow.month.isin(SUMMER) & flow.year.between(1993, 2020) & (flow.flow > 0)].assign(q=lambda v: np.log(v.flow))
    d["q"] -= d.set_index(["id", "month"]).index.map(d[d.year <= 2010].groupby(["id", "month"]).q.mean())
    d = d.groupby(["id", "year"]).q.mean().unstack().mean()
    SUMMARY["o3_outflow_against_1993_to_2010"] = {**{str(y): np.expm1(d[y]) for y in range(2010, 2021)}, "spread of ln outflow over the years 1993 to 2010": d.loc[:2010].std()}
    SUMMARY["o3"] = dict(observed_spread_ratio_without_2013_to_2015=np.exp(calm.mean()), lakes_with_larger_spread_without_2013_to_2015=int((calm > 0).sum()), observed_rise=rise, observed_ac1_2010=c[K0], observed_ac1_2020=c[-1], observed_spread_ratio=np.exp(spread.mean()), lakes_with_larger_spread=int((spread > 0).sum()), lakes=len(x), median_release_months=np.median(k))


def o3_growing(yearly_input):
    """A release time that grows evenly over three, five or ten years, as thaw would do it. If the outlet carries less water per metre, the storage has to fill up."""
    x, gaps = L.standardise(L.fill(LAKES)), LAKES.notna().to_numpy()
    rise = np.subtract(*mean_curve(x, W0)[[-1, K0]])
    timed = LAKES.index.isin(change_of_time(RATE, FIRST, SECOND, generator(21))[1].index)
    rise_timed = np.subtract(*L.ac1(x, W0)[timed][:, [-1, K0]].mean(0))
    spread, k = ln_spread(x).mean(), RELEASE.fillna(RELEASE.median()).to_numpy()
    kind, rows, more, n = "one number per year, May to September" if yearly_input else "one number per month", [], [], 2000
    scale = early_spread(reservoirs(k, common_root(x), 1.0, N_SIM, generator(299 + 50 * yearly_input), yearly_input), gaps) / LAKES.loc[:, 2002:2010].std(axis=1).to_numpy()
    cases = [(b, b + years) for years in (3, 5) for b in range(2008, 2013)] + [(2011, 2021)] + [(b, b + 10) for b in (2004, 2006, 2008)]
    grown = lambda b, e, winters: np.mean([np.clip((y + (m - 0.5) / 12 - b) / (e - b), 0, 1) for y in winters for m in range(1, 5)])
    for j, cause in enumerate(("outlet carries less, storage fills up", "storage grows")):
        for c, (begin, end) in enumerate(cases):
            first, last = grown(begin, end, FIRST), grown(begin, end, SECOND)                           # part of the growth in the winters of the two periods of O2
            allowed = 0.18 / (last - 1.18 * first)                                                      # growth for which the winters 2013 to 2020 fall 1.18 times as slowly as those of 2003 to 2010
            for i, f in enumerate((1, 1 + allowed, 1.5, 2, 3, 4, 6, 10, 20)):
                y, mean = growing(k, common_root(x), f, n, generator(2000 + i + 10 * c + 200 * j + 500 * yearly_input), yearly_input, j == 1, begin, end)
                y = treat(y if j else ln_outflow(y, mean, scale), gaps)
                single, s = L.ac1(y, W0), ln_spread(y).mean(1)
                up = single[..., -1] - single[..., K0]
                r, r11 = up.mean(1), up[:, timed].mean(1)
                rows.append(dict(cause=cause, input=kind, grows_from=begin, grows_to=end, factor="1.18 in the winters of the test" if i == 1 else "%g" % f, factor_at_the_end=f, factor_between_the_winters_of_the_test=(1 + (f - 1) * last) / (1 + (f - 1) * first),
                                 mean_rise=r.mean(), share_of_draws_with_at_least_the_observed_rise=L.p_upper(r, rise), mean_rise_in_the_lakes_with_a_release_time=r11.mean(),
                                 share_of_draws_with_at_least_the_observed_rise_in_these_lakes=L.p_upper(r11, rise_timed), mean_spread_ratio=np.exp(s.mean()), share_with_rise_and_spread=(np.sum((r >= rise) & (s >= spread)) + 1) / (n + 1)))
            g = pd.DataFrame([r for r in rows[-9:] if not r["factor"].startswith("1.18")])
            at = lambda f: g[g.factor_at_the_end == f].iloc[0]
            more.append(dict(input=kind, cause="release time grows from %d to %d, %s" % (begin, end, cause), factor_needed_for_all_lakes=needed(g.factor_at_the_end, g.mean_rise, rise),
                             spread_ratio_at_this_factor=at_factor(g.factor_at_the_end, g.mean_spread_ratio, needed(g.factor_at_the_end, g.mean_rise, rise)),
                             factor_needed_for_the_lakes_with_a_release_time=needed(g.factor_at_the_end, g.mean_rise_in_the_lakes_with_a_release_time, rise_timed),
                             factor_needed_for_half_the_rise_of_these_lakes=needed(g.factor_at_the_end, g.mean_rise_in_the_lakes_with_a_release_time, rise_timed / 2),
                             rise_at_a_factor_of_1_18_in_the_lakes_with_a_release_time=at_factor(g.factor_at_the_end, g.mean_rise_in_the_lakes_with_a_release_time, 1.18),
                             factor_between_the_winters_of_the_test_that_belongs_to_it=at_factor(g.factor_at_the_end, g.factor_between_the_winters_of_the_test, needed(g.factor_at_the_end, g.mean_rise_in_the_lakes_with_a_release_time, rise_timed)),
                             rise_at_a_factor_of_2=at(2).mean_rise, rise_at_a_factor_of_2_in_the_lakes_with_a_release_time=at(2).mean_rise_in_the_lakes_with_a_release_time,
                             rise_at_a_factor_of_1_5_in_the_lakes_with_a_release_time=at(1.5).mean_rise_in_the_lakes_with_a_release_time))
    TABLES["o3_growing_release_time.csv"], TABLES["o3_needed.csv"] = pd.DataFrame(rows), pd.DataFrame(more)


def o3_short(yearly_input, months=4.2, seen=1.49):
    """The second measure of the recovery, the decay of single anomalies, gives a shorter time (4.2 months) and a factor of 1.49. Which rise belongs to this factor, and which factor would the
    observed rise need, if all lakes had this shorter time? An outlet that carries less water, change suddenly or over 3 to 5 years. Added after a checker had asked for it."""
    x, gaps = L.standardise(L.fill(LAKES)), LAKES.notna().to_numpy()
    timed = LAKES.index.isin(change_of_time(RATE, FIRST, SECOND, generator(21))[1].index)
    rise_timed = np.subtract(*L.ac1(x, W0)[timed][:, [-1, K0]].mean(0))
    k, root, n, rows = np.full(len(x), months), common_root(x), 2000, []
    kind = "one number per year, May to September" if yearly_input else "one number per month"
    scale = early_spread(reservoirs(k, root, 1.0, N_SIM, generator(298 + 50 * yearly_input), yearly_input), gaps) / LAKES.loc[:, 2002:2010].std(axis=1).to_numpy()
    factors = (1, 1.25, seen, 2, 2.5, 3, 4, 6, 10)
    for c, (begin, end) in enumerate([(t, t) for t in (2010.5, 2011, 2011.5, 2012, 2012.5, 2013, 2013.5)] + [(b, b + years) for years in (3, 5) for b in range(2008, 2013)]):
        up = []
        for i, f in enumerate(factors):
            rng = generator(3000 + i + 10 * c + 500 * yearly_input)
            if begin == end:
                y = ln_outflow(reservoirs(k, root, f, n, rng, yearly_input, turn=begin) * np.where(YEARS + 0.5 >= begin - 1e-9, 1 / f, 1.0), filling(k, f, turn=begin), scale)
            else:
                y = ln_outflow(*growing(k, root, f, n, rng, yearly_input, False, begin, end), scale)
            each = L.ac1(treat(y, gaps), W0)[:, timed].mean((0, 1))
            up.append(each[-1] - each[K0])
        rows.append(dict(input=kind, release_time_months=months, change="sudden" if begin == end else "over %d years" % (end - begin), change_from=begin, change_to=end, factor_needed_for_the_lakes_with_a_release_time=needed(factors, up, rise_timed),
                         rise_at_a_factor_of_1_49=up[2], share_of_the_observed_rise_at_1_49=up[2] / rise_timed, rise_at_a_factor_of_2=up[3]))
    TABLES["o3_shorter_release_time.csv"] = pd.DataFrame(rows)


def o3_monthly():
    o3_slowdown(False)


def o3_yearly():
    o3_slowdown(True)


# ---------------------------------------------------------------- O4
def o4_input():
    """x(t) = phi x(t-1) + input(t), phi = exp(-12 months / release time). This takes the release time as constant, so it needs the result of O2."""
    x = L.standardise(L.fill(LAKES))
    put = x[:, 1:] - np.exp(-12 / RELEASE.fillna(RELEASE.median()).to_numpy())[:, None] * x[:, :-1]
    rng, rows = generator(4), []
    null = L.surrogate(put, rng, L.draws(put))
    for w in WINDOWS:
        ends = YEARS[1:][w - 1:]
        c, n = mean_curve(put, w), np.concatenate([mean_curve(part, w) for part in np.array_split(null, 8)])
        o, s = L.curve_stats(c, ends), L.curve_stats(n, ends)
        rows.append(dict(test="yearly input", window=w, value_2010=c[ends == 2010][0], value_2020=c[-1], rise=o["rise"], p_rise=L.p_upper(s["rise"], o["rise"]), shift=o["shift"], p_shift=L.p_upper(s["shift"], o["shift"])))
        if w == W0:
            curves.extend(dict(series="yearly input, permafrost", lakes=len(x), window=w, end_year=int(y), ac1=v) for y, v in zip(ends, c))
    ends = YEARS[W0 - 1:]
    for label, years in (("all years", []), ("2020 set to the mean of each lake", [2020]), ("2014 set to the mean", [2014]), ("2013 to 2015 set to the mean", [2013, 2014, 2015])):
        y = x.copy()
        y[:, np.isin(YEARS, years)] = 0
        c = mean_curve(y, W0)
        rows.append(dict(test="outflow, " + label, window=W0, value_2010=c[ends == 2010][0], value_2020=c[-1], rise=c[-1] - c[ends == 2010][0]))
    others = (x.sum(0) - x) / (len(x) - 1)
    c = mean_curve(x - (x * others).sum(1, keepdims=True) / (others ** 2).sum(1, keepdims=True) * others, W0)
    rows.append(dict(test="outflow, signal common to the lakes removed", window=W0, value_2010=c[ends == 2010][0], value_2020=c[-1], rise=c[-1] - c[ends == 2010][0]))
    TABLES["o4_input.csv"] = pd.DataFrame(rows)


# ---------------------------------------------------------------- O5
def lakes_in_window(seen, w):
    """A lake counts in a window only if at most two of its years are missing."""
    return np.stack([seen[:, i:i + w].sum(1) for i in range(seen.shape[1] - w + 1)], 1) >= w - 2


def observed_curve(x, seen, w):
    return np.nanmean(np.where(lakes_in_window(seen, w), L.ac1(x, w), np.nan), axis=-2)


def quickest_rise(c, span=10):
    """Largest rise from any value to a later one at most 'span' years ahead, with its first and last position."""
    return max(((c[..., j] - c[..., i]).max(), i, j) for i in range(c.shape[-1]) for j in range(i + 1, min(i + span, c.shape[-1] - 1) + 1))


def o5_long(season, months, first, need):
    years, rows = np.arange(first, 2024), []
    q = choose(yearly_flow(months, first, 2023, need), GROUPS["permafrost"])
    x, seen = L.standardise(L.fill(q)), q.notna().to_numpy()
    TABLES["o5_yearly_means.csv"] = pd.DataFrame(dict(season=season, first_year=first, lakes=len(x), year=years, mean_outflow_anomaly=np.nanmean(np.where(seen, x, np.nan), axis=0)))
    sim, by_month = (treat(reservoirs(RELEASE.reindex(q.index).fillna(RELEASE.median()).to_numpy(), common_root(x), 1.0, 2000, generator(k), yearly, years=years, months=months), seen) for k, yearly in ((5, True), (6, False)))
    for w in (9, 12, 15):
        ends = years[w - 1:]
        c = pd.Series(observed_curve(x, seen, w), ends)
        n, n2 = observed_curve(sim, seen, w), observed_curve(by_month, seen, w)
        change = (c - c.shift(10)).dropna()
        earlier, before = change.loc[:2010], c.loc[:2009].dropna()
        swing, i, j = quickest_rise(before.to_numpy())
        counted = lakes_in_window(seen, w)
        single = np.where(counted, L.ac1(x, w), np.nan)
        u, z = (list(ends).index(int(before.index[m])) for m in (i, j))
        same, now = counted[:, u] & counted[:, z], c[2020] - c[2010]
        ten = np.stack([n[:, m + 10] - n[:, m] for m in range(n.shape[1] - 10)], 1)
        recent = c.loc[2010:]
        last, i2, j2 = quickest_rise(recent.to_numpy())
        rows.append(dict(season=season, first_year=first, lakes=len(x), window=w, rise_2010_2020=now, largest_earlier_10_year_rise=earlier.max(), it_ended_in=int(earlier.idxmax()),
                         rise_to_2020_from_the_lowest_of_the_ten_years_before=c[2020] - c.loc[2010:2019].min(), largest_earlier_rise_within_10_years=swing, it_ran_from=int(before.index[i]), it_ran_to=int(before.index[j]),
                         largest_rise_within_10_years_since_2010=last, it_runs_from=int(recent.index[i2]), it_runs_to=int(recent.index[j2]), largest_10_year_rise_of_the_whole_record=change.max(), this_one_ended_in=int(change.idxmax()),
                         constant_recovery_share_with_a_10_year_rise_as_large_as_the_largest_anywhere=L.p_upper(ten.max(1), change.max()),
                         lakes_in_both_windows=int(same.sum()), the_same_rise_with_only_these_lakes=(single[same, z] - single[same, u]).mean(), fewest_lakes_in_a_window=int(counted.sum(0).min()),
                         constant_recovery_share_with_such_a_rise_from_2010_to_2020=L.p_upper(ten[:, list(ends).index(2010)], now), constant_recovery_share_with_such_a_10_year_rise_anywhere=L.p_upper(ten.max(1), now),
                         value_2010=c[2010], lowest_value=c.min(), lowest_in=int(c.idxmin()), value_2020=c[2020], value_2023=c[2023], mean_before_2010=c.loc[:2009].mean(), highest_before_2010=c.loc[:2009].max(), highest_before_2010_in=int(c.loc[:2009].idxmax()), highest_since_2010=recent.max(), highest_since_2010_in=int(recent.idxmax()),
                         share_of_earlier_values_at_least_as_high_as_2020=(c.loc[:2009] >= c[2020]).mean(), share_of_earlier_values_as_low_as_2010=(c.loc[:2009] <= c[2010]).mean(),
                         constant_recovery_share_with_a_value_as_low_as_2010=L.p_upper(-n[:, list(ends).index(2010)], -c[2010]), constant_recovery_share_with_a_value_as_low_as_2010_monthly_input=L.p_upper(-n2[:, list(ends).index(2010)], -c[2010]), constant_recovery_share_with_such_a_low_in_some_window=L.p_upper(-n.min(1), -c[2010]),
                         constant_recovery_share_with_such_a_low_in_some_window_monthly_input=L.p_upper(-n2.min(1), -c[2010]), expected_mean_monthly_input=n2.mean(),
                         constant_recovery_share_with_a_value_as_high_as_2020=L.p_upper(n[:, list(ends).index(2020)], c[2020]), expected_mean=n.mean(), expected_5=np.quantile(n, 0.05), expected_95=np.quantile(n, 0.95)))
        curves.extend(dict(series="outflow from %d, permafrost%s" % (first, "" if months == SUMMER else ", June to October"), lakes=len(x), window=w, end_year=int(y), ac1=v) for y, v in c.items())
    TABLES["o5_long_record.csv"] = pd.DataFrame(rows)


# ---------------------------------------------------------------- O6
def carry_over(y, river, boot=None, last_year=True):
    """Outflow of a year = b x own value of the last year + c x rivers this year + d x rivers last year (this term can be left out), one fit for 1994 to 2010
    and one for 2011 to 2020, all lakes together. y and river: draws x lakes x years. boot: positions of the years of each period, to resample them.
    Returns draws x periods x (b, c, d)."""
    first = int(np.argmax(YEARS[1:] == 2011))
    out = []
    for k, z in enumerate((np.arange(first), np.arange(first, len(YEARS) - 1))):
        z = z if boot is None else boot[k]
        g = np.stack([v[:, :, z].reshape(len(y), -1) for v in (y[:, :, :-1], river[:, :, 1:], river[:, :, :-1])[:2 + last_year]], -1)
        t = y[:, :, 1:][:, :, z].reshape(len(y), -1, 1)
        g, t = g - g.mean(1, keepdims=True), t - t.mean(1, keepdims=True)
        out.append(np.linalg.solve(g.transpose(0, 2, 1) @ g, g.transpose(0, 2, 1) @ t)[..., 0])
    return np.stack(out, 1)


def rise_each(v, w=W0):
    """Change of the autocorrelation from the window that ends in 2010 to the one that ends in 2020, for every series."""
    k = 2010 - YEARS[w - 1]
    return L.ac1(v[..., -w:], w)[..., 0] - L.ac1(v[..., k:k + w], w)[..., 0]


def river_data():
    """Natural lake outlets and natural rivers with complete summers, their distances in km, and the release times of the rivers.
    A river may carry the water of a lake if its station number has the same first three characters and its basin is not smaller."""
    river, table = pd.read_csv(DATA / "hydat_rivers.csv").set_index("id"), pd.read_csv(DATA / "hydat_rivers_monthly.csv.gz")
    a, b = yearly_flow(SUMMER, 1993, 2020, 25), yearly_flow(SUMMER, 1993, 2020, 25, flow=table)
    a = choose(a, natural)
    river = river.loc[b.index]
    place = lambda d: np.radians(d[["lat", "lon"]].to_numpy())
    p, q = place(station.loc[a.index]), place(river)
    km = 6371 * np.arccos(np.clip(np.sin(p[:, :1]) * np.sin(q[:, 0]) + np.cos(p[:, :1]) * np.cos(q[:, 0]) * np.cos(p[:, 1:] - q[:, 1]), -1, 1))
    below = np.array([[i[:3] == j[:3] and not river.basin_km2[j] < station.basin_km2[i] for j in b.index] for i in a.index])
    cold = frozen.reindex(a.index).to_numpy(bool)
    # as planned, a winter in which the flow stops counts as emptied storage
    rate = winter_rates(WINTER["December to April"], table, np.inf)[0].reindex(index=b.index, columns=range(1994, 2021)).median(axis=1)
    river["release_months"] = 1 / rate.where(rate > FLOOR)
    river["permafrost"], river["at_the_outlet_of_a_lake"] = river.cont + river.disc > 0.5, river.km_to_lake_outlet < 10
    river["km_to_the_nearest_lake_of_the_main_test"], river["may_carry_water_of_such_a_lake"] = km[cold].min(0), below[cold].any(0)
    river["rise"] = rise_each(L.standardise(L.fill(b)))
    return a, river, table, km, below, cold


def o6_rivers():
    """Rivers whose name does not say that they are lake outlets show the water input more directly than lake outflow does. Groups of rivers, for the months
    of the lakes, the planned months (May to September) and others. Same years and treatment as for the lakes."""
    a, river, table, km, below, cold = river_data()
    TABLES["o6_single_rivers.csv"] = river[["name", "lat", "lon", "basin_km2", "rise", "permafrost", "release_months", "km_to_lake_outlet", "lake_km2", "km_to_the_nearest_lake_of_the_main_test", "may_carry_water_of_such_a_lake"]].reset_index()
    river["near"], river["east"], river["free"] = river.km_to_the_nearest_lake_of_the_main_test < 300, river.lon > -118, ~river.at_the_outlet_of_a_lake & ~river.may_carry_water_of_such_a_lake
    may = tuple(range(5, 10))
    rows = []
    for label, months, planned in (("July to September", SUMMER, False), ("May to September", may, False), ("May to September", may, True), ("July to September", SUMMER, True), ("June to September", (6, 7, 8, 9), False),
                                   ("June to October", LONG_SUMMER, False), ("July and August", (7, 8), False), ("August and September", (8, 9), False), ("July to October", (7, 8, 9, 10), False),
                                   ("August to October", (8, 9, 10), False), ("whole year", tuple(range(1, 13)), False)):
        rng, main = generator(60), months == SUMMER and not planned
        c = yearly_flow(months, 1993, 2020, 25, flow=table, mean_first=planned)
        c = c[c.index.isin(river.index)]
        v = river.loc[c.index]
        z, ice, quick, soon = L.standardise(L.fill(c)), v.permafrost, v.release_months < 3, v.release_months < 6
        sets = [("rivers, permafrost", ice), ("rivers, permafrost, near the lakes", ice & v.near), ("rivers, permafrost, near the lakes, release time below 3 months", ice & v.near & quick),
                ("rivers, permafrost, release time below 3 months", ice & quick), ("rivers, permafrost, near the lakes, release time below 6 months", ice & v.near & soon),
                ("rivers, permafrost, near the lakes, east of 118 W", ice & v.near & v.east), ("rivers, permafrost, near the lakes, east of 118 W, not at or below a lake", ice & v.near & v.east & v.free),
                ("rivers, permafrost, near the lakes, west of 118 W", ice & v.near & ~v.east), ("rivers, permafrost, farther than 300 km", ice & ~v.near)]
        if months == SUMMER:
            sets += [("rivers, little or no permafrost", ~ice), ("rivers, little or no permafrost, not at the outlet of a lake", ~ice & ~v.at_the_outlet_of_a_lake)]
        sets = [(name, z[k.to_numpy(bool)]) for name, k in sets]
        y = choose(yearly_flow(months, 1993, 2020, 25, mean_first=planned), GROUPS["permafrost"])
        right = (station.lon.loc[y.index] > -118).to_numpy()
        y = L.standardise(L.fill(y))
        for name, v in sets + [("lakes of the main test, east of 118 W", y[right]), ("lakes of the main test, west of 118 W", y[~right])]:
            if not len(v):
                rows.append(dict(months=label, yearly_value="logarithm of the mean flow" if planned else "mean of the logarithms of the monthly flows", group=name, stations=0))
                continue
            null = [L.surrogate(v, rng, 250) for _ in range(80 if main else 16)]
            for w in WINDOWS if main and len(v) <= 40 else (W0,):
                rise = rise_each(v, w)
                rows.append(dict(months=label, yearly_value="logarithm of the mean flow" if planned else "mean of the logarithms of the monthly flows", group=name, stations=len(v), window=w,
                                 rise=rise.mean(), stations_up=int((rise > 0).sum()), p_rise=L.p_upper(np.concatenate([rise_each(n, w).mean(1) for n in null]), rise.mean())))
    TABLES["o6_river_groups.csv"] = pd.DataFrame(rows).astype(dict(window="Int64"))
    # the line at 118 W was chosen after a look at the results. How often does chance give as much at the best of 17 lines from 126 to 110 W?
    v = river[river.permafrost & river.near]
    z, lines = L.standardise(L.fill(yearly_flow(SUMMER, 1993, 2020, 25, flow=table).loc[v.index])), np.arange(-126, -109)
    side = np.stack([v.lon > x for x in lines]).astype(float)
    part = np.concatenate([side, 1 - side]) / np.concatenate([side, 1 - side]).sum(1, keepdims=True)
    seen, null = part @ rise_each(z), np.concatenate([rise_each(L.surrogate(z, generator(1000 + i), 250)) for i in range(80)]) @ part.T
    score, best = (seen - null.mean(0)) / null.std(0), (null - null.mean(0)) / null.std(0)
    k, m = int(np.argmax(lines == -118)), len(lines)
    p, gap = [L.p_upper(null[:, i], seen[i]) for i in range(2 * m)], null[:, k] - null[:, m + k]
    SUMMARY["o6_line_at_118_W"] = dict(p_east=p[k], lines=m, lines_with_p_east_below_0_05=int(np.sum(np.array(p[:m]) < 0.05)), p_east_corrected_for_the_choice_of_the_line=L.p_upper(best[:, :m].max(1), score[k]),
                                       p_east_corrected_for_the_choice_of_line_and_side=L.p_upper(best.max(1), score[k]), east_minus_west=seen[k] - seen[m + k], p_east_minus_west=L.p_upper(gap, seen[k] - seen[m + k]),
                                       p_east_minus_west_two_sided=L.p_upper(np.abs(gap), abs(seen[k] - seen[m + k])))
    # the 17 lines give few different divisions of the rivers. The same with every possible division
    order = np.sort(v.lon.to_numpy())
    middle = (order[1:] + order[:-1]) / 2
    SUMMARY["o6_line_at_118_W"]["different_divisions_by_these_lines"] = len(np.unique(side, axis=0))
    for text, least in (("all_divisions", 1), ("divisions_with_3_or_more_rivers_on_each_side", 3)):
        side = np.stack([v.lon > x for x in middle if min((order > x).sum(), (order < x).sum()) >= least]).astype(float)
        part = np.concatenate([side, 1 - side]) / np.concatenate([side, 1 - side]).sum(1, keepdims=True)
        whole = np.concatenate([rise_each(L.surrogate(z, generator(1000 + i), 250)) for i in range(80)]) @ part.T
        best, m = (whole - whole.mean(0)) / whole.std(0), len(side)
        k = int(np.argmax((side == (v.lon > -118).to_numpy()).all(1)))
        score = ((part @ rise_each(z)) - whole.mean(0)) / whole.std(0)
        SUMMARY["o6_line_at_118_W"].update({text: m, text + "_with_p_east_below_0_05": sum(L.p_upper(whole[:, i], (part @ rise_each(z))[i]) < 0.05 for i in range(m)),
                                            text + "_p_east_corrected": L.p_upper(best[:, :m].max(1), score[k]), text + "_p_east_corrected_for_the_side_too": L.p_upper(best.max(1), score[k])})
    SUMMARY["o6_rivers_at_the_outlet_of_a_lake"] = dict(rivers=len(river), within_5_km=int((river.km_to_lake_outlet < 5).sum()), within_10_km=int(river.at_the_outlet_of_a_lake.sum()))
    # did the release time of these rivers change? Same periods and same rule as for the lake outlets
    rows = []
    for season, months in WINTER.items():
        rate = winter_rates(months, table)[0].reindex(river.index)
        for name, k in (("rivers, permafrost", river.permafrost), ("rivers, permafrost, near the lakes", river.permafrost & river.near), ("rivers, permafrost, near the lakes, east of 118 W", river.permafrost & river.near & river.east),
                        ("rivers, permafrost, near the lakes, west of 118 W", river.permafrost & river.near & ~river.east)):
            rows.append(dict(group=name, winter=season, comparison="winters 2003 to 2010 against 2013 to 2020", **change_of_time(rate[k], FIRST, SECOND, generator(65))[0]))
    TABLES["o6_river_release.csv"] = pd.DataFrame(rows)


def o6_lakes_and_rivers():
    """Lake by lake: do lakes rise where the rivers around them rise (planned test), and how much of an anomaly does a lake keep from the last year if the rivers are the measured input."""
    a, river, table, km, below, cold = river_data()
    b = yearly_flow(SUMMER, 1993, 2020, 25, flow=table).loc[river.index]
    x, r = L.standardise(L.fill(a)), L.standardise(L.fill(b))
    up, great = rise_each(x), (a.index == "10JC003")
    time = RELEASE.reindex(a.index).fillna(RELEASE.median()).to_numpy()
    # lakes and rivers with constant persistence. All series get the same random phases, so lakes and rivers share their weather
    both = np.concatenate([x, r])
    null = np.concatenate([rise_each(L.surrogate(both, generator(670 + i), 250)) for i in range(4 * N_SIM // 250)])
    rows, single = [], station.loc[a.index, ["name", "lat", "lon"]].assign(permafrost=cold, rise=up)
    match = lambda u, v: (L.standardise(u) * L.standardise(v)).mean(-1)
    for d in (300, 200, 400):
        for which, allowed in (("all", True), ("without stations at the outlet of a lake", ~river.at_the_outlet_of_a_lake.to_numpy())):
            use = (km < d) & ~below & allowed
            share = use / np.maximum(use.sum(1, keepdims=True), 1)
            if which == "all":
                single["rivers_within_%d_km" % d], single["mean_rise_of_rivers_within_%d_km" % d] = use.sum(1), np.where(use.any(1), share @ river.rise.to_numpy(), np.nan)
            for group, g in (("permafrost", cold), ("permafrost, without Great Bear Lake", cold & ~great), ("little or no permafrost", ~cold), ("all", cold | True)):
                k = np.flatnonzero(g & use.any(1))
                m, around, rng = up[k], (share @ river.rise.to_numpy())[k], generator(61)
                c, lake, stream = match(m, around), null[:, k], null[:, len(x):] @ share[k].T
                shuffled = match(m[np.argsort(rng.random((N_SIM * 5, len(k))), axis=1)], around)
                lo, hi = interval(m - around, rng)
                apart, shared = match(lake, np.roll(stream, 1, 0)), match(lake, stream)
                row = dict(lakes_group=group, rivers=which, distance_km=d, lakes=len(k), lakes_that_share_a_river=int(sum((use[i] & use[np.setdiff1d(k, i)].any(0)).any() for i in k)), median_rivers_per_lake=np.median(use[k].sum(1)),
                           rise_lakes=m.mean(), rise_rivers=around.mean(), lakes_minus_rivers=(m - around).mean(), low=lo, high=hi, correlation_lake_by_lake=c, p_correlation=L.p_upper(shuffled, c),
                           p_if_neighbours_share_rivers=L.p_upper(apart, c), mean_correlation_if_only_the_weather_is_shared=shared.mean(), p_if_the_weather_is_shared=L.p_upper(shared, c))
                y, w = x[k][None], L.standardise(np.array([r[use[i]].mean(0) for i in k]))[None]
                row["same_year_correlation"] = np.mean([np.corrcoef(u, v)[0, 1] for u, v in zip(y[0], w[0])])
                for name, last in (("", True), ("_without_the_rivers_of_the_last_year", False)):
                    fit = carry_over(y, w, last_year=last)[0]
                    more = np.concatenate([carry_over(y, w, [s[rng.integers(0, len(s), len(s))] for s in (np.arange(17), np.arange(17, 27))], last) for _ in range(1000)])
                    more = np.quantile(more[:, 1, 0] - more[:, 0, 0], [0.025, 0.975])
                    row.update({"carry_over_before" + name: fit[0, 0], "carry_over_after" + name: fit[1, 0], "change_of_carry_over" + name: fit[1, 0] - fit[0, 0], "change_low" + name: more[0], "change_high" + name: more[1]})
                if group == "permafrost" and which == "all":
                    # the same fit for simulated lakes whose storage is always in balance. Rivers are the input plus noise, so that they agree with the outflow as well as the real ones
                    root = common_root(x[k])
                    for f in (1, 2):
                        keep = [np.exp(-12 / (time[k] * h)) for h in (1, f)]
                        part = np.minimum(1, row["same_year_correlation"] / np.sqrt(1 - keep[0] ** 2))[:, None]
                        put, noise = (np.einsum("ij,njt->nit", root, generator(62 + f).standard_normal((N_SIM, len(k), 2 * (len(YEARS) + 30)))[..., s::2]) for s in (0, 1))
                        z, out = np.zeros((N_SIM, len(k))), []
                        for t in range(put.shape[-1]):
                            z = keep[int(t - 30 >= np.argmax(YEARS == 2011))] * z + put[:, :, t]
                            out.append(z)
                        gaps = a.notna().to_numpy()[k]
                        fit = carry_over(*[L.standardise(treat(v[:, :, 30:], gaps)) for v in (np.stack(out, -1), part * put + np.sqrt(1 - part ** 2) * noise)])
                        change = fit[:, 1, 0] - fit[:, 0, 0]
                        name = "constant_release_time" if f == 1 else "doubled_release_time"
                        row["expected_change_with_" + name], row["share_of_draws_at_or_below_the_observed_change_with_" + name] = change.mean(), L.p_upper(-change, -row["change_of_carry_over"])
                rows.append(row)
    TABLES["o6_lakes_and_rivers.csv"], TABLES["o6_single_lakes.csv"] = pd.DataFrame(rows), single.reset_index()
    # the planned test once more with the logarithm of the mean flow as yearly value of the rivers (the value of plan C)
    other = yearly_flow(SUMMER, 1993, 2020, 25, flow=table, mean_first=True)
    here = river.index.isin(other.index)
    rise = np.full(len(river), np.nan)
    rise[here] = rise_each(L.standardise(L.fill(other.loc[river.index[here]])))
    use = (km < 300) & ~below & here
    k = np.flatnonzero(~cold & use.any(1))
    around = np.array([rise[use[i]].mean() for i in k])
    c = match(up[k], around)
    SUMMARY["o6_planned_test_with_the_logarithm_of_the_mean_flow"] = dict(lakes=len(k), correlation=c, p=L.p_upper(match(up[k][np.argsort(generator(61).random((N_SIM * 5, len(k))), axis=1)], around), c))


# ---------------------------------------------------------------- O8
def o8_to_2024():
    """The main test and the two tests of the recovery once more, with the summers of 2021 to 2024, which HYDAT already has. Added after the results were known.
    The window 2016 to 2024 shares no year with the dry years 2013 to 2015."""
    years, rows = np.arange(1993, 2025), []
    ends, main = list(years[W0 - 1:]), change_of_time(RATE, FIRST, SECOND, generator(21))[1].index
    a = yearly_flow(SUMMER, 1993, 2024, 25).reindex(LAKES.index)
    for k, (label, ids) in enumerate((("lakes of the main test", LAKES.index), ("lakes with a release time", main))):
        q = a.loc[ids]
        x = L.standardise(L.fill(q))
        each, null = L.ac1(x, W0), np.concatenate([mean_curve(part, W0) for part in np.array_split(L.surrogate(x, generator(80 + k), 20000), 40)])
        c = each.mean(0)
        for last in (2020, 2022, 2023, 2024):
            i, j, span = ends.index(2010), ends.index(last), last - 2010
            up, z = c[j] - c[i], null[:, j] - null[:, i]
            rows.append(dict(group=label, lakes=len(ids), last_year=last, value_2010=c[i], value_at_the_end=c[j], rise=up, p_rise=L.p_upper(z, up), p_rise_two_sided=L.p_upper(np.abs(z), abs(up)),
                             p_if_the_years_are_not_fixed=L.p_upper(largest_change(null, span), up), p_if_years_and_length_are_not_fixed=L.p_upper(np.max([largest_change(null, s) for s in (10, 12, 13, 14)], axis=0), up),
                             largest_rise_of_this_length=largest_change(c, span), lakes_up=int((each[:, j] > each[:, i]).sum()),
                             missing_summers_since_2016=int(q.loc[:, 2016:last].isna().sum().sum())))
        if k == 0:
            curves.extend(dict(series="outflow to 2024, permafrost", lakes=len(x), window=W0, end_year=int(y), ac1=v) for y, v in zip(ends, c))
    TABLES["o8_to_2024.csv"] = pd.DataFrame(rows)
    # the record to 2020 of the 11 lakes: how rare is such a rise if the decade is not fixed in advance
    x = L.standardise(L.fill(LAKES.loc[main]))
    c, null = mean_curve(x, W0), np.concatenate([mean_curve(part, W0) for part in np.array_split(L.surrogate(x, generator(82), 20000), 40)])
    SUMMARY["o8_lakes_with_a_release_time_to_2020"] = dict(rise=c[-1] - c[K0], p=L.p_upper(null[:, -1] - null[:, K0], c[-1] - c[K0]), p_if_the_decade_is_not_fixed=L.p_upper(largest_change(null), c[-1] - c[K0]))
    rate = winter_rates(WINTER["December to April"])[0].reindex(LAKES.index)
    v = change_of_time(rate, FIRST, range(2017, 2025), generator(83))[0]
    SUMMARY["o8_release_time_winters_2003_to_2010_against_2017_to_2024"] = {name: v[name] for name in ("lakes", "change", "low", "high", "low_lakes_and_winters", "high_lakes_and_winters", "lakes_slower")}


# ---------------------------------------------------------------- O9
def o9_between_lakes(n=4000):
    """Does the release time from the winter fall set the persistence from year to year? If the model lakes are right, lakes with a longer release time have a higher yearly autocorrelation.
    Measured over the whole record of each lake, and the same in simulated lakes with the measured release times, the same gaps and an input without memory. Added after a checker had asked for it."""
    rows, rates = [], winter_rates(WINTER["December to April"])[0].reindex(columns=range(1994, 2021))
    rates = rates.median(axis=1).where(rates.notna().sum(axis=1) >= 10)
    tested = change_of_time(RATE, FIRST, SECOND, generator(21))[1].index
    match = lambda u, v: (L.standardise(u) * L.standardise(v)).mean(-1)
    for first, last, need in ((1979, 2023, 36), (1993, 2020, 25)):
        years = np.arange(first, last + 1)
        q = choose(yearly_flow(SUMMER, first, last, need), natural)
        rate = rates.reindex(q.index)
        q = q[(rate > FLOOR).to_numpy()]
        time = 1 / rate.loc[q.index].to_numpy()
        whole = lambda v: L.ac1(v, v.shape[-1])[..., 0]
        for label, keep in (("permafrost", frozen), ("permafrost, without Great Bear Lake", frozen & (frozen.index != "10JC003")), ("all natural outlets", natural), ("all natural outlets, without Great Bear Lake", natural & (natural.index != "10JC003")),
                            ("lakes of the winter test", pd.Series(natural.index.isin(tested), index=natural.index))):
            s = keep.reindex(q.index).to_numpy(bool)
            x, seen, t = L.standardise(L.fill(q[s])), q[s].notna().to_numpy(), time[s]
            own, memory, double = whole(x), np.exp(-12 / t), np.log2(t)
            slope = lambda y, d=double: ((d - d.mean()) * (y - y.mean(-1, keepdims=True))).sum(-1) / ((d - d.mean()) ** 2).sum()
            for kind, yearly in (("one number per month", False), ("one number per year, May to September", True)):
                sim = np.concatenate([whole(treat(reservoirs(t, common_root(x), 1.0, 500, generator(900 + i + 10 * yearly), yearly, years=years), seen)) for i in range(n // 500)])
                r, e = match(memory, own), match(memory, sim)
                pick = generator(85).integers(0, len(t), (4000, len(t)))
                pick = pick[np.ptp(double[pick], axis=1) > 0.5]
                b = np.array([slope(own[j], double[j]) for j in pick])
                rows.append(dict(first_year=first, last_year=last, group=label, lakes=len(t), input=kind, shortest_release_time=t.min(), longest_release_time=t.max(), correlation_of_expected_memory_and_yearly_autocorrelation=r, expected_correlation=np.median(e),
                                 expected_5=np.quantile(e, 0.05), expected_95=np.quantile(e, 0.95), share_of_simulations_with_a_correlation_as_low=L.p_upper(-e, -r), yearly_autocorrelation_per_doubling_of_the_release_time=slope(own),
                                 low=np.quantile(b, 0.025), high=np.quantile(b, 0.975), expected_per_doubling=slope(sim).mean()))
    TABLES["o9_between_lakes.csv"] = pd.DataFrame(rows)


def o9_same_lakes():
    """Seven of the 14 lakes are also in the satellite database. Do the two records rise in the same lakes?"""
    monthly = pd.read_csv(DATA / "glws_natural_lakes_monthly.csv.gz")
    info = pd.read_csv(DATA / "glws_natural_lakes.csv").set_index("id")
    s = L.yearly_anomalies(monthly[monthly.id.isin(SATELLITE_ID.values())], years=YEARS)
    s = s.loc[[SATELLITE_ID[i] for i in SATELLITE_ID]]
    q = LAKES.loc[list(SATELLITE_ID)]
    u, v = rise_each(L.standardise(L.fill(s))), rise_each(L.standardise(L.fill(q)))
    r = np.corrcoef(u, v)[0, 1]
    every = np.array([np.corrcoef(u, v[list(p)])[0, 1] for p in permutations(range(len(u)))])
    both = [np.corrcoef(a[k], b[k])[0, 1] for a, b, k in zip(s.to_numpy(), q.to_numpy(), s.notna().to_numpy() & q.notna().to_numpy())]
    TABLES["o9_same_lakes.csv"] = pd.DataFrame(dict(id=q.index, name=info.name.reindex(s.index).to_numpy(), glws_id=s.index, glws_type=info.glws_type.reindex(s.index).to_numpy(), years_with_satellite_levels=s.notna().sum(axis=1).to_numpy(), rise_satellite=u, rise_outflow=v, correlation_of_the_yearly_values=both))
    SUMMARY["o9_same_lakes"] = dict(lakes=len(u), mean_rise_satellite=u.mean(), mean_rise_outflow=v.mean(), correlation_of_the_rises=r, p_exact_permutation=(every >= r - 1e-9).mean(),
                                    **{"correlation_without_one_lake_" + name: f(np.corrcoef(np.delete(u, i), np.delete(v, i))[0, 1] for i in range(len(u))) for name, f in (("lowest", min), ("highest", max))})


TASKS = ((o3_short, False), (o3_short, True), (o8_to_2024,), (o9_between_lakes,), (o9_same_lakes,), (o1_rise,), (o1_single_years,), (o1_near_the_gauges,), (o2_times,), (o2_power,), (o2_anomalies,), (o3_monthly,), (o3_yearly,), (o3_growing, False), (o3_growing, True), (o4_input,), (o5_long, "July to September", SUMMER, 1970, 45), (o5_long, "July to September", SUMMER, 1979, 36),
         (o5_long, "June to October", LONG_SUMMER, 1970, 45), (o5_long, "June to October", LONG_SUMMER, 1979, 36), (o6_rivers,), (o6_lakes_and_rivers,), (o2_one_winter_left_out,))


def run(k):
    """Run one test in its own process and hand back what it produced."""
    TASKS[k][0](*TASKS[k][1:])
    return SUMMARY, TABLES, curves


if __name__ == "__main__":
    tables, summary, lines = {}, {}, []
    with ProcessPoolExecutor(max_workers=max(1, min(6, (os.cpu_count() or 2) - 1)), max_tasks_per_child=1) as pool:
        for s, t, c in pool.map(run, range(len(TASKS))):
            summary.update(s)
            lines += c
            for name, table in t.items():
                tables[name] = pd.concat([tables[name], table]) if name in tables else table
    for name, table in tables.items():
        table.to_csv(RESULTS / name, index=False, float_format="%.5f")
    pd.DataFrame(lines).to_csv(RESULTS / "outflow_curves.csv", index=False, float_format="%.5f")
    tidy = lambda v: {k: tidy(u) for k, u in v.items()} if isinstance(v, dict) else round(float(v), 5)
    text = json.dumps(tidy(summary), indent=1)
    (RESULTS / "outflow_summary.json").write_text(text)
    print(text)
