"""PC-10547. Collect the numbers quoted in README.md from the result tables, so that text and results can be compared.

Run after 02_analysis.py, 03_outflow.py and 04_precipitation.py: python 06_key_numbers.py      (writes ../results/key_numbers.csv)
"""
import json
import sys
from pathlib import Path

import pandas as pd

sys.dont_write_bytecode = True
R = Path(__file__).resolve().parent.parent / "results"
note, flow = json.load(open(R / "summary.json")), json.load(open(R / "outflow_summary.json"))
table = lambda name: pd.read_csv(R / name)
rows = []


def add(claim, what, value, source, digits=3):
    rows.append(dict(claim=claim, quantity=what, value=round(float(value), digits) + 0.0, source=source))


def pick(d, **conditions):
    for k, v in conditions.items():
        d = d[d[k] == v]
    return d.iloc[0]


# claim 1, significance of the published trends
t = table("t2_published_tau_by_window.csv")
for key, name in (("arctic_continuous_58", "58 lakes, continuous permafrost"), ("arctic_discontinuous_11", "11 lakes, discontinuous permafrost")):
    for source in ("text", "curve in Figure 4"):
        d, label = t[(t.published_curve == key) & (t.tau_from == source)], "%s, %s" % (source, name)
        add(1, "published tau, " + label, d.published_tau.iloc[0], "Brovkin et al. 2025", 2)
        add(1, "P of the standard test, " + label, d.p_of_the_standard_test.iloc[0], "Brovkin et al. 2025" if source == "text" else "t2_published_tau_by_window.csv", 4)
        add(1, "two-sided P with constant persistence, 9-year window, " + label, pick(d, window=9).p_constant_persistence_two_sided, "t2_published_tau_by_window.csv", 2)
        add(1, "smallest two-sided P, windows of 8 to 15 years, " + label, d.p_constant_persistence_two_sided.min(), "t2_published_tau_by_window.csv", 2)
        add(1, "largest two-sided P, windows of 8 to 15 years, " + label, d.p_constant_persistence_two_sided.max(), "t2_published_tau_by_window.csv", 2)
    for k, years in (("rise", "2010 to 2020"), ("rise_2019", "2010 to 2019")):
        add(1, "rise of the published curve from %s, %s" % (years, name), note["t2_published"][key][k]["value"], "summary.json", 2)
        add(1, "its one-sided P with constant persistence, %s, %s" % (years, name), note["t2_published"][key][k]["p_constant_persistence"], "summary.json")
add(1, "window length that matches the published curve best, years", note["t0"]["matched_window"], "t0_reproduction.csv", 0)
add(1, "share of single lakes with constant persistence that the standard test calls significant", note["t2_single_lakes"]["expected_share_called_significant"], "summary.json", 2)

t = table("t2_constant_persistence.csv")
for r in t[t.group == "permafrost all"].itertuples():
    name = "all satellite lakes, window of %d years, %s, " % (r.window, r.null)
    add(7, name + "rise", r.rise, "t2_constant_persistence.csv", 2)
    add(7, name + "one-sided P", r.p_rise, "t2_constant_persistence.csv", 3)
    if r.window == 9:
        add(7, name + "one-sided P of the rise until 2019", r.p_rise_2019, "t2_constant_persistence.csv", 2)
        add(7, name + "one-sided P of tau", r.p_tau, "t2_constant_persistence.csv", 2)
for null, name in (("AR(1), observed months, constant noise", "constant noise"), ("AR(1), observed months, noise by sensor era", "noise by sensor era")):
    d = t[(t.null == null) & (t.group == "permafrost all")]
    for w0, p in zip(d.window, d.p_rise):
        add(7, "144 satellite lakes against simulated lakes with real gaps, %s, window of %d years, one-sided P of the rise" % (name, w0), p, "t2_constant_persistence.csv", 4)
t = table("t3_groups.csv")
for r in t[t.group == "permafrost, altimeter levels in every year"].itertuples():
    add(2, "altimeter levels in every year, window of %d years, rise" % r.window, r.rise, "t3_groups.csv", 2)
    add(2, "altimeter levels in every year, window of %d years, one-sided P" % r.window, r.p_rise, "t3_groups.csv", 3)

# claim 2, the rise in lakes that were measured well
o, g, l = table("o1_outflow_rise.csv"), table("t3_groups.csv"), table("t5_gauges.csv")
SUMMER = "logarithm of flow, July to September"
main = pick(o, series=SUMMER, group="permafrost", window=9)
scaled = table("t3_scaled_by_month.csv")
sets = (("gauged outflow, July to September", main, "o1_outflow_rise.csv"),
        ("satellite altimeter levels", pick(g, group="permafrost, altimeter levels", window=9), "t3_groups.csv"),
        ("altimeter levels in every year", pick(g, group="permafrost, altimeter levels in every year", window=9), "t3_groups.csv"),
        ("water level gauges, July to September", pick(l, season="July to September", group="natural, continuous or discontinuous permafrost", window=9), "t5_gauges.csv"),
        ("water level gauges in any permafrost zone, July to September", pick(l, season="July to September", group="natural, any permafrost", window=9), "t5_gauges.csv"),
        ("all satellite lakes", pick(g, group="permafrost all", window=9), "t3_groups.csv"),
        ("lakes with levels from Landsat area", pick(g, group="permafrost, Landsat area levels", window=9), "t3_groups.csv"),
        ("altimeter levels in every year, every month scaled by its spread", pick(scaled, group="permafrost, altimeter levels in every year"), "t3_scaled_by_month.csv"),
        ("all satellite lakes, every month scaled by its spread", pick(scaled, group="permafrost all"), "t3_scaled_by_month.csv"),
        ("gauged outflow, little or no permafrost", pick(o, series=SUMMER, group="little or no permafrost", window=9), "o1_outflow_rise.csv"))
for name, d, source in sets:
    add(2, name + ", lakes", d.lakes, source, 0)
    add(2, name + ", rise of lag-1 autocorrelation from 2010 to 2020", d.rise, source, 2)
    add(2, name + ", one-sided P with constant persistence", d.p_rise, source, 4)
    if "p_tau_two_sided" in d.index:
        add(2, name + ", Kendall tau of the windows that end in 2010 to 2020", d.tau, source, 2)
        add(2, name + ", two-sided P of this tau with constant persistence", d.p_tau_two_sided, source, 3)
add(2, "outflow, value of the window that ends in 2010", main.value_2010, "o1_outflow_rise.csv", 2)
add(2, "outflow, value of the window that ends in 2020", main.value_2020, "o1_outflow_rise.csv", 2)
add(2, "outflow, lakes that rise", main.lakes_up, "o1_outflow_rise.csv", 0)
add(2, "outflow, two-sided P with constant persistence", main.p_rise_two_sided, "o1_outflow_rise.csv", 3)
add(2, "outflow, effective number of independent lakes", flow["o1_effective_number_of_independent_lakes"], "outflow_summary.json", 1)
s = o[(o.group == "permafrost") & (o.series == SUMMER)]
add(2, "outflow, smallest rise for windows of 8 to 15 years", s.rise.min(), "o1_outflow_rise.csv", 2)
add(2, "outflow, smallest two-sided P of tau for windows of 8 to 12 years", s[s.window <= 12].p_tau_two_sided.min(), "o1_outflow_rise.csv", 3)
add(2, "outflow, largest two-sided P of tau for windows of 8 to 12 years", s[s.window <= 12].p_tau_two_sided.max(), "o1_outflow_rise.csv", 3)
add(2, "outflow, smallest two-sided P of tau for windows of 13 to 15 years", s[s.window >= 13].p_tau_two_sided.min(), "o1_outflow_rise.csv", 2)
add(2, "outflow, largest two-sided P of tau for windows of 13 to 15 years", s[s.window >= 13].p_tau_two_sided.max(), "o1_outflow_rise.csv", 2)
add(2, "outflow, two-sided P of tau for 15-year windows", s[s.window == 15].p_tau_two_sided.iloc[0], "o1_outflow_rise.csv", 2)
add(2, "outflow, largest rise for windows of 8 to 15 years", s.rise.max(), "o1_outflow_rise.csv", 2)
add(2, "outflow, largest P for windows of 8 to 15 years", s.p_rise.max(), "o1_outflow_rise.csv")
add(2, "outflow, smallest P for windows of 8 to 15 years if the decade is not fixed in advance", s.p_largest_10_year_rise.min(), "o1_outflow_rise.csv", 2)
add(2, "outflow, largest P for windows of 8 to 15 years if the decade is not fixed in advance", s.p_largest_10_year_rise.max(), "o1_outflow_rise.csv", 2)
for what, name in (("one mean and one variance per window", "the other common estimator"), ("without 10RA001, 06HB002 and 06KC003", "without three doubtful stations")):
    d = pick(o, series=SUMMER + ", " + what, window=9)
    add(2, "outflow, %s, rise" % name, d.rise, "o1_outflow_rise.csv", 2)
    add(2, "outflow, %s, one-sided P" % name, d.p_rise, "o1_outflow_rise.csv")
s = o[(o.group == "permafrost") & (o.window == 9) & o.series.str.startswith("logarithm") & ~o.series.str.contains("whole|without|one mean")]
add(2, "outflow, smallest rise for other months", s.rise.min(), "o1_outflow_rise.csv", 2)
add(2, "outflow, largest rise for other months", s.rise.max(), "o1_outflow_rise.csv", 2)
add(2, "outflow, largest P for other months (June included)", s.p_rise.max(), "o1_outflow_rise.csv", 2)
d = pick(o, series="logarithm of the mean flow, July to September", group="permafrost", window=9)
add(2, "outflow, logarithm of the mean flow as yearly value, rise", d.rise, "o1_outflow_rise.csv", 2)
add(2, "outflow, logarithm of the mean flow as yearly value, one-sided P", d.p_rise, "o1_outflow_rise.csv")
for need, v in ((n, flow["o1_whole_year_and_summer_in_the_same_lakes_with_%d_years" % n]) for n in (25, 23, 21)):
    for k, what, digits in (("lakes", "lakes", 0), ("rise_whole_year", "rise with the flow of all months", 2), ("rise_summer", "rise with the flow of July to September", 2)):
        add(2, "outflow, lakes with %d or more complete years, %s" % (need, what), v[k], "outflow_summary.json", digits)
for near, v in flow["o1_satellite_lakes_near_the_gauges"].items():
    for k, what, digits in (("satellite_lakes", "lakes", 0), ("r_of_the_mean_series_2012_to_2020", "correlation of their mean level with the mean outflow, 2012 to 2020", 2), ("p_one_sided", "one-sided P of this correlation", 3),
                            ("r_without_2020", "the same correlation without 2020", 2), ("r_of_the_mean_series_2002_to_2010", "the same correlation, 2002 to 2010", 2), ("rise", "rise", 2), ("rise_with_2013_to_2015_set_to_the_mean", "rise with 2013 to 2015 set to the mean", 2),
                            ("outlets_with_such_lakes", "outlets with such lakes", 0), ("r_of_the_rises_outlet_by_outlet", "correlation of the rises outlet by outlet", 2)):
        add(2, "satellite lakes %s, %s" % (near, what), v[k], "outflow_summary.json", digits)
y = table("o1_one_year_left_out.csv")
for treatment in ("its pairs of years dropped", "filled like a gap", "filled like a gap, in the random series too"):
    d = y[(y.treatment == treatment) & (y.year_left_out != "none")]
    add(2, "outflow, one year left out, %s, years tried" % treatment, len(d), "o1_one_year_left_out.csv", 0)
    add(2, "outflow, one year left out, %s, smallest rise" % treatment, d.rise.min(), "o1_one_year_left_out.csv", 2)
    add(2, "outflow, one year left out, %s, largest rise" % treatment, d.rise.max(), "o1_one_year_left_out.csv", 2)
    add(2, "outflow, one year left out, %s, cases with P below 0.05" % treatment, (d.p_one_sided < 0.05).sum(), "o1_one_year_left_out.csv", 0)
    for r in d[d.p_one_sided >= 0.05].itertuples():
        add(2, "outflow, without %s, %s, rise" % (r.year_left_out, treatment), r.rise, "o1_one_year_left_out.csv", 2)
        add(2, "outflow, without %s, %s, one-sided P" % (r.year_left_out, treatment), r.p_one_sided, "o1_one_year_left_out.csv", 2)
for limit in (10, 50):
    d = pick(l, season="July to September", group="natural, any permafrost on more than %d percent of the land" % limit)
    name = "water level gauges with permafrost on more than %d percent of the land, " % limit
    add(2, name + "lakes", d.lakes, "t5_gauges.csv", 0)
    add(2, name + "rise", d.rise, "t5_gauges.csv", 2)
    add(2, name + "one-sided P", d.p_rise, "t5_gauges.csv", 3)
    add(2, name + "tau", d.tau, "t5_gauges.csv", 2)
    add(2, name + "two-sided P of tau", d.p_tau_two_sided, "t5_gauges.csv", 2)
for text in ("natural, continuous or discontinuous permafrost", "natural, any permafrost"):
    d = pick(l, group=text + ", only summers with all three months")
    for column, what, digits in (("lakes", "lakes", 0), ("rise", "rise", 2), ("p_rise", "one-sided P", 3)):
        add(2, "water level gauges, %s, only summers with all three months, %s" % (text, what), d[column], "t5_gauges.csv", digits)
for text in (", levels of Wollaston Lake joined with the conversion of HYDAT", ", without Wollaston Lake"):
    d = pick(l, group="natural, continuous or discontinuous permafrost" + text)
    add(2, "water level gauges, July to September" + text + ", rise", d.rise, "t5_gauges.csv", 2)
    add(2, "water level gauges, July to September" + text + ", one-sided P", d.p_rise, "t5_gauges.csv", 3)
for text in ("without the two lakes with the largest rise, 10RA001 and 07TA001", "summers with a missing month count too"):
    d = pick(o, series="logarithm of flow, July to September, " + text)
    for column, what, digits in (("lakes", "lakes", 0), ("rise", "rise", 2), ("p_rise", "one-sided P", 3), ("p_rise_two_sided", "two-sided P", 3)):
        add(2, "outflow, %s, %s" % (text, what), d[column], "o1_outflow_rise.csv", digits)
add(2, "rise in permafrost lakes minus other gauged lakes", flow["o1_difference_permafrost_minus_other"]["value"], "outflow_summary.json", 2)
add(2, "lower 95 percent limit of this difference", flow["o1_difference_permafrost_minus_other"]["low"], "outflow_summary.json", 2)
add(2, "upper 95 percent limit of this difference", flow["o1_difference_permafrost_minus_other"]["high"], "outflow_summary.json", 2)

# claim 3, recovery
own, m, seen, n = flow["o2_own_recovery_time"], flow["o2_release_time"], flow["o3"], table("o3_slowdown.csv")
lowflow, wide = flow["o2_change_of_own_recovery_time_at_the_flow_of_each_period"], table("o3_free_input.csv")
SUDDEN = "outlet suddenly carries less, storage fills up first"
add(3, "own recovery time, lakes", own["lakes"], "outflow_summary.json", 0)
add(3, "own recovery time, mean change, percent", 100 * own["change"], "outflow_summary.json", 1)
add(3, "own recovery time, lower 95 percent limit, percent", 100 * own["low"], "outflow_summary.json", 1)
add(3, "own recovery time, upper 95 percent limit, percent", 100 * own["high"], "outflow_summary.json", 1)
for k, what in (("change", "mean change"), ("low", "lower 95 percent limit"), ("high", "upper 95 percent limit"), ("median_change", "median change")):
    add(3, "own recovery time at the flow of each period, %s, percent" % what, 100 * lowflow[k], "outflow_summary.json", 1)
v = table("o2_lakes.csv")
add(3, "release time, single lakes, smallest change, percent", 100 * v.change_of_release_time.min(), "o2_lakes.csv", 0)
add(3, "release time, single lakes, largest change, percent", 100 * v.change_of_release_time.max(), "o2_lakes.csv", 0)
add(3, "winters without flow that are left out, stations", flow["o2_winters_without_flow"]["stations"], "outflow_summary.json", 0)
add(3, "winters without flow that are left out, 2003 to 2010 and 2013 to 2020", flow["o2_winters_without_flow"]["before"] + flow["o2_winters_without_flow"]["after"], "outflow_summary.json", 0)
add("method", "release time in the simulations, winters 1994 to 2020, median of the lakes, months", v.release_months_1994_2020.median(), "o2_lakes.csv", 1)
for name, code in (("Dubawnt River", "06KC003"), ("Back River", "10RA001")):
    add("method", "release time in the simulations, winters 1994 to 2020, %s, months" % name, pick(v, id=code).release_months_1994_2020, "o2_lakes.csv", 1)
add("limits", "basins of the 14 lakes, smallest, km2", v.basin_km2.min(), "o2_lakes.csv", 0)
add("limits", "basins of the 14 lakes, largest, km2", v.basin_km2.max(), "o2_lakes.csv", 0)
q = pick(v, id="07SB010")
add(3, "own recovery time at the flow of each period, change below Reid Lake, percent", 100 * q.change_of_own_recovery_time_at_the_flow_of_each_period, "o2_lakes.csv", 0)
add(3, "median summer flow below Reid Lake, 2013 to 2020 relative to 2003 to 2010, percent", 100 * q["median_summer_flow_2013_2020"] / q["median_summer_flow_2003_2010"], "o2_lakes.csv", 0)
add(3, "own recovery time, lakes with a known area", own["lakes_with_area"], "outflow_summary.json", 0)
add(3, "own recovery time, shortest, months", own["months_min"], "outflow_summary.json", 1)
add(3, "own recovery time, median, months", own["months_median"], "outflow_summary.json", 1)
add(3, "own recovery time, longest, months", own["months_max"], "outflow_summary.json", 0)
add(3, "release time, lakes", m["lakes"], "outflow_summary.json", 0)
add(3, "release time, median, winters 2003 to 2010, months", m["median_time_before"], "outflow_summary.json", 1)
add(3, "release time, median, winters 2013 to 2020, months", m["median_time_after"], "outflow_summary.json", 1)
add(3, "release time, mean change, percent", 100 * m["change"], "outflow_summary.json", 0)
add(3, "release time, lower 95 percent limit, percent", 100 * m["low_lakes_and_winters"], "outflow_summary.json", 0)
add(3, "release time, upper 95 percent limit, percent", 100 * m["high_lakes_and_winters"], "outflow_summary.json", 0)
add(3, "release time, lakes with a longer time after 2010", m["lakes_slower"], "outflow_summary.json", 0)
late = pick(table("o2_release_time.csv"), group="permafrost", comparison="winters 2003 to 2010 against 2016 to 2023")
for column, what in (("lakes", "lakes"), ("change", "mean change"), ("low_lakes_and_winters", "lower 95 percent limit"), ("high_lakes_and_winters", "upper 95 percent limit")):
    add(3, "release time, winters 2016 to 2023 against 2003 to 2010, %s%s" % (what, "" if column == "lakes" else ", percent"), late[column] * (1 if column == "lakes" else 100), "o2_release_time.csv", 0)
add(3, "correlation of the rise with the change of the release time, lake by lake", flow["o2_r_of_the_rise_with_the_change_of_the_release_time"], "outflow_summary.json", 2)
add(3, "rise of lag-1 autocorrelation from 2010 to 2020 in exactly these lakes", m["rise_in_these_lakes"], "outflow_summary.json", 2)
add(3, "one-sided P of this rise with constant persistence", m["p_rise_in_these_lakes"], "outflow_summary.json", 4)
add(3, "two-sided P of this rise with constant persistence", m["p_rise_in_these_lakes_two_sided"], "outflow_summary.json", 2)
add(3, "lakes without a release time", flow["o2_lakes_without_release_time"]["lakes"], "outflow_summary.json", 0)
add(3, "rise of lag-1 autocorrelation in these lakes", flow["o2_lakes_without_release_time"]["rise"], "outflow_summary.json", 2)
t = table("o2_release_time.csv")
for fall in (1, 3, 5):
    for winter in ("December to April", "December to March", "January to April"):
        d = pick(t, group="permafrost", winter=winter, correction="winters without flow count as a fall of %d per month" % fall)
        name = "release time, winters without flow counted as a fall of ln flow by %d per month, %s, " % (fall, winter)
        add(3, name + "lakes", d.lakes, "o2_release_time.csv", 0)
        for column, what in (("change", "mean change"), ("low_lakes_and_winters", "lower 95 percent limit"), ("high_lakes_and_winters", "upper 95 percent limit")):
            add(3, name + what + ", percent", 100 * d[column], "o2_release_time.csv", 0)
t = table("o2_decay_of_anomalies.csv")
short = {"winters 2003 to 2010 against 2013 to 2020": "winters 2003 to 2010 against 2013 to 2020", "winters 1994 to 2010 against 2011 to 2020": "winters 1994 to 2010 against 2011 to 2020",
         "winters 2003 to 2010 against 2016 to 2023": "winters 2003 to 2010 against 2016 to 2023", "winters 1994 to 2010 against 2011 to 2023": "winters 1994 to 2010 against 2011 to 2023"}
versions = {"flow, with Lac La Martre and Back River": "with Lac La Martre and Back River", "logarithm of the flow, lakes with a release time": "logarithm of the flow"}
for r in t[t.version.isin(versions)].itertuples():
    for column, what, digits in (("lakes", "lakes", 0), ("factor", "factor", 2), ("low", "factor, lower 95 percent limit", 2), ("high", "factor, upper 95 percent limit", 2)):
        add(3, "decay of October anomalies until March, %s, %s, %s" % (versions[r.version], r.comparison, what), getattr(r, column), "o2_decay_of_anomalies.csv", digits)
t = t[~t.version.isin(versions)]
for comparison in short:
    d = pick(t, from_month=10, to_month=3, comparison=comparison)
    name = "decay of October anomalies until March, %s, " % comparison
    add(3, name + "lakes", d.lakes, "o2_decay_of_anomalies.csv", 0)
    for column, what, digits in (("share_left_before", "share left before", 2), ("share_left_after", "share left after", 2), ("months_before", "months before", 1), ("months_after", "months after", 1), ("factor", "factor", 2),
                                 ("low", "factor, lower 95 percent limit", 2), ("high", "factor, upper 95 percent limit", 2), ("share_of_draws_with_a_factor_of_2_or_more", "share of draws with a factor of 2 or more", 2)):
        add(3, name + what, d[column], "o2_decay_of_anomalies.csv", digits)
    others = t[(t.comparison == comparison) & ~((t.from_month == 10) & (t.to_month == 3))].factor
    add(3, "decay of anomalies, other pairs of months, %s, smallest factor" % comparison, others.min(), "o2_decay_of_anomalies.csv", 1)
    add(3, "decay of anomalies, other pairs of months, %s, largest factor" % comparison, others.max(), "o2_decay_of_anomalies.csv", 1)
t = table("o2_decay_simulated.csv")
for f, column, what in ((1, "share_with_an_estimate_as_high_as_observed", "high"), (2, "share_with_an_estimate_as_low_as_observed", "low")):
    v = t[(t.spread_of_the_winter_input == 1) & (t.true_factor == f)][column]
    for end, x in (("smallest", v.min()), ("largest", v.max())):
        add(3, "decay of October anomalies, winter input as variable as summer input, true factor %d, share of simulated records with a factor as %s as observed, %s of two simulations" % (f, what, end), x, "o2_decay_simulated.csv")
t = t[t.spread_of_the_winter_input == t.spread_of_the_winter_input.min()]
add(3, "mean correlation of the flow of October and March, winters 1994 to 2020, measured", flow["o2_mean_correlation_of_october_and_march_flow_1994_to_2020"], "outflow_summary.json", 2)
for r in t[t.true_factor == 1].itertuples():
    add(3, "the same correlation in the simulation, release time " + r.release_time_before, r.mean_correlation_of_october_and_march, "o2_decay_simulated.csv", 2)
for f in sorted(t.true_factor.unique()):
    d = t[t.true_factor == f]
    for column, what, digits in (("share_with_an_estimate_as_high_as_observed", "share of simulated records with a factor as high as observed", 2), ("share_with_an_estimate_as_low_as_observed", "share of simulated records with a factor as low as observed", 3),
                                 ("mean_rise_of_the_yearly_autocorrelation", "mean rise of the yearly autocorrelation", 2)):
        for end, v in (("smallest", d[column].min()), ("largest", d[column].max())):
            add(3, "decay of October anomalies, true factor %g, %s, %s of two simulations" % (f, what, end), v, "o2_decay_simulated.csv", digits)
for f, share in flow["o2_power_of_the_winter_test"].items():
    if not f.endswith(" 1"):
        add(3, "share of data sets in which the winter test finds a release time longer by a factor of " + f.split()[-1], share, "outflow_summary.json", 2)
add(3, "year-to-year spread of outflow, 2012 to 2020 over 2002 to 2010", seen["observed_spread_ratio"], "outflow_summary.json", 2)
add(3, "lakes with a larger spread", seen["lakes_with_larger_spread"], "outflow_summary.json", 0)
add(3, "the same spread without the years 2013 to 2015", seen["observed_spread_ratio_without_2013_to_2015"], "outflow_summary.json", 2)
add(3, "lakes with a larger spread without the years 2013 to 2015", seen["lakes_with_larger_spread_without_2013_to_2015"], "outflow_summary.json", 0)
add(3, "the same spread with measured years only", flow["o3_spread_with_measured_years_only"]["spread_ratio"], "outflow_summary.json", 2)
add(3, "lakes with a larger spread with measured years only", flow["o3_spread_with_measured_years_only"]["lakes_with_larger_spread"], "outflow_summary.json", 0)
for y in ("2010", "2011", "2012", "2013", "2014", "2015"):
    add(3, "mean outflow of the summer %s against 1993 to 2010, percent" % y, 100 * flow["o3_outflow_against_1993_to_2010"][y], "outflow_summary.json", 0)
add(3, "spread of ln outflow from summer to summer, 1993 to 2010", flow["o3_outflow_against_1993_to_2010"]["spread of ln outflow over the years 1993 to 2010"], "outflow_summary.json", 2)
w, c = table("o3_needed.csv"), table("o3_sudden_change.csv")
early, late = (["sudden change on %.1f" % t for t in v] for v in ((2010.5, 2011, 2011.5, 2012, 2012.5), (2013, 2013.5)))
for name, d in (("sudden change of the outlet between July 2010 and July 2012", w[w.cause.isin(early)]), ("sudden change of the outlet in January 2011 or 2012", w[w.cause.isin(["sudden change on 2011.0", "sudden change on 2012.0"])]),
                ("storage grows", w[w.cause == "storage grows"]), ("outlet carries less", w[w.cause == "outlet carries less"])):
    for column, what in (("factor_needed_for_all_lakes", "needed factor for the rise of all lakes"), ("factor_needed_for_the_lakes_with_a_release_time", "needed factor for the rise of the lakes with a release time"), ("rise_at_a_factor_of_2", "rise at a factor of 2")):
        add(3, "%s, %s, smallest" % (name, what), d[column].min(), "o3_needed.csv", 1 if "needed" in what else 2)
        add(3, "%s, %s, largest" % (name, what), d[column].max(), "o3_needed.csv", 1 if "needed" in what else 2)
add(3, "sudden change of the outlet in 2013, rise at a factor of 2, largest", w[w.cause.isin(late)].rise_at_a_factor_of_2.max(), "o3_needed.csv", 2)
between = w[w.factor_needed_for_the_lakes_with_a_release_time.notna()].factor_between_the_winters_of_the_test_that_belongs_to_it
add(3, "release time grows over 3 to 10 years, release time of the winters 2013 to 2020 over that of 2003 to 2010 where the rise of the lakes with a release time is reached, smallest", between.min(), "o3_needed.csv", 2)
add(3, "sudden change of the outlet in 2013, largest rise for any factor up to 10", c[c.change_on >= 2013].mean_rise.max(), "o3_sudden_change.csv", 2)
for f in (2, 3, 5, 10):
    d = c[(c.factor == f) & (c.change_on < 2013)]
    for column, what, digits in (("change_of_the_outflow_in_the_first_summer", "outflow of the first summer, percent", 0), ("share_with_rise_and_spread", "share of draws with at least the observed rise and spread", 3)):
        for end, v in (("smallest", d[column].min()), ("largest", d[column].max())):
            add(3, "sudden change of the outlet by a factor of %d between July 2010 and July 2012, %s, %s" % (f, what, end), v * (100 if "percent" in what else 1), "o3_sudden_change.csv", digits)
for when, days in (("between July 2010 and July 2011", (2010.5, 2011, 2011.5)), ("in January 2012", (2012,)), ("in July 2012", (2012.5,))):
    d = c[(c.factor == 2) & c.change_on.isin(days)]
    for end, v in (("smallest", d.mean_spread_ratio.min()), ("largest", d.mean_spread_ratio.max())):
        add(3, "sudden change of the outlet by a factor of 2 %s, spread ratio, %s" % (when, end), v, "o3_sudden_change.csv", 2)
d = n[(n.factor == 1.18) & (n.quantity != "level") & (n.cause != SUDDEN)]
e = c[(c.factor == 1.18) & (c.change_on < 2013)]
for name, v in (("filling of the storage left out", d.mean_rise), ("sudden change between July 2010 and July 2012", e.mean_rise)):
    add(3, "simulated, release time longer by the upper limit of the winter test (1.18), %s, mean rise, smallest" % name, v.min(), "o3_slowdown.csv" if name[0] == "f" else "o3_sudden_change.csv", 2)
    add(3, "simulated, release time longer by the upper limit of the winter test (1.18), %s, mean rise, largest" % name, v.max(), "o3_slowdown.csv" if name[0] == "f" else "o3_sudden_change.csv", 2)
for f, name in ((1.18, "release time longer by the upper limit of the winter test (1.18)"), (1, "release time unchanged")):
    v = n[(n.factor == f) & (n.quantity != "level")].share_of_draws_with_at_least_the_observed_rise_in_these_lakes
    for end, x in (("smallest", v.min()), ("largest", v.max())):
        add(3, "simulated, %s, records that reach the measured rise of the lakes with a release time, percent, %s" % (name, end), 100 * x, "o3_slowdown.csv", 0)
    v = c[(c.factor == f) & (c.change_on < 2013)].share_of_draws_with_at_least_the_observed_rise_in_these_lakes
    for end, x in (("smallest", v.min()), ("largest", v.max())):
        add(3, "simulated, %s, sudden change between July 2010 and July 2012, records that reach the measured rise of the lakes with a release time, percent, %s" % (name, end), 100 * x, "o3_sudden_change.csv", 0)
for f in (1.25, 2, 3, 5, 10):
    d = n[(n.factor == f) & (n.cause == SUDDEN)]
    for column, what in (("mean_rise", "mean rise"), ("mean_spread_ratio", "mean spread ratio")):
        for end, v in (("smallest", d[column].min()), ("largest", d[column].max())):
            add(3, "simulated, outlet suddenly carries less by a factor of %g and the storage fills up first, %s, %s of two simulations" % (f, what, end), v, "o3_slowdown.csv", 2)
d = wide[(wide.factor == 1) & (wide.input_larger_by == 1)]
add(3, "simulated, nothing changes, share of draws with at least the observed rise and spread, smallest of six simulations", d.share_with_both.min(), "o3_free_input.csv", 4)
add(3, "simulated, nothing changes, share of draws with at least the observed rise and spread, largest of six simulations", d.share_with_both.max(), "o3_free_input.csv", 4)
for f in (1, 2):
    for larger in (1.5, 2, 2.5):
        d = wide[(wide.factor == f) & (wide.input_larger_by == larger)]
        name = "simulated, release time longer by a factor of %d and input that varies more by a factor of %g, " % (f, larger)
        for column, what, digits in (("mean_spread_ratio", "mean spread ratio", 2), ("share_with_both", "share of draws with at least the observed rise and spread", 3)):
            add(3, name + what + ", smallest of six simulations", d[column].min(), "o3_free_input.csv", digits)
            add(3, name + what + ", largest of six simulations", d[column].max(), "o3_free_input.csv", digits)
for f in (2, 3):
    for name, d in (("filling of the storage left out", wide[(wide.factor == f) & (wide.cause != SUDDEN)]), ("sudden change of the outlet", wide[(wide.factor == f) & (wide.cause == SUDDEN)])):
        add(3, "simulated, release time longer by a factor of %d, %s, input that varies more by a factor of 1 to 3, largest share of draws with at least the observed rise and spread" % (f, name), d.share_with_both.max(), "o3_free_input.csv", 3)
        add(3, "simulated, release time longer by a factor of %d, %s, the input as before, largest share of draws with at least the observed rise and spread" % (f, name), d[d.input_larger_by == 1].share_with_both.max(), "o3_free_input.csv", 3)
for f in (1, 2, 3, 10):
    d = n[(n.factor == f) & (n.quantity != "level") & (n.cause != SUDDEN)]
    for column, what, digits in (("mean_rise", "mean rise", 2), ("share_of_draws_with_at_least_the_observed_rise", "share of draws with at least the observed rise", 2), ("mean_spread_ratio", "mean spread ratio", 2),
                                 ("share_of_draws_with_at_least_the_observed_spread_ratio", "share of draws with at least the observed spread ratio", 4)):
        add(3, "simulated, release time longer by a factor of %d, %s, smallest of four simulations" % (f, what), d[column].min(), "o3_slowdown.csv", digits)
        add(3, "simulated, release time longer by a factor of %d, %s, largest of four simulations" % (f, what), d[column].max(), "o3_slowdown.csv", digits)

r = table("o2_release_time.csv")
for group, text in (("permafrost, the lakes of the main comparison", "the 11 lakes"), ("permafrost", "with Back River as a twelfth lake")):
    for fall in (1, 3, 5):
        d = pick(r, group=group, winter="December to April", correction="winters without flow count as a fall of %d per month" % fall)
        name = "winters without flow count as a fall of ln Q by %d per month, %s, " % (fall, text)
        for column, what in (("change", "change of the release time"), ("low_lakes_and_winters", "lower 95 percent limit"), ("high_lakes_and_winters", "upper 95 percent limit")):
            add(3, name + what + ", percent", 100 * d[column], "o2_release_time.csv", 0)
d = w[w.cause.isin(["storage grows", "outlet carries less"])]
for end, v in (("smallest", d.rise_at_a_factor_of_1_5_in_the_lakes_with_a_release_time.min()), ("largest", d.rise_at_a_factor_of_1_5_in_the_lakes_with_a_release_time.max())):
    add(3, "filling of the storage left out, factor 1.5, rise of the lakes with a release time, " + end, v, "o3_needed.csv", 2)
d = w[w.cause.isin(early)]
for end, v in (("smallest", d.rise_at_a_factor_of_1_5_in_the_lakes_with_a_release_time.min()), ("largest", d.rise_at_a_factor_of_1_5_in_the_lakes_with_a_release_time.max())):
    add(3, "sudden change of the outlet between July 2010 and July 2012, factor 1.5, rise of the lakes with a release time, " + end, v, "o3_needed.csv", 2)
half, part = "factor_needed_for_half_the_rise_of_these_lakes", "rise_at_a_factor_of_1_18_in_the_lakes_with_a_release_time"
grows = w.cause.str.startswith("release time grows")
length = (w.cause.str.extract(r"to (\d{4})")[0].astype(float) - w.cause.str.extract(r"from (\d{4})")[0].astype(float)).fillna(0)
for name, d in (("sudden change of the outlet between July 2010 and July 2012", w[w.cause.isin(early)]), ("sudden change of the outlet in 2013", w[w.cause.isin(late)]),
                ("release time grows over three to five years, outlet carries less", w[grows & length.isin((3, 5)) & w.cause.str.contains("outlet")]), ("release time grows over three to five years, storage grows", w[grows & length.isin((3, 5)) & w.cause.str.endswith("storage grows")]),
                ("release time grows over ten years, outlet carries less", w[grows & (length == 10) & w.cause.str.contains("outlet")]), ("release time grows over ten years, storage grows", w[grows & (length == 10) & w.cause.str.endswith("storage grows")]),
                ("release time grows over ten years from 2004, 2006 or 2008, outlet carries less", w[grows & (length == 10) & w.cause.str.contains("outlet") & ~w.cause.str.contains("from 2011")]),
                ("release time grows over ten years from 2004, 2006 or 2008, storage grows", w[grows & (length == 10) & w.cause.str.endswith("storage grows") & ~w.cause.str.contains("from 2011")])):
    columns = [(half, "factor needed for half of the rise of the lakes with a release time", 2), (part, "rise of the lakes with a release time at a factor of 1.18", 2), ("rise_at_a_factor_of_1_5_in_the_lakes_with_a_release_time", "rise of the lakes with a release time at a factor of 1.5", 2)]
    if "from 2004" in name:
        columns += [("factor_needed_for_all_lakes", "needed factor for the rise of all lakes", 1), ("factor_needed_for_the_lakes_with_a_release_time", "needed factor for the rise of the lakes with a release time", 1),
                    ("factor_between_the_winters_of_the_test_that_belongs_to_it", "the same change seen between the winters that the test compares", 1)]
    for column, what, digits in columns:
        for end, v in (("smallest", d[column].min()), ("largest", d[column].max())):
            if v == v:
                add(3, "%s, %s, %s" % (name, what, end), v, "o3_needed.csv", digits)
        if column == half:
            add(3, "%s, %s, simulations that never reach it" % (name, what), d[column].isna().sum(), "o3_needed.csv", 0)
d = table("o3_shorter_release_time.csv")
d["kind"] = d.change.where(d.change == "sudden", "over 3 to 5 years")
for kind, v in d.groupby(["kind", d.change_from >= 2013]):
    name = "release time of 4.2 months before 2010, %s, " % (kind[0] if kind[0] != "sudden" else "sudden change in 2013" if kind[1] else "sudden change between July 2010 and July 2012")
    for column, what, digits in (("factor_needed_for_the_lakes_with_a_release_time", "needed factor for the rise of the lakes with a release time", 1), ("rise_at_a_factor_of_1_49", "rise at a factor of 1.49", 2),
                                 ("share_of_the_observed_rise_at_1_49", "share of the measured rise at a factor of 1.49", 2)):
        for end, x in (("smallest", v[column].min()), ("largest", v[column].max())):
            if x == x:
                add(3, name + what + ", " + end, x, "o3_shorter_release_time.csv", digits)
d = d[(d.kind != "sudden") & (d.change_from != 2008)]
for end, x in (("smallest", d.factor_needed_for_the_lakes_with_a_release_time.min()), ("largest", d.factor_needed_for_the_lakes_with_a_release_time.max())):
    add(3, "release time of 4.2 months before 2010, over 3 to 5 years from 2009 or later, needed factor for the rise of the lakes with a release time, " + end, x, "o3_shorter_release_time.csv", 1)
for r in table("o8_to_2024.csv").itertuples():
    name = "record continued to %d, %s, " % (r.last_year, r.group)
    for column, what, digits in (("rise", "rise since 2010", 2), ("p_rise", "one-sided P", 3), ("p_rise_two_sided", "two-sided P", 3), ("p_if_the_years_are_not_fixed", "one-sided P if the years are not fixed", 3), ("p_if_years_and_length_are_not_fixed", "one-sided P if neither the years nor the length of 10, 12, 13 or 14 years are fixed", 2), ("lakes_up", "lakes that rise", 0), ("missing_summers_since_2016", "missing summers since 2016", 0)):
        add(2, name + what, getattr(r, column), "o8_to_2024.csv", digits)
d = flow["o8_lakes_with_a_release_time_to_2020"]
for key, what, digits in (("rise", "rise from 2010 to 2020", 2), ("p", "one-sided P", 3), ("p_if_the_decade_is_not_fixed", "one-sided P if the decade is not fixed", 2)):
    add(2, "lakes with a release time, " + what, d[key], "outflow_summary.json", digits)
d = flow["o8_release_time_winters_2003_to_2010_against_2017_to_2024"]
for key, what, digits in (("change", "change of the release time, percent", 0), ("low_lakes_and_winters", "lower 95 percent limit, percent", 0), ("high_lakes_and_winters", "upper 95 percent limit, percent", 0)):
    add(3, "winters 2003 to 2010 against 2017 to 2024, " + what, 100 * d[key], "outflow_summary.json", digits)
add(3, "winters 2003 to 2010 against 2017 to 2024, lakes that became slower", d["lakes_slower"], "outflow_summary.json", 0)
for r in table("o9_between_lakes.csv").itertuples():
    name = "comparison between lakes, %d to %d, %s, " % (r.first_year, r.last_year, r.group)
    kind = "monthly input, " if "month" in r.input else "yearly input, "
    if "month" in r.input:
        for column, what, digits in (("lakes", "lakes", 0), ("correlation_of_expected_memory_and_yearly_autocorrelation", "measured correlation", 2), ("yearly_autocorrelation_per_doubling_of_the_release_time", "yearly autocorrelation per doubling of the release time", 3),
                                     ("low", "its lower 95 percent limit", 3), ("high", "its upper 95 percent limit", 3)):
            add(3, name + what, getattr(r, column), "o9_between_lakes.csv", digits)
    for column, what, digits in (("expected_correlation", "expected correlation", 2), ("share_of_simulations_with_a_correlation_as_low", "share of simulations with a correlation as low", 3), ("expected_per_doubling", "expected autocorrelation per doubling", 2)):
        add(3, name + kind + what, getattr(r, column), "o9_between_lakes.csv", digits)
d = flow["o9_same_lakes"]
for key, what, digits in (("lakes", "lakes", 0), ("mean_rise_satellite", "mean rise of the satellite level", 2), ("mean_rise_outflow", "mean rise of the outflow", 2), ("correlation_of_the_rises", "correlation of the rises", 2), ("p_exact_permutation", "its exact P", 3),
                          ("correlation_without_one_lake_lowest", "lowest correlation without one lake", 2), ("correlation_without_one_lake_highest", "highest correlation without one lake", 2)):
    add(2, "lakes that are in both data sets, " + what, d[key], "outflow_summary.json", digits)
d = table("o9_same_lakes.csv").correlation_of_the_yearly_values
add(2, "lakes that are in both data sets, correlation of the yearly values, smallest", d.min(), "o9_same_lakes.csv", 2)
add(2, "lakes that are in both data sets, correlation of the yearly values, largest", d.max(), "o9_same_lakes.csv", 2)
d = table("t5_gauges.csv")
for r in d[d.group.str.contains("Nonacho")].itertuples():
    for column, what, digits in (("lakes", "lakes", 0), ("rise", "rise from 2010 to 2020", 2), ("p_rise", "one-sided P", 3)):
        add(2, "outlets%s, %s" % (", with Nonacho Lake", what), getattr(r, column), "t5_gauges.csv", digits)
u = table("o3_growing_release_time.csv")
u["years"] = u.grows_to - u.grows_from
w["years"] = (w.cause.str.extract(r"to (\d{4})")[0].astype(float) - w.cause.str.extract(r"from (\d{4})")[0].astype(float)).fillna(0).astype(int)
for text, span in (("three to five years", (3, 5)), ("ten years", (10,))):
    for kind in ("outlet carries less, storage fills up", "storage grows"):
        d = w[w.years.isin(span) & w.cause.str.endswith(kind)]
        for column, what, digits in (("factor_needed_for_all_lakes", "needed factor for the rise of all lakes", 1), ("factor_needed_for_the_lakes_with_a_release_time", "needed factor for the rise of the lakes with a release time", 1),
                                     ("spread_ratio_at_this_factor", "spread ratio at the factor needed for all lakes", 2)):
            add(3, "release time grows over %s, %s, %s, smallest" % (text, kind, what), d[column].min(), "o3_needed.csv", digits)
            add(3, "release time grows over %s, %s, %s, largest" % (text, kind, what), d[column].max(), "o3_needed.csv", digits)
        add(3, "release time grows over %s, %s, simulations that never reach the rise" % (text, kind), d.factor_needed_for_all_lakes.isna().sum(), "o3_needed.csv", 0)
        v = u[u.years.isin(span) & (u.cause == kind) & (u.factor_at_the_end <= 4)]
        add(3, "release time grows over %s, %s, factor up to 4, largest share of draws with at least the observed rise and spread" % (text, kind), v.share_with_rise_and_spread.max(), "o3_growing_release_time.csv", 3)
for text, d in (("all lakes", u[u.factor.str.startswith("1.18")].mean_rise), ("the lakes with a release time", u[u.factor.str.startswith("1.18")].mean_rise_in_the_lakes_with_a_release_time)):
    add(3, "release time grows over three to ten years and is 1.18 times as long in the winters of the test, rise of %s, smallest" % text, d.min(), "o3_growing_release_time.csv", 2)
    add(3, "release time grows over three to ten years and is 1.18 times as long in the winters of the test, rise of %s, largest" % text, d.max(), "o3_growing_release_time.csv", 2)

# claim 4, water input, and claim 5, the long record
i, k = table("o4_input.csv"), table("o5_long_record.csv")
add(4, "rise of the autocorrelation of the yearly input", pick(i, test="yearly input", window=9).rise, "o4_input.csv", 2)
add(4, "one-sided P with constant persistence of the input", pick(i, test="yearly input", window=9).p_rise, "o4_input.csv", 4)
add(4, "rise of the outflow with 2013 to 2015 set to the mean", pick(i, test="outflow, 2013 to 2015 set to the mean").rise, "o4_input.csv", 2)
for first in (1970, 1979):
    for w in (9, 15):
        d, name = pick(k, season="July to September", first_year=first, window=w), "record from %d, %d-year window, " % (first, w)
        if w == 9:
            add(5, "record from %d, lakes" % first, d.lakes, "o5_long_record.csv", 0)
        add(5, name + "rise from 2010 to 2020", d.rise_2010_2020, "o5_long_record.csv", 2)
        add(5, name + "largest earlier rise within ten years", d.largest_earlier_rise_within_10_years, "o5_long_record.csv", 2)
        add(5, name + "that rise ran from", d.it_ran_from, "o5_long_record.csv", 0)
        add(5, name + "that rise ran to", d.it_ran_to, "o5_long_record.csv", 0)
        add(5, name + "largest rise within ten years since 2010", d.largest_rise_within_10_years_since_2010, "o5_long_record.csv", 2)
        add(5, name + "this one runs from", d.it_runs_from, "o5_long_record.csv", 0)
        add(5, name + "this one runs to", d.it_runs_to, "o5_long_record.csv", 0)
        add(5, name + "largest earlier rise over exactly ten years", d.largest_earlier_10_year_rise, "o5_long_record.csv", 2)
        add(5, name + "largest rise over exactly ten years in the whole record", d.largest_10_year_rise_of_the_whole_record, "o5_long_record.csv", 2)
        add(5, name + "it ended in", d.this_one_ended_in, "o5_long_record.csv", 0)
        add(5, name + "share of simulated records with a 10-year rise as large as this largest one anywhere", d.constant_recovery_share_with_a_10_year_rise_as_large_as_the_largest_anywhere, "o5_long_record.csv", 2)
        add(5, name + "share of simulated records with constant recovery and memoryless input with such a rise from 2010 to 2020", d.constant_recovery_share_with_such_a_rise_from_2010_to_2020, "o5_long_record.csv", 3)
        add(5, name + "share of the same records with such a 10-year rise anywhere", d.constant_recovery_share_with_such_a_10_year_rise_anywhere, "o5_long_record.csv", 2)

s = k[k.season == "July to September"]
add(5, "long records, six curves, largest share of the earlier windows with a value as low as in 2010", s.share_of_earlier_values_as_low_as_2010.max(), "o5_long_record.csv", 2)
add(5, "long records, six curves, smallest share of the earlier windows with a value at least as high as in 2020", s.share_of_earlier_values_at_least_as_high_as_2020.min(), "o5_long_record.csv", 2)
add(5, "long records, six curves, largest share of the earlier windows with a value at least as high as in 2020", s.share_of_earlier_values_at_least_as_high_as_2020.max(), "o5_long_record.csv", 2)
add(5, "long records, six curves, curves with a value in 2023 above all values before 2010", (s.value_2023 > s.highest_before_2010).sum(), "o5_long_record.csv", 0)
add(5, "long records, six curves, curves with some value since 2010 above all values before 2010", (s.highest_since_2010 > s.highest_before_2010).sum(), "o5_long_record.csv", 0)
j = k[k.season == "June to October"]
add(5, "long records, June to October, six curves, curves with an earlier value below the one of 2010", (j.share_of_earlier_values_as_low_as_2010 > 0).sum(), "o5_long_record.csv", 0)
for column, what in (("constant_recovery_share_with_such_a_rise_from_2010_to_2020", "such a rise from 2010 to 2020"), ("constant_recovery_share_with_such_a_10_year_rise_anywhere", "such a 10-year rise anywhere")):
    add(5, "long records, June to October, six curves, smallest share of simulated records with constant recovery and " + what, j[column].min(), "o5_long_record.csv", 2)
    add(5, "long records, June to October, six curves, largest share of simulated records with constant recovery and " + what, j[column].max(), "o5_long_record.csv", 2)
for column, what in (("constant_recovery_share_with_a_value_as_low_as_2010", "a value as low as in 2010 in that window"), ("constant_recovery_share_with_a_value_as_low_as_2010_monthly_input", "a value as low as in 2010 in that window, monthly input"), ("constant_recovery_share_with_such_a_low_in_some_window", "a value as low as in 2010 in some window, one input per year"),
                     ("constant_recovery_share_with_such_a_low_in_some_window_monthly_input", "a value as low as in 2010 in some window, monthly input"), ("constant_recovery_share_with_a_value_as_high_as_2020", "a value as high as in 2020 in that window")):
    add(5, "long records, six curves, smallest share of simulated records with constant recovery and " + what, s[column].min(), "o5_long_record.csv", 2)
    add(5, "long records, six curves, largest share of simulated records with constant recovery and " + what, s[column].max(), "o5_long_record.csv", 2)

# claim 6, origin of the levels
frozen, every = (next(r for r in note["t1_origin"] if r["group"] == g) for g in ("permafrost all", "all natural lakes"))
add(6, "natural lakes in continuous or discontinuous permafrost", frozen["lakes"], "t1_origin.csv", 0)
add(6, "of these, level is an exact straight line of Landsat area", frozen["level_is_straight_line_of_area"], "t1_origin.csv", 0)
add(6, "natural lakes in the database with enough data", every["lakes"], "t1_origin.csv", 0)
add(6, "of these, level is an exact straight line of Landsat area", every["level_is_straight_line_of_area"], "t1_origin.csv", 0)
add(6, "satellite lakes with a yearly curve in continuous or discontinuous permafrost", note["t1_permafrost_lakes_in_canada"]["lakes"], "summary.json", 0)
add(6, "of these, between 141 and 52 degrees west", note["t1_permafrost_lakes_in_canada"]["between_141_and_52_degrees_west"], "summary.json", 0)
same = table("t5_same_lakes.csv")
for source in ("altimeter", "Landsat area"):
    add(6, "same lakes, years and months, %s, lakes in continuous or discontinuous permafrost" % source, (same[same.source == source].zone.isin(["continuous", "discontinuous"])).sum(), "t5_same_lakes.csv", 0)
    d = note["t5_same_lakes, " + source]
    add(6, "same lakes, years and months, %s, lakes" % source, d["lakes"], "t5_same_lakes.csv", 0)
    add(6, "correlation between the change seen by satellite and by gauge, " + source, d["r_of_rises"], "t5_same_lakes.csv", 2)

long = k[k.season == "July to September"]
for first in (1970, 1979):
    add(5, "record from %d, fewest lakes in a window" % first, long[long.first_year == first].fewest_lakes_in_a_window.min(), "o5_long_record.csv", 0)
for text, d in (("July to September, windows of 12 and 15 years", long[long.window != 9]), ("June to October", j)):
    column = "constant_recovery_share_with_a_10_year_rise_as_large_as_the_largest_anywhere"
    add(5, "long records, %s, smallest share of simulated records with a 10-year rise as large as the largest one anywhere" % text, d[column].min(), "o5_long_record.csv", 2)
    add(5, "long records, %s, largest share of simulated records with a 10-year rise as large as the largest one anywhere" % text, d[column].max(), "o5_long_record.csv", 2)

# numbers in the sections Limits, Method and Comparison
c, r = table("t3_difference.csv"), table("o2_release_time.csv")
for name in ("control N America 45N+", "control Eurasia 45N+"):
    d = pick(c, control=name, window=9)
    for column in ("difference", "lo95", "hi95"):
        add("limits", "satellite lakes, rise in permafrost minus %s, %s" % (name, column), d[column], "t3_difference.csv", 2)
d = pick(l, season="all months", group="natural, any permafrost", window=9)
add("limits", "water level gauges in any permafrost zone, all months, rise", d.rise, "t5_gauges.csv", 2)
add("limits", "water level gauges in any permafrost zone, all months, one-sided P", d.p_rise, "t5_gauges.csv", 2)
add("limits", "share of winter days with ice flag, winters 2003 to 2010", m["share_of_winter_days_with_ice_flag_before"], "outflow_summary.json", 2)
add("limits", "share of winter days with ice flag, winters 2013 to 2020", m["share_of_winter_days_with_ice_flag_after"], "outflow_summary.json", 2)
for part, years in (("before", "2003 to 2010"), ("after", "2013 to 2020")):
    add("limits", "share of lake winters with a rise of the flow from one month to the next, winters " + years, flow["o2_share_of_winters_with_a_rise_from_month_to_month"][part], "outflow_summary.json", 2)
for name in ("lakes with a stable share of days with ice flag", "lakes without any day with ice flag"):
    d = pick(r, group="permafrost, " + name)
    add("limits", name + ", lakes", d.lakes, "o2_release_time.csv", 0)
    add("limits", name + ", change of the release time, percent", 100 * d.change, "o2_release_time.csv", 0)
d = r[r.group == "permafrost"]
v = d[d.comparison.str.startswith("winters") & ~d.comparison.str.contains("2016") & ~d.correction.str.contains("without flow")]
for part, count, name in ((v[v.correction == "none"], 8, "eight comparisons of the release time"), (v[v.correction.str.endswith("in both periods")], 4, "four comparisons of the release time at the same starting flow, lakes whose flow falls in both periods")):
    part = part.sort_values("change")
    assert len(part) == count
    add("limits", name + ", smallest change, percent", 100 * part.change.iloc[0], "o2_release_time.csv", 0)
    add("limits", name + ", second largest change, percent", 100 * part.change.iloc[-2], "o2_release_time.csv", 0)
    add("limits", name + ", third largest change, percent", 100 * part.change.iloc[-3], "o2_release_time.csv", 0)
    add("limits", name + ", largest change, percent", 100 * part.change.iloc[-1], "o2_release_time.csv", 0)
    add("limits", name + ", comparisons with a longer release time", (part.change.round(3) > 0).sum(), "o2_release_time.csv", 0)
    add("limits", name + ", fewest lakes", part.lakes.min(), "o2_release_time.csv", 0)
    add("limits", name + ", highest upper 95 percent limit, lakes drawn, percent", 100 * part.high.max(), "o2_release_time.csv", 0)
    add("limits", name + ", lowest upper 95 percent limit, lakes drawn, percent", 100 * part.high.min(), "o2_release_time.csv", 0)
for w in ("December to April", "December to March", "January to April", "December to February"):
    e = pick(v, winter=w, correction="same flow at the start of the winter")
    for column in ("change", "low", "high", "median_change"):
        add("limits", "same starting flow, %s, minus the change of the fall per month as a part of its median, %s, percent" % (w, column), 100 * e[column], "o2_release_time.csv", 0)
    e = pick(v, winter=w, correction="same flow at the start of the winter, lakes whose flow falls in both periods")
    for column in ("change", "low", "high"):
        add("limits", "same starting flow, %s, change of the release time in the lakes whose flow falls in both periods, %s, percent" % (w, column), 100 * e[column], "o2_release_time.csv", 0)
    e = pick(v, winter=w, correction="same flow at the start of the winter, lakes whose flow falls in both periods, any fall above zero")
    for column in ("change", "low", "high", "median_change"):
        add("limits", "same starting flow, %s, any fall above zero, change of the release time in the lakes whose flow falls in both periods, %s, percent" % (w, column), 100 * e[column], "o2_release_time.csv", 0)
    add("limits", "same starting flow, %s, any fall above zero, lakes" % w, e.lakes, "o2_release_time.csv", 0)
e = pick(table("o2_same_starting_flow.csv"), group="permafrost", winter="December to April", id="10JC003")
for column in ("fall_of_ln_flow_per_month_2003_2010", "fall_of_ln_flow_per_month_2013_2020"):
    add("limits", "same starting flow, December to April, Great Bear Lake, " + column.replace("_", " "), e[column], "o2_same_starting_flow.csv", 3)
left = table("o2_one_winter_left_out.csv")
left = left[left.months == "December to April"]
one = (left.id == "10JC003") & (left.winter_left_out == 2007)
for column, factor, digits in (("fall_of_ln_flow_per_month_in_this_winter", 1, 3), ("fitted_fall_2003_2010", 1, 3), ("fitted_fall_2013_2020", 1, 3), ("lakes", 1, 0), ("change", 100, 0), ("low", 100, 0), ("high", 100, 0)):
    add("limits", "same starting flow, December to April, any fall above zero, without the winter of 2007 at Great Bear Lake, %s%s" % (column.replace("_", " "), ", percent" if factor == 100 else ""), factor * left[one].iloc[0][column], "o2_one_winter_left_out.csv", digits)
for end in ("min", "max"):
    add("limits", "same starting flow, December to April, any fall above zero, without any other single winter of one lake, %s change, percent" % ("smallest" if end == "min" else "largest"), 100 * getattr(left[~one].change, end)(), "o2_one_winter_left_out.csv", 0)
for key, value in flow["o2_great_bear_lake"].items():
    add("limits", "Great Bear Lake, December to April, " + key.replace("_", " "), value, "outflow_summary.json", 3 if key.startswith("median") else 0)
for w in ("December to April", "December to March", "January to April", "December to February"):
    e = pick(d, winter=w, comparison="winters 2003 to 2010 against 2013 to 2020", correction="none")
    for column, what in (("change", "change"), ("low_lakes_and_winters", "lower 95 percent limit, lakes and winters drawn"), ("high_lakes_and_winters", "upper 95 percent limit, lakes and winters drawn"), ("lakes_slower", "lakes that became slower")):
        add("limits", "winters 2003 to 2010 against 2013 to 2020, %s, %s%s" % (w, what, "" if column == "lakes_slower" else ", percent"), (1 if column == "lakes_slower" else 100) * e[column], "o2_release_time.csv", 0)
    e = pick(d, winter=w, comparison="trend per decade over the whole record")
    for column in ("change", "low", "high", "median_change"):
        add("limits", "trend of the fall per month over the whole record, sign reversed, part of its median per decade, %s, %s, percent" % (w, column), 100 * e[column], "o2_release_time.csv", 0)
    for column, what in (("lakes", "lakes"), ("lakes_slower", "lakes in which the fall became weaker")):
        add("limits", "trend of the fall per month over the whole record, %s, %s" % (w, what), e[column], "o2_release_time.csv", 0)
d = n[(n.factor == 2) & (n.quantity == "level")]
add("method", "simulated level, outlet carries less, factor 2, mean spread ratio, smallest", d.mean_spread_ratio.min(), "o3_slowdown.csv", 2)
add("method", "simulated level, outlet carries less, factor 2, mean spread ratio, largest", d.mean_spread_ratio.max(), "o3_slowdown.csv", 2)
for first in (1970, 1979):
    d = pick(k, season="July to September", first_year=first, window=9)
    add("method", "record from %d, observed mean autocorrelation of the windows that end before 2010" % first, d.mean_before_2010, "o5_long_record.csv", 2)
    add("method", "record from %d, expected from the measured release times and memoryless input" % first, d.expected_mean, "o5_long_record.csv", 2)
add("method", "root mean square difference to the published curve, 9-year window", note["t0"]["rmse_by_window"]["9"], "t0_reproduction.csv", 3)
single = note["t2_single_lakes"]
add("comparison", "single lakes with constant persistence called rising, of 58", single["expected_up"], "summary.json", 1)
add("comparison", "single lakes with constant persistence called falling, of 58", single["expected_down"], "summary.json", 1)
add("comparison", "P of the published excess of rising over falling lakes", single["p_net_excess_at_least_12"], "summary.json", 2)
for half, value in zip(("most", "least"), note["t1_sampling_permafrost"]["rise_of_half_with_most_and_least_gain"]):
    add("comparison", "rise in the half of the lakes that gained the %s observations" % half, value, "summary.json", 2)

# rivers without a lake outlet in their name
g, m, one = table("o6_river_groups.csv"), table("o6_lakes_and_rivers.csv"), table("o6_single_rivers.csv")
g = g[(g.window == 9) | (g.stations == 0)]
LOGS, PLANNED = "mean of the logarithms of the monthly flows", "logarithm of the mean flow"


def groups(d, prefix=""):
    for r in d.itertuples():
        add("rivers", prefix + r.group + ", stations", r.stations, "o6_river_groups.csv", 0)
        if r.stations:
            add("rivers", prefix + r.group + ", rise", r.rise, "o6_river_groups.csv", 2)
            add("rivers", prefix + r.group + ", stations that rise", r.stations_up, "o6_river_groups.csv", 0)
            add("rivers", prefix + r.group + ", one-sided P with constant persistence", r.p_rise, "o6_river_groups.csv", 3)


groups(g[(g.months == "July to September") & (g.yearly_value == LOGS)])
groups(g[(g.months == "July to September") & (g.yearly_value == PLANNED) & g.group.str.startswith("rivers")], "planned yearly value, ")
groups(g[(g.months == "May to September") & (g.yearly_value == PLANNED) & g.group.isin(["rivers, permafrost", "rivers, permafrost, near the lakes", "rivers, permafrost, near the lakes, release time below 3 months"])], "planned months and yearly value, ")
for months in ("June to September", "June to October", "July and August", "August and September", "July to October", "August to October", "whole year"):
    groups(g[(g.months == months) & (g.yearly_value == LOGS) & g.group.isin(["rivers, permafrost, near the lakes", "rivers, permafrost, near the lakes, east of 118 W", "rivers, permafrost, near the lakes, west of 118 W"])], months + ", ")
line, near = flow["o6_line_at_118_W"], flow["o6_rivers_at_the_outlet_of_a_lake"]
for k, v in line.items():
    add("rivers", "line at 118 W, " + k.replace("_", " "), v, "outflow_summary.json", 0 if float(v).is_integer() else 2 if k == "east_minus_west" else 3)
v = flow["o6_planned_test_with_the_logarithm_of_the_mean_flow"]
add("rivers", "planned test with the logarithm of the mean flow as yearly value of the rivers, correlation", v["correlation"], "outflow_summary.json", 2)
add("rivers", "planned test with the logarithm of the mean flow as yearly value of the rivers, one-sided P", v["p"], "outflow_summary.json", 3)
for k, v in near.items():
    add("rivers", "rivers in the test, %s of a mapped outlet of a lake of 5 km2 or more" % k.replace("_", " ") if k != "rivers" else "rivers in the test", v, "outflow_summary.json", 0)
e = table("o6_river_release.csv")
e = pick(e, group="rivers, permafrost, near the lakes, east of 118 W", winter="December to April")
for column, what in (("change", "mean change"), ("low_lakes_and_winters", "lower 95 percent limit"), ("high_lakes_and_winters", "upper 95 percent limit")):
    add("rivers", "release time of the rivers near the lakes east of 118 W, %s, percent" % what, 100 * e[column], "o6_river_release.csv", 0)
add("rivers", "release time of the rivers near the lakes east of 118 W, stations", e.lakes, "o6_river_release.csv", 0)
names = dict(lakes=("lakes with such rivers", 0), rise_lakes=("rise of the lakes", 2), rise_rivers=("rise of the rivers", 2), lakes_minus_rivers=("lakes minus rivers", 2), low=("lakes minus rivers, lower 95 percent limit", 2),
             high=("lakes minus rivers, upper 95 percent limit", 2), correlation_lake_by_lake=("correlation of the rises lake by lake", 2), p_correlation=("one-sided P of this correlation, planned test", 3),
             p_if_neighbours_share_rivers=("one-sided P of this correlation if neighbours share rivers", 3), mean_correlation_if_only_the_weather_is_shared=("mean correlation if only the weather is shared", 2),
             p_if_the_weather_is_shared=("one-sided P against shared weather", 2), carry_over_before=("carry-over 1994 to 2010", 2), carry_over_after=("carry-over 2011 to 2020", 2), change_of_carry_over=("change of the carry-over", 2),
             change_low=("change of the carry-over, lower 95 percent limit", 2), change_high=("change of the carry-over, upper 95 percent limit", 2),
             change_of_carry_over_without_the_rivers_of_the_last_year=("change of the carry-over without the rivers of the last year", 2), expected_change_with_constant_release_time=("expected change of the carry-over, constant release time", 2),
             expected_change_with_doubled_release_time=("expected change of the carry-over, doubled release time", 2))
for group in ("permafrost", "permafrost, without Great Bear Lake", "little or no permafrost"):
    for which in ("all", "without stations at the outlet of a lake"):
        for km in (300, 200, 400):
            d = pick(m, lakes_group=group, distance_km=km, rivers=which)
            for column, (what, digits) in names.items():
                short = column in ("lakes", "correlation_lake_by_lake", "p_correlation", "p_if_neighbours_share_rivers", "change_of_carry_over", "change_of_carry_over_without_the_rivers_of_the_last_year")
                if (short or (km == 300 and which == "all" and group != "permafrost, without Great Bear Lake")) and d[column] == d[column]:
                    add("rivers", "lakes, %s, rivers within %d km%s, %s" % (group, km, "" if which == "all" else " " + which, what), d[column], "o6_lakes_and_rivers.csv", digits)

# precipitation over the basins. The data of JRA-3Q are not part of the package, the results are
both = lambda name: pd.concat([table("o7_%s.csv" % name).assign(file="o7_%s.csv" % name), table("o7_%s_jra.csv" % name).assign(file="o7_%s_jra.csv" % name)])
for r in both("precipitation_rise").query("window == 9").itertuples():
    if r.months == "October to September":
        add("precipitation", "%s, rise" % r.source, r.rise, r.file, 2)
        add("precipitation", "%s, one-sided P" % r.source, r.p_one_sided, r.file, 4)
        add("precipitation", "%s, two-sided P" % r.source, r.p_two_sided, r.file, 3)
        add("precipitation", "%s, basins that rise" % r.source, r.basins_up, r.file, 0)
        add("precipitation", "%s, spread 2012 to 2020 over 2002 to 2010" % r.source, r.spread_ratio, r.file, 2)
    else:
        add("precipitation", "%s, %s, rise" % (r.source, r.months), r.rise, r.file, 2)
        add("precipitation", "%s, %s, one-sided P" % (r.source, r.months), r.p_one_sided, r.file, 3)
d = both("precipitation_rise")
for source, v in d[d.months == "October to September"].groupby("source", sort=False):
    add("precipitation", "%s, windows of 8 to 15 years with a one-sided P below 0.05" % source, (v.p_one_sided < 0.05).sum(), v.file.iloc[0], 0)
v = d[(d.kind == "gauges") & (d.window == 9) & (d.months != "October to September")].p_one_sided
add("precipitation", "GPCC V2022, CRU TS 4.10 and PREC/L, other parts of the year, smallest one-sided P", v.min(), "o7_precipitation_rise.csv", 2)
add("precipitation", "GPCC V2022, CRU TS 4.10 and PREC/L, other parts of the year, largest one-sided P", v.max(), "o7_precipitation_rise.csv", 2)
d = both("driven_reservoirs").dropna(subset=["cause"])
for (source, factor), v in d[d.factor.isin([1, 2])].groupby(["source", "factor"], sort=False):
    name = "outflow simulated from %s, release time %s, " % (source, "constant" if factor == 1 else "doubled")
    for column, what, digits in (("rise", "rise", 2), ("spread_ratio", "spread ratio", 2), ("mean_r_lake_by_lake", "correlation with the measured outflow, mean over the lakes", 2), ("r_of_the_mean_series_with_outflow", "correlation of the mean series", 2)):
        for end, x in (("smallest", v[column].min()), ("largest", v[column].max())):
            if factor == 2 or end == "largest":
                add("precipitation", name + what + (", %s of two versions" % end if factor == 2 else ""), x, v.file.iloc[0], digits)
    if factor == 1:
        add("precipitation", name + "share of random series with at least the observed rise", v.random_phases_share_with_at_least_the_observed_rise.max(), v.file.iloc[0], 3)
for r in both("best_factor").itertuples():
    if r.source in ("ERA5", "MERRA-2 not corrected", "MERRA-2 corrected"):
        if r.measure == "shape and size":
            add("precipitation", "%s, %s, share of the outflow variance of 2011 to 2020 that is explained with a constant release time" % (r.source, r.cause), 1 - r.value_at_factor_1, r.file, 2)
            add("precipitation", "%s, %s, share of the outflow variance of 2011 to 2020 that is not explained at the best factor" % (r.source, r.cause), r.value_at_best, r.file, 2)
        for column, what in (("best_factor", "best factor for the release time after 2010"), ("low", "lower 95 percent limit"), ("high", "upper 95 percent limit")):
            add("precipitation", "%s, %s, %s, %s" % (r.source, r.cause, r.measure, what), getattr(r, column), r.file, 2)
d = both("best_factor_with_filling")
d["when"] = d.change_from.astype(str) + " to " + d.change_to.astype(str)
for source, v in d.groupby("source", sort=False):
    for what, q in (("sudden change of the outlet with filling, 2010 to 2013", v[v.change_from == v.change_to]), ("change of the outlet over 3 or 5 years with filling", v[(v.change_to > v.change_from) & (v.change_to - v.change_from <= 5)]),
                    ("change of the outlet over 10 years with filling", v[v.change_to - v.change_from > 5])):
        for column, name, digits in (("best_factor", "best factor", 2), ("high", "upper 95 percent limit", 2), ("not_explained_at_best", "share of the variance not explained at the best factor", 2), ("not_explained_at_factor_1_5", "share of the variance not explained at a factor of 1.5", 2)):
            add("precipitation", "%s, %s, %s, smallest" % (source, what, name), q[column].min(), v.file.iloc[0], digits)
            add("precipitation", "%s, %s, %s, largest" % (source, what, name), q[column].max(), v.file.iloc[0], digits)
for r in both("rest_with_constant_persistence").query("coefficient == 'one per lake'").itertuples():
    for column, what, digits in (("rise_of_the_rest", "rise of the part of the outflow that the precipitation does not explain", 2), ("p_rise_of_the_rest", "its one-sided P", 3), ("rise_of_the_rest_in_the_lakes_with_a_release_time", "rise of this part in the lakes with a release time", 2),
                                 ("p_rise_of_the_rest_in_these_lakes", "its one-sided P in these lakes", 3)):
        add("precipitation", "%s, %s" % (r.source, what), getattr(r, column), r.file, digits)
d = both("carry_over")
for with_last, v in d.groupby("precipitation_of_the_last_year_in_the_model", sort=False):
    for years, q in v.groupby("years_compared", sort=False):
        name = "all data sets, part of the outflow of the last year that is carried over, %s, %s precipitation of the last year in the model, " % (years, "with" if with_last == "yes" else "without")
        add("precipitation", name + "data sets", q.source.nunique(), "o7_carry_over.csv and o7_carry_over_jra.csv", 0)
        add("precipitation", name + "change, smallest", q.change.min(), "o7_carry_over.csv and o7_carry_over_jra.csv", 2)
        add("precipitation", name + "change, largest", q.change.max(), "o7_carry_over.csv and o7_carry_over_jra.csv", 2)
        add("precipitation", name + "data sets with a change that fewer than 5 percent of the records with constant recovery reach", (q.share_with_at_least_this_change_with_constant_recovery < 0.05).sum(), "o7_carry_over.csv and o7_carry_over_jra.csv", 0)
for r in both("agreement_in_time").itertuples():
    add("precipitation", "%s, lakes with a record since 1981, windows that end in 1989 to 2009, with the rule for missing years, correlation" % r.source, r.r_with_the_rule_for_missing_years, r.file, 2)
    add("precipitation", "%s, lakes with a record since 1981, windows that end in 1989 to 2009, with the rule for missing years, one-sided P" % r.source, r.p_with_the_rule_for_missing_years, r.file, 3)
for r in table("o7_chance_of_the_reading.csv").itertuples():
    add("precipitation", "constant persistence, share of cases in which " + r.item, r.share, "o7_chance_of_the_reading.csv", 3)
for r in table("o7_if_it_had_doubled.csv").itertuples():
    add("precipitation", "%s, %s, share of simulated records with a doubled release time and a best factor as low as the one found" % (r.source, r.cause), r.share_as_low_as_found, "o7_if_it_had_doubled.csv", 3)
for (source, what), v in table("o7_stability.csv").groupby(["source", "what"], sort=False):
    for column, name, digits in (("rise", "rise", 2), ("p_one_sided", "one-sided P", 3)):
        add("precipitation", "%s, %s, smallest %s" % (source, what, name), v[column].min(), "o7_stability.csv", digits)
        add("precipitation", "%s, %s, largest %s" % (source, what, name), v[column].max(), "o7_stability.csv", digits)
for r in both("rest_with_constant_persistence").query("coefficient == 'one per lake'").itertuples():
    for column, what, digits in (("share_of_variance_explained", "share of the variance of the outflow explained, 1993 to 2020", 2), ("expected_rise", "expected rise if the rest of the outflow keeps a constant persistence", 2), ("rise_5", "5 percent of these rises lie below", 2),
                                 ("rise_95", "5 percent of these rises lie above", 2), ("share_with_at_least_the_observed_rise", "share of such records with at least the observed rise", 3),
                                 ("expected_rise_in_the_lakes_with_a_release_time", "expected rise in the lakes with a release time", 2), ("share_with_at_least_the_observed_rise_in_these_lakes", "share of such records with at least the observed rise in these lakes", 2)):
        add("precipitation", "%s, %s" % (r.source, what), getattr(r, column), r.file, digits)
d = both("carry_over")
for source in ("ERA5", "MERRA-2 not corrected", "MERRA-2 corrected"):
    for years, v in d[d.source == source].groupby("years_compared", sort=False):
        for r in v.itertuples():
            name = "%s, part of the outflow of the last year that is carried over, %s, %s precipitation of the last year in the model, " % (source, years, "with" if r.precipitation_of_the_last_year_in_the_model == "yes" else "without")
            for column, what, digits in (("change", "change", 2), ("low", "lower 95 percent limit", 2), ("high", "upper 95 percent limit", 2), ("share_with_at_least_this_change_with_constant_recovery", "share of records with constant recovery and at least this change", 2)):
                add("precipitation", name + what, getattr(r, column), r.file, digits)
for r in both("agreement_in_time").itertuples():
    for period in ("1993_to_2010", "2011_to_2020"):
        for text in ("precipitation", "simulated_outflow"):
            add("precipitation", "%s, %s and measured outflow, %s, correlation of the mean series" % (r.source, text.replace("_", " "), period.replace("_", " ")), getattr(r, "r_of_the_mean_series_%s_%s" % (text, period)), r.file, 2)
            add("precipitation", "%s, %s and measured outflow, %s, mean correlation lake by lake" % (r.source, text.replace("_", " "), period.replace("_", " ")), getattr(r, "mean_r_lake_by_lake_%s_%s" % (text, period)), r.file, 2)
    add("precipitation", "%s, correlation of the simulated and the measured rise over the lakes" % r.source, r.r_of_simulated_and_measured_rise_over_the_lakes, r.file, 2)
    add("precipitation", "%s, lakes with a record since 1981, correlation of the simulated and the measured curve of the autocorrelation, windows that end in 1989 to 2009" % r.source, r.r_of_the_curves_windows_that_end_1989_to_2009, r.file, 2)
    add("precipitation", "%s, lakes with a record since 1981, one-sided P of this correlation" % r.source, r.p_one_sided, r.file, 4)
    add("precipitation", "%s, lakes with a record since 1981, the same correlation, windows that end in 1989 to 2001" % r.source, r.r_of_the_curves_windows_that_end_1989_to_2001, r.file, 2)
    add("precipitation", "%s, lakes with a record since 1981, one-sided P, windows that end in 1989 to 2001" % r.source, r.p_one_sided_1989_to_2001, r.file, 3)
    add("precipitation", "%s, lakes with a record since 1981, the same correlation, windows that end in 2010 to 2020" % r.source, r.r_of_the_curves_windows_that_end_2010_to_2020, r.file, 2)
for _, r in both("agreement_in_time").iterrows():
    for start, what in (("r_1989_to_2009_with_release_times", "correlation of the simulated and the measured curve, windows that end in 1989 to 2009"), ("rise_of_the_14_lakes_with_release_times", "rise from 2010 to 2020")):
        v = r[[k for k in r.index if k.startswith(start)]]
        add("precipitation", "%s, all release times 0.05 to 4 times as long, %s, smallest" % (r.source, what), v.min(), r.file, 2)
        add("precipitation", "%s, all release times 0.05 to 4 times as long, %s, largest" % (r.source, what), v.max(), r.file, 2)
add("precipitation", "lakes with a record since 1981", table("o7_agreement_in_time.csv").lakes_since_1981.iloc[0], "o7_agreement_in_time.csv", 0)
for r in table("o7_by_gauges.csv").itertuples():
    for column, what, digits in (("basins", "basins", 0), ("rise", "rise", 2), ("p_one_sided", "one-sided P", 3)):
        add("precipitation", "%s, basins %s, %s" % (r.source, r.basins_are, what), getattr(r, column), "o7_by_gauges.csv", digits)
d = table("o7_stability.csv")
for source in ("GPCC V2022", "PREC/L", "ERA5"):
    e = d[(d.source == source) & (d.what == "one year left out") & (d.left_out.astype(str) == "2002")].iloc[0]
    add("precipitation", "%s, without the water year 2002, rise" % source, e.rise, "o7_stability.csv", 2)
    add("precipitation", "%s, without the water year 2002, one-sided P" % source, e.p_one_sided, "o7_stability.csv", 3)
    e = d[(d.source == source) & (d.what == "one year left out, its pairs of years dropped") & (d.left_out.astype(str) == "2002")].iloc[0]
    add("precipitation", "%s, the pair of years with the water year 2002 dropped, rise" % source, e.rise, "o7_stability.csv", 2)
    add("precipitation", "%s, the pair of years with the water year 2002 dropped, one-sided P" % source, e.p_one_sided, "o7_stability.csv", 3)
d = table("o7_single_basins.csv")
wet = d[d.id.isin(["06HB002", "06KC003", "06LA001", "06MA006"])]
for name, v in [*((s, wet[wet.source == s].total_2002_over_median_of_2003_to_2010) for s in ("GPCC V2022", "PREC/L", "ERA5")), ("measured outflow of July to September", wet.measured_summer_flow_2002_over_median_of_2003_to_2010)]:
    add("precipitation", "%s, 2002 over the median of 2003 to 2010 in 06HB002, 06KC003, 06LA001 and 06MA006, smallest" % name, v.min(), "o7_single_basins.csv", 1)
    add("precipitation", "%s, 2002 over the median of 2003 to 2010 in 06HB002, 06KC003, 06LA001 and 06MA006, largest" % name, v.max(), "o7_single_basins.csv", 1)
add("precipitation", "CRU TS 4.10, basins whose totals of 2015 to 2020 differ by less than 0.5 mm", (d[d.source == "CRU TS 4.10"].range_of_the_totals_2015_to_2020_mm < 0.5).sum(), "o7_single_basins.csv", 0)
d = pd.read_csv(R.parent / "data" / "basin_precipitation_gauges.csv")
for source in ("GPCC V2022", "PREC/L"):
    v = d[(d.source == source) & (d.gauges_in_2012_2020 > 0)]
    for r in v.itertuples():
        add("precipitation", "%s, %s, share of the basin in cells with a gauge, 2012 to 2020, percent" % (source, r.id), 100 * r.share_of_area_in_cells_with_a_gauge_2012_2020, "data/basin_precipitation_gauges.csv", 1)
        add("precipitation", "%s, %s, months with a gauge, 1993 to 2020" % (source, r.id), r.months_with_a_gauge_in_1993_to_2020, "data/basin_precipitation_gauges.csv", 0)
for source in ("GPCC V2022", "PREC/L"):
    v = d[d.source == source]
    for years in ("2002_2010", "2012_2020"):
        name = "%s, rain gauges, %s, " % (source, years.replace("_", " to "))
        add("precipitation", name + "basins with a gauge in their grid cells", (v["gauges_in_" + years] > 0).sum(), "data/basin_precipitation_gauges.csv", 0)
        add("precipitation", name + "mean number in or next to the grid cells of a basin", v["gauges_in_or_next_" + years].mean(), "data/basin_precipitation_gauges.csv", 1)
for years in ("2002_2010", "2012_2020"):
    v = d[d.source == "CRU TS 4.10"]["share_of_area_and_months_without_a_station_in_reach_" + years]
    add("precipitation", "CRU TS 4.10, share of area and months without a station in reach, %s, percent" % years.replace("_", " to "), 100 * v.mean(), "data/basin_precipitation_gauges.csv", 0)

out = pd.DataFrame(rows)
out.to_csv(R / "key_numbers.csv", index=False)
print(out.to_string(index=False, max_colwidth=125))
