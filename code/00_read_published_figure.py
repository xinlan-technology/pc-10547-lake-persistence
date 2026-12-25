"""Read the published curves of mean lag-1 autocorrelation from Fig. 4a and 4c of Brovkin et al. (2025).

Usage: python 00_read_published_figure.py FIGURE.png ../data/published_fig4.json
FIGURE.png is the 708 x 450 pixel version of Fig. 4 in the open access copy of the paper (PMC open data).
Marker centres are found at the pixel column of each year. The columns follow from the tick marks at 2005, 2010, 2015
and 2020. The reading error is about 0.005.
"""
import json, sys
import numpy as np
from PIL import Image

rgb = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(int)
r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
BLUE = (b > r + 35) & (b > g + 35)
BLACK = (r + g + b) < 330


def read(mask, x2010, per_year, top, bottom, y_zero, per_unit, years):
    out = {}
    for y in years:
        c = int(round(x2010 + (y - 2010) * per_year))
        rows = np.where(mask[top:bottom, c - 1:c + 2].sum(1) >= 2)[0]
        if len(rows):
            run = max(np.split(rows, np.where(np.diff(rows) > 2)[0] + 1), key=len)
            out[y] = round((y_zero - (run.mean() + top)) / per_unit, 3)
    return out


curves = {"all_97": read(BLACK, 181, 20.10, 30, 97, 87, 250.0, range(2006, 2021)),
          "arctic_continuous_58": read(BLUE, 103.5, 9.13, 158, 258, 225, 346.7, range(2004, 2021)),
          "arctic_discontinuous_11": read(BLUE, 312, 9.20, 158, 258, 225, 346.7, range(2006, 2021))}
json.dump(curves, open(sys.argv[2], "w"), indent=1)
for k, v in curves.items():
    print(k, v)
