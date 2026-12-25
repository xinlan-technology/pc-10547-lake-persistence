"""Shared functions for PC-10547. Lag-1 autocorrelation of yearly lake anomalies and its null models."""
import numpy as np
import pandas as pd

YEARS = np.arange(1993, 2021)


def yearly_anomalies(monthly, value="level", years=YEARS, scale=False):
    """monthly: columns id, year, month, value. Returns lakes x years after removal of a straight line and of the monthly climatology, both in one fit.
    (A line fitted before the seasons are removed is tilted by them, and the tilt stays in the yearly values.)
    scale True: each calendar month is also divided by its standard deviation, as in the paper (months seen less than five times are left out)."""
    out = {}
    d = monthly.dropna(subset=[value])
    d = d[(d.year >= years[0]) & (d.year <= years[-1])]
    for i, g in d.groupby("id"):
        t = g.year + (g.month - 0.5) / 12
        if len(g) < 20:
            continue
        both = np.column_stack([pd.get_dummies(g.month).to_numpy(float), t - 2006])
        x = g[value] - both @ np.linalg.lstsq(both, g[value].to_numpy(float), rcond=None)[0]
        if scale:
            x = (x / x.groupby(g.month).transform("std")).where(x.groupby(g.month).transform("size") >= 5).replace([np.inf, -np.inf], np.nan)
        out[i] = x.groupby(g.year).mean()
    return pd.DataFrame(out).T.reindex(columns=years)


def fill(a):
    """Linear interpolation of short gaps along time."""
    return a.interpolate(axis=1, limit_direction="both").to_numpy(float)


def ac1(x, w):
    """Pearson correlation of each year with the next one in sliding windows of w years. x has time on the last axis and no gaps."""
    n = w - 1
    out = []
    for k in range(x.shape[-1] - w + 1):
        a = x[..., k:k + n]
        b = x[..., k + 1:k + w]
        a = a - a.mean(-1, keepdims=True)
        b = b - b.mean(-1, keepdims=True)
        out.append((a * b).sum(-1) / np.sqrt((a * a).sum(-1) * (b * b).sum(-1)))
    return np.stack(out, -1)


def ac1_one_mean(x, w):
    """The other common estimator: one mean and one variance per window. Its values are closer to zero in short windows."""
    v = np.lib.stride_tricks.sliding_window_view(x, w, axis=-1)
    v = v - v.mean(-1, keepdims=True)
    return (v[..., 1:] * v[..., :-1]).sum(-1) / (v * v).sum(-1)


def kendall(m):
    """Kendall tau of m against time on the last axis (no ties expected)."""
    n = m.shape[-1]
    i, j = np.triu_indices(n, 1)
    return np.sign(m[..., j] - m[..., i]).sum(-1, dtype=float) / (n * (n - 1) / 2)


def curve_stats(m, ends):
    """Statistics of one curve (or of many curves, time on the last axis) of mean autocorrelation.

    tau        Kendall tau of the values that end in 2010 to 2020
    rise       value of 2020 minus value of 2010
    rise_2019  value of 2019 minus value of 2010, the same without the last year
    rise_low   value of 2020 minus the lowest value up to 2012
    shift      mean of the values of 2016 to 2020 minus mean of the values of 2009 to 2011, does not hinge on single years
    fall       first value minus the lowest value up to 2012
    """
    at = {int(y): k for k, y in enumerate(ends)}
    low = m[..., :at[2012] + 1].min(-1)
    return dict(tau=kendall(m[..., at[2010]:]), rise=m[..., -1] - m[..., at[2010]], rise_2019=m[..., at[2019]] - m[..., at[2010]],
                rise_low=m[..., -1] - low, shift=m[..., -5:].mean(-1) - m[..., at[2009]:at[2011] + 1].mean(-1), fall=m[..., 0] - low)


def surrogate(x, rng, n):
    """Phase randomisation with the same random phases for all lakes.
    Keeps the autocorrelation of each lake and the lagged correlation of each pair of lakes. Persistence is constant in time."""
    t = x.shape[1]
    f = np.fft.rfft(x - x.mean(1, keepdims=True), axis=1)
    ph = np.exp(1j * rng.uniform(0, 2 * np.pi, (n, f.shape[1])))
    ph[:, 0] = 1
    if t % 2 == 0:
        ph[:, -1] = rng.choice([-1.0, 1.0], n)
    return np.fft.irfft(f[None] * ph[:, None, :], t, axis=2)


def draws(x):
    """Number of random series. Few lakes need little memory, so their P values are computed with more draws."""
    return 20000 if len(x) <= 30 else 4000


def standardise(x):
    return (x - x.mean(-1, keepdims=True)) / x.std(-1, keepdims=True)


def p_upper(null, obs):
    """Share of null values at least as large as the observed value, with the usual +1 correction."""
    return (np.sum(null >= obs - 1e-6, axis=0) + 1) / (len(null) + 1)
