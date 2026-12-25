# Work log for PC-10547

All times are UTC on 24 December 2026 unless another day is given. The work was done by Claude Opus 5.6 (effort max) in Claude Code, with Claude Haiku 5.5 for web searches and summaries of web pages. The contributor chose this problem from proposals of the AI and gave the rules. Times come from the session record and from file dates.

## 1. Order of the work

| Time | Step |
|---|---|
| 17:19 | Rules, problem list and accepted solutions downloaded. No accepted solution for PC-10547. |
| to 18:07 | Literature first. Brovkin et al. 2025 read. No test of its lake result found. |
| 18:07 | GLWS natural lakes, permafrost zones and HYDAT downloaded. |
| 18:16 | Published curves read from Fig. 4 of the paper. |
| 18:19 | Plan A written (section 2). Exploratory checks done before are listed in it. |
| 18:23 | Lakes matched with gauges by position. |
| 18:25 to 18:47 | Tests T0 to T6 run and extended. |
| 18:48 | First independent check started. |
| 18:50 | First look at the outflow of 15 lakes, July to September. It also showed a rise (0.44, or 0.46 for the logarithm). The planned reading had to change. The same look showed natural rivers (section 4). |
| 18:52 | Plan B and its rules for winters written (section 3) before any winter recession was looked at. |
| 18:52 to 18:56 | Winter recession, needed slowdown and long record computed. |
| 18:57 | Precipitation of GPCC tried, weak result, dropped. It came back on 25 December (section 5). |
| 19:06 | Second independent check started, on the outflow part. |
| 19:07 to 19:09 | Errors found by the first check corrected, everything rerun (section 8). |
| 19:11 to 19:20 | Other choices of months and the rise in exactly the 11 lakes added. |
| 19:27 | Report of the second check. It changed the reading of the winter recession and replaced one simulation (section 8). |
| 19:27 to 19:40 | Recovery time of the lake itself, new simulation, spread test, second estimator, 20,000 instead of 4,000 draws for groups of up to 30 lakes. Complete reruns in empty folders. |
| 25 December, from 04:52 | New software environment after a break. |
| 25 December, from 05:01 | Third check by three new agents on a frozen copy (section 8). |
| 25 December, 05:05 and 05:08 | Plans C and D for rivers that are not lake outlets (section 4). |
| 25 December, 05:16 | All ten tables of `data/` built again from the original files. They came out byte by byte the same. |
| 25 December, 05:09 to 05:50 | River tests, sudden change at the outlet, more variable input together with a longer release time, own recovery time at the flow of each period, comparison of all groups with the published measure, the low of 2010 in the long records. |
| 25 December, 05:32 | Plan E for precipitation (section 5). |
| 25 December, 05:52 | Fourth check by two new agents, on the rivers and on the other late additions (section 8). |
| 25 December, 05:55 to 05:59 | Open choices of plan E fixed before any result (section 5). |
| 25 December, 06:00 | Results of the precipitation test. Added checks until 06:12. |
| 25 December, 06:15 and 06:20 | Findings of the third check examined by one more agent. Reports of the fourth check. |
| 25 December, 06:20 to 06:35 | Changes after these reports (section 8), decay of single anomalies, sudden change at other dates, one year left out. All scripts run again. |
| 25 December, 06:38 | Precipitation files downloaded again with the script of this package. The tables came out byte by byte the same. |
| 25 December, 06:46 to 07:45 | Last check of the complete package by four new agents and one that examined their findings (section 8). |
| 25 December, 06:48 to 06:53 | All scripts run in a new software environment. All tables and figures came out byte by byte the same. |
| 25 December, 07:53 to 08:01 | Corrections after the last check, the most important one is the removal of the line and the seasons (section 8). Basin tables built again from the precipitation files. All scripts run again. |
| 25 December, 08:35 to 09:22 | Check of the corrected package by three new agents and one that examined their findings (section 8). |
| 25 December, 09:24 to 09:41 | Corrections after this check, new calculations (section 6), all scripts run again. |
| 25 December, 10:02 to 11:25 | Check before the release by three new agents and one that examined their findings (section 8). |
| 25 December, 10:20 to 11:40 | Corrections, new calculations (section 6), all scripts run again, short check script written. |
| 25 December, 11:18 to 11:27 | Package run in a new software environment. All tables and figures came out the same. |
| 25 December, 11:37 to 12:05 | Three new agents checked a frozen copy: one recomputed the numbers that had been changed or added last, one compared every sentence with the tables and the sources, one read the package like the person who submits it (section 8). |
| 25 December, 12:05 to 12:20 | Corrections after this check. |
| 25 December, 12:36 to 12:57 | Two new agents checked a frozen copy: one compared the changed sentences with the tables, one read the package like a reviewer who sees it for the first time (section 8). |
| 25 December, 12:43 to 12:48 | Package run in a new software environment. All files came out byte by byte the same. |
| 25 December, 12:53 to 13:07 | Corrections of the texts after this check. No table and no script was changed. |
| 25 December, 13:08 to 13:16 | One more new agent checked these corrections (section 8). Texts corrected again until 13:17. |
| 25 December, 13:32 to 13:38 | One more new agent checked the last changed sentences (section 8). |
| 25 December, 16:00 to 16:09 | Use of AI completed. The texts had not named Claude Haiku 5.5, which carried out the web searches and summarised web pages. No number, table or script was changed. |
| 25 December, 16:09 to 16:31 | Review of the finished package with another AI program (Codex), asked for by the contributor. Its findings were checked with own calculations and the errors corrected (section 8). |
| 25 December, 16:26 to 16:31 | Scripts 02 to 06 run again in a new folder from the tables in `data/`, after the corrections of the row above. All 59 result files and 7 figures came out byte by byte the same (the nine tables of JRA-3Q were taken over). |
| 25 December, 16:43 to 17:05 | Second review with Codex. Its findings were checked with own calculations and corrected (section 8). One table and some rows and one column added, no earlier number changed. Scripts 02 to 06 run again in a new folder from 16:56 to 17:00, all files byte by byte the same (JRA-3Q as above). |
| 25 December, 17:08 to 17:11 | Third review with Codex. One sentence added (section 8). Basin precipitation of all ten data sets and the nine tables of JRA-3Q computed again from the raw files, all byte by byte the same. No number changed. |
| 25 December, 17:12 to 17:40 | Final check of a frozen copy by three new agents (numbers with own code, every sentence against the tables, view of a judge) and one that examined their findings (section 8). |
| 25 December, 17:14 to 17:56 | Corrections of the texts during and after the final check. Two calculations added (section 6): `o2_one_winter_left_out.csv` is new and `t5_gauges.csv` has two more rows. Scripts 02 to 05 run again in a new folder from 17:30 to 17:34. All earlier numbers, tables and figures came out the same. |
| 25 December, 17:42 to 17:52 | One new agent checked only the changed sentences and the new numbers (section 8). |
| 25 December, 18:09 to 18:21 | Last look at all files by three new agents before the upload. One wrong cell of `hydat_rivers.csv` corrected (section 8). Scripts 03, 05 and 06 run again in a new folder. Apart from the column with this cell in `o6_single_rivers.csv` all files came out byte by byte the same. |

## 2. Plan A, written before the final runs of the database part

Already seen when the plan was written: levels in the database are often an exact multiple of the area, 15-year windows give tau 0.64 and P 0.006 for the continuous zone, constant persistence gives P values of about 0.02 to 0.15 for tau, lakes without permafrost show a similar low near 2011 to 2013, gauges show a fall and a rise in a first look, and the idea that the stripes of Landsat 7 raised the noise from 2003 to 2012 was not supported.

Fixed choices: years 1993 to 2020, lakes with yearly values in at least 27 of 28 years, recipe of the paper, windows of 8, 9, 10, 11, 12, 13 and 15 years all reported.

Tests: T1 origin of the levels, T2 constant persistence, T3 control lakes without permafrost, T4 removal of the yearly signal of the control lakes, T5 gauges (main set: unregulated lakes in any permafrost zone) and long record, T6 detectability.

Rule A: slower recovery is supported only if (1) the rise exceeds the 95 percent level of constant persistence, (2) the rise is larger in permafrost lakes than in control lakes, (3) the rise appears in independent levels and exceeds earlier swings in the long record. If one fails, slower recovery is reported as not supported.

Outcome of rule A:

| Condition | Result | Met |
|---|---|---|
| 1 | 144 lakes, 9-year window, rise 0.17, P 0.006 to 0.011 for three kinds of constant persistence | yes |
| 2 | 0.21 (0.02 to 0.36) against North American and 0.14 (-0.03 to 0.30) against Eurasian control lakes | partly |
| 3 | Main set of 16 natural gauged lakes: rise 0.11, P 0.19. Long record: recent rise 0.21 against 0.25 earlier for July to September, 0.34 against 0.29 for June to October, 0.38 against 0.26 for all months | no |

By rule A slower recovery is not supported. This does not show that the recovery stayed the same. Plan B was needed for that. The long record of condition 3 has only 7 lakes from 1965 on. With the 12 natural lakes that have level gauges since 1980 the recent rise is 0.06.

T4 gave no decrease of the rise when the signal of the control lakes was removed (0.17). T6 was replaced by test O3, which uses measured times.

## 3. Plan B, written after the first look at outflow and before the winter recession was looked at

Reason: the lakes with altimeter levels and the gauged outflow both showed a larger rise than the lakes with area based levels. This spoke against our first idea that the rise is an artefact of the satellite levels.

Fixed choices: gauging stations at the outlet of a lake or below a lake, natural flow, continuous or discontinuous permafrost. Recovery rate from the slope of the logarithm of the monthly flow from December to April. Winters inside the two windows that define the rise are compared. Statistic: mean over lakes of the logarithm of the ratio of the median times, interval from resampling the lakes. Other choices all reported.

Rule B: if the upper 95 percent limit of the measured change in recovery time lies below the factor needed for the observed rise, slower recovery is rejected as the main cause of the rise in these lakes. If the interval reaches the needed factor, it is not rejected.

Outcome of rule B: change -10 percent, 95 percent interval -20 to +1 as planned and -26 to +18 when lakes and winters are resampled. The upper limit is a factor of 1.18. In the simulation of the outflow a mean rise of 0.41 needs a factor of 2.0 to 2.9 if the outlet changed suddenly between July 2010 and July 2012 and the storage had to fill up first, 2.4 to 5.8 if this change took 3 to 5 years, and more in the other versions (`o3_needed.csv`). For the rise of 0.32 in these 11 lakes the needed factor is 1.7 to 2.5 after a sudden change and 2.0 to 4.5 after a change over 3 to 5 years. Earlier versions of these factors were a little too small (section 8, check before the release). By rule B slower recovery is rejected as the main cause in the 11 lakes with a release time. The README does not draw this conclusion and leaves the cause open, because two later results are less clear. With winters without any flow counted as emptied storage the upper limit in the 11 lakes is 1.44, 1.81 or 2.03 if ln Q is assumed to fall by 1, 3 or 5 per month in such a winter (1.33, 1.55 or 1.69 with Back River as a twelfth lake). With 1.81 the interval reaches the factor of 1.7 that a sudden change needs, so in this case rule B does not reject slower recovery. All three limits reach the factor of 1.4 that half of the rise needs. All of this comes from the three winters of Sekulmun River. The decay of single anomalies gives a factor of 1.49 with an interval that includes 2.

The winters with at least one month without flow are those of 2007, 2008 and 2009 at Sekulmun River and those of 2005, 2014, 2015, 2018 and 2019 at Back River. Back River has only 3 complete winters from 2013 to 2020 and is not among the 11 lakes.

When plan B was written we took the winter recession as the recovery time of the lake. The second check showed that it is the release time of all water above the gauge. The rule and its outcome stay the same, the reading of the measured time changed. The recovery time of the lake itself was added.

## 4. Plans C and D for rivers that are not lake outlets, 25 December

Plan C, 05:05:36, before any river flow outside the lake outlets was read:

```
Question: did the yearly water input itself become more persistent after 2010? So far this was inferred from lake outflow with a constant release time (O4). Rivers without much storage above the gauge show the input directly.

Stations: HYDAT, daily flow, latitude 50 or higher, never regulated, continuous plus discontinuous permafrost on more than half of the land within 20 km (same map and function as before), not one of the stations in hydat_lake_outlets.csv.
Storage: release time 1 / (median fall of ln Q per month, December to April, winters 1994 to 2020), as for the lake outlets. Winters in which the flow reaches zero count as emptied. "Little storage" = release time below 3 months, or zero flow in at least half of the winters with data. A time of 3 months keeps 2 percent of an anomaly after one year. Stations without winter data are reported as a separate group and are not in the main group.
Yearly value: ln of the mean flow of May to September (snowmelt and summer rain, the water input of the year). Second series: July to September, as for the lakes. Years 1993 to 2020, at least 25 of 28 years, line removed, gaps interpolated, standardised. Same code as O1.
Region: main group = stations within 300 km of one of the 14 lake outlets. Second group = all stations that fulfil the rest.
Statistic: rise of the mean lag-1 autocorrelation in 9-year windows, 2020 minus 2010, one-sided P from series with random phases (same phases for all stations, 20,000 draws up to 30 stations, 4,000 above). Windows 8, 10, 12 and 15 also reported.
Reading fixed now: P below 0.05 in the main group and series = the rise of the persistence of the input is confirmed without lakes. Otherwise item 4 of the README stays an inference and the text says that rivers do not confirm it. The difference to the lake outflow is given with an interval from resampled stations.
```

These plans were not blind. The first look at outflow on 24 December had also shown natural rivers: north of 60 degrees 74 rivers with a rise of 0.08 (0.14 for the logarithm of the flow), from 50 to 60 degrees 0.24 (0.17). Plan C does not say this.

Outcome of plan C: only one river (Scotty Creek) has a release time below 3 months, enough data from May to September and a place within 300 km of the lakes. Its autocorrelation falls (-0.22, P 0.651). All 13 rivers near the lakes give -0.19 (P 0.801), all 23 rivers in permafrost -0.12 (P 0.774). So rivers do not confirm the rise of the input. In the second series, July to September, the 35 rivers in permafrost rise by 0.04 (P 0.382), the 22 near the lakes by 0.08 (P 0.311), the 6 of them with release times below 6 months by 0.41 (P 0.044) and the 2 below 3 months by 0.57 (P 0.029).

Two errors in this test were found by the independent checks. The first code counted winters without flow as missing and not as emptied, so the group of plan C was empty. It also used the mean of the logarithms of the monthly flows, as for the lakes, although the plan says logarithm of the mean flow, and this had been changed after the first river results were seen. Both are corrected. The tables give both yearly values. With the value used for the lakes the numbers are 0.08 (P 0.276) for 35 rivers, 0.14 (P 0.188) for 22, 0.45 (P 0.028) for 6 and 0.56 (P 0.026) for 2.

After a look at the map the stations were divided at 118 W. East of it, where 12 of the 14 lakes lie, 7 rivers rise by 0.45 (P 0.025) and the lakes by 0.49. West of it 15 rivers give -0.01 (P 0.517) and 2 lakes -0.07. Three of the 7 rivers lie at the end of a large lake or below lakes of the main test. The other 4 rise by 0.59 (P 0.007). With 17 possible lines 14 have P below 0.05 for the east. Corrected for the choice of the line P is 0.057, and 0.092 if the side is free too. This corrected P is the share of random series in which the largest standardised rise over all divisions is at least the one at 118 W. But the 17 lines give only 6 different divisions of the 22 rivers. With all 17 divisions that leave at least 3 rivers on each side P is 0.079, and 0.125 if the side is free too. With all 21 divisions it is 0.097 and 0.159. The difference between east and west (0.45) has a two-sided P of 0.139.

The rise of the 22 rivers depends on the months: -0.06 for June to September (17 rivers with enough data), 0.06 for July and August, 0.20 for August and September (P 0.085), 0.34 for July to October (16 rivers, P 0.023), 0.41 for August to October (17 rivers, P 0.005) and 0.25 for the whole year (11 rivers, P 0.118). The 13 rivers farther than 300 km give -0.02. 363 rivers with little or no permafrost rise by 0.16 (P 0.050). The release times of the eastern rivers did not change measurably (-5 percent, -24 to +33, 5 rivers).

Plan D, 05:08:35:

```
Seen before this plan: all results for permafrost lakes and permafrost rivers (planned group of plan C has one station, rise 0.04 in 35 rivers, 0.40 in 5 rivers with release time below 6 months within 300 km, correlation lake by lake 0.72). Not seen: any river outside permafrost, and any comparison for the 19 lake outlets with little or no permafrost.

Prediction: if the rise came with the water input, lakes rise where the rivers around them rise. If it came from slower recovery of lakes, rivers show nothing of the kind.
Test set (new data): the 19 natural lake outlets with little or no permafrost of O1 (July to September, at least 25 of 28 summers).
Rivers: natural HYDAT stations, latitude 50 or higher, not in hydat_lake_outlets.csv, at least 25 of 28 summers, within 300 km of the lake outlet. A river is left out for a lake if it has the same first three characters of the station number and a larger basin (it could lie downstream and carry the water of the lake). All release times.
Main statistic: correlation over lakes between the rise of the lake outflow and the mean rise of its rivers, one-sided P from 20,000 permutations. Second: mean difference lake minus rivers with an interval from resampled lakes. Third: memory of the lake outflow with the mean flow of the rivers as measured input, before and after 2010 (coefficient on the own value of the last year), interval from resampled years.
Also reported: distances 200 and 400 km, the permafrost lakes with the same rule, and all lakes together.
Reading fixed now: prediction confirmed if the main statistic has P below 0.05 in the new test set. If not, this is said.
```

Outcome of plan D: correlation 0.10 (P 0.337) at 300 km in the new test set, so the prediction is not confirmed. At 200 km it is 0.63 (P 0.005) and at 400 km 0.44 (P 0.031). The correlations rest on 18, 16 and 19 lakes at 300, 200 and 400 km. Neighbouring lakes share rivers. If this is respected, P is 0.387, 0.032 and 0.085. Weather shared by lakes and rivers alone gives a mean correlation of 0.41, 0.39 and 0.32 in the test set at 300, 200 and 400 km. Against this P is 0.86, 0.23 and 0.36, so the values at 200 and 400 km are no support either. With the logarithm of the mean flow the correlation at 300 km is 0.22 (P 0.19). For the permafrost lakes the correlation is 0.63 (P 0.024, or 0.031) at 300 km, 0.80 at 200 km and 0.43 at 400 km. It rests on Great Bear Lake, without it 0.27 (P 0.226) at 300 km. Weather that is shared by lakes and rivers gives a correlation of 0.31 even if nothing changes, so 0.63 has P 0.15 against this. The permafrost lakes rise more than the rivers by 0.19 (0.01 to 0.37), which has no explanation yet.

The part of the value of the last year that a lake keeps, with the rivers as measured input, changed from 0.29 to 0.18 in 11 permafrost lakes (change -0.11, interval -0.37 to +0.14). A constant release time would give -0.05 and a doubled one +0.11. Without Great Bear Lake the change is +0.03, and without the flow of the rivers in the last year -0.01. This cannot decide between constant and slower recovery, and the README does not use it.

The same test with the precipitation of the basins instead of the rivers was made with all ten data sets (`o7_carry_over.csv`, `o7_carry_over_jra.csv`). The part of the outflow of the last year that is carried over grew between the two 9-year windows in all ten, by 0.20 to 0.38. With constant recovery so large a growth appears in less than 5 percent of simulated records in seven of them (ERA5 0.31 with 3 percent, GPCP, JRA-3Q, both versions of GPCC, PREC/L, NCEP/DOE), but not in MERRA-2 (0.20 and 0.21 with 13 and 15 percent) and CRU. With the precipitation of the last year in the model the growth is 0.08 to 0.40. Six data sets stay below 5 percent, ERA5 (0.14 with 46 percent), MERRA-2 (0.10 and 0.08 with 37 and 41 percent) and CRU (7 percent) do not. With the winters 1994 to 2010 against 2011 to 2020 the growth is 0.08 to 0.27 (four data sets below 5 percent), or -0.02 to 0.31 with the precipitation of the last year (two). Slower recovery would look like this. A persistent input that a data set misses would look the same, and the data sets that follow the outflow best show it least. So this neither supports nor excludes slower recovery. An earlier version of this log gave only ERA5 and MERRA-2.

## 5. Plan E for precipitation, 25 December, 05:32:09

```
# Plan E for PC-10547 (precipitation as an independent water input), written 2026-12-25 05:32:09 UTC

Question: did the precipitation over the basins of the 14 lakes become more persistent after 2010, and does it reproduce the rise of the outflow if the release time stays constant?

Seen before this plan: (1) our own first try with GPCC, 0.25 degrees, was weak. (2) An independent reviewer tried three data sets with approximate places (points near the gauges) and total precipitation from October to September: GPCC V2022 at 2.5 degrees rise 0.13 (P 0.19), MERRA-2 0.46 (P 0.005), ERA5 0.51 (P 0.004). Reservoirs with constant release times driven by MERRA-2 and ERA5 gave a rise of 0.45 and 0.53 and a spread ratio of 1.19 and 1.17 (observed 0.41 and 1.53), with doubled release times 0.59 and 0.64 and spread ratios of 0.89 and 0.87. With October to June only the rise was 0.21 and 0.20 (P 0.16 and 0.21). So this is not a blind test. New are the true basins, more data sets and the comparison with the outflow year by year.

Basins: polygons of the Water Survey of Canada for the 14 gauging stations. Basin mean of the grid cells, weighted by the area of each cell inside the basin.
Data sets: every one that can be downloaded without an account, at least: gauge based GPCC Full Data Monthly V2022, CRU TS, PREC/L, satellite and gauges GPCP v2.3, reanalysis ERA5, MERRA-2 (corrected and not corrected), one of JRA-55, JRA-3Q or NCEP. All that are tried are reported, none is dropped because of its result.
Yearly value: precipitation from October of the last year to September. Years 1993 to 2020 (first total October 1992 to September 1993). Other choices reported: October to June, May to September, January to December.
Treatment as for the outflow: line removed, standardised, lag-1 autocorrelation in 9-year windows, mean over the 14 basins, rise 2020 minus 2010, one-sided P from series with random phases (same phases for all basins, 20,000 draws). Windows 8, 10, 12 and 15 also reported.

E1 rise of the yearly precipitation in each data set, spread 2012 to 2020 over 2002 to 2010, correlation with the measured outflow of July to September (mean over the lakes).
E2 linear reservoirs with the measured release times, driven by the monthly precipitation anomalies of each data set (precipitation of October to April enters from May 1 to June 30 as snow melt), from the first year of the data set on. Outflow of July to September, same treatment. Rise, spread ratio, correlation with the measured outflow. The same with release times multiplied by 1.5, 2 and 3 from 2011 on (storage grows, and outlet carries less).
E3 which release time after 2010 fits the measured outflow of 2011 to 2020 best (factor 0.5 to 5), with an interval from resampled years. 

Reading fixed now: the water input as the source is called confirmed by independent data only if E1 has P below 0.05 in ERA5 and MERRA-2 and in at least one gauge based data set. If only the reanalyses show it, the text says: seen in two reanalyses, not in gauge based data. If neither, the text says: not confirmed by precipitation. The spread is reported whatever it is.
```

The "independent reviewer" in this plan was one of the checking AI agents.

Choices that the plan leaves open, fixed between 05:55 and 05:59 before any result was seen:

* Grid cells are weighted by their area inside the basin.
* The precipitation of October to April enters as melt water, 31/61 of it in May and 30/61 in June.
* The reservoirs start without an anomaly in the first year of each data set.
* For E3 48 factors from 0.5 to 5 are tried. Every lake has one scale between simulated and measured outflow, taken from 1993 to 2010. A negative scale is set to zero. Only measured summers count. The interval comes from resampled years.
* GPCC V2025 is computed too, because it has newer station data. It does not count for the reading.
* The same random numbers are used for all data sets.

Results of E1, 9-year windows, October to September, mean of 14 basins:

| Data set | Kind | Rise | One-sided P | Basins that rise | Spread after / before |
|---|---|---|---|---|---|
| GPCC V2022 | gauges | -0.01 | 0.53 | 8 | 0.43 |
| CRU TS 4.10 | gauges | 0.18 | 0.18 | 9 | 0.24 |
| PREC/L | gauges | 0.60 | 0.0506 | 13 | 0.47 |
| GPCP v2.3 | satellite and gauges | 0.24 | 0.15 | 12 | 0.73 |
| ERA5 | reanalysis | 0.58 | 0.001 | 14 | 0.88 |
| MERRA-2 not corrected | reanalysis | 0.55 | 0.004 | 14 | 1.14 |
| MERRA-2 corrected | reanalysis | 0.52 | 0.006 | 14 | 1.08 |
| JRA-3Q | reanalysis | 0.30 | 0.047 | 11 | 0.90 |
| NCEP/DOE | reanalysis | 0.34 | 0.033 | 12 | 0.80 |
| GPCC V2025 | gauges, not in the plan | 0.03 | 0.44 | 8 | 0.63 |

These P values rest on 1,000,000 random series, because PREC/L lies so close to the limit. With the 20,000 draws of the plan PREC/L has P 0.05005, also not below 0.05. Both are in the table `o7_precipitation_rise.csv`.

Outcome of plan E: the reading fixed in advance is not met (ERA5 P 0.001, MERRA-2 P 0.004 and 0.006, PREC/L P 0.051, CRU P 0.18, GPCC P 0.53). Correction of 25 December: the line had been fitted to monthly values that still contained the seasons. This left a false trend in the yearly values. Before the correction PREC/L had P 0.045 and the reading seemed to be met.

JRA-55 (https://gdex.ucar.edu/datasets/d628001/) was read before we saw that its page asks users to register. It gave a rise of 0.38 (P 0.016) in the precipitation and of 0.35 in the simulated outflow. These two numbers come from the version before the correction above and were not computed again, so they are no result. JRA-55 is no longer part of the results.

What this means for the gauge based sets:

* A P value near 0.05 in one of three sets is weak. One of the three passes by chance in 13 percent of the cases, and in 23 percent if both reanalyses pass. The whole reading passes by chance in 0.4 percent, because it needs both reanalyses. These share observations and are not independent.
* The three sets contradict each other. In 2012 to 2020 only 3 of the 14 basins have a rain gauge of GPCC in their grid cells (8 in 2002 to 2010), and these cells cover at most 13 percent of a basin. In these three GPCC rises by 0.39 (P 0.07), in the other eleven it does not (-0.12, P 0.76). PREC/L has gauges in 2 basins since 1993. There it rises by 0.47 (P 0.13), in the other twelve by 0.63 (P 0.048).
* CRU cannot test this. It has no station in reach for 80 percent of the area and months of 2012 to 2020 (26 percent in 2002 to 2010). In 12 of the 14 basins its yearly totals of 2015 to 2020 differ by less than 0.5 mm, because cells without a station hold the long-term mean.
* The spread from year to year falls to 0.24 to 0.47 of the earlier value in the three sets, as expected if stations disappear.
* After 2010 PREC/L does not follow the measured outflow (mean correlation -0.05 lake by lake in 2011 to 2020, ERA5 0.67).
* PREC/L and GPCC have doubtful values for the water year 2002 in four basins (06HB002, 06KC003, 06LA001, 06MA006). Their totals are 1.9 to 3.1 times the median of 2003 to 2010, against 1.1 times in ERA5 and 1.1 to 1.4 times in the measured outflow. This is the first year of the early window. Without it PREC/L rises by 0.41 (P 0.12) and GPCC by -0.11 (P 0.74). ERA5 stays at 0.57 (P 0.001). In these numbers the missing year is filled by a line. If its pair of years is dropped instead, PREC/L rises by 0.80 (P 0.017), so PREC/L decides nothing either way.
* Windows of 8 to 15 years: MERRA-2 has P below 0.05 in all, ERA5 for 8 to 14 years, PREC/L only for 8, CRU only for 11 and 15, GPCC V2022 for 12 to 15, GPCP for 13 to 15, NCEP/DOE for 8 to 13 and JRA-3Q for 8 and 9.
* Other parts of the year change the picture. From May to September only ERA5 and MERRA-2 have P below 0.05, from October to June no data set does. For the calendar year ERA5, MERRA-2, PREC/L (0.034) and NCEP/DOE (0.019) do, but not CRU (0.117) and GPCC (0.702).

E2, release times constant: ERA5 gives a rise of 0.54 and a spread ratio of 1.18, MERRA-2 0.47 and 1.47 (not corrected) or 0.41 and 1.39 (corrected). Measured are 0.41 and 1.52. The other seven data sets give CRU 0.27, NCEP/DOE 0.21, JRA-3Q 0.17, GPCC V2022 0.11, PREC/L 0.06, GPCP 0.03 and GPCC V2025 -0.01. With doubled release times the rise is 0.49 to 0.64 and the spread ratio 0.73 to 0.93 for ERA5 and MERRA-2. E3: see item 4 of the README and `o7_best_factor.csv`. If the release time had doubled, a best factor as low as the one found for ERA5 or MERRA-2 would appear in at most 4.5 percent of simulated records.

Added after the results were known, the whole curve since 1981: the autocorrelation of the outflow simulated with constant release times was compared with the measured one for the 13 lakes with a record since 1981, in the windows that end in 1989 to 2009. One-sided P values come from random phases of the simulated outflow. r is 0.90 for ERA5 (P 0.0002), 0.80 for GPCP (P 0.006), 0.66 for CRU (P 0.03), 0.60 and 0.54 for MERRA-2 (P 0.06 and 0.08), 0.57 for PREC/L (P 0.06), 0.51 for NCEP/DOE (P 0.08), 0.46 for JRA-3Q (P 0.12), 0.45 for GPCC V2025 (P 0.13) and 0.32 for GPCC V2022 (P 0.21). Eight of these 21 windows share years with the window that ends in 2010. Without them (windows that end in 1989 to 2001) r is 0.80 for ERA5 (P 0.009), 0.86 for GPCP (P 0.002), 0.80 for CRU (P 0.008), 0.64 for GPCC V2025 (P 0.06), 0.59 for GPCC V2022 (P 0.08), 0.39 and 0.31 for MERRA-2 (P 0.24 and 0.30), 0.36 for PREC/L and NCEP/DOE (P 0.26 and 0.25) and 0.14 for JRA-3Q (P 0.41). In the windows that end in 2010 to 2020 r is 0.98 for ERA5, 0.85 and 0.82 for MERRA-2, 0.82 for CRU and 0.68 for JRA-3Q. The curve depends on the input and hardly on the release time. With all release times 0.05 to 4 times as long r stays at 0.82 to 0.91 for ERA5 (0.38 to 0.82 for MERRA-2, windows that end in 1989 to 2009). Here all 13 lakes count in every window. If windows of a lake with too many missing summers are left out, as in the long records (six of them), r in the windows until 2009 is 0.89 for ERA5, 0.79 for GPCP, 0.64 for CRU and 0.22 to 0.56 for the others.

Added after the last check, the part that precipitation leaves open: the measured outflow of each lake is split into a multiple of the outflow simulated with a constant release time and a rest. The rest gets random phases, so its persistence is constant. The multiples are fitted to the same years, which favours the precipitation a little. Errors of the precipitation data make the multiples too small, which works against the precipitation. Expected rise and share of records that reach 0.41: ERA5 0.27 and 16 percent, MERRA-2 0.24 and 0.21, 23 and 16 percent, CRU 0.06 and 0.7 percent, JRA-3Q 0.05 and 1.3 percent, NCEP/DOE 0.02 and 1.4 percent, the others at most 0.02 and 0.9 percent. With one multiple for all lakes the numbers are nearly the same (`o7_rest_with_constant_persistence.csv`).

Tried once and not part of the final scripts: grid points next to the gauges in place of the basins. After the plan this gave a rise of 0.37 for ERA5 and 0.39 and 0.40 for MERRA-2 (P below 0.01, before the correction). One of the independent agents took the GPCC cells around the stations and got 0.39 (P 0.005) for October to September, 0.15 for October to June and 0.01 for June to September. With the true basins GPCC gives -0.01, so its result depends on the place.

## 6. Added after results had been seen

* Interval with lakes and winters resampled together. It is wider than the planned one and is the one we quote.
* Rise for a decade that is not fixed in advance.
* Test O4, the yearly input after removal of the memory of the storage, and the test with the years 2013 to 2015 set to the mean. These years were picked after a look at the yearly means.
* Lakes with altimeter levels in every year as a separate group.
* Five more choices of months for the outflow, after the sensitivity to June had been noticed.
* The rise in exactly the 11 lakes with a measured release time.
* After the second check: recovery time of the lake from level and flow, simulation of outflow instead of level, year to year spread, power of the winter test, second estimator of the autocorrelation, the record without three doubtful stations, lakes with a stable share of ice days.
* After the results of plan E: one basin and one year left out, the chance of the reading, the best factor for simulated lakes with a doubled release time, the number of rain gauges.
* After the fourth check: winters without flow counted as emptied storage, the decay of single anomalies, a sudden change of the outlet at seven dates, the outflow of the single summers 2010 to 2020, level gauges with other limits of the permafrost share, one year of the outflow left out.
* After the last check: the comparison with the whole curve since 1981, basins with and without rain gauges, the water year 2002 in single basins, the satellite lakes near the outlets (100, 200, 300 and 500 km), the rise with the whole year and with the summer in the same outflow lakes, the largest release time that the winter fall allows (1.18) in the simulations, an assumed fall of ln Q by 5 per month in winters without flow, the decay of anomalies with two more lakes and with logarithms, all divisions of the rivers, and the share of simulated long records with a value as low as the one of 2010.
* After the check of the corrected package: a release time that grows evenly over 3, 5 or 10 years, winters without flow in the 11 lakes alone, the windows since 1981 that share no year with the window of 2010, the same curve with other release times, the part of the outflow that precipitation leaves open, the carry-over with precipitation as input, one year of the precipitation dropped like one year of the outflow, the outflow without the two lakes with the largest rise and with summers that miss a month, and the level gauges with Wollaston Lake joined or left out.
* After the third check: Kendall's tau with two-sided P values for every group, the curves of Fig. 4 next to the values in the text of the paper, months scaled by their spread, the sudden change at the outlet, a more variable input together with a longer release time, winters 2016 to 2023, the own recovery time at the flow of each period, the share of earlier windows with values as low as 2010 or as high as 2020, rivers and precipitation (plans C to E).
* After the check before the release: the record until 2024, the lakes that are in both data sets, the comparison between lakes of release time and yearly memory, the change that half of the rise needs, changes over ten years, a release time of 4.2 months, the rise at the upper limit of the winter test for the 11 lakes, best factors with filling of the storage for changes over 3, 5 and 10 years, the unexplained part of the outflow in all data sets, twelve instead of nine comparisons of winters, the level gauges with Nonacho Lake kept, and the short script `check_main_numbers.py`.
* After the reviews with Codex: the P value if the length of the period is not fixed either, the release time at the same starting flow in lakes whose fitted fall is above zero in both periods (with the limit of 0.005 per month and with every fall above zero), and the share of simulated records that reach the rise of the 11 lakes with a release time longer by 18 percent or unchanged. Plan B did not name the limit of 0.005 per month.
* After the final check: the comparison at the same starting flow with one winter of one lake left out, and the level gauges with the same rule for complete summers as the outflow.

Satellite lakes near the outlets. The mean level of the lakes within 100, 200, 300 and 500 km (31, 96, 112 and 120 lakes) has a correlation of 0.82, 0.86, 0.83 and 0.82 with the mean outflow in 2012 to 2020 (P 0.017, 0.009, 0.014 and 0.017), 0.66 to 0.74 without 2020 and 0.10 to 0.23 in 2002 to 2010. P comes from random phases of the mean satellite series. With 2013 to 2015 set to the mean the rise falls from 0.17 to 0.15, from 0.17 to 0.07, from 0.19 to 0.10 and from 0.19 to 0.11. The rises outlet by outlet have a correlation of 0.69 (11 outlets), 0.05, -0.10 and -0.11 (13 outlets each).

Decay of anomalies with the logarithm of the flow: a factor of 1.90 for the winters 2003 to 2010 against 2013 to 2020 with an interval from below 0.01 to above 600. This version says nothing and is only in the table.

Level gauges. The datum of Wollaston Lake changed between 2010 and 2011. With the conversion of 363.313 m that HYDAT gives, the six lakes rise by 0.40 (P 0.025), so the change of the datum does not cause the rise. Without this lake the other five rise by 0.30 (P 0.08).

Outflow without the two lakes with the largest rise (Back River and Lac La Martre): 0.32 in 12 lakes (P 0.057, two-sided 0.10).

Fairy Lake River has no summer 2020. Its rise is 0.39 with the filled year and 0.19 with measured pairs of years only.

## 7. Tried and not used

* Stripes of Landsat 7 as the cause of the low autocorrelation around 2010. Not supported.
* More observations per year as the cause of the rise. No relation (r 0.02).
* Removal of the common signal of the permafrost lakes themselves. The rise drops to 0.02 (9 years) but a general slowdown would be removed too, so this cannot separate the explanations.
* A simulated slowdown sampled like the satellite lakes (T6, run once, not part of the final scripts). A doubling of the recovery time was found in 28 percent of the simulations. Replaced by the direct test.
* The first window length we assumed was 15 years, because the paper speaks of a 15-year series (2006 to 2020). Comparison with the published figure showed that 9 years fits best by root mean square difference (0.035, the same as 8 years). A 15-year window follows the shape but gives only a third of the published rise.
* A split of the outflow lakes by their own recovery time. The rise is larger in lakes with a short time (0.62 in 6 lakes against 0.22 in 7 lakes), but the split was found after seeing the data and the difference vanishes in windows of 12 and 15 years. Run once, not part of the final scripts.

## 8. Independent checks

All checks were made by AI agents that had taken no part in the work, none by a person.

First check, database part, own code. The main numbers were reproduced. Errors found and corrected:

* Lakes in Ireland counted as North American control lakes, because the border was set at longitude 0.
* Permafrost shares divided by the wrong area for lakes on the map border. Two lakes left the sample (146 to 144).
* One-sided P values of the simulation had been compared with two-sided published P values. Now two-sided values are compared.
* The database flag "natural" was wrong for some gauges. Nonacho Lake has a dam (built in 1968, not used for power generation since 1986, its gate was operated once between 2010 and May 2017, on 5 June 2014). Kluane Lake lost its main inflow in 2016. Lake Superior, Vaseux Lake and Comox Lake are regulated. Nonacho and Kluane are now excluded and a group of gauges without permafrost was removed. If Nonacho is kept, the rise in continuous and discontinuous permafrost is 0.19 (7 lakes, P 0.15) instead of 0.41 (6 lakes, P 0.025).
* A rule against level jumps removed real changes of reservoirs. It is now 4 m for natural and 30 m for regulated lakes.
* The choice of months in the long gauge record had not been reported.

Second check, outflow part, own code. The rise, the winter recession, the input, the long record and all 65,238 monthly flows were reproduced. Errors and gaps found:

* The winter recession was described as the recovery time of the lake. It is the release time of all water above the gauge, which is much longer for most stations. Text, names and figures were changed, and the recovery time of the lake was added.
* The first simulation of a slowdown used the equation for the level and compared it with outflow. It said that even a hundredfold slowdown would not reach the observed rise. This was wrong. For outflow the rise is reached at a factor of about 5 to somewhat above 10, depending on the version. The simulation was replaced.
* The spread of the outflow was proposed as a better test. It is now the part "Spread" of item 3 in the README.
* The text described another estimator of the autocorrelation than the code used. Both are now given.
* The yearly input is computed with a constant release time. It cannot show by itself that the release time stayed constant. The README says so.
* Three stations were called doubtful: Back River below Beechy Lake (a widening of the river), Thlewiaza River above the outlet of Sealhole Lake, and Dubawnt River at Marjorie Lake (inside the basin of another station). Without them the rise is 0.37 (P 0.030, 11 lakes). They stay in the main result because the rule for stations was fixed before.
* 355 other pairs of periods gave changes of the release time between -20 and +2 percent (run once by the checker, not part of the final scripts).
* The change of +11 percent per decade for December to March comes half from Lac La Martre, where all winter flows are marked as affected by ice.
* The altimeter lakes outside the river systems of the outflow stations are 5 lakes with a rise of 0.20 (P 0.14). The altimeter result is therefore not independent of the outflow result.

After these changes the new parts were compared with the tables of the second check. Recovery time of the lake +1.7 percent here and +1.4 percent there, spread 1.53 (now 1.52) and 1.52, simulated rise for a doubling 0.15 to 0.19 (now 0.15 to 0.18) and 0.15 to 0.18, winter test finds a doubling in all data sets in both.

Third check on 25 December, three agents that had taken no part in the work: one ran the package again and checked the code, one compared every sentence with the tables and the sources, one wrote a critical review. The result tables came out the same and no wrong number was found in the main results. Points raised and corrected:

* The result was called "slower recovery is not the main cause in the lakes with gauged outflow". A release time could be measured in only 11 of the 14 lakes. The text now says so.
* Three measurements were given as equal evidence. The recovery time of the lake itself rests on the rating curve, and the spread speaks against slower recovery only if the input did not become more variable. If the release time doubled and the input varied 2.5 to 3 times as much, rise and spread would both be reached in up to 8 percent of simulated records with monthly input and 10 percent with yearly input (values of the last version). Only the measured release time is independent evidence, and the text now says so.
* The rise of the input is computed from the outflow. It was called a finding, now it is called an inference, and data on rivers and precipitation were added.
* The altimeter lakes were described as having "true altimeter levels". In two of the 11 lakes (Yathkyed and Ford) the levels of 2012 to 2020 are computed from area. The README now quotes the 8 lakes with altimeter levels in every year.
* The groups were compared by the size of the rise and the published result by Kendall's tau. Now tau is given for all groups. The altimeter lakes do not pass it.
* The published curves in Fig. 4 give higher values of tau than the text of the paper. Both are now tested.
* A slowdown had been simulated without the time in which the storage fills up. With a sudden change at the outlet a much smaller factor is enough for the observed rise. This is now included.
* The low of 2010 in the long records was not in the text. It is now item 5 of the README.
* Brovkin et al. say that they cannot tell internal natural variability from climate change. We had written "from slower recovery". Corrected.

Fourth check on 25 December: two new agents with their own code, one on the rivers and one on the other additions of that day, and one agent that examined the findings of the third check. Points raised and corrected:

* The test with rivers did not follow plan C in two points (section 4). 17 of the rivers end within 5 km of the outlet of a mapped lake, so groups without them were added. The correlation of lakes and rivers rests on Great Bear Lake, and neighbouring lakes share rivers. Both are now tested. Most river results were moved from the README to this log.
* Two-sided P values of tau for the satellite and gauge groups were too small, because tau was summed in single precision. For the 6 gauged lakes P is 0.005 and not 0.002, for the 11 altimeter lakes 0.51 and not 0.46.
* Winters without any flow had been left out without saying so. The README now gives the result with these winters too.
* The winter fall of the flow can hide a slowdown if the inflow in winter changes at the same time. The decay of single anomalies was added as a second measure. It gives a factor of 1.49 with a wide interval. The statement "slower recovery is not the main cause" became "probably not the main cause".
* The sudden change at the outlet had been simulated for one date only. The needed factor depends on the date, and such a change would have lowered the outflow of the first summer. Both are now in the README.
* If the decade is free, the largest rises of the long records lie after 2010. Item 5 of the README now says so.
* The text said that rise and spread are reached "most easily" by a doubled release time with a more variable input. Other combinations reach them more often. Corrected.
* The three lakes without a release time were said to rise most. They rise by 0.74 on average, but one of them (Dubawnt River) by only 0.23. Corrected.
* The logarithm in the yearly value was described wrongly. It is the mean of the logarithms of the monthly flows, not the logarithm of the mean flow. Both give 0.41.

Last check on 25 December: four new agents on the complete package (precipitation, late additions, every sentence against the tables, and a critical review as a judge of the site could write it) and one that examined their findings with its own code. The package reproduced itself byte by byte, also in a new software environment. Points raised and corrected:

* The most important error of the whole work. The straight line was fitted to monthly values that still contained the seasons, and the seasons were removed afterwards. For precipitation this left a false trend in the yearly values. The line is now fitted together with the monthly means. This changed the precipitation results (section 5) and some other numbers in the last digit. The reading of plan E, first reported as met, is not met.
* The simulated lakes driven by precipitation used the flow at the end of each month. They now use the exact mean of the month.
* The README said that rain gauges support the result weakly. With so few gauges they cannot test it. The heading and the text of item 4 say so now.
* MERRA-2 rises too early, and seven data sets do not reach the measured rise. The text had named only the two that do.
* A sudden doubling in July 2012 would have raised the spread of the outflow and not lowered it. The text had given only one date.
* The summers of 2013 to 2015 were low, as after a sudden change of the outlet. The text had given only the summers of 2010 to 2012.
* "Unusual low of 2010" was too strong. In simulated long records such a low appears in some window in 16 to 79 percent of the cases.
* The text counted the curves of the long records that stand above their earlier maximum in 2023. It now counts those that have passed it at any time since 2010 (three instead of two).
* The choice of the line at 118 W had been corrected with 17 lines that give only 6 different divisions (section 4).
* The question names three possible artefacts. They now have their own item in the README.
* Several methods were not described: how missing years are filled, which lakes enter the long records and the release times used for three lakes.

Check of the corrected package on 25 December: three new agents (own calculations, every sentence, view of a judge) and one that examined their 49 findings with its own code. It confirmed 39 of them and 10 in part. No wrong number was found in the main results. Points raised and corrected:

* The word gradual was used for a change that came in one step in January 2011, with the filling of the storage left out. A change over several years had never been simulated. Now it is. If the outlet narrows over 3 to 5 years, 2.2 to 4.3 times is enough, much less than the 5 to 13 times given before (both ranges were corrected again in the next check). The conclusion does not change, because the longest time that the winter fall allows gives only a small part of the rise in every version, but the text overstated the case.
* The numbers for winters without flow came from 12 lakes in a paragraph about 11 lakes. In the 11 lakes the upper limits are larger, and two of them reach the needed factor (section 3).
* The comparison since 1981 was said to use years that were not used for the conclusion. Eight of its 21 windows share years with the window of 2010. The text now quotes the windows without shared years.
* Persistence was said to have come back to usual values. This holds for 2020. Until 2023 three of the six long curves passed their earlier maximum.
* Two of the seven precipitation data sets that do not reach the rise are reanalyses, so few rain gauges are not the only reason. The text had not said so.
* The model lakes feel precipitation only. With the unexplained part included the expected rise is smaller than 0.41 in all data sets. The water input is now called a plausible cause and not the likely cause.
* A precipitation year had been left out in another way than a year of the outflow. Both ways are now given.
* The correlations 0.84 and 0.68 are means over single lakes. The text had said that the agreement holds only for the mean of the lakes.
* The noise in the simulated satellite lakes does not cover errors that last a whole summer. The README now says so.
* The licences of the tables in `results/` were not stated. A file with all licences was added.

Check before the release: three new agents (own calculations, every sentence, view of a judge) and one that examined their 45 findings with its own code. It confirmed 36 of them and 9 in part. Points raised and corrected:

* Two errors of scale in the simulation of a narrower outlet. While the storage fills up, the mean outflow is lower, and a deviation counts more in the logarithm. This was left out. And the simulated spread was taken over all years, while the measured one is that of nine years. The needed factors became larger: 2.0 to 2.9 instead of 1.9 to 2.7 after a sudden change and 2.4 to 5.8 instead of 2.2 to 4.3 over 3 to 5 years for the 14 lakes, 1.7 to 2.5 instead of 1.7 to 2.4 and 2.0 to 4.5 instead of 1.9 to 3.5 for the 11 lakes.
* A test that speaks against our reading (carry-over with measured precipitation) was only in this log and only for two of ten data sets. It is now in the README with all ten.
* The argument of item 3 rests on the winter fall. Nothing had shown that the winter fall sets the yearly memory. The comparison between lakes shows only a weak link, much weaker than in the model lakes. This is now in the README and in its first paragraph.
* The main record ended in 2020 although the data go to 2024. With them the rise is clearer.
* The factor of 1.49 from single anomalies was compared with needed factors for much longer release times. It is now also compared with those for 4.2 months.
* Half of the rise needs only a factor of 1.4 to 1.7 after a sudden change. The README now gives this column too.
* The text said that slower recovery lowers the spread unless it came in 2012. A sudden change in 2011 by a factor of about 4 or more also raises it.
* The three groups of lakes were listed like separate confirmations. They share lakes. One altimeter lake lies in Mongolia.
* P values for the satellite lakes were given only for windows of 9 years. Longer windows give up to 0.11.
* The statement that gauged outflow shows that the rise of the satellite lakes is real was too strong. The lakes in both data sets are now compared directly.
* The factors in the table are those at the end of a change, and the winter test compares two groups of winters. The factor between these two groups is now given too (at least 1.7 where the rise of the 11 lakes is reached).
* Several numbers rounded wrongly, some dates and licences missing, three published studies added.

Check of 25 December, 11:37 to 12:05, by three new agents. The one that recomputed the numbers reproduced them and found one error, two P values that belonged to another rise (first point). No conclusion was refuted. Points raised and corrected:

* Two P values for years that are not fixed belonged to the largest rise of the record and not to the quoted one. For the quoted rises they are 0.026 instead of 0.011 (14 lakes until 2024) and 0.24 instead of 0.20 (11 lakes until 2020).
* The correlation of 0.21 between lakes was given in the submission text without saying that Great Bear Lake is left out. With it the correlation is 0.66. Both values are now given.
* "Ordinary variability can explain the rise" was too strong, because the rise together with the larger spread is rare in the model lakes with constant release time and constant input (0.1 to 0.2 percent). The text now says that ordinary variability is not excluded.
* The text said that the upper limits reach the factor of 1.4 only if winters without flow are counted. Another choice of the winter months does it too (+133 percent).
* The rise until 2024 was the largest of the three new end years. Those for 2022 and 2023 are now given too.
* The text used the larger spread against slower recovery and did not say that most precipitation data sets do not explain it either.
* The good agreement of seven lakes between gauges and satellites (r 0.81) stood in the submission text without the poor agreement of single lakes with water levels from lake area. It was taken out of that text.
* The words on Bennett et al. 2023 said more than the abstract. Missing details of the method were added.

Check of 25 December, 12:36 to 12:57, by two new agents. One compared the changed sentences with the tables and computed the two P values that had been corrected last with own code (0.027 and 0.247, here 0.026 and 0.24). One computed the eight main claims of the submission text again from the data. No number was wrong and no conclusion was refuted. Points raised and corrected:

* The texts put the 0.1 to 0.2 percent for rise and larger spread together, which hold for this decade, next to the one third for the rise in some decade. These are different questions. In own simulations of the two agents rise and spread together appear in some decade of a long record in 1.7 to 6.9 percent and in 2.1 to 5.1 percent of the cases. The texts now keep this decade and some decade apart.
* The Result of the submission text did not name the weakest step, the low correlation between winter drainage and yearly memory between lakes.
* Berghuijs et al. 2025 find that linear drainage does not reproduce most signs of yearly memory in rivers and stored water. The needed factors and the model lakes here are linear reservoirs, and the texts did not say so.
* For the windows that end in 2022 and 2023 only the P values for fixed years were given. Those for years that are not fixed are now given too (0.12 and 0.10 in 14 lakes, 0.25 and 0.20 in 11 lakes). If the record itself ended in 2022 or 2023, with the straight line fitted until then, one agent got 0.41 (P 0.027) and 0.43 (P 0.020) for the 14 lakes and 0.33 (P 0.069) and 0.37 (P 0.048) for the 11 lakes.
* The method did not define the P value for a decade that is not fixed.
* The submission text did not give the upper limit of +133 percent, and it did not say that the 11 outlets of the correlation of 0.21 are not the same as the 11 lakes of the test.

Check of these corrections, 13:08 to 13:16, by one new agent. All new numbers agreed with the tables. Nine points were corrected. The most important ones: Kendall tau of the planned group of 16 lakes (0.53, P 0.28) was not in the texts, in the shorter years 1993 to 2020 the limits between lakes include the values of the model for the permafrost lakes, but not for all natural outlets, and the P value for a decade that is not fixed grows with the longer record not only because there are more decades (about half of the change in the 14 lakes).

Last look at the sentences changed after that, 13:32 to 13:38, by one new agent. No error in the numbers. Three wordings were corrected.

Review of 25 December with another AI program. The contributor had the finished package reviewed with Codex (one main agent and three of its own). It ran the scripts 02 to 06 again from the tables of the package and got the same files byte by byte. Claude Opus 5.6 then checked each finding with own calculations. Corrected:

* Fall per month and release time were mixed up in two side results. At the same starting flow, and for the trend over the whole record, the code gives the change of the fall of ln Q per month divided by its median. The texts called this a change of the release time (+39 percent with an upper limit of +133 percent, and +11 and +13 percent per decade, also in the points above). From January to April the flow of Sekulmun and Great Bear Lake no longer falls after 2010 at the same starting flow, so they have no release time there. The table `o2_release_time.csv` now names the quantity of each row and also gives the change of the release time in the lakes where it exists (-17 to -7 percent). The main result (-10 percent) was computed correctly and did not change.
* The rise of 0.08 at a release time longer by 18 percent was given like an upper limit. It is a mean over simulated records. Single records scatter widely, and 7 to 9 percent of them reach the measured rise with this factor, against 5 to 6 percent without any change. The needed factors are now also called means.
* Title and result said that slower recovery is probably not the main cause. They now give the measured rise and the winter test and say that the cause stays open.
* The P value of 0.026 until 2024 holds for a rise over 14 years that may lie anywhere in the record. If the length is not fixed either (10, 12, 13 or 14 years), it is 0.09, and 0.21 in the 11 lakes.
* In the simulated satellite lakes (T2) the line was removed before the months, in the real lakes both in one fit. Now both use one fit. The P values changed by less than 0.004. Of those quoted in the README one changed after rounding (0.08 instead of 0.09 for windows of 15 years).
* The explained variance with ERA5 and MERRA-2 is now called a fit in hindsight. The errors that the simulated satellite lakes do not cover are named more fully.
* The commands for a rebuild from the original files were in the wrong order. The numbers of JRA-55 were from a version before a correction and are no longer in the README. Messager et al. 2016 was opened and read in part.

Second review of 25 December with Codex. The contributor gave the corrected package to Codex again (OpenAI GPT-6.3 Astra Ultra, one main agent and three supporting agents). It found no error in the main numbers. Claude Opus 5.6 then checked each finding with own calculations. Corrected:

* The comparison at the same starting flow depends on a limit that the texts did not name there. A release time is given only if ln Q falls by more than 0.005 per month in both periods. From December to April this leaves out Great Bear Lake, whose fall at the same starting flow is 0.015 per month before and 0.003 after 2010. If every fall above zero counts, the change is +6 percent (-20 to +51, 11 lakes) instead of -7 percent (10 lakes). The other choices of months and the main result (-10 percent, -26 to +18) do not depend on this limit. Both versions are in `results/o2_release_time.csv`, and the values of the single lakes in the new table `results/o2_same_starting_flow.csv`.
* The result field gave the shares of simulated records for the long records (2 to 3 percent, and about a third for some decade) right after the winter test of the 11 lakes, as if they belonged to it. They belong to the 10 lakes since 1970 and the 14 lakes since 1979. For the 11 lakes the share is 5 to 6 percent. Each value now names its lakes.
* The 7 to 9 percent with a release time longer by 18 percent hold for a change in January 2011. For an outlet that suddenly carries less at one of five dates from July 2010 to July 2012 it is 8 to 11 percent. These shares are in a new column of `results/o3_sudden_change.csv`.

Third review of 25 December with Codex, by the same agents as in the first two. It got the new table and the new shares again and found no new error in the calculations. Corrected after own checks:

* The README did not say that the intervals at the same starting flow come from drawing lakes only, while the main comparison draws lakes and winters. No number changed.
* All earlier repeated runs had taken over the nine tables of JRA-3Q. They were now computed again from the raw files and came out byte by byte the same.

Final check of 25 December, 17:12 to 17:40, by three new agents and one that examined their findings. They compared 89 numbers with the tables and found no wrong one. The points were checked again with own calculations and corrected:

* The texts said that the winter flow of Great Bear Lake hardly falls or no longer falls after 2010. That holds only for the fitted values at the same starting flow, and there it rests on the winter of 2007, in which the flow, estimated under ice on 133 of 151 days, rose from December to April. The measured fall did not become weaker (median 0.015 per month before and 0.019 after 2010). Without this winter the comparison for December to April gives -6 percent with all 11 lakes, and without the winter of 2016 at the same lake -7 percent with 10 lakes. Without any other single winter it gives +1 to +17 percent. The new table `results/o2_one_winter_left_out.csv` leaves out every single winter of every lake in turn. The points above about this lake describe the earlier reading.
* The title did not say that the rise is an average. Two of the 14 lakes fall.
* The growth of the carry-over with measured precipitation as input was only in item 4 and in the notes. It speaks for slower recovery or for an input that the data miss, and it now also stands in the answer of the README.
* The level gauges count a summer with any of the three months, the outflow only with all three. The method did not say so. With the rule of the outflow the planned group has 14 lakes and rises by 0.09 (P 0.25).
* The trends of the winter fall over the whole record (11 and 13 percent per decade) come mostly from two lakes. In the median lake they are 3 and 4 percent.
* For the windows that end in 2022 and 2023 the texts gave no P value for a length that is not fixed either (0.19 and 0.21 in the 14 lakes, 0.38 and 0.36 in the 11 lakes). They gave only the lowest one, that for 2024.
* The limit of 0.005 per month was not in plan B. Section 6 and the README now say so.
* The sentence on the weak link between winter drainage and yearly memory, which an earlier check had asked for in the result field, now stands in the notes only.
* Three papers on cycles and serial correlation in Canadian river flow were added to the comparison (abstracts only).

Check of the changed sentences on 25 December, 17:42 to 17:52, by one more new agent. It compared 28 numbers with the tables and computed the two new calculations again from the data with own code (670 versions without one winter, all the same). No number was wrong. Corrected after it:
* The texts gave a range of -7 to +17 percent for the comparison with one winter left out. The -7 comes only from the winter of 2016 at Great Bear Lake, without which this lake drops out. The other 157 versions of December to April give +1 to +17 percent.
* Without the winter of 2007 Great Bear Lake has 4 winters before 2010, one fewer than the rule asks for. The texts did not say so.
* The answer of the README spoke of measured precipitation. Five of the ten data sets are reanalyses, so it now speaks of precipitation data.
* The part of storage in the delays of Spence 2002 was given for both groups of rivers. The abstract gives it for the subarctic rivers only.

Last look on 25 December, 18:09 to 18:16, by three new agents. They searched the files for private information and found none. Two of them noticed a wrong cell in `hydat_rivers.csv`:
* The area of the lake near station 04GB004 was given as the printed areas of two lakes, because two lakes had the same row number in script 01. The nearest lake has 114.8 km2. Script 01, `hydat_rivers.csv` and `o6_single_rivers.csv` are corrected. The other 397 stations came out the same. The area is only listed and enters no calculation.

## 9. All settings

Every setting that was run in the final version is in the tables of `results/`:

| Tables | Content |
|---|---|
| `t0_reproduction.csv`, `t2_constant_persistence.csv`, `t2_published_tau_by_window.csv`, `t3_groups.csv`, `t3_scaled_by_month.csv` | windows, groups of satellite lakes, simulated lakes with constant persistence, months scaled by their spread |
| `t5_gauges.csv` | months, groups, limits of the permafrost share and windows of the level gauges |
| `o1_outflow_rise.csv`, `o1_one_year_left_out.csv` | series, months, windows, estimators, dropped stations and dropped years of the outflow |
| `o2_release_time.csv`, `o2_lakes.csv`, `o2_same_starting_flow.csv`, `o2_one_winter_left_out.csv` | comparisons of winters with three ways to treat winters without flow, single lakes, single lakes at the same starting flow, the comparison at the same starting flow with one winter of one lake left out |
| `o2_decay_of_anomalies.csv`, `o2_decay_simulated.csv` | decay of single anomalies for 8 pairs of months and 6 comparisons, and the same for simulated lakes |
| `o3_slowdown.csv`, `o3_sudden_change.csv`, `o3_growing_release_time.csv`, `o3_needed.csv`, `o3_free_input.csv` | factors, dates of a sudden change, changes over 3, 5 and 10 years, needed factors, more variable input. In `o3_slowdown.csv` the causes "outlet carries less" and "storage grows" leave the filling of the storage out |
| `o3_shorter_release_time.csv` | the same with a release time of 4.2 months in every lake |
| `o5_long_record.csv` | long records |
| `o8_to_2024.csv`, `o9_between_lakes.csv`, `o9_same_lakes.csv` | record until 2024, release time and yearly memory between lakes, lakes in both data sets |
| tables that begin with `o6` | rivers |
| `outflow_summary.json` | single values, among them the satellite lakes near the outlets, the whole year against the summer in the same lakes and all divisions of the rivers |
| tables that begin with `o7` | precipitation, also the curve since 1981, the part that precipitation leaves open, single basins and basins with and without gauges. Tables that end with `_jra` hold the results for JRA-3Q |

## 10. Commands

```
python -m pip install -r requirements.txt
python code/00_read_published_figure.py FIGURE.png data/published_fig4.json
python code/01_prepare_data.py --glws GLWS_DIR --zones PERZONES_DIR --hydat Hydat.sqlite3 --hydrolakes HydroLAKES_points_v10_shp.zip --coast COASTLINE_DIR --out data
sh code/01b_download_precipitation.sh RAW_DIR jra3q
python code/01c_basin_precipitation.py RAW_DIR data
python code/02_analysis.py
python code/03_outflow.py
python code/04_precipitation.py
python code/04_precipitation.py RAW_DIR/basin_precipitation_jra.csv.gz
python code/05_figures.py
python code/06_key_numbers.py
python code/check_main_numbers.py > check_output.txt
```

The scripts 00, 01, 01b and 01c are only needed to build the tables in `data/` again. The second call of 04 needs the data of JRA-3Q, which are not part of the package. Original files: GLWS v1.1 (natural lakes, coordinates and lake table read from GLWS v1.1.zip, checked with the CRC values of the archive), PANGAEA 888600 PERZONES archive (sha256 4761fda8f3c87d3594b7267454e018561ed15b246169267ff21383a6318df9f0), Hydat_sqlite3_20261019.zip (sha256 644d0b262963a0dd48ac25cd960d3194f02d993eed9aba8cf84f99523c602ed4), Natural Earth coastline in 1:50 million (ne_50m_coastline.zip), Fig. 4 of Brovkin et al. 2025 (https://cdn.ncbi.nlm.nih.gov/pmc/blobs/426d/12095457/9b57a2477dc3/10712_2025_9885_Fig4_HTML.jpg, 708 x 450 pixels, sha256 96a9435884ec41a700626b5b513168bdf90f462ef17a588ecbd8cac8d2c0728e). A new download of the figure can have another checksum, the script gives the same values.
HydroLAKES_points_v10_shp.zip (https://data.hydrosheds.org/file/hydrolakes/HydroLAKES_points_v10_shp.zip, 78,725,399 bytes, sha256 587df22034639230899498775d6272966c93adcfbda831fc704bb36b6cc9d681). The precipitation files, their versions and links are in `data/basin_precipitation_sources.csv`.
