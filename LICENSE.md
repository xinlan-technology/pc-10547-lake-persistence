# Licences

Copyright 2026 the contributors named in the Physics Commons issue for PC-10547, for the code, the text and the figures, and for our own part of the tables in `results/`.

**Code** (`code/`, `requirements.txt`): Apache License 2.0, https://www.apache.org/licenses/LICENSE-2.0. It is distributed on an "AS IS" basis, without warranties or conditions of any kind.

**Text and figures** (`README.md`, `log.md`, `LICENSE.md`, `check_output.txt`, `figures/`): Creative Commons Attribution 4.0, https://creativecommons.org/licenses/by/4.0/. The points and numbers of CRU TS and JRA-3Q are an exception, see below.

**Tables in `results/`**: Creative Commons Attribution 4.0, with two exceptions.

* The rows, points and numbers of CRU TS 4.10 in `results/`, Figure 3, `README.md` and `log.md` contain information from CRU TS 4.10 (https://crudata.uea.ac.uk/cru/data/hrg/cru_ts_4.10/), which is made available here under the Open Database License, https://opendatacommons.org/licenses/odbl/1-0/.
* The tables `o7_*_jra.csv` and the rows, points and numbers of JRA-3Q in `key_numbers.csv`, Figure 3, `README.md` and `log.md` come from JRA-3Q, Japan Meteorological Agency, https://gdex.ucar.edu/datasets/d640002/. They are passed on under Creative Commons Attribution-NonCommercial-ShareAlike 4.0, https://creativecommons.org/licenses/by-nc-sa/4.0/.

**Tables in `data/`**: they come from others and keep the licence of their source, except our own list of precipitation sources. Changed by us: columns and lakes selected, means over basins, shares of permafrost added.

| File | Licence |
|---|---|
| `glws_natural_lakes*.csv*`, `published_fig4.json` | CC BY 4.0 |
| permafrost shares in all lake and river tables | CC BY 3.0, https://creativecommons.org/licenses/by/3.0/ |
| `hydat_*.csv*` and the limits of the basins | Open Government Licence Canada, https://open.canada.ca/en/open-government-licence-canada. Contains information licensed under this licence |
| distances to lake outlets and lake areas in `hydat_rivers.csv` (HydroLAKES) | CC BY 4.0 |
| `coastline.csv` | public domain |
| `basin_precipitation_monthly.csv.gz`, `basin_precipitation_gauges.csv` without the rows of CRU TS | CC BY 4.0 (GPCC, ERA5, NASA POWER), public domain or no restrictions (PREC/L, GPCP, NCEP/DOE, MERRA-2) |
| `basin_precipitation_cru.csv.gz`, rows of CRU TS in `basin_precipitation_gauges.csv` | Open Database License, https://opendatacommons.org/licenses/odbl/1-0/ |
| `basin_precipitation_sources.csv` | our own list, CC BY 4.0 |

Sources, links and the credits that they ask for are in `README.md` under Data and licences and in `data/basin_precipitation_sources.csv`.
