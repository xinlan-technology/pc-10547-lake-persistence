"""PC-10547. Test O7: precipitation over the basins of the 14 lakes as an independent measure of the water input.

Run: python 04_precipitation.py            reads ../data, writes the tables o7_*.csv in ../results, about 1.5 minutes
     python 04_precipitation.py FILE       the same tests for JRA-3Q, whose data are not part of the package (RAW_DIR/basin_precipitation_jra.csv.gz, made by 01c_basin_precipitation.py)

All functions and constants of the treatment come from 03_outflow.py, so precipitation is treated like the outflow.

E1  did the yearly precipitation become more persistent after 2010
E2  linear reservoirs with the measured release times, driven by the monthly precipitation
E3  which release time after 2010 fits the measured outflow of 2011 to 2020 best
Added after the results had been seen: how stable E1 is, how often constant persistence passes the reading fixed in advance, what E3 would give if the release time had doubled,
the agreement with the outflow before and after 2010 and since 1981, basins with and without rain gauges,
the part of the outflow that precipitation leaves open, and the part of the last year that is carried over
"""
import importlib.util
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
DATA, RESULTS = HERE.parent / "data", HERE.parent / "results"
_spec = importlib.util.spec_from_file_location("outflow", HERE / "03_outflow.py")
O = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(O)
L, YEARS, SUMMER, WINDOWS, W0, K0, N_SIM = O.L, O.YEARS, O.SUMMER, O.WINDOWS, O.W0, O.K0, O.N_SIM
LAKES, RELEASE, generator, mean_curve, yearly_flow, treat, ln_spread = O.LAKES, O.RELEASE, O.generator, O.mean_curve, O.yearly_flow, O.treat, O.ln_spread

KIND = {"GPCC V2022": "gauges", "CRU TS 4.10": "gauges", "PREC/L": "gauges", "GPCP v2.3": "satellite and gauges", "ERA5": "reanalysis", "MERRA-2 not corrected": "reanalysis",
        "MERRA-2 corrected": "reanalysis", "JRA-3Q": "reanalysis", "NCEP/DOE": "reanalysis", "GPCC V2025": "gauges, not in the plan"}
# months counted from October, so that a year runs from October to September. Shift 0 keeps the calendar year
SEASONS = {"October to September": (3, range(1, 13)), "October to June": (3, range(1, 10)), "May to September": (0, range(5, 10)), "January to December": (0, range(1, 13))}
CAUSES = {"outlet carries less": False, "storage grows": True}
DRIVEN_FACTORS, FIT_FACTORS = (1, 1.5, 2, 3), np.append(0.5 * 2 ** (np.arange(47) / 14), 5)
MAIN, MANY = "October to September", 1000000             # the season of the reading fixed in advance, and its number of random series, because one P value lies at 0.05


def yearly_precipitation(p, season):
    """Yearly anomalies of the precipitation of the chosen months, treated by yearly_flow like the outflow, without logarithm. Every month counts with its sum."""
    shift, months = SEASONS[season]
    t = 12 * p.year + p.month - 1 + shift
    return yearly_flow(tuple(months), YEARS[0], YEARS[-1], 25, log=False, flow=p.assign(year=t // 12, month=t % 12 + 1, flow=p.mm)).reindex(LAKES.index)


def rise_of(x, w):
    """Mean autocorrelation in the windows that end in 2010 and in 2020. x has time on the last axis."""
    k = 2010 - YEARS[w - 1]
    return mean_curve(x[..., k:k + w], w)[..., 0], mean_curve(x[..., -w:], w)[..., 0]


def many_draws(x, rise, batch=2500):
    """One-sided and two-sided P value of the rise in 9-year windows from many random series."""
    rng, up, away = generator(74), 0, 0
    for _ in range(MANY // batch):
        r = np.subtract(*rise_of(L.surrogate(x, rng, batch), W0)[::-1])
        up, away = up + (r >= rise - 1e-6).sum(), away + (np.abs(r) >= abs(rise) - 1e-6).sum()
    return (up + 1) / (MANY + 1), (away + 1) / (MANY + 1)


def rise_test(x):
    """Rise and P values of E1 for every window."""
    null, rows = np.array_split(L.surrogate(x, generator(70), L.draws(x)), 8), []
    for w in WINDOWS:
        a, b = rise_of(x, w)
        single = [L.ac1(x[:, s], w)[:, 0] for s in (slice(2010 - YEARS[w - 1], 2010 - YEARS[w - 1] + w), slice(-w, None))]
        n = np.concatenate([np.subtract(*rise_of(part, w)[::-1]) for part in null])
        rows.append(dict(window=w, basins=len(x), value_2010=a, value_2020=b, rise=b - a, p_one_sided=L.p_upper(n, b - a), p_two_sided=L.p_upper(np.abs(n), abs(b - a)), draws=L.draws(x), basins_up=int((single[1] > single[0]).sum())))
    return rows


def row_correlation(a, b):
    a, b = (v - v.mean(-1, keepdims=True) for v in (a, b))
    return (a * b).sum(-1) / np.sqrt((a * a).sum(-1) * (b * b).sum(-1))


def compare(z, q):
    """Correlation with the measured outflow: of the mean series, and mean over the lakes."""
    return dict(r_of_the_mean_series_with_outflow=np.corrcoef(L.standardise(z).mean(0), q.mean(0))[0, 1], mean_r_lake_by_lake=row_correlation(z, q).mean())


def anomalies(p):
    """Monthly precipitation minus the mean of its calendar month: lakes x years x 12, and the first year."""
    a = p.pivot_table(index="id", columns=["year", "month"], values="mm").reindex(LAKES.index).to_numpy()
    a = a.reshape(len(a), -1, 12)
    return a - a.mean(1, keepdims=True), int(p.year.min())


def melt(a):
    """Input of the reservoirs: draws x lakes x months in a row. Precipitation of October to April enters from May 1 to June 30 as snow melt."""
    e = np.zeros(a.shape)
    e[..., 4:9] = a[..., 4:9]
    snow = a[..., :4].sum(-1)
    snow[..., 1:] += a[..., :-1, 9:].sum(-1)
    e[..., 4] += snow * 31 / 61
    e[..., 5] += snow * 30 / 61
    return e.reshape(e.shape[:-2] + (-1,))


def driven(k, e, factor, storage, first, turn=2011, months=SUMMER, years=YEARS):
    """Linear reservoirs with release times k (months) and a given monthly input e (mm) from January of the year 'first' on. Returns the outflow of the chosen months, one value per year.
    The input is steady within a month, and the outflow is the exact mean of the month. From the year 'turn' on the release time is multiplied by factor.
    storage False: the outlet carries less water per metre. storage True: area or storage grows. factor: one number, or an array that takes the place of the draws."""
    year, month = first + np.arange(e.shape[-1]) // 12, np.arange(e.shape[-1]) % 12 + 1
    f = np.asarray(factor, float)[..., None, None]
    time = k[:, None] * np.where(year >= turn, f, 1.0)
    keep = np.exp(-1 / time)
    s = np.zeros(np.broadcast_shapes(keep.shape[:-1], e.shape[:-1]))                                       # stored water
    out = np.zeros(s.shape + (len(years),))
    for i in range(e.shape[-1]):
        if storage and i:
            s = s * time[..., i] / time[..., i - 1]
        new = e[..., i] * time[..., i] * (1 - keep[..., i]) + s * keep[..., i]
        if year[i] >= years[0] and month[i] in months:
            out[..., year[i] - years[0]] += (e[..., i] + s - new) / len(months)
        s = new
    return out


def best_factor(z, q, seen, rng, n=N_SIM):
    """z: simulated outflow, factors x lakes x years. q: measured outflow. Best factor by two measures, with 95 percent intervals from resampled years.
    shape and size: scale of each lake from 1993 to 2010, then the smallest sum of squared differences in 2011 to 2020.
    shape only: highest mean correlation in 2011 to 2020."""
    late = YEARS >= 2011
    pick = lambda years, m: np.concatenate([np.ones((1, m)), np.stack([np.bincount(i, minlength=m) for i in rng.integers(0, m, (years, m))])])
    before, after = pick(n, int((~late).sum())), pick(n, int(late.sum()))
    total = lambda w, v, part: np.tensordot(w, np.where(seen, v, 0)[..., part], (1, -1))                 # draws x factors x lakes, or draws x lakes
    scale = np.maximum(total(before, z * q, ~late) / total(before, z * z, ~late), 0)
    s1, sz, sq, szz, sqq, szq = (total(after, v, late) for v in (np.ones(q.shape), z, q, z * z, q * q, z * q))
    s1, sq, sqq = (v[:, None] for v in (s1, sq, sqq))
    size = (sqq - 2 * scale * szq + scale ** 2 * szz).sum(-1) / sqq.sum(-1)
    shape = -np.nanmean((s1 * szq - sz * sq) / np.sqrt(np.maximum((s1 * szz - sz ** 2) * (s1 * sqq - sq ** 2), 1e-12)), -1)
    rows, one, two = [], *(int(np.argmin(np.abs(FIT_FACTORS - f))) for f in (1, 2))
    for name, text, v in (("shape and size", "share of the outflow variance of 2011 to 2020 not explained", size), ("shape only", "mean correlation in 2011 to 2020", shape)):
        best = FIT_FACTORS[v.argmin(1)]
        sign = -1 if name == "shape only" else 1
        rows.append(dict(measure=name, value_is=text, best_factor=best[0], low=np.quantile(best[1:], 0.025), high=np.quantile(best[1:], 0.975), at_the_end_of_the_range="yes" if best[0] in FIT_FACTORS[[0, -1]] else "no",
                         value_at_best=sign * v[0].min(), value_at_factor_1=sign * v[0, one], value_at_factor_2=sign * v[0, two], share_of_draws_with_factor_below_1=(best[1:] < 0.99).mean(), share_of_draws_with_factor_2_or_more=(best[1:] > 1.99).mean(),
                         lakes_with_positive_scale=int((scale[0, one] > 0).sum())))
    return rows


def driven_outlet(k, e, factors, first, begin, end, months=SUMMER, years=YEARS):
    """Reservoirs like those of driven() whose outlet carries less water per metre, with their mean outflow. The release time grows from the time 'begin' to the time 'end', in one step if they are
    the same. Returns the two parts of ln outflow, each as factors x lakes x years: anomaly over mean outflow (mm), and ln of the mean outflow relative to its old value. The mean outflow
    falls at the change and comes back while the storage fills up. The mean input stays the same."""
    year, month = first + np.arange(e.shape[-1]) // 12, np.arange(e.shape[-1]) % 12 + 1
    t = year + (month - 1) / 12
    part = (t >= begin - 1e-9).astype(float) if begin == end else np.clip((t + 0.5 / 12 - begin) / (end - begin), 0, 1)
    time = k[None, :, None] * (1 + (np.asarray(factors, float)[:, None] - 1) * part)[:, None]
    keep = np.exp(-1 / time)
    s, m = np.zeros(time.shape[:2]), time[..., 0].copy()                                                  # stored water: anomaly, and mean for a mean input of 1 per month
    parts = np.zeros((2,) + time.shape[:2] + (len(years),))
    for i in range(e.shape[-1]):
        a, b = time[..., i] * (1 - keep[..., i]), keep[..., i]
        s2, m2 = e[:, i] * a + s * b, a + m * b
        if year[i] >= years[0] and month[i] in months:
            mean = 1 + m - m2
            parts[0, ..., year[i] - years[0]] += (e[:, i] + s - s2) / mean / len(months)
            parts[1, ..., year[i] - years[0]] += np.log(mean) / len(months)
        s, m = s2, m2
    return parts


CHANGES = [(t, t) for t in (2010.5, 2011, 2011.5, 2012, 2012.5, 2013, 2013.5)] + [(2010, 2013), (2012, 2015), (2010, 2015), (2011, 2021)]


def best_factor_with_filling(table):
    """The measure 'shape and size' of best_factor() for an outlet that carries less water, with the filling of the storage and for several dates. Measured and simulated values are ln outflow.
    The scale of each lake (ln outflow per mm) comes from 1993 to 2010, where nothing has changed yet or only the first year. 95 percent intervals from resampled years. Added later."""
    q, seen, rows = np.nan_to_num(L.fill(LAKES)), LAKES.notna().to_numpy(), []
    k, late, size = RELEASE.fillna(RELEASE.median()).to_numpy(), YEARS >= 2011, q.var(1)
    draw = lambda rng, m: np.concatenate([np.ones((1, m)), np.stack([np.bincount(i, minlength=m) for i in rng.integers(0, m, (N_SIM, m))])])
    one, half, two = (int(np.argmin(np.abs(FIT_FACTORS - f))) for f in (1, 1.5, 2))
    for name, p in table.groupby("source", sort=False):
        a, first = anomalies(p)
        e = melt(a)
        steady = treat(driven_outlet(k, e, [1.0], first, 2011, 2011)[0], seen)[0]
        for begin, end in CHANGES:
            rng = generator(78)
            before, after = draw(rng, int((~late).sum())), draw(rng, int(late.sum()))
            total = lambda w, v, part: np.tensordot(w, np.where(seen, v, 0)[..., part], (1, -1))
            scale = np.maximum(total(before, steady * q, ~late) / total(before, steady ** 2, ~late), 0)[:, None]
            z, mean = (treat(v, seen) for v in driven_outlet(k, e, FIT_FACTORS, first, begin, end))
            rest = q - mean
            left = (total(after, rest ** 2, late) - 2 * scale * total(after, z * rest, late) + scale ** 2 * total(after, z ** 2, late)) / size
            left = left.sum(-1) / (total(after, np.broadcast_to(q ** 2, z.shape), late) / size).sum(-1)
            best = FIT_FACTORS[left.argmin(1)]
            rows.append(dict(source=name, change_from=begin, change_to=end, best_factor=best[0], low=np.quantile(best[1:], 0.025), high=np.quantile(best[1:], 0.975), not_explained_at_best=left[0].min(), not_explained_at_factor_1=left[0, one],
                             not_explained_at_factor_1_5=left[0, half], not_explained_at_factor_2=left[0, two], share_of_draws_with_factor_1_5_or_more=(best[1:] > 1.49).mean(), share_of_draws_with_factor_2_or_more=(best[1:] > 1.99).mean()))
    return pd.DataFrame(rows)


def yearly_rows(source, cause, factor, z):
    """Mean of the standardised series over the lakes, and the mean autocorrelation of the window that ends in the year."""
    m, c = L.standardise(z).mean(0), mean_curve(L.standardise(z), W0)
    return [dict(source=source, cause=cause, factor=factor, year=int(y), mean_of_standardised_outflow=m[i], ac1_of_the_window_that_ends_here=c[i - W0 + 1] if i >= W0 - 1 else np.nan) for i, y in enumerate(YEARS)]


def one_source(name, p, q, seen, observed):
    head = dict(source=name, kind=KIND.get(name, ""))
    e1, e2, series = [], [], []
    for season in SEASONS:
        x = L.standardise(L.fill(yearly_precipitation(p, season)))
        same = dict(spread_ratio=np.exp(ln_spread(x).mean()), basins_with_larger_spread=int((ln_spread(x) > 0).sum()), **compare(x, q))
        rows = rise_test(x)
        if season == MAIN:
            row = next(r for r in rows if r["window"] == W0)
            row["p_one_sided_with_20000_draws"] = row["p_one_sided"]
            row["p_one_sided"], row["p_two_sided"] = many_draws(x, row["rise"])
            row["draws"] = MANY
        e1 += [dict(head, months=season, **row, **same) for row in rows]
    k = RELEASE.fillna(RELEASE.median()).to_numpy()
    a, first = anomalies(p)
    e = melt(a)
    # constant persistence: every calendar month of every basin is one yearly series, all with the same random phases
    rng, flat, shares = generator(71), a.transpose(0, 2, 1).reshape(-1, a.shape[1]), {}
    for _ in range(8):
        s = L.surrogate(flat, rng, N_SIM // 8).reshape(-1, len(a), 12, a.shape[1]).transpose(0, 1, 3, 2)
        for f in (1, 2):
            for cause, storage in CAUSES.items():
                z = treat(driven(k, melt(s), f, storage, first), seen)
                u, v = rise_of(z, W0)
                shares.setdefault((f, cause), []).append((v - u, ln_spread(z).mean(1)))
    for cause, storage in CAUSES.items():
        for f in DRIVEN_FACTORS:
            z = treat(driven(k, e, f, storage, first)[None], seen)[0]
            u, v = rise_of(z, W0)
            if f in (1, 2):
                series += yearly_rows(name, cause, f, z)
            row = dict(head, first_year=first, cause=cause, factor=f, value_2010=u, value_2020=v, rise=v - u, spread_ratio=np.exp(ln_spread(z).mean()), lakes_with_larger_spread=int((ln_spread(z) > 0).sum()), **compare(z, q))
            if (f, cause) in shares:
                r, s = (np.concatenate(c) for c in zip(*shares[f, cause]))
                row.update(random_phases_mean_rise=r.mean(), random_phases_share_with_at_least_the_observed_rise=L.p_upper(r, observed[0]), random_phases_mean_spread_ratio=np.exp(s.mean()),
                           random_phases_share_with_at_least_the_observed_spread_ratio=L.p_upper(s, observed[1]))
            e2.append(row)
    e3 = []
    for cause, storage in CAUSES.items():
        z = treat(driven(k, e[None], FIT_FACTORS, storage, first), seen)
        e3 += [dict(head, cause=cause, **row) for row in best_factor(z, q, seen, generator(72))]
    return e1, e2, e3, series


def o7_precipitation(table):
    """All tests for every data set. Returns the tables E1, E2 and E3 and the yearly means."""
    q, seen = L.standardise(L.fill(LAKES)), LAKES.notna().to_numpy()
    u, v = rise_of(q, W0)
    observed = v - u, ln_spread(q).mean()
    with ThreadPoolExecutor(4) as pool:
        parts = list(pool.map(lambda s: one_source(s, table[table.source == s], q, seen, observed), table.source.unique()))
    measured = dict(source="measured outflow, July to September", value_2010=u, value_2020=v, rise=observed[0], spread_ratio=np.exp(observed[1]), lakes_with_larger_spread=int((ln_spread(q) > 0).sum()))
    e1, e2, e3, series = (pd.DataFrame([row for part in parts for row in part[i]]) for i in range(4))
    return e1, pd.concat([pd.DataFrame([measured]), e2])[e2.columns], e3, pd.concat([pd.DataFrame(yearly_rows("measured outflow", "", 1, q)), series])


def agreement(table):
    """Correlation between the data sets, yearly values as in E1 (October to September), mean over the 14 basins."""
    x = {name: L.standardise(L.fill(yearly_precipitation(p, MAIN))) for name, p in table.groupby("source", sort=False)}
    return pd.DataFrame([[row_correlation(x[a], x[b]).mean() for b in x] for a in x], list(x), list(x)).rename_axis("source")


# ---------------------------------------------------------------- added after the results had been seen
def main_value(p, leave_out=None):
    if leave_out is not None:
        p = p[(12 * p.year + p.month + 2) // 12 != leave_out]
    return L.standardise(L.fill(yearly_precipitation(p, MAIN)))


def null_rise(x):
    return np.concatenate([np.subtract(*rise_of(part, W0)[::-1]) for part in np.array_split(L.surrogate(x, generator(70), L.draws(x)), 8)])


def stability(table):
    """E1, October to September, 9-year windows, with one basin or one year left out. A year left out is filled like a gap in the outflow (line between its neighbours),
    or the two pairs of years that contain it are dropped, in the random series too."""
    def one(name):
        p, rows = table[table.source == name], []
        x = main_value(p)
        cases = [("one basin left out", i, np.delete(x, k, 0)) for k, i in enumerate(LAKES.index)] + [("one year left out", y, main_value(p, y)) for y in YEARS]
        for what, which, v in cases:
            r = np.subtract(*rise_of(v, W0)[::-1])
            rows.append(dict(source=name, what=what, left_out=which, rise=r, p_one_sided=L.p_upper(null_rise(v), r)))
        null = np.array_split(L.surrogate(x, generator(70), L.draws(x)), 8)
        for y in YEARS[YEARS >= 2002]:
            r = O.rise_without_pairs(x, y).mean()
            rows.append(dict(source=name, what="one year left out, its pairs of years dropped", left_out=y, rise=r, p_one_sided=L.p_upper(np.concatenate([O.rise_without_pairs(v, y).mean(1) for v in null]), r)))
        return rows
    with ThreadPoolExecutor(4) as pool:
        return pd.DataFrame([row for rows in pool.map(one, table.source.unique()) for row in rows])


def chance_of_the_reading(table):
    """All data sets get the same random phases, so their ties stay. Each random record is tested against the others."""
    below = {}
    for name in ("GPCC V2022", "CRU TS 4.10", "PREC/L", "ERA5", "MERRA-2 not corrected", "MERRA-2 corrected"):
        n = null_rise(main_value(table[table.source == name]))
        below[name] = 1 - n.argsort().argsort() / len(n) < 0.05
    gauges, rows = below["GPCC V2022"] | below["CRU TS 4.10"] | below["PREC/L"], []
    rows.append(dict(item="at least one of the three gauge based data sets has P below 0.05", share=gauges.mean()))
    for m in ("MERRA-2 not corrected", "MERRA-2 corrected"):
        both = below["ERA5"] & below[m]
        rows += [dict(item="ERA5 and %s have P below 0.05" % m, share=both.mean()), dict(item="the whole reading is passed, with " + m, share=(both & gauges).mean()),
                 dict(item="at least one gauge based data set passes if ERA5 and %s pass" % m, share=(both & gauges).sum() / both.sum())]
    return pd.DataFrame(rows)


def if_it_had_doubled(table, n=200):
    """The outflow comes from the precipitation of a data set and a doubled release time. The simulation gets the same precipitation plus an error series of the same size
    and the same persistence, so that both agree about as well as in reality. How often is the best factor of E3 (shape and size) as low as the one found in the data?"""
    q, seen, k = L.standardise(L.fill(LAKES)), LAKES.notna().to_numpy(), RELEASE.fillna(RELEASE.median()).to_numpy()

    def one(case):
        name, (cause, storage) = case
        a, first = anomalies(table[table.source == name])
        rng = generator(73)
        found = best_factor(treat(driven(k, melt(a)[None], FIT_FACTORS, storage, first), seen), q, seen, rng, 1)[0]["best_factor"]
        y, best, r = treat(driven(k, melt(a), 2, storage, first)[None], seen)[0], [], []
        for error in L.surrogate(a.transpose(0, 2, 1).reshape(-1, a.shape[1]), rng, n):
            z = treat(driven(k, melt(a + error.reshape(len(a), 12, a.shape[1]).transpose(0, 2, 1))[None], FIT_FACTORS, storage, first), seen)
            r.append(row_correlation(z[np.argmin(np.abs(FIT_FACTORS - 1))], y).mean())
            best.append(best_factor(z, L.standardise(y), seen, rng, 1)[0]["best_factor"])
        return dict(source=name, cause=cause, best_factor_found=found, median_best_factor_if_it_had_doubled=np.median(best), share_as_low_as_found=np.mean(np.array(best) <= found * 1.0001), mean_correlation_with_factor_1=np.mean(r), draws=n)
    with ThreadPoolExecutor(6) as pool:
        return pd.DataFrame(list(pool.map(one, [(s, c) for s in ("ERA5", "MERRA-2 not corrected", "MERRA-2 corrected") for c in CAUSES.items()])))


def constant_time(p, storage=True, years=YEARS, times=1):
    """Outflow simulated with constant release times, 14 lakes x years, before any treatment. times: all release times are multiplied by this number."""
    a, first = anomalies(p)
    return driven(times * RELEASE.fillna(RELEASE.median()).to_numpy(), melt(a), 1, storage, first, years=years)


def agreement_in_time(table, first=1981, need=36):
    """Reservoirs with constant release times against the measured outflow.
    1. The 14 lakes: correlation of the mean series and mean correlation lake by lake in 1993 to 2010 and in 2011 to 2020, for the precipitation itself and for the simulated outflow,
       and the correlation of the simulated with the measured rise over the lakes.
    2. The curve of the mean autocorrelation since 1981, in the lakes with at least 36 of the 40 summers to 2020. 
       The windows that end from 1989 to 2001 share no year with the window that ends in 2010, those that end from 2002 to 2009 do.
       P: share of random series (simulated outflow with random phases, the same for all lakes) whose curve follows the measured curve as well as the simulated one does."""
    q, seen = L.standardise(L.fill(LAKES)), LAKES.notna().to_numpy()
    years = np.arange(first, 2021)
    long = yearly_flow(SUMMER, first, 2020, need)
    long = long[long.index.isin(LAKES.index)]
    here, gaps, ends = LAKES.index.isin(long.index), long.notna().to_numpy(), years[W0 - 1:]
    measured = mean_curve(L.standardise(L.fill(long)), W0)
    old, apart = ends < 2010, ends < 2002
    follow = lambda c, part: row_correlation(c[..., part], np.broadcast_to(measured[part], c[..., part].shape))
    rows, curves = [], [dict(source="measured outflow", lakes=len(long), year=int(y), ac1_of_the_window_that_ends_here=v) for y, v in zip(ends, measured)]
    for name, p in table.groupby("source", sort=False):
        x, z = main_value(p), L.standardise(treat(constant_time(p)[None], seen)[0])
        row = dict(source=name)
        for text, v in (("precipitation", x), ("simulated_outflow", z)):
            for period, part in (("1993_to_2010", YEARS <= 2010), ("2011_to_2020", YEARS >= 2011)):
                row["r_of_the_mean_series_%s_%s" % (text, period)] = np.corrcoef(v[:, part].mean(0), q[:, part].mean(0))[0, 1]
                row["mean_r_lake_by_lake_%s_%s" % (text, period)] = row_correlation(v[:, part], q[:, part]).mean()
        row["r_of_simulated_and_measured_rise_over_the_lakes"] = np.corrcoef(O.rise_each(z), O.rise_each(q))[0, 1]
        s = L.standardise(treat(constant_time(p, years=years)[here][None], gaps)[0])
        c, null = mean_curve(s, W0), np.concatenate([mean_curve(n, W0) for n in np.array_split(L.surrogate(s, generator(75), 20000), 8)])
        row.update(lakes_since_1981=len(long), r_of_the_curves_windows_that_end_1989_to_2009=follow(c, old), p_one_sided=L.p_upper(follow(null, old), follow(c, old)), r_of_the_curves_windows_that_end_2010_to_2020=follow(c, ~old),
                   r_of_the_curves_windows_that_end_1989_to_2001=follow(c, apart), p_one_sided_1989_to_2001=L.p_upper(follow(null, apart), follow(c, apart)))
        # all lakes count in every window here. With the rule of the long record, a lake counts in a window only if at most two of its years are missing
        few = O.lakes_in_window(gaps, W0)
        rule = lambda v: np.nanmean(np.where(few, L.ac1(v, W0), np.nan), axis=-2)
        there = rule(L.standardise(L.fill(long)))
        follow2 = lambda c, part: row_correlation(c[..., part], np.broadcast_to(there[part], c[..., part].shape))
        c3, null = rule(s), np.concatenate([rule(n) for n in np.array_split(L.surrogate(s, generator(75), 20000), 8)])
        row.update(r_with_the_rule_for_missing_years=follow2(c3, old), p_with_the_rule_for_missing_years=L.p_upper(follow2(null, old), follow2(c3, old)), windows_and_lakes_left_out=int((~few).sum()))
        for times in (0.05, 0.25, 0.5, 2, 4):
            c2 = mean_curve(L.standardise(treat(constant_time(p, years=years, times=times)[here][None], gaps)[0]), W0)
            row["r_1989_to_2009_with_release_times_x_%g" % times] = follow(c2, old)
            row["rise_of_the_14_lakes_with_release_times_x_%g" % times] = O.rise_each(L.standardise(treat(constant_time(p, times=times)[None], seen)[0])).mean()
        for y in (2001, 2010, 2020):
            row["value_%d" % y], row["measured_value_%d" % y] = c[ends == y][0], measured[ends == y][0]
        rows.append(row)
        curves += [dict(source=name, lakes=len(long), year=int(y), ac1_of_the_window_that_ends_here=v) for y, v in zip(ends, c)]
    return pd.DataFrame(rows), pd.DataFrame(curves)


def rest_with_constant_persistence(table, n=20000):
    """The reservoirs feel precipitation only. Here the measured outflow is split in a part that follows the simulated outflow with constant release times (one coefficient per lake
    or one for all lakes, least squares, not below zero) and a rest. The rest gets random phases, so its persistence is constant. Which rise follows, and how often is it as large as the measured one?
    The same series show how a regression behaves if the recovery is constant: outflow of a year = b x outflow of the last year + c x precipitation of the year (+ d x precipitation of the last year).
    A larger b after 2010 would mean slower recovery. b is compared for the two 9-year windows and for all years before and after 2010."""
    q, seen, rows, more = L.standardise(L.fill(LAKES)), LAKES.notna().to_numpy(), [], []
    timed = LAKES.index.isin(O.change_of_time(O.RATE, O.FIRST, O.SECOND, generator(21))[1].index)
    rise, spread, late = O.rise_each(q), ln_spread(q).mean(), YEARS >= 2011
    pairs = YEARS[1:]
    spans = {"2003 to 2010 against 2013 to 2020": [np.flatnonzero(np.isin(pairs, range(a, a + 8))) for a in (2003, 2013)], "1994 to 2010 against 2011 to 2020": [np.flatnonzero(pairs <= 2010), np.flatnonzero(pairs >= 2011)]}
    change = lambda y, w, span, last: np.subtract(*O.carry_over(y, w, span, last)[:, ::-1, 0].T)
    for name, p in table.groupby("source", sort=False):
        z, x = L.standardise(treat(constant_time(p)[None], seen)[0]), main_value(p)
        each = np.maximum((z * q).sum(1) / (z * z).sum(1), 0)
        for text, b in (("one per lake", each), ("one for all lakes", np.full(len(q), max((z * q).sum() / (z * z).sum(), 0)))):
            part = b[:, None] * z
            rest = q - part
            y = part + L.surrogate(rest, generator(76), n)
            r, s = O.rise_each(y), ln_spread(y).mean(1)
            own, alone = O.rise_each(rest), O.rise_each(y - part)                                          # does the rest itself become more persistent?
            rows.append(dict(source=name, coefficient=text, rise_of_the_rest=own.mean(), p_rise_of_the_rest=L.p_upper(alone.mean(1), own.mean()), rise_of_the_rest_in_the_lakes_with_a_release_time=own[timed].mean(),
                             p_rise_of_the_rest_in_these_lakes=L.p_upper(alone[:, timed].mean(1), own[timed].mean()), share_of_variance_explained=1 - (rest ** 2).sum() / (q ** 2).sum(), rise_of_the_simulated_outflow_alone=O.rise_each(z).mean(), expected_rise=r.mean(), rise_5=np.quantile(r.mean(1), 0.05), rise_95=np.quantile(r.mean(1), 0.95),
                             share_with_at_least_the_observed_rise=L.p_upper(r.mean(1), rise.mean()), expected_rise_in_the_lakes_with_a_release_time=r[:, timed].mean(),
                             share_with_at_least_the_observed_rise_in_these_lakes=L.p_upper(r[:, timed].mean(1), rise[timed].mean()), expected_spread_ratio=np.exp(s.mean()),
                             share_with_rise_and_spread=(np.sum((r.mean(1) >= rise.mean()) & (s >= spread)) + 1) / (n + 1)))
            if text == "one per lake":
                for period, span in spans.items():
                    for last in (False, True):
                        rng, w = generator(77), x[None]
                        b2 = O.carry_over(q[None], w, span, last)[0, :, 0]
                        boot = [change(q[None], w, [v[rng.integers(0, len(v), len(v))] for v in span], last) for _ in range(2000)]
                        null = change(y[:N_SIM], np.broadcast_to(w, (N_SIM,) + x.shape), span, last)
                        more.append(dict(source=name, years_compared=period, precipitation_of_the_last_year_in_the_model="yes" if last else "no", carry_over_before=b2[0], carry_over_after=b2[1], change=b2[1] - b2[0],
                                         low=np.quantile(boot, 0.025), high=np.quantile(boot, 0.975), expected_change_with_constant_recovery=null.mean(), share_with_at_least_this_change_with_constant_recovery=L.p_upper(null, b2[1] - b2[0])))
    return pd.DataFrame(rows), pd.DataFrame(more)


def single_basins(table):
    """Every basin and data set: rises, and two signs of doubtful values. The water year 2002 (October 2001 to September 2002) is the first one of the early window."""
    q, seen, rows = L.standardise(L.fill(LAKES)), LAKES.notna().to_numpy(), []
    flow = O.flow[O.flow.month.isin(SUMMER)].groupby(["id", "year"]).flow.agg(["mean", "size"]).query("size == 3")["mean"].unstack().reindex(LAKES.index)
    for name, p in table.groupby("source", sort=False):
        t = 12 * p.year + p.month + 2
        total = p.assign(water_year=t // 12).groupby(["id", "water_year"]).mm.sum().unstack().reindex(LAKES.index)
        z = L.standardise(treat(constant_time(p)[None], seen)[0])
        rows.append(pd.DataFrame(dict(source=name, rise_of_precipitation=O.rise_each(main_value(p)), rise_of_simulated_outflow=O.rise_each(z), rise_of_measured_outflow=O.rise_each(q), total_2002_over_median_of_2003_to_2010=total[2002] / total.loc[:, 2003:2010].median(axis=1),
                                      measured_summer_flow_2002_over_median_of_2003_to_2010=flow[2002] / flow.loc[:, 2003:2010].median(axis=1), range_of_the_totals_2015_to_2020_mm=total.loc[:, 2015:2020].max(axis=1) - total.loc[:, 2015:2020].min(axis=1)), LAKES.index).rename_axis("id").reset_index())
    return pd.concat(rows)


def by_gauges(table):
    """Rise of the precipitation in basins with and without a rain gauge in their grid cells."""
    g, rows = pd.read_csv(DATA / "basin_precipitation_gauges.csv"), []
    for name in ("GPCC V2022", "PREC/L"):
        x = main_value(table[table.source == name])
        d = g[g.source == name].set_index("id").reindex(LAKES.index)
        has = (d.gauges_in_2012_2020 > 0).to_numpy()
        for text, k in (("with a gauge in 2012 to 2020", has), ("without a gauge in 2012 to 2020", ~has)):
            r = np.subtract(*rise_of(x[k], W0)[::-1])
            rows.append(dict(source=name, basins_are=text, basins=int(k.sum()), rise=r, p_one_sided=L.p_upper(null_rise(x[k]), r)))
    return pd.DataFrame(rows)


def main(extra=None):
    names = ("o7_precipitation_rise.csv", "o7_driven_reservoirs.csv", "o7_best_factor.csv", "o7_yearly_means.csv", "o7_agreement_in_time.csv", "o7_curves_since_1981.csv", "o7_rest_with_constant_persistence.csv", "o7_carry_over.csv")
    if extra:
        # the results of a data set that we do not pass on. Every data set uses the same random numbers, so the order does not matter
        names = tuple(n.replace(".csv", "_jra.csv") for n in names)
        data = pd.read_csv(extra)
        data = data[data.source == "JRA-3Q"]
        best_factor_with_filling(data).to_csv(RESULTS / "o7_best_factor_with_filling_jra.csv", index=False, float_format="%.5f")
    else:
        data = pd.concat([pd.read_csv(DATA / f) for f in ("basin_precipitation_monthly.csv.gz", "basin_precipitation_cru.csv.gz")])
    for name, t in zip(names, (*o7_precipitation(data), *agreement_in_time(data), *rest_with_constant_persistence(data))):
        t.to_csv(RESULTS / name, index=False, float_format="%.5f")
    if not extra:
        agreement(data).to_csv(RESULTS / "o7_agreement_of_data_sets.csv", float_format="%.3f")
        for test in (best_factor_with_filling, stability, chance_of_the_reading, if_it_had_doubled, single_basins, by_gauges):
            test(data).to_csv(RESULTS / ("o7_%s.csv" % test.__name__), index=False, float_format="%.5f")


if __name__ == "__main__":
    main(*sys.argv[1:2])
