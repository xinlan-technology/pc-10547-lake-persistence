"""Figures for PC-10547. Run after 02_analysis.py, 03_outflow.py and 04_precipitation.py: python 05_figures.py   (writes ../figures)"""
import json
import re
import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from pyproj import Transformer

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lakemem as L

DATA, RESULTS, OUT = HERE.parent / "data", HERE.parent / "results", HERE.parent / "figures"
OUT.mkdir(exist_ok=True)
INK, SOFT, GRID = "#222222", "#5f6368", "#e3e5e8"
BLUE, ORANGE, GREEN, BAND = "#1f5fa8", "#d1602b", "#2a8f6d", "#d9dce0"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": SOFT, "axes.labelcolor": INK, "text.color": INK, "xtick.color": SOFT, "ytick.color": SOFT,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
                     "figure.dpi": 150, "savefig.dpi": 200, "savefig.bbox": "tight", "axes.titlesize": 10.5, "axes.titleweight": "bold", "axes.titlelocation": "left"})
W = json.load(open(RESULTS / "summary.json"))["t0"]["matched_window"]
curves = pd.read_csv(RESULTS / "curves.csv")
published = json.load(open(DATA / "published_fig4.json"))
outflow = pd.read_csv(RESULTS / "outflow_curves.csv")


def curve(source, group, w=W):
    c = curves[(curves.source == source) & (curves.group == group) & (curves.window == w)]
    return c.end_year.to_numpy(), c.ac1.to_numpy()


def outflow_curve(name, w=W):
    c = outflow[(outflow.series == name) & (outflow.window == w)]
    return c.end_year.to_numpy(), c.ac1.to_numpy()


def count(table, name, column):
    """Number of lakes behind a curve, read from the table so that labels cannot go out of date."""
    d = pd.read_csv(RESULTS / table)
    return int(d[(d[column] == name) & (d.window == W)].lakes.iloc[0])


def fig1():
    fig, axes = plt.subplots(1, 2, figsize=(11.6, 4.3), sharey=True, gridspec_kw=dict(wspace=0.06))
    aligned = "constant persistence, aligned in 2010"
    x, lo = curve(aligned, "5 percent")
    _, hi = curve(aligned, "95 percent")
    x2, lo2 = outflow_curve("constant persistence from 2010, 5 percent, permafrost")
    _, hi2 = outflow_curve("constant persistence from 2010, 95 percent, permafrost")
    for ax, u, v, w in ((axes[0], x, lo, hi), (axes[1], x2, lo2, hi2)):
        k = u >= 2010
        ax.fill_between(u[k], v[k], w[k], color=BAND, lw=0)
        ax.axhline(0, color=SOFT, lw=0.8)
        ax.set(xlabel="last year of the %d-year window" % W, xlim=(2000.5, 2024.4), xticks=range(2002, 2021, 3), ylim=(-0.5, 0.5))
        ax.grid(axis="x", visible=False)
    ax = axes[0]
    ax.annotate("grey: 5 to 95 percent of draws\nif persistence never changed", (2010.3, 0.30), color=SOFT, fontsize=9, va="bottom")
    p = published["arctic_continuous_58"]
    ax.plot([int(y) for y in p], list(p.values()), color=INK, lw=1.6, marker="o", ms=4)
    ax.annotate("published,\n58 lakes", (2020, p["2020"]), xytext=(6, -2), textcoords="offset points", color=INK, fontsize=9)
    x, y = curve("satellite", "permafrost all")
    ax.plot(x, y, color=BLUE, lw=2.2, marker="o", ms=5)
    ax.annotate("this work,\n%d lakes" % count("curves.csv", "permafrost all", "group"), (x[-1], y[-1]), xytext=(6, -14), textcoords="offset points", color=BLUE, fontsize=9)
    ax.set(ylabel="mean lag-1 autocorrelation")
    ax.set_title("Satellite database, lakes in permafrost")
    ax = axes[1]
    x, y = curve("satellite", "permafrost, altimeter levels in every year")
    ax.plot(x, y, color=ORANGE, lw=2.2, marker="o", ms=5)
    ax.annotate("altimeter levels,\n%d lakes" % count("curves.csv", "permafrost, altimeter levels in every year", "group"), (x[-1], y[-1]), xytext=(6, -16), textcoords="offset points", color=ORANGE, fontsize=9)
    x, y = outflow_curve("outflow, permafrost")
    ax.plot(x, y, color=GREEN, lw=2.2, marker="s", ms=5)
    ax.annotate("gauged outflow,\n%d lakes" % count("outflow_curves.csv", "outflow, permafrost", "series"), (x[-1], y[-1]), xytext=(6, 1), textcoords="offset points", color=GREEN, fontsize=9)
    ax.annotate("grey: the same for the outflow", (2010.3, 0.42), color=SOFT, fontsize=9, va="bottom")
    ax.set_title("Well measured lakes rise too, but at other times")
    fig.savefig(OUT / "fig1_rise.png")
    plt.close(fig)


def fig2():
    fall, need = (pd.read_csv(RESULTS / f) for f in ("o2_mean_winter_fall.csv", "o3_slowdown.csv"))
    winter, decay, fit, wanted = (pd.read_csv(RESULTS / f) for f in ("o2_release_time.csv", "o2_decay_of_anomalies.csv", "o7_best_factor.csv", "o3_needed.csv"))
    note = json.load(open(RESULTS / "outflow_summary.json"))
    own, release, seen = note["o2_own_recovery_time"], note["o2_release_time"], note["o3"]
    fig, axes = plt.subplots(2, 2, figsize=(11.6, 9.4), gridspec_kw=dict(wspace=0.3, hspace=0.4, width_ratios=(1.12, 1)))
    ax = axes[0, 0]
    pick = lambda d, **k: d[np.logical_and.reduce([d[c] == v for c, v in k.items()])].iloc[0]
    main = dict(winter="December to April", comparison="winters 2003 to 2010 against 2013 to 2020", group="permafrost")
    a, b = pick(winter, correction="none", **main), pick(winter, correction="winters without flow count as a fall of 3 per month", **{**main, "group": "permafrost, the lakes of the main comparison"})
    one = lambda d: (1 + d.change, 1 + d.low_lakes_and_winters, 1 + d.high_lakes_and_winters)
    two = lambda d: tuple(d[["factor", "low", "high"]])
    three = lambda source, measure: tuple(pick(fit, source=source, measure=measure, cause="storage grows")[["best_factor", "low", "high"]])
    c, d = (pick(decay, from_month=10, to_month=3, comparison=k) for k in ("winters 2003 to 2010 against 2013 to 2020", "winters 1994 to 2010 against 2011 to 2020"))
    rows = [("winter fall of the flow, %d lakes" % a.lakes, one(a)), ("with winters that have a month without flow, %d lakes" % b.lakes, one(b)), ("decay of October anomalies, %d lakes" % c.lakes, two(c)), ("the same, winters 1994 to 2020", two(d)),
            ("fit to ERA5 precipitation", three("ERA5", "shape and size")), ("the same, timing only", three("ERA5", "shape only")), ("fit to MERRA-2 (corr.) precipitation", three("MERRA-2 corrected", "shape and size")),
            ("lake alone, from its level, %d lakes" % own["lakes"], (1 + own["change"], 1 + own["low"], 1 + own["high"]))]
    y = np.arange(len(rows), 0, -1) + 1.6
    for k, (name, (value, low, high)) in zip(y, rows):
        ax.plot([low, high], [k, k], color=BLUE, lw=2)
        ax.plot(value, k, "o", color=BLUE, ms=7.5, mec="white", mew=1)
    sudden = wanted[wanted.cause.isin(["sudden change on %.1f" % t for t in (2010.5, 2011, 2011.5, 2012, 2012.5)])].factor_needed_for_the_lakes_with_a_release_time
    slow = wanted[wanted.cause.str.startswith("release time grows")]
    span = slow.cause.str.extract(r"from (\d+) to (\d+)").astype(int)
    short, long = (slow[k].factor_needed_for_the_lakes_with_a_release_time for k in (span[1] - span[0] <= 5, span[1] - span[0] == 10))
    for k, v in ((1, sudden), (0, short), (-1, long)):
        ax.plot([v.min(), v.max()], [k, k], color=ORANGE, lw=8, solid_capstyle="butt")
    ax.axvline(1, color=SOFT, lw=0.9)
    ax.axhline(1.9, color=SOFT, lw=0.8, ls=(0, (1, 2)))
    ax.set(xscale="log", xlim=(0.5, 20), xticks=[0.5, 1, 2, 5, 10, 20], xticklabels=["0.5", "1", "2", "5", "10", "20"], ylim=(-1.7, y[0] + 0.7), yticks=[*y, 1, 0, -1], yticklabels=[*(r[0] for r in rows), "needed, sudden change 2010 to 2012, %d lakes" % a.lakes, "needed, change over 3 to 5 years, %d lakes" % a.lakes, "needed, change over 10 years, %d lakes" % a.lakes],
           xlabel="time after 2010 relative to before")
    ax.minorticks_off()
    ax.grid(axis="y", visible=False)
    ax.set_title("a  Measured (blue) and needed (orange) change")
    ax = axes[0, 1]
    for (period, q), color, dx, mark in zip(fall.groupby("period"), (BLUE, ORANGE), (-0.03, 0.03), "os"):
        ax.errorbar(q.months_after_december + dx, q.ln_flow_relative_to_december, yerr=q.standard_error, color=color, lw=2.2, marker=mark, ms=5.5, elinewidth=1.1, label="winters " + period)
    ax.set(xticks=range(5), xticklabels=["Dec", "Jan", "Feb", "Mar", "Apr"], ylabel="logarithm of outflow relative to December")
    ax.legend(frameon=False, fontsize=9, loc="lower left", title="bars: standard errors", title_fontsize=9, alignment="left")
    ax.set_title("b  Winter fall of the outflow, mean of %d lakes" % release["lakes"])
    need = need[(need.quantity != "level") & need.factor.between(1, 10)]
    looks = [("outlet carries less", "month", BLUE, "o", "outlet carries less, monthly input"), ("outlet carries less", "year", BLUE, "s", "outlet carries less, yearly input"),
             ("storage grows", "month", ORANGE, "o", "storage grows, monthly input"), ("storage grows", "year", ORANGE, "s", "storage grows, yearly input"),
             ("outlet suddenly carries less, storage fills up first", "month", GREEN, "o", "outlet changes suddenly in January 2011, storage fills up first")]
    for ax, column, observed, label, title in ((axes[1, 0], "mean_rise", seen["observed_rise"], "observed rise", "c  Slower recovery would raise the autocorrelation"),
                                               (axes[1, 1], "mean_spread_ratio", seen["observed_spread_ratio"], "observed", "d  Spread of the outflow if only the recovery slows down")):
        for cause, kind, color, mark, name in looks:
            q = need[(need.cause == cause) & need.input.str.contains("per " + kind)]
            ax.plot(q.factor, q[column], color=color, lw=1.9, ls="-" if kind == "month" else (0, (5, 2)), marker=mark, ms=5.5, label=name)
        ax.axhline(observed, color=INK, lw=1.4, ls=(0, (5, 3)))
        ax.annotate("%s, %.2f" % (label, observed), (1.23, observed), xytext=(0, 5), textcoords="offset points", fontsize=9)
        ax.axvline(1 + release["high_lakes_and_winters"], color=SOFT, lw=1.2, ls=(0, (1, 2)))
        ax.annotate("upper limit of the\nwinter fall, %.2f" % (1 + release["high_lakes_and_winters"]), (1.21, 0.98), xycoords=("data", "axes fraction"), color=SOFT, fontsize=9, va="top")
        ax.set(xscale="log", xlim=(0.93, 10.8), xticks=[1, 1.5, 2, 3, 5, 10], xticklabels=["1", "1.5", "2", "3", "5", "10"], xlabel="release time after 2010 relative to before")
        ax.minorticks_off()
        ax.set_title(title)
    axes[1, 0].set(ylabel="mean rise of lag-1 autocorrelation", ylim=(-0.04, 0.95), yticks=np.arange(0, 0.9, 0.2))
    fig.legend(*axes[1, 0].get_legend_handles_labels(), frameon=False, fontsize=9, loc="upper center", bbox_to_anchor=(0.5, 0.06), ncols=3)
    axes[1, 1].set(ylabel="year-to-year spread, after / before", ylim=(0, 1.95))
    axes[1, 1].axhline(1, color=SOFT, lw=0.8)
    fig.savefig(OUT / "fig2_recovery_time.png")
    plt.close(fig)


def fig3():
    """Precipitation as the input of reservoirs whose release time never changes."""
    series = pd.read_csv(RESULTS / "o7_yearly_means.csv", keep_default_na=False, na_values=[""])
    long = pd.read_csv(RESULTS / "o7_curves_since_1981.csv")
    sets = pd.concat([pd.read_csv(RESULTS / f) for f in ("o7_driven_reservoirs.csv", "o7_driven_reservoirs_jra.csv")])
    measured, sets = sets.iloc[0], sets[sets.cause == "storage grows"]
    fig, axes = plt.subplots(2, 2, figsize=(11.6, 9.4), gridspec_kw=dict(wspace=0.24, hspace=0.36))
    looks = (("measured outflow", INK, 2.6, "s", "measured outflow"), ("ERA5", GREEN, 2.0, "o", "simulated, ERA5"), ("MERRA-2 corrected", ORANGE, 2.0, "o", "simulated, MERRA-2 (corr.)"))
    series = series[(series.factor == 1) & (series.cause.isna() | (series.cause == "storage grows"))]
    for ax, table, column, title in ((axes[0, 0], series, "mean_of_standardised_outflow", "a  Outflow simulated with a constant release time"), (axes[0, 1], long, "ac1_of_the_window_that_ends_here", "b  Autocorrelation of %d lakes with a record since 1981" % long.lakes.iloc[0])):
        for source, color, width, mark, name in looks:
            d = table[table.source == source].dropna(subset=[column])
            ax.plot(d.year, d[column], color=color, lw=width, marker=mark, ms=4.5, label=name, zorder=4 if source == "measured outflow" else 3)
        ax.axhline(0, color=SOFT, lw=0.8)
        ax.grid(axis="x", visible=False)
        ax.set_title(title)
    axes[0, 0].set(ylabel="mean summer outflow (standard deviations)", ylim=(-2.1, 1.7), xticks=range(1995, 2021, 5))
    axes[0, 0].legend(frameon=False, fontsize=9, loc="lower left")
    axes[0, 1].set(xlabel="last year of the %d-year window" % W, ylabel="mean lag-1 autocorrelation", xticks=range(1990, 2021, 5))
    order = sets[sets.factor == 1].sort_values("r_of_the_mean_series_with_outflow").source.tolist()
    kinds = sets.drop_duplicates("source").set_index("source").kind.str.replace(", not in the plan", "")
    r_with = sets[sets.factor == 1].set_index("source").r_of_the_mean_series_with_outflow
    for ax, column, label, title in ((axes[1, 0], "rise", "rise of the lag-1 autocorrelation, 2010 to 2020", "c  Rise in all %d data sets" % sets.source.nunique()), (axes[1, 1], "spread_ratio", "year-to-year spread, after / before", "d  Spread in all %d data sets" % sets.source.nunique())):
        for factor, color, face, mark, name in ((1, GREEN, GREEN, "o", "release time constant"), (2, BLUE, "white", "s", "release time doubled after 2010")):
            d = sets[sets.factor == factor].set_index("source")[column]
            ax.plot([d[s] for s in order], range(len(order)), ls="", marker=mark, ms=7.5, mfc=face, mec=color, mew=1.8, label=name, zorder=3)
        ax.axvline(measured[column], color=INK, lw=1.6, ls=(0, (5, 3)), label="measured outflow")
        ax.set(yticks=range(len(order)), yticklabels=["%s, %s, r %.2f" % (s.replace(" not corrected", " (not corr.)").replace(" corrected", " (corr.)"), kinds[s], r_with[s]) for s in order] if ax is axes[1, 0] else [], xlabel=label, ylim=(-0.6, len(order) - 0.4))
        ax.grid(axis="y", visible=False)
        ax.set_title(title)
    axes[1, 0].set_xlim(-0.05, 0.75)
    axes[1, 1].set_xlim(0, 1.7)
    axes[1, 1].axvline(1, color=SOFT, lw=0.8)
    fig.legend(*axes[1, 0].get_legend_handles_labels(), frameon=False, fontsize=9, loc="upper center", bbox_to_anchor=(0.5, 0.055), ncols=3)
    fig.savefig(OUT / "fig3_precipitation.png")
    plt.close(fig)


def fig4():
    means, long = pd.read_csv(RESULTS / "o5_yearly_means.csv"), pd.read_csv(RESULTS / "o5_long_record.csv")
    pick = lambda d: d[(d.first_year == 1970) & (d.season == "July to September")]
    means, row = pick(means), pick(long)[pick(long).window == W].iloc[0]
    fig, axes = plt.subplots(1, 2, figsize=(11.6, 4.1), gridspec_kw=dict(wspace=0.2))
    ax = axes[0]
    dry = means.year.between(2013, 2015)
    ax.bar(means.year[~dry], means.mean_outflow_anomaly[~dry], color=BLUE, width=0.75)
    ax.bar(means.year[dry], means.mean_outflow_anomaly[dry], color=ORANGE, width=0.75)
    ax.annotate("2013 to 2015", (2014, means.mean_outflow_anomaly[dry].min()), xytext=(0, -13), textcoords="offset points", ha="center", color=ORANGE, fontsize=9)
    ax.axhline(0, color=SOFT, lw=0.8)
    ax.set(ylabel="mean summer outflow (standard deviations)", ylim=(-2.1, 1.75), title="Outflow of %d lakes since 1970" % row.lakes)
    ax.grid(axis="x", visible=False)
    ax = axes[1]
    x, y = outflow_curve("outflow from 1970, permafrost")
    ax.axhspan(row.expected_5, row.expected_95, color=BAND, lw=0)
    ax.axhline(row.expected_mean, color=SOFT, lw=1, ls=(0, (4, 3)))
    ax.plot(x, y, color=GREEN, lw=2.2, marker="s", ms=4.5)
    ax.annotate("grey: 5 to 95 percent if the release time never\nchanged and the input has no memory", (1977.5, -0.2), color=SOFT, fontsize=9, va="top")
    for year, dx, dy in ((2010, 0, -15), (2020, -17, 3)):
        ax.annotate(str(year), (year, y[list(x).index(year)]), xytext=(dx, dy), textcoords="offset points", ha="center", fontsize=9.5, fontweight="bold")
    ax.axhline(0, color=SOFT, lw=0.8)
    ax.set(xlabel="last year of the %d-year window" % W, ylabel="mean lag-1 autocorrelation", ylim=(-0.32, 0.68), title="The persistence of outflow has risen before")
    ax.grid(axis="x", visible=False)
    fig.savefig(OUT / "fig4_long_record.png")
    plt.close(fig)


def fig5():
    glws = pd.read_csv(DATA / "glws_natural_lakes_monthly.csv.gz")
    gauge = pd.read_csv(DATA / "hydat_lake_levels_monthly.csv.gz")
    pairs = pd.read_csv(RESULTS / "t1_gauge_pairs.csv")
    show = [("Contwoyto", 277, "10QC003"), ("Wollaston", 87, "06DA001"), ("Ennadai", 247, "06LA003"), ("Athabasca", 21, "07MD001")]
    fig, axes = plt.subplots(2, 4, figsize=(12.2, 5.4), gridspec_kw=dict(hspace=0.55, wspace=0.34))
    for k, (name, i, g) in enumerate(show):
        d = glws[(glws.id == i) & glws.year.between(1993, 2020)].dropna()
        ax = axes[0, k]
        ax.scatter(d.area, d.level, s=13, color=BLUE if k < 3 else ORANGE, alpha=0.75, lw=0)
        ax.set(xlabel="Landsat water area (km²)", ylabel="level in the database (m)" if k == 0 else "")
        ax.set_title(name + ("\nlevel computed from area" if k < 3 else "\nlevel from altimeters"), fontsize=9.5)
        ax.xaxis.set_major_locator(plt.MaxNLocator(3))
        both = d.merge(gauge[gauge.id == g], on=["year", "month"], suffixes=("_s", "_g")).sort_values(["year", "month"])
        both["level_g"] -= both.groupby((both.level_g.diff().abs() > 4).cumsum()).level_g.transform("mean")
        y = both.assign(**{c: both[c] - both.groupby("month")[c].transform("mean") for c in ("level_s", "level_g")}).groupby("year")[["level_s", "level_g"]].mean()
        ax = axes[1, k]
        ax.plot(y.index, y.level_s, color=BLUE if k < 3 else ORANGE, lw=1.8, marker="o", ms=3.5, label="satellite database")
        ax.plot(y.index, y.level_g, color=INK, lw=1.6, marker="s", ms=3, label="gauge")
        r = pairs[(pairs.glws_id == i) & (pairs.gauge == g)].r_yearly.iloc[0]
        ax.set_title("r = %.2f, %d years" % (r, len(y)), fontsize=9.5)
        ax.set(xlabel="year", ylabel="yearly anomaly (m)" if k == 0 else "")
        ax.axhline(0, color=SOFT, lw=0.8)
    fig.legend(handles=[plt.Line2D([], [], color=c, lw=1.8, marker=k, ms=4) for c, k in ((BLUE, "o"), (ORANGE, "o"), (INK, "s"))],
               labels=["database, level computed from area", "database, altimeter level", "gauge"], loc="lower center", ncol=3, frameon=False, fontsize=9, bbox_to_anchor=(0.5, -0.06))
    fig.savefig(OUT / "fig5_level_from_area.png")
    plt.close(fig)


def fig6():
    d = pd.read_csv(RESULTS / "t5_same_lakes.csv")
    note = json.load(open(RESULTS / "summary.json"))
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.7), sharex=True, sharey=True, gridspec_kw=dict(wspace=0.08))
    for ax, source, color, title in zip(axes, ("altimeter", "Landsat area"), (ORANGE, BLUE), ("Level measured by altimeters", "Level computed from Landsat area")):
        q, s = d[d.source == source], note["t5_same_lakes, " + source]
        ax.plot([-1.25, 1.05], [-1.25, 1.05], color=SOFT, lw=1, ls=(0, (4, 3)))
        ax.axhline(0, color=SOFT, lw=0.7)
        ax.axvline(0, color=SOFT, lw=0.7)
        ax.scatter(q.rise_gauge, q.rise_satellite, s=52, color=color, edgecolor="white", lw=1.1, zorder=3)
        ax.set_title("%s\n%d lakes, r = %.2f, same sign in %d" % (title, s["lakes"], s["r_of_rises"], s["lakes_with_same_sign"]), fontsize=10)
        ax.set(xlabel="change seen by the gauge", xlim=(-1.25, 1.05), ylim=(-1.25, 1.05), aspect="equal")
    axes[0].set_ylabel("change seen by the satellite database")
    axes[0].annotate("equal", (0.86, 0.9), rotation=45, fontsize=8.5, color=SOFT, ha="center", va="bottom")
    fig.suptitle("Change of lag-1 autocorrelation from 2010 to 2020 in the same lakes, years and months", x=0.075, y=1.0, ha="left", fontsize=10.5, fontweight="bold")
    fig.savefig(OUT / "fig6_same_lakes.png")
    plt.close(fig)


def fig7():
    """Where the persistence rose: rivers and lake outlets on a map, and every lake against the rivers around it."""
    lakes, table = pd.read_csv(RESULTS / "o6_single_lakes.csv"), pd.read_csv(RESULTS / "o6_lakes_and_rivers.csv")
    rivers, coast = pd.read_csv(RESULTS / "o6_single_rivers.csv"), pd.read_csv(DATA / "coastline.csv")
    to = Transformer.from_crs(4326, "+proj=laea +lat_0=62 +lon_0=-112", always_xy=True).transform
    colour = LinearSegmentedColormap.from_list("rise", ["#1f5fa8", "#8fb0d6", "#dfe1e4", "#ecab8c", "#c04a14"])
    fig, axes = plt.subplots(1, 2, figsize=(11.6, 5.3), gridspec_kw=dict(wspace=0.16, width_ratios=(1.55, 1)))
    ax = axes[0]
    for _, d in coast.groupby("line"):
        ax.plot(*(v / 1e6 for v in to(d.lon.to_numpy(), d.lat.to_numpy())), color="#b4b8be", lw=0.7, zorder=1)
    frozen = lakes[lakes.permafrost]
    look = dict(cmap=colour, vmin=-0.8, vmax=0.8)
    for d, mark, size, edge, width in ((rivers[~rivers.permafrost], "o", 12, "none", 0), (rivers[rivers.permafrost], "o", 46, INK, 0.7), (frozen, "D", 74, INK, 1.4)):
        x, y = to(d.lon.to_numpy(), d.lat.to_numpy())
        dots = ax.scatter(x / 1e6, y / 1e6, c=d.rise, marker=mark, s=size, edgecolors=edge, linewidths=width, zorder=3, **look)
    x, y = to(np.full(60, -118.0), np.linspace(58, 70.2, 60))
    ax.plot(x / 1e6, y / 1e6, color=SOFT, lw=1, ls=(0, (4, 3)), zorder=2)
    ax.annotate("118 W", (x[-1] / 1e6, y[-1] / 1e6), xytext=(0, 4), textcoords="offset points", color=SOFT, fontsize=9, ha="center", bbox=dict(facecolor="white", edgecolor="none", pad=1))
    ax.set(xlim=(-1.75, 1.35), ylim=(-1.38, 1.12), xticks=[], yticks=[], aspect="equal")
    ax.grid(False)
    ax.spines[["left", "bottom"]].set_visible(False)
    ax.legend(handles=[plt.Line2D([], [], ls="", marker=m, ms=s, mfc="#dfe1e4", mec=e, mew=w) for m, s, e, w in (("D", 8, INK, 1.4), ("o", 6.5, INK, 0.7), ("o", 3.5, "#9a9da3", 0.5))],
              labels=["lake outlet, permafrost", "river, permafrost", "river, little or no permafrost"], frameon=False, fontsize=9, loc="upper center", bbox_to_anchor=(0.5, 0.01), ncols=3, columnspacing=1.2, handletextpad=0.3)
    bar = fig.colorbar(dots, ax=ax, orientation="horizontal", fraction=0.045, pad=0.1, aspect=34, ticks=[-0.8, -0.4, 0, 0.4, 0.8])
    bar.outline.set_visible(False)
    bar.set_label("rise of the lag-1 autocorrelation from 2010 to 2020, 9-year windows")
    ax.set_title("a  Rise at lake outlets and at rivers")
    ax = axes[1]
    ax.plot([-0.9, 1.3], [-0.9, 1.3], color=SOFT, lw=1, ls=(0, (4, 3)))
    ax.annotate("equal rise", (0.98, 0.58), color=SOFT, fontsize=9, ha="right")
    ax.axhline(0, color=SOFT, lw=0.8)
    ax.axvline(0, color=SOFT, lw=0.8)
    for d, face, name in ((lakes[~lakes.permafrost], "white", "little or no permafrost"), (frozen, GREEN, "permafrost")):
        d = d.dropna(subset=["mean_rise_of_rivers_within_300_km"])
        ax.plot(d.mean_rise_of_rivers_within_300_km, d.rise, "o", ms=7, mfc=face, mec=GREEN if face == "white" else "white", mew=1.4 if face == "white" else 0.9, label="%s, %d lakes" % (name, len(d)))
    ax.set(xlim=(-0.7, 1.0), ylim=(-0.7, 1.55), xticks=[-0.5, 0, 0.5, 1], yticks=[-0.5, 0, 0.5, 1, 1.5], xlabel="mean rise of the rivers within 300 km", ylabel="rise of the lake outflow")
    ax.legend(frameon=True, framealpha=1, edgecolor="none", fontsize=9, loc="upper left", borderaxespad=0.1)
    ax.set_title("b  Lake by lake")
    fig.savefig(OUT / "fig7_rivers.png")
    plt.close(fig)


for draw in (fig1, fig2, fig3, fig4, fig5, fig6, fig7):
    draw()
print("figures written")
