#!/bin/sh
# PC-10547. Downloads the original files of test O7 (precipitation over the basins of the lakes), about 1.8 GB, no account needed.
#
# Run: sh 01b_download_precipitation.sh RAW_DIR [jra3q]        then: python 01c_basin_precipitation.py RAW_DIR ../data
#
# This script is only needed to rebuild the precipitation tables in ../data. The word jra3q also fetches JRA-3Q (CC BY-NC-SA 4.0). We do not
# pass on its data. Read the terms first: https://gdex.ucar.edu/datasets/d640002/
# Files that exist are not fetched again. The regional parts reach from 55.5 to 70.5 N and from 141 to 94 W.
set -u
RAW=$1
MORE=${2:-no}
mkdir -p "$RAW" && cd "$RAW" || exit 1
get() { # folder, file name, address
  mkdir -p "$1"
  [ -s "$1/$2" ] || { curl -q -f -sS -g -L -m 1800 --retry 3 -o "$1/$2.part" -w "$1/$2 %{http_code} %{size_download}\n" "$3" && mv "$1/$2.part" "$1/$2"; }
}

# basin polygons of the Water Survey of Canada
for k in 06 07 08 10; do
  get wsc "MDA_ADP_$k.zip" "https://collaboration.cmc.ec.gc.ca/cmc/hydrometrics/www/HydrometricNetworkBasinPolygons/shp/MDA_ADP_$k.zip"
  mkdir -p wsc/shp && unzip -q -o -j "wsc/MDA_ADP_$k.zip" -d wsc/shp
done

# gauge based: GPCC V2022, GPCC V2025, CRU TS 4.10
for y in 1971_1980 1981_1990 1991_2000 2001_2010 2011_2020; do
  get gpcc10 "full_data_monthly_v2022_${y}_10.nc.gz" "https://opendata.dwd.de/climate_environment/GPCC/full_data_monthly_v2022/10/full_data_monthly_v2022_${y}_10.nc.gz"
done
for y in 1976_1980 1981_1985 1986_1990 1991_1995 1996_2000 2001_2005 2006_2010 2011_2015 2016_2020; do
  f="gpcc_precipitation_analysis_monthly_${y}_v2025_100.nc.gz"
  get gpcc2025 "$f" "https://opendata.dwd.de/climate_environment/GPCC/GPCC_Precipitation_Analysis_Monthly/Version_2025/100_degree/$f"
done
for y in 1971.1980 1981.1990 1991.2000 2001.2010 2011.2020; do
  for k in dat stn; do
    get cru "cru_ts4.10.$y.pre.$k.gz" "https://crudata.uea.ac.uk/cru/data/hrg/cru_ts_4.10/cruts.2604091129.v4.10/pre/cru_ts4.10.$y.pre.$k.gz"
  done
done

# NOAA PSL: PREC/L with its number of gauges, GPCP v2.3, NCEP/DOE reanalysis 2
B=https://downloads.psl.noaa.gov/Datasets
get psl precl.precip.mon.mean.0.5x0.5.nc "$B/precl/0.5deg/precip.mon.mean.0.5x0.5.nc"
get psl precl.number_gauges.0.5x0.5.nc "$B/precl/0.5deg/precip.mon.number_gauges.0.5x0.5.nc"
get psl gpcp.precip.mon.mean.nc "$B/gpcp/precip.mon.mean.nc"
get psl ncep2.prate.sfc.mon.mean.nc "$B/ncep.reanalysis2.derived/gaussian_grid/prate.sfc.mon.mean.nc"

# ERA5 monthly means (NCAR data set d633001)
D=https://tds.gdex.ucar.edu/thredds/dodsC/files
for y in $(seq 1979 2020); do
  get era5 "era5_tp_$y.dods" "$D/d633001/e5.moda.fc.sfc.accumu/$y/e5.moda.fc.sfc.accumu.128_228_tp.ll025sc.${y}010100_${y}120100.nc.dods?TP[0:1:11][78:1:138][876:1:1064],utc_date[0:1:11]"
done

# MERRA-2, precipitation of the model (not corrected), 1980 to 2020, blocks of 60 months
a=480
while [ $a -le 971 ]; do
  b=$((a + 59)); [ $b -gt 971 ] && b=971
  get merra2_region "merra2_pr_${a}_$b.dods" "https://ds.nccs.nasa.gov/thredds/dodsC/bypass/CREATE-IP/reanalysis/MERRA2/mon/atmos/pr.ncml.dods?pr%5B$a:1:$b%5D%5B291:1:321%5D%5B350:1:426%5D"
  a=$((b + 1))
done

# MERRA-2, precipitation corrected with observations, from NASA POWER, tiles of at most 10 by 10 degrees
for x in "-141 -131" "-131 -121" "-121 -111" "-111 -101" "-101 -94"; do
  for y in "56 66" "66 70"; do
    set -- $x $y
    get power "power_PRECTOTCORR_${1}_${2}_${3}_${4}.json" "https://power.larc.nasa.gov/api/temporal/monthly/regional?parameters=PRECTOTCORR&community=AG&longitude-min=$1&longitude-max=$2&latitude-min=$3&latitude-max=$4&start=1981&end=2020&format=JSON"
  done
done

[ "$MORE" = jra3q ] || exit 0
for y in $(seq 1979 2020); do
  for m in 01 02 03 04 05 06 07 08 09 10 11 12; do
    case $m in 04|06|09|11) d=30 ;; 02) d=28; [ $((y % 4)) -eq 0 ] && d=29 ;; *) d=31 ;; esac
    get jra3q "jra3q_tprate_$y$m.dods" "$D/d640002/fcst_phy2m/$y$m/jra3q-ms-mn.fcst_phy2m.0_1_52.tprate1have-sfc-fc-gauss-mn.${y}${m}0100_${y}${m}${d}23.nc.dods?tprate1have-sfc-fc-gauss-mn[0:1:0][48:1:95][584:1:712],utc_date_int[0:1:0]"
  done
done
