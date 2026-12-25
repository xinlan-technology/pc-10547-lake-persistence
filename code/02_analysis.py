"""PC-10547. Does the rise of lake-level autocorrelation after 2010 mean slower recovery?

Run: python 02_analysis.py      (reads ../data, writes ../results, about 50 seconds on 6 cores, fixed seeds)
The tests are independent of each other and run in parallel. Results do not depend on the number of processes.

T0  reproduce the published curves and find the window length that matches them
T1  origin of the level series and comparison with gauges on the same lakes
T2  lakes with constant persistence: phase randomised series, and AR(1) lakes seen only in the observed months
T3  lakes with altimeter levels only, and lakes without permafrost as controls
T4  yearly signal shared with lakes without permafrost, and signal shared among the permafrost lakes themselves
T5  independent gauge records, 1993 to 2020 and 1965 to 2023
The direct test of the recovery time is in 03_outflow.py.
"""
import json
import os
import sys
import time
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import kendalltau

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lakemem as L

warnings.filterwarnings("ignore")
DATA, RESULTS = HERE.parent / "data", HERE.parent / "results"
RESULTS.mkdir(exist_ok=True)
YEARS = L.YEARS                              # 1993 to 2020
SEED, N_SIM = 20261224, 4000
WINDOWS = (8, 9, 10, 11, 12, 13, 15)         # window lengths in years
MIN_YEARS = 27                               # a satellite lake is used if at least 27 of 28 years have data
ERAS = {"1993-1998 Landsat 5": (1993, 1998), "1999-2002 Landsat 5 and 7": (1999, 2002), "2003-2011 Landsat 5 and 7 with stripes": (2003, 2011),
        "2012 Landsat 7 only": (2012, 2012), "2013-2020 Landsat 7 and 8": (2013, 2020)}
# level gauges that HYDAT flags as natural although the lake is not natural in the whole period
NOT_NATURAL = {"07QD002": "Nonacho Lake, storage dam with gates (NTPC presentation of 11 May 2017, public registry of the Mackenzie Valley Land and Water Board)",
               "09CA001": "Kluane Lake, inflow lost to the Alsek River in 2016 after retreat of the Kaskawulsh Glacier (remark in HYDAT)"}
START, SUMMARY, TABLES, curves = time.time(), {}, {}, []


def generator(k):
    """Independent random numbers for every test, so that tests can be rerun alone."""
    return np.random.default_rng([SEED, k])


def save(table, name):
    table.to_csv(RESULTS / name, index=False, float_format="%.5f")


def note(*text):
    print("[%5.1f s]" % (time.time() - START), *text, flush=True)


def mean_curve(x, w):
    """Mean over lakes of the lag-1 autocorrelation in sliding windows. x: lakes x years, or draws x lakes x years."""
    if x.ndim == 2:
        return L.ac1(x, w).mean(0)
    return np.concatenate([L.ac1(part, w).mean(1) for part in np.array_split(x, 8)])


def compare(x, null, kind, group):
    """One row per window: statistics of the observed mean curve and one-sided P values under a null model."""
    rows = []
    for w in WINDOWS:
        ends = YEARS[w - 1:]
        curve = mean_curve(x, w)
        obs, sim = L.curve_stats(curve, ends), L.curve_stats(mean_curve(null, w), ends)
        row = dict(null=kind, group=group, lakes=len(x), window=w, **obs)
        row["p_tau_standard"] = kendalltau(ends[ends >= 2010], curve[ends >= 2010]).pvalue
        row.update({"p_" + k: L.p_upper(sim[k], obs[k]) for k in obs})
        both = (sim["fall"] >= obs["fall"]) & (sim["rise_low"] >= obs["rise_low"])
        row["p_fall_and_rise"] = (both.sum() + 1) / (len(null) + 1)
        row["null_rise_95"] = np.quantile(sim["rise"], 0.95)
        rows.append(row)
    return rows


# ---------------------------------------------------------------- data and groups
glws = pd.read_csv(DATA / "glws_natural_lakes_monthly.csv.gz")
lakes = pd.read_csv(DATA / "glws_natural_lakes.csv").set_index("id")
gauges = pd.read_csv(DATA / "hydat_lake_stations.csv").set_index("id")
gauge_levels = pd.read_csv(DATA / "hydat_lake_levels_monthly.csv.gz")
published = {k: {int(y): v for y, v in c.items()} for k, c in json.load(open(DATA / "published_fig4.json")).items()}

anomaly = L.yearly_anomalies(glws[glws.year.between(1993, 2020)])
lakes = lakes.loc[anomaly.index]
lakes["years"] = anomaly.notna().sum(axis=1)
frozen = lakes[["cont", "disc", "spor", "isol"]].sum(axis=1)
lakes["zone"] = np.select(
    [(lakes.zone_point == 4) | ((lakes.zone_point != 3) & (lakes.cont > 0.5)),
     (lakes.zone_point == 3) | (lakes.cont + lakes.disc > 0.5),
     (frozen < 0.1) & (lakes.zone_point == 0)], ["continuous", "discontinuous", "none"], "sporadic")
used = lakes.years >= MIN_YEARS
north = (lakes.lat >= 50) & lakes.zone.isin(["continuous", "discontinuous"])
free = lakes.zone == "none"
america = lakes.lon < -30
GROUPS = {
    "permafrost continuous": north & (lakes.zone == "continuous"),
    "permafrost discontinuous": north & (lakes.zone == "discontinuous"),
    "permafrost all": north,
    "permafrost N America": north & america,
    "control N America 45N+": free & (lakes.lat >= 45) & america,
    "control Eurasia 45N+": free & (lakes.lat >= 45) & ~america,
    "control 25N to 45N": free & lakes.lat.between(25, 45),
    "control south of 25N": lakes.lat < 25}
# ConstantArea: altimeter level in every year. Poly: altimeter level where there is one, otherwise a level computed from the Landsat area
altimeter = lakes.glws_type.isin(["Poly", "ConstantArea"])
GROUPS["permafrost, altimeter levels"] = north & altimeter
GROUPS["permafrost, altimeter levels in every year"] = north & (lakes.glws_type == "ConstantArea")
GROUPS["permafrost, Landsat area levels"] = north & ~altimeter
SERIES = {k: L.standardise(L.fill(anomaly[s & used])) for k, s in GROUPS.items()}


def keep_curve(source, group, x, w, ends):
    curves.extend(dict(source=source, group=group, lakes=len(x), window=w, end_year=int(y), ac1=v)
                  for y, v in zip(ends, mean_curve(x, w)))


# ---------------------------------------------------------------- T0
def t0_reproduce():
    rows = []
    for w in range(6, 16):
        ends = YEARS[w - 1:]
        for need in (20, 24, 26, 27, 28):
            for name, group in (("arctic_continuous_58", "permafrost continuous"), ("arctic_discontinuous_11", "permafrost discontinuous")):
                s = GROUPS[group] & (lakes.years >= need)
                mine = pd.Series(mean_curve(L.fill(anomaly[s]), w), ends)
                both = pd.concat([mine, pd.Series(published[name])], axis=1).dropna()
                tau = kendalltau(np.arange(11), mine.loc[2010:])
                rows.append(dict(window=w, min_years=need, published_curve=name, lakes=int(s.sum()), tau=tau.statistic, p_tau_standard=tau.pvalue,
                                 rise=mine[2020] - mine[2010], published_rise=published[name][2020] - published[name][2010],
                                 rmse=np.sqrt(((both[0] - both[1]) ** 2).mean()) if len(both) > 11 else np.nan,
                                 r=both.corr().iloc[0, 1] if len(both) > 11 else np.nan))
    table = pd.DataFrame(rows)
    save(table, "t0_reproduction.csv")
    best = table[(table.published_curve == "arctic_continuous_58")].groupby("window").rmse.min()
    tau = {k: kendalltau(np.arange(11), [c[y] for y in range(2010, 2021)]) for k, c in published.items()}
    row = table[(table.published_curve == "arctic_continuous_58") & (table.min_years == MIN_YEARS)].set_index("window")
    SUMMARY["t0"] = dict(matched_window=int(best.idxmin()), rmse_by_window=best.round(3).to_dict(),
                         rise_by_window=row.rise.round(3).to_dict(), published_rise=round(published["arctic_continuous_58"][2020] - published["arctic_continuous_58"][2010], 3),
                         published_curve_tau_and_p={k: [round(t.statistic, 3), round(t.pvalue, 5)] for k, t in tau.items()})
    note("T0", SUMMARY["t0"])
    return int(best.idxmin())


# ---------------------------------------------------------------- T1
def straight_line_misfit(d):
    """Residual of level against area for a straight line, relative to the standard deviation of the level."""
    if len(d) < 8 or d.area.std() == 0:
        return np.nan
    rest = d.level - np.polyval(np.polyfit(d.area, d.level, 1), d.area)
    return np.sqrt((rest ** 2).mean()) / max(d.level.std(), 1e-9)


def t1_origin(w):
    pair = glws.dropna(subset=["level", "area"])
    lakes["misfit"] = pair.groupby("id")[["level", "area"]].apply(straight_line_misfit)
    derived = lakes.misfit < 0.01
    altimetry = altimeter
    rows = []
    for name, s in {"all natural lakes": lakes.lat > -90, **{k: v for k, v in GROUPS.items() if "levels" not in k}}.items():
        rows.append(dict(group=name, lakes=int(s.sum()), level_is_straight_line_of_area=int((s & derived).sum()), altimeter_level=int((s & altimetry).sum()),
                         used=int((s & used).sum()), used_straight_line=int((s & used & derived).sum()), used_altimeter=int((s & used & altimetry).sum())))
    save(pd.DataFrame(rows), "t1_origin.csv")
    SUMMARY["t1_origin"] = rows
    s = GROUPS["permafrost all"] & used
    SUMMARY["t1_permafrost_lakes_in_canada"] = dict(lakes=int(s.sum()), between_141_and_52_degrees_west=int((s & lakes.lon.between(-141, -52)).sum()))
    # altimeter lakes of the permafrost group: is the level of one of the two windows a straight line of the area after all?
    out = []
    for i in lakes.index[GROUPS["permafrost, altimeter levels"] & used]:
        for a, b in ((2002, 2010), (2012, 2020)):
            d = pair[(pair.id == i) & pair.year.between(a, b)]
            out.append(dict(id=i, name=lakes.name[i], glws_type=lakes.glws_type[i], years="%d to %d" % (a, b), months_with_level_and_area=len(d), different_areas=d.area.nunique(),
                            misfit_of_a_straight_line_relative_to_the_spread=straight_line_misfit(d) if d.area.nunique() > 2 else np.nan))
    save(pd.DataFrame(out), "t1_altimeter_lakes.csv")
    seen = glws[glws.id.isin(anomaly.index[GROUPS["permafrost all"] & used]) & glws.year.between(1993, 2020)].dropna(subset=["level"])
    per_year = seen.groupby(["id", "year"]).size()
    SUMMARY["t1_sampling_permafrost"] = dict(median_months_per_year=float(per_year.median()), share_of_years_with_one_month=round(float((per_year == 1).mean()), 2),
                                             share_july_to_september=round(float(seen.month.isin([7, 8, 9]).mean()), 2))
    # do lakes that gained more observations after 2010 show a larger rise?
    months = per_year.unstack().reindex(columns=YEARS).fillna(0)
    gained = (months.loc[:, 2012:2020].mean(axis=1) - months.loc[:, 2002:2010].mean(axis=1)).to_numpy()
    ac = L.ac1(SERIES["permafrost all"], w)
    rise = ac[:, -1] - ac[:, 2010 - YEARS[w - 1]]
    SUMMARY["t1_sampling_permafrost"].update(mean_months_per_year_by_sensor_era={e: round(float(months.loc[:, a:b].mean().mean()), 2) for e, (a, b) in ERAS.items()},
                                             r_of_gained_months_with_rise=round(float(np.corrcoef(gained, rise)[0, 1]), 2),
                                             rise_of_half_with_most_and_least_gain=[round(float(rise[gained >= np.median(gained)].mean()), 3), round(float(rise[gained < np.median(gained)].mean()), 3)])
    rows = []
    for i, st in gauges[gauges.glws_id > 0].iterrows():
        if st.glws_id not in lakes.index:
            continue
        both = glws[glws.id == st.glws_id].merge(gauge_levels[gauge_levels.id == i], on=["year", "month"], suffixes=("_s", "_g")).dropna(subset=["level_s", "level_g"])
        both = both[both.year.between(1993, 2020)].sort_values(["year", "month"])
        if len(both) < 20 or both.year.nunique() < 15:
            continue
        both["level_g"] -= both.groupby((both.level_g.diff().abs() > 4).cumsum()).level_g.transform("mean")
        for c in ("level_s", "level_g"):
            both[c + "a"] = both[c] - both.groupby("month")[c].transform("mean")
        yearly = both.groupby("year")[["level_sa", "level_ga"]].mean()
        rows.append(dict(lake=lakes.name[st.glws_id], glws_id=st.glws_id, gauge=i, station=st["name"], source="altimeter" if altimetry[st.glws_id] else "Landsat area", zone=lakes.zone[st.glws_id],
                         lat=st.lat, lon=st.lon, regulated=st.regulated, months=len(both), years=len(yearly), r_monthly=both.level_sa.corr(both.level_ga), r_yearly=yearly.level_sa.corr(yearly.level_ga),
                         sd_satellite_m=both.level_s.std(), sd_gauge_m=both.level_g.std()))
    table = pd.DataFrame(rows).sort_values(["source", "r_yearly"])
    save(table, "t1_gauge_pairs.csv")
    table["sd_ratio"] = table.sd_satellite_m / table.sd_gauge_m
    one = table.groupby(["source", "zone", "glws_id"], as_index=False)[["r_monthly", "r_yearly", "sd_ratio"]].median()
    cold = one.zone.isin(["continuous", "discontinuous"])
    for name, s in (("altimeter", one.source == "altimeter"), ("Landsat area", one.source != "altimeter"), ("Landsat area, continuous or discontinuous permafrost", (one.source != "altimeter") & cold)):
        d = one[s]
        SUMMARY["t1_pairs " + name] = dict(lakes=len(d), r_yearly_median=round(d.r_yearly.median(), 2), r_yearly_quartiles=[round(d.r_yearly.quantile(q), 2) for q in (0.25, 0.75)],
                                           lakes_with_r_below_half=int((d.r_yearly < 0.5).sum()), sd_ratio_median=round(d.sd_ratio.median(), 2))
        note("T1", name, SUMMARY["t1_pairs " + name])


# ---------------------------------------------------------------- T2
class SampledLakes:
    """Lakes that follow a monthly AR(1) process with constant persistence and spatially correlated forcing.

    They are seen only in the months in which the real lake was observed, with measurement noise, and then treated like
    the real data (trend, monthly climatology, yearly mean). The parameters come from the pooled monthly anomalies.
    """

    def __init__(self, ids, x):
        self.ids, self.months, self.to_years, years, lag = ids, [], [], [], {1: [0, 0], 2: [0, 0], 12: [0, 0], 24: [0, 0]}
        within = {e: [0.0, 0.0, 0.0] for e in ERAS}
        obs = glws[glws.id.isin(ids) & glws.year.between(1993, 2020)].dropna(subset=["level"]).sort_values(["id", "year", "month"])
        z_all = []
        for i in ids:
            d = obs[obs.id == i]
            t = ((d.year - 1993) * 12 + d.month - 1).to_numpy()
            n = len(t)
            both = np.column_stack([pd.get_dummies(d.month).to_numpy(float), (t - t.mean()) / 100])
            prep = np.eye(n) - both @ np.linalg.pinv(both)                 # line and seasons in one fit, as in lakemem.yearly_anomalies
            z = prep @ d.level.to_numpy()
            z = z / z.std()
            z_all.append((d.year.to_numpy(), t, z))
            yr = d.year.to_numpy()[None] == YEARS[:, None]
            has = yr.any(1)
            mean = yr / np.maximum(yr.sum(1, keepdims=True), 1)
            gaps = np.stack([np.interp(YEARS, YEARS[has], unit[has]) for unit in np.eye(len(YEARS))], 1)
            self.months.append(t)
            self.to_years.append(gaps @ mean @ prep)
            years.append(d.year.to_numpy())
            step = t[None] - t[:, None]
            for k in lag:
                lag[k][0] += (z[:, None] * z[None])[step == k].sum()
                lag[k][1] += (step == k).sum()
        r = {k: a / b for k, (a, b) in lag.items()}
        self.ar = float(np.clip(r[2] / r[1], 0.05, 0.99))
        self.signal = float(np.clip(r[1] / self.ar, 0, 1))
        for yr, t, z in z_all:
            for e, (a, b) in ERAS.items():
                for y in range(a, b + 1):
                    k = yr == y
                    if k.sum() > 1:
                        rho = self.ar ** np.abs(t[k][None] - t[k][:, None])
                        n = k.sum()
                        within[e][0] += z[k].var(ddof=1) * (n - 1)
                        within[e][1] += self.signal * (1 - (rho.sum() - n) / (n * (n - 1))) * (n - 1)
                        within[e][2] += n - 1
        noise = {e: max((a - b) / c, 0.05) for e, (a, b, c) in within.items()}
        era_of = lambda y: next(e for e, (a, b) in ERAS.items() if a <= y <= b)
        every = np.concatenate([[noise[era_of(y)] for y in yr] for yr in years])
        self.noise_sd = [np.sqrt([noise[era_of(y)] / every.mean() for y in yr]) for yr in years]
        self.era_noise = {e: round(float(np.sqrt(v / every.mean())), 2) for e, v in noise.items()}
        la, lo = np.radians(lakes.lat[ids].to_numpy()), np.radians(lakes.lon[ids].to_numpy())
        cos = np.sin(la)[:, None] * np.sin(la) + np.cos(la)[:, None] * np.cos(la) * np.cos(lo[:, None] - lo)
        dist = 6371 * np.arccos(np.clip(cos, -1, 1))
        pairs = np.triu_indices(len(ids), 1)
        edges = np.array([0, 100, 200, 400, 800, 1600, 3200, 12000])
        seen = pd.Series(np.corrcoef(x)[pairs]).groupby(pd.cut(dist[pairs], edges)).mean().to_numpy()
        middle = (edges[1:] + edges[:-1]) / 2
        fit = min((np.nansum((seen - r0 * np.exp(-middle / d) - far) ** 2), r0, d, far) for d in (100, 200, 300, 400, 600, 800, 1200)
                  for r0 in np.arange(0.05, 1, 0.05) for far in np.arange(0, 0.13, 0.01))
        scale = 1 / max(self.signal, fit[1] + fit[3])
        cov = scale * (fit[1] * np.exp(-dist / fit[2]) + fit[3])
        np.fill_diagonal(cov, 1)
        val, vec = np.linalg.eigh(cov)
        self.root = vec * np.sqrt(np.clip(val, 1e-9, None))
        self.report = dict(monthly_ar=round(self.ar, 3), signal_share=round(self.signal, 3), lagged_correlation={str(k): round(v, 3) for k, v in r.items()},
                           correlation_near=round(float(fit[1]), 2), length_km=int(fit[2]), correlation_far=round(float(fit[3]), 2), noise_sd_by_sensor_era=self.era_noise)

    def draw(self, n, rng, sensor_noise=False):
        """n draws of yearly anomalies of lakes with a memory that never changes."""
        spin = 60
        force = np.einsum("ij,njt->nit", self.root, rng.standard_normal((n, len(self.ids), 336 + spin)))
        level = np.empty_like(force)
        level[..., 0] = force[..., 0]
        for t in range(1, force.shape[-1]):
            level[..., t] = self.ar * level[..., t - 1] + np.sqrt(1 - self.ar ** 2) * force[..., t]
        out = np.empty((n, len(self.ids), len(YEARS)), np.float32)
        for j, (t, op) in enumerate(zip(self.months, self.to_years)):
            sd = np.sqrt(1 - self.signal) * (self.noise_sd[j] if sensor_noise else 1.0)
            out[:, j] = (np.sqrt(self.signal) * level[:, j][:, t + spin] + sd * rng.standard_normal((n, len(t)))) @ op.T
        return out


def t2_phase(w):
    rows, rng, null = [], generator(2), {}
    for name in ("permafrost continuous", "permafrost discontinuous", "permafrost all"):
        null[name] = L.surrogate(SERIES[name], rng, N_SIM).astype(np.float32)
        rows += compare(SERIES[name], null[name], "phase randomised", name)
    ends = YEARS[w - 1:]
    # published values against draws with the published number of lakes
    result, by_window = {}, []
    for name, key, n, tau_text in (("permafrost continuous", "arctic_continuous_58", 58, 35 / 55), ("permafrost discontinuous", "arctic_discontinuous_11", 11, 29 / 55)):
        x, c = SERIES[name], published[key]
        pick = np.stack([rng.choice(len(x), n, replace=False) for _ in range(N_SIM)])
        sim = L.curve_stats(L.ac1(null[name][np.arange(N_SIM)[:, None], pick], w).mean(1), ends)
        own = L.curve_stats(L.ac1(x[pick], w).mean(1), ends)["rise"]
        low = min(v for y, v in c.items() if y <= 2012)
        obs = dict(tau_in_text=(tau_text, "tau"), tau_of_curve=(L.kendall(np.array([c[y] for y in range(2010, 2021)])), "tau"), rise=(c[2020] - c[2010], "rise"),
                   rise_2019=(c[2019] - c[2010], "rise_2019"), rise_low=(c[2020] - low, "rise_low"))
        result[key] = {k: dict(value=round(float(v), 3), p_constant_persistence=round(float(L.p_upper(sim[s], v)), 4)) for k, (v, s) in obs.items()}
        # the paper gives tau in its text. The curve in its Figure 4 has a larger tau, so both are tested
        last = [c[y] for y in range(2010, 2021)]
        for v in WINDOWS:
            t = L.curve_stats(L.ac1(null[name][np.arange(N_SIM)[:, None], pick], v).mean(1), YEARS[v - 1:])["tau"]
            for source, value, p in (("text", tau_text, 0.006 if n == 58 else 0.03), ("curve in Figure 4", obs["tau_of_curve"][0], kendalltau(range(11), last).pvalue)):
                by_window.append(dict(published_curve=key, tau_from=source, lakes=n, window=v, published_tau=value, p_of_the_standard_test=p, p_constant_persistence_two_sided=L.p_upper(np.abs(t), value - 1e-9),
                                      p_constant_persistence_one_sided=L.p_upper(t, value - 1e-9), tau_reached_by_5_percent_of_draws=np.quantile(t, 0.95),
                                      share_of_draws_called_significant_by_standard_test=(np.abs(t) > 0.49).mean()))
        result[key]["rise_in_random_subsets_of_my_lakes_5_50_95"] = [round(float(q), 3) for q in np.quantile(own, [0.05, 0.5, 0.95])]
    SUMMARY["t2_published"] = result
    TABLES["t2_published_tau_by_window.csv"] = pd.DataFrame(by_window)
    # trends of single lakes. Published for the 58 lakes: 20 up, 8 down, 30 without trend (standard Kendall test, P < 0.05)
    tau = L.kendall(L.ac1(null["permafrost continuous"][:2000], w)[..., ends >= 2010])
    pick = np.stack([rng.choice(tau.shape[1], 58, replace=False) for _ in range(len(tau))])
    tau58 = np.take_along_axis(tau, pick, 1)
    up, down = (tau58 > 0.49).sum(1), (tau58 < -0.49).sum(1)
    SUMMARY["t2_single_lakes"] = dict(published=dict(lakes=58, up=20, down=8), expected_up=round(float(up.mean()), 1), expected_down=round(float(down.mean()), 1),
                                      expected_share_called_significant=round(float((np.abs(tau) > 0.49).mean()), 3),
                                      p_at_least_28_significant=L.p_upper(up + down, 28), p_net_excess_at_least_12=L.p_upper(up - down, 12))
    x = SERIES["permafrost all"]
    k0 = int(np.where(ends == 2010)[0][0])
    sim = mean_curve(null["permafrost all"], w)
    band = np.quantile(sim - sim[:, [k0]], [0.05, 0.5, 0.95], axis=0) + mean_curve(x, w)[k0]
    curves.extend(dict(source="constant persistence, aligned in 2010", group=g, lakes=len(x), window=w, end_year=int(y), ac1=v)
                  for g, line in zip(("5 percent", "median", "95 percent"), band) for y, v in zip(ends, line))
    TABLES["t2_constant_persistence.csv"] = pd.DataFrame(rows)
    note("T2 phase randomised", SUMMARY["t2_published"], SUMMARY["t2_single_lakes"])


def t2_sampled(w, sensor_noise):
    rng = generator(22 if sensor_noise else 21)
    kind = "AR(1), observed months, " + ("noise by sensor era" if sensor_noise else "constant noise")
    x = SERIES["permafrost all"]
    ids = anomaly.index[GROUPS["permafrost all"] & used]
    cont = (lakes.zone[ids] == "continuous").to_numpy()
    model = SampledLakes(ids, x)
    sim = np.concatenate([model.draw(500, rng, sensor_noise) for _ in range(N_SIM // 500)])
    TABLES["t2_constant_persistence.csv"] = pd.DataFrame(compare(x, sim, kind, "permafrost all") + compare(x[cont], sim[:, cont], kind, "permafrost continuous"))
    SUMMARY["t2_sampled_lakes, " + kind] = dict(model.report, mean_ac1_simulated=round(float(L.ac1(sim, 28).mean()), 3), mean_ac1_observed=round(float(L.ac1(x, 28).mean()), 3))
    note("T2", kind, "done")


def t2_constant_noise(w):
    t2_sampled(w, False)


def t2_sensor_noise(w):
    t2_sampled(w, True)


# ---------------------------------------------------------------- T3
def t3_groups(w0):
    rows = []
    for k, (name, x) in enumerate(SERIES.items()):
        null = L.surrogate(x, generator(300 + k), L.draws(x)).astype(np.float32)
        for w in WINDOWS:
            ends = YEARS[w - 1:]
            keep_curve("satellite", name, x, w, ends)
            c = mean_curve(x, w)
            o, sim = L.curve_stats(c, ends), L.curve_stats(mean_curve(null, w), ends)
            n = sim["rise"]
            rows.append(dict(window=w, group=name, lakes=len(x), first=c[0], value_2010=c[ends == 2010][0], value_2020=c[-1], tau=o["tau"], fall=o["fall"], rise=o["rise"], rise_low=o["rise_low"],
                             null_rise_95=np.quantile(n, 0.95), p_rise=L.p_upper(n, o["rise"]), p_tau_two_sided=L.p_upper(np.abs(sim["tau"]), abs(o["tau"]) - 1e-9)))
    TABLES["t3_groups.csv"] = pd.DataFrame(rows)
    note("T3 groups done")


def t3_scaled(w0):
    """The rise if every calendar month is also divided by its standard deviation before the yearly mean, as in the paper. Same lakes as before."""
    scaled, rows = L.yearly_anomalies(glws[glws.year.between(1993, 2020)], scale=True), []
    for k, name in enumerate(("permafrost all", "permafrost continuous", "permafrost discontinuous", "permafrost, altimeter levels", "permafrost, altimeter levels in every year", "permafrost, Landsat area levels")):
        x = L.standardise(L.fill(scaled.reindex(anomaly.index)[GROUPS[name] & used]))
        ends = YEARS[w0 - 1:]
        o, n = L.curve_stats(mean_curve(x, w0), ends), L.curve_stats(mean_curve(L.surrogate(x, generator(350 + k), L.draws(x)).astype(np.float32), w0), ends)["rise"]
        rows.append(dict(window=w0, group=name, lakes=len(x), tau=o["tau"], rise=o["rise"], p_rise=L.p_upper(n, o["rise"]), rise_without_this_step=L.curve_stats(mean_curve(SERIES[name], w0), ends)["rise"]))
    TABLES["t3_scaled_by_month.csv"] = pd.DataFrame(rows)


def t3_difference(control, k):
    """Rise in permafrost lakes minus rise in control lakes. Interval from a bootstrap over 5 by 5 degree blocks of lakes,
    P value from phase randomised series of all lakes of both groups with common phases."""
    rows, rng = [], generator(30 + k)
    name = "permafrost N America" if "N America" in control else "permafrost all"
    a, b = SERIES[name], SERIES[control]
    joint = L.surrogate(np.concatenate([a, b]), rng, N_SIM).astype(np.float32)
    blocks = [pd.factorize((lakes.lat[GROUPS[g] & used] // 5).astype(str) + "_" + (lakes.lon[GROUPS[g] & used] // 5).astype(str))[0] for g in (name, control)]
    for w in WINDOWS:
        k0 = int(np.where(YEARS[w - 1:] == 2010)[0][0])
        boot, value = [], []
        for x, block in zip((a, b), blocks):
            ac = L.ac1(x, w)
            rise = ac[:, -1] - ac[:, k0]
            total, count = np.bincount(block, rise), np.bincount(block)
            pick = rng.integers(0, len(count), (N_SIM, len(count)))
            boot.append(total[pick].sum(1) / count[pick].sum(1))
            value.append(rise.mean())
        lo, hi = np.quantile(boot[0] - boot[1], [0.025, 0.975])
        ca, cb = mean_curve(joint[:, :len(a)], w), mean_curve(joint[:, len(a):], w)
        sim = (ca[:, -1] - ca[:, k0]) - (cb[:, -1] - cb[:, k0])
        rows.append(dict(window=w, permafrost=name, control=control, lakes_permafrost=len(a), lakes_control=len(b), rise_permafrost=value[0], rise_control=value[1], difference=value[0] - value[1],
                         lo95=lo, hi95=hi, p_constant_persistence=L.p_upper(sim, value[0] - value[1])))
    TABLES["t3_difference.csv"] = pd.DataFrame(rows)
    note("T3 difference,", control)


def t3_north_america(w0):
    t3_difference("control N America 45N+", 1)


def t3_eurasia(w0):
    t3_difference("control Eurasia 45N+", 2)


def t3_middle(w0):
    t3_difference("control 25N to 45N", 3)


def t3_south(w0):
    t3_difference("control south of 25N", 4)


# ---------------------------------------------------------------- T4
def without_group_signal(x):
    """Remove from each lake the part that follows the mean of all other lakes (time on the last axis, lakes on the one before)."""
    n = x.shape[-2]
    x = x - x.mean(-1, keepdims=True)
    others = (x.sum(-2, keepdims=True) - x) / (n - 1)
    return x - (x * others).sum(-1, keepdims=True) / (others ** 2).sum(-1, keepdims=True) * others


def t4_shared(w0):
    rng = generator(4)
    common = SERIES["control N America 45N+"].mean(0)
    common = common - common.mean()
    x = SERIES["permafrost N America"]
    beta = (x * common).mean(1, keepdims=True) / common.var()
    rest = x - beta * common
    plain = L.surrogate(x, rng, N_SIM).astype(np.float32)
    plus = L.surrogate(rest, rng, N_SIM).astype(np.float32) + (beta * common).astype(np.float32)
    own, own_null = without_group_signal(x), without_group_signal(plain)
    mean = L.ac1(x.mean(0)[None], w0)[0]
    curves.extend(dict(source="satellite, group signal removed", group="permafrost N America", lakes=len(x), window=w0, end_year=int(y), ac1=v) for y, v in zip(YEARS[w0 - 1:], mean_curve(own, w0)))
    curves.extend(dict(source="satellite, mean series of the group", group="permafrost N America", lakes=len(x), window=w0, end_year=int(y), ac1=v) for y, v in zip(YEARS[w0 - 1:], mean))
    TABLES["yearly_means.csv"] = pd.concat([pd.DataFrame(dict(series="satellite, " + g, lakes=len(SERIES[g]), year=YEARS, value=SERIES[g].mean(0))) for g in ("permafrost N America", "control N America 45N+")])
    SUMMARY["t4_shared"] = dict(ac1_of_group_mean_2010=round(float(mean[2010 - YEARS[w0 - 1]]), 2), ac1_of_group_mean_2020=round(float(mean[-1]), 2), variance_share_of_group_mean=round(float(x.mean(0).var()), 3),
                                r_of_mean_series=round(float(np.corrcoef(common, x.mean(0))[0, 1]), 2), mean_slope=round(float(beta.mean()), 2))
    rows = []
    for w in WINDOWS:
        ends = YEARS[w - 1:]
        a, b = L.curve_stats(mean_curve(x, w), ends), L.curve_stats(mean_curve(rest, w), ends)
        n0, n1 = L.curve_stats(mean_curve(plain, w), ends), L.curve_stats(mean_curve(plus, w), ends)
        rows.append(dict(window=w, lakes=len(x), rise=a["rise"], shift=a["shift"], rise_without_shared_signal=b["rise"], p_rise_constant=L.p_upper(n0["rise"], a["rise"]), p_shift_constant=L.p_upper(n0["shift"], a["shift"]),
                         p_rise_constant_plus_shared=L.p_upper(n1["rise"], a["rise"]), mean_rise_of_constant_plus_shared=n1["rise"].mean()))
        c, n2 = L.curve_stats(mean_curve(own, w), ends), L.curve_stats(mean_curve(own_null, w), ends)
        rows[-1].update({k + "_without_group_signal": c[k] for k in ("tau", "rise", "rise_2019", "rise_low", "shift")})
        rows[-1].update({"p_" + k + "_without_group_signal": L.p_upper(n2[k], c[k]) for k in ("tau", "rise", "rise_2019", "rise_low", "shift")})
    TABLES["t4_shared_signal.csv"] = pd.DataFrame(rows)
    note("T4", SUMMARY["t4_shared"])


# ---------------------------------------------------------------- T5
def lake_years(months, first, last, need, levels=None):
    """Yearly anomalies of gauged lakes. Level jumps above 4 m (30 m in regulated lakes) are changes of the datum. Gauges on the same lake are averaged."""
    d = gauge_levels if levels is None else levels
    d = d[d.month.isin(months) & d.year.between(first, last)].sort_values(["id", "year", "month"]).copy()
    jump = d.groupby("id")["level"].diff().abs() > np.where(gauges.regulated.reindex(d.id) == "no", 4, 30)
    part = jump.groupby(d["id"]).cumsum()
    d["level"] = d["level"] - d.groupby([d["id"], part])["level"].transform("mean")
    a = L.yearly_anomalies(d, years=np.arange(first, last + 1))
    a = a[a.notna().sum(axis=1) >= need]
    return a.groupby(gauges.lake_key.reindex(a.index)).mean()


def t5_gauges(w0):
    rng = generator(5)
    gauges["natural"] = (gauges.regulated == "no") & ~gauges.index.isin(NOT_NATURAL)
    info = gauges.groupby("lake_key").agg(natural=("natural", "all"), cont=("cont", "mean"), disc=("disc", "mean"), spor=("spor", "mean"), isol=("isol", "mean"))
    ice = info[["cont", "disc", "spor", "isol"]].sum(axis=1)
    choose = {"natural, continuous or discontinuous permafrost": info.natural & (info.cont + info.disc > 0.5), "natural, any permafrost": info.natural & (ice > 0.3),
              "natural or regulated, any permafrost": ice > 0.3}
    rows = []
    seasons = {"July to September": (7, 8, 9), "June to October": (6, 7, 8, 9, 10), "all months": tuple(range(1, 13))}
    for season, months in seasons.items():
        a = lake_years(months, 1993, 2020, 25)
        for name, s in choose.items():
            q = a[s.reindex(a.index).to_numpy(bool)]
            x = L.standardise(L.fill(q))
            null = L.surrogate(x, rng, L.draws(x)).astype(np.float32)
            for w in (w0, 15):
                ends = YEARS[w - 1:]
                keep_curve("gauge, " + season, name, x, w, ends)
                each = L.ac1(x, w)
                o, n = L.curve_stats(each.mean(0), ends), L.curve_stats(mean_curve(null, w), ends)
                single = each[:, -1] - each[:, int(np.where(ends == 2010)[0][0])]
                loo = (single.sum() - single) / (len(single) - 1)
                rows.append(dict(season=season, group=name, lakes=len(q), window=w, value_2010=each.mean(0)[ends == 2010][0], value_2020=each.mean(0)[-1], tau=o["tau"], rise=o["rise"],
                                 p_rise=L.p_upper(n["rise"], o["rise"]), p_tau_two_sided=L.p_upper(np.abs(n["tau"]), abs(o["tau"]) - 1e-9), null_rise_95=np.quantile(n["rise"], 0.95), rise_low=o["rise_low"], p_rise_low=L.p_upper(n["rise_low"], o["rise_low"]),
                                 rise_leave_one_out_min=loo.min(), rise_leave_one_out_max=loo.max(), names=" | ".join(q.index) if len(q) < 10 else ""))
    # "any permafrost" means more than 30 percent of the land around the gauge. Other limits for the same months and window
    a = lake_years((7, 8, 9), 1993, 2020, 25)
    for k, limit in enumerate((0.1, 0.5)):
        x = L.standardise(L.fill(a[(info.natural & (ice > limit)).reindex(a.index).to_numpy(bool)]))
        ends, each = YEARS[w0 - 1:], L.ac1(x, w0)
        o, n = L.curve_stats(each.mean(0), ends), L.curve_stats(mean_curve(L.surrogate(x, generator(51 + k), L.draws(x)), w0), ends)
        rows.append(dict(season="July to September", group="natural, any permafrost on more than %d percent of the land" % (100 * limit), lakes=len(x), window=w0, value_2010=each.mean(0)[ends == 2010][0], value_2020=each.mean(0)[-1],
                         tau=o["tau"], rise=o["rise"], p_rise=L.p_upper(n["rise"], o["rise"]), p_tau_two_sided=L.p_upper(np.abs(n["tau"]), abs(o["tau"]))))
    # the group with continuous or discontinuous permafrost depends on Wollaston Lake, whose datum changed between 2010 and 2011. HYDAT gives the conversion, 363.313 m
    joined = gauge_levels.copy()
    joined.loc[(joined.id == "06DA001") & (joined.year >= 2011), "level"] -= 363.313
    name = "natural, continuous or discontinuous permafrost"
    joined = lake_years((7, 8, 9), 1993, 2020, 25, joined)
    # Nonacho Lake has a dam, but HYDAT marks its level gauge as natural. The result with this lake shows what leaving it out does
    kept = lake_years((7, 8, 9), 1993, 2020, 25)
    dam = kept.index == gauges.lake_key["07QD002"]
    kept = kept[choose[name].reindex(kept.index).to_numpy(bool) | dam]
    joined = joined[choose[name].reindex(joined.index).to_numpy(bool)]
    for k, (text, q) in enumerate(((", levels of Wollaston Lake joined with the conversion of HYDAT", joined), (", without Wollaston Lake", joined.drop("06 WOLLASTON LAKE")), (", with Nonacho Lake", kept))):
        x, ends = L.standardise(L.fill(q)), YEARS[w0 - 1:]
        o, n = L.curve_stats(L.ac1(x, w0).mean(0), ends), L.curve_stats(mean_curve(L.surrogate(x, generator(53 + k), L.draws(x)), w0), ends)
        c = L.ac1(x, w0).mean(0)
        rows.append(dict(season="July to September", group=name + text, lakes=len(x), window=w0, value_2010=c[ends == 2010][0], value_2020=c[-1], tau=o["tau"], rise=o["rise"], p_rise=L.p_upper(n["rise"], o["rise"]),
                         p_tau_two_sided=L.p_upper(np.abs(n["tau"]), abs(o["tau"]))))
    # a summer of the outflow counts only if all three months have a value. Here the level gauges follow the same rule (above, any of the three months is enough)
    full = gauge_levels[gauge_levels.month.isin((7, 8, 9)) & gauge_levels.level.notna()]
    full = lake_years((7, 8, 9), 1993, 2020, 25, full[full.groupby(["id", "year"])["month"].transform("size") == 3])
    for k, name in enumerate(("natural, continuous or discontinuous permafrost", "natural, any permafrost")):
        x, ends = L.standardise(L.fill(full[choose[name].reindex(full.index).to_numpy(bool)])), YEARS[w0 - 1:]
        c, null = L.ac1(x, w0).mean(0), mean_curve(L.surrogate(x, generator(56 + k), L.draws(x)), w0)
        o, n = L.curve_stats(c, ends), L.curve_stats(null, ends)
        rows.append(dict(season="July to September", group=name + ", only summers with all three months", lakes=len(x), window=w0, value_2010=c[ends == 2010][0], value_2020=c[-1], tau=o["tau"], rise=o["rise"], p_rise=L.p_upper(n["rise"], o["rise"]),
                         p_tau_two_sided=L.p_upper(np.abs(n["tau"]), abs(o["tau"]))))
    table = pd.DataFrame(rows)
    TABLES["t5_gauges.csv"] = table
    rows = []
    for season, first, need in [(s, *k) for s in seasons for k in ((1965, 52), (1980, 40))]:
        years = np.arange(first, 2024)
        a = lake_years(seasons[season], first, 2023, need)
        for name, s in choose.items():
            q = a[s.reindex(a.index).to_numpy(bool)]
            if len(q) < 3:
                continue
            x = L.standardise(L.fill(q))
            for w in (w0, 15):
                if season == "July to September":
                    keep_curve("gauge from %d" % first, name, x, w, years[w - 1:])
                c = pd.Series(mean_curve(x, w), years[w - 1:])
                change = (c - c.shift(10)).dropna().loc[:2010]
                rise = c[2020] - c[2010]
                rows.append(dict(season=season, first_year=first, group=name, lakes=len(q), window=w, rise_2010_2020=rise, largest_earlier_10_year_rise=change.max() if len(change) else np.nan,
                                 it_ended_in=int(change.idxmax()) if len(change) else 0, share_of_earlier_10_year_changes_as_large=(change >= rise).mean() if len(change) else np.nan,
                                 value_2020=c[2020], value_2023=c[2023], highest_before_2010=c.loc[:2009].max()))
    long = pd.DataFrame(rows)
    TABLES["t5_long_record.csv"] = long
    # is the yearly signal shared by the satellite permafrost lakes seen by gauges?
    a = lake_years((7, 8, 9), 1993, 2020, 25)
    here = GROUPS["permafrost N America"] & used
    rows = []
    for source, s in (("Landsat area levels", here & ~altimeter), ("altimeter levels", here & altimeter)):
        sat = L.standardise(L.fill(anomaly[s])).mean(0)
        for name, c in choose.items():
            gau = L.standardise(L.fill(a[c.reindex(a.index).to_numpy(bool)]))
            sim = L.surrogate(gau.mean(0)[None], rng, N_SIM)[:, 0]
            r = np.corrcoef(sat, gau.mean(0))[0, 1]
            null = (L.standardise(sim) * L.standardise(sat)).mean(1)
            rows.append(dict(satellite=source, lakes_satellite=int(s.sum()), gauges=name, lakes_gauges=len(gau), r_of_yearly_means=r, p_one_sided=L.p_upper(null, r)))
    TABLES["t5_shared_signal_gauges.csv"] = pd.DataFrame(rows)
    means = {name: L.standardise(L.fill(a[c.reindex(a.index).to_numpy(bool)])) for name, c in choose.items()}
    TABLES["yearly_means.csv"] = pd.concat([pd.DataFrame(dict(series="gauge, " + n, lakes=len(v), year=YEARS, value=v.mean(0))) for n, v in means.items()])
    # the same lakes, years and months seen by both sources
    pairs = pd.read_csv(RESULTS / "t1_gauge_pairs.csv").sort_values(["years", "months"]).drop_duplicates("glws_id", keep="last")
    k0 = int(np.where(YEARS[w0 - 1:] == 2010)[0][0])
    rows = []
    for d in pairs.itertuples():
        both = glws[glws.id == d.glws_id].merge(gauge_levels[gauge_levels.id == d.gauge], on=["year", "month"], suffixes=("_s", "_g")).dropna(subset=["level_s", "level_g"])
        both = both[both.year.between(1993, 2020)].sort_values(["year", "month"])
        if both.year.nunique() < 25:
            continue
        both["level_g"] -= both.groupby((both.level_g.diff().abs() > 4).cumsum()).level_g.transform("mean")
        both["id"] = d.glws_id
        s, g = (L.standardise(L.fill(L.yearly_anomalies(both, value=c))) for c in ("level_s", "level_g"))
        ws, wg = L.ac1(s, w0)[0], L.ac1(g, w0)[0]
        rows.append(dict(lake=d.lake, glws_id=d.glws_id, gauge=d.gauge, source=d.source, zone=d.zone, regulated=d.regulated, years=both.year.nunique(), r_yearly=np.corrcoef(s[0], g[0])[0, 1],
                         ac1_satellite=L.ac1(s, 28)[0, 0], ac1_gauge=L.ac1(g, 28)[0, 0], rise_satellite=ws[-1] - ws[k0], rise_gauge=wg[-1] - wg[k0]))
    same = pd.DataFrame(rows).sort_values(["source", "lake"])
    TABLES["t5_same_lakes.csv"] = same
    for source, d in same.groupby("source"):
        SUMMARY["t5_same_lakes, " + source] = dict(lakes=len(d), mean_rise_satellite=round(d.rise_satellite.mean(), 3), mean_rise_gauge=round(d.rise_gauge.mean(), 3),
                                                   r_of_rises=round(d.rise_satellite.corr(d.rise_gauge), 2), lakes_with_same_sign=int((np.sign(d.rise_satellite) == np.sign(d.rise_gauge)).sum()),
                                                   mean_ac1_satellite=round(d.ac1_satellite.mean(), 3), mean_ac1_gauge=round(d.ac1_gauge.mean(), 3))
        note("T5 same lakes", source, SUMMARY["t5_same_lakes, " + source])


TASKS = (t2_phase, t2_constant_noise, t2_sensor_noise, t3_groups, t3_north_america, t3_eurasia, t3_middle, t3_south, t4_shared, t5_gauges, t3_scaled)


def run(job):
    """Run one test in its own process and hand back what it produced."""
    k, w = job
    TASKS[k](w)
    return SUMMARY, TABLES, curves


if __name__ == "__main__":
    W0 = t0_reproduce()
    t1_origin(W0)
    with ProcessPoolExecutor(max_workers=max(1, min(6, (os.cpu_count() or 2) - 1)), max_tasks_per_child=1) as pool:
        for summary, tables, part in pool.map(run, [(k, W0) for k in range(len(TASKS))]):
            SUMMARY.update(summary)
            curves += part
            for name, table in tables.items():
                TABLES[name] = pd.concat([TABLES[name], table]) if name in TABLES else table
    for name, table in TABLES.items():
        save(table, name)
    save(pd.DataFrame(curves), "curves.csv")
    json.dump(SUMMARY, open(RESULTS / "summary.json", "w"), indent=1, default=float)
    note("finished")
