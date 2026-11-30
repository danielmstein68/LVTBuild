"""Write cities/minneapolis/model.ipynb (run once; the notebook is the reproducible run)."""

import nbformat as nbf

nb = nbf.v4.new_notebook()
C = []
md = lambda s: C.append(nbf.v4.new_markdown_cell(s))
code = lambda s: C.append(nbf.v4.new_code_cell(s))

md("""# Minneapolis, MN: LVTBuild

How much housing a 4:1 land/building split-rate tax would add in Minneapolis, plus a
baseline backtest against apartments actually built 2016-2025.

**Status: UNREVIEWED.** The zoning rules table and every config value were assembled by an
agent and have not been checked by a person. See `zoning/notes.md` and `backtest_notes.md`.

Data: City of Minneapolis Assessing Department Parcel Data 2026 (values, year built, units,
lot area, exempt flag) joined to Hennepin County parcel polygons (the source LVTShift uses);
City Planning primary zoning and built form overlay layers; ACS 2024 5-year summary files.""")

md("## 1. Setup")
code("""import sys; sys.path.insert(0, '../..')
from pathlib import Path
import json
import numpy as np
import pandas as pd
import geopandas as gpd
from lvtbuild.lvtshift import use_lvtshift; use_lvtshift()
from lvtbuild.config import load_config
from lvtbuild.zoning import load_rules, join_zoning, match_report
from lvtbuild.parcels import standardize, coverage
from lvtbuild.inputs import load_base_costs
from lvtbuild.run import run_city
from lvtbuild.report import write_outputs, headline
import mpls_data, build_zoning, tax_classes
CITY = 'minneapolis'
config, rules, costs = load_config(CITY), load_rules(CITY), load_base_costs()
print(config.name, '| rules rows:', len(rules), '| millage', config.current_millage.value)
print('class millage:', config.class_millage, '| new building class:', config.new_building_class)""")

md("""## 2. Load parcels

The LVTShift notebook loads Hennepin County's parcel layer, which has year built but **no unit
count**. The City of Minneapolis assessor table (same parcels, PIN = 'p' + county PID) has
year built, total units, lot area, an exempt flag and property type, so values and
attributes come from the city table and polygons from the county layer. Minnesota assesses
at estimated market value (100%), so no ratio conversion is needed.""")
code("""ass = mpls_data.assessor()
# The assessor table has one record per BUILDING: parcel values repeat on each record while
# YEARBUILT/TOTALUNITS/BUILDINGUSE describe each building (1,629 records on 625 PINs).
# Collapse to one row per parcel: units summed, year built and building use from the
# building with the most units (ties: newest).
n0 = len(ass)
ass = ass.sort_values(['PIN', 'TOTALUNITS', 'YEARBUILT'], ascending=[True, False, False])
tot_units = ass.groupby('PIN')['TOTALUNITS'].sum()
ass = ass.drop_duplicates('PIN').set_index('PIN')
ass['TOTALUNITS'] = tot_units
ass = ass.reset_index()
print(f'assessor building records {n0:,} -> parcels {len(ass):,}')
geo = mpls_data.hennepin_geometry()
ass['PID'] = ass['PIN'].str.strip().str.lstrip('pP')
geo = geo.drop_duplicates('PID')[['PID', 'PR_TYP_NM1', 'geometry']]
raw = gpd.GeoDataFrame(ass.merge(geo, on='PID', how='left'), geometry='geometry', crs=geo.crs)
print(f'assessor records: {len(ass):,}; with county polygon: {raw.geometry.notna().sum():,}')

pt = raw['PROPERTYTYPE'].fillna('').str.upper()
raw['is_exempt'] = raw['ISEXEMPT'].eq('Y')
raw['is_condo'] = pt.str.contains('CONDO') | pt.str.contains('CO-OP')
# Minnesota tax class (county property type + homestead flag; see tax_classes.py). Parcels with
# no county record (mostly exempt public land) fall to the default 'apartment' class.
raw['tax_class'] = tax_classes.tax_class(raw['PR_TYP_NM1'], raw['HOMESTEAD'])
# Subsidized: class 4d(1) affordable rental ('LOW INCOME RENTAL'). TIF is not in the public data.
raw['is_subsidized'] = raw['PR_TYP_NM1'].fillna('').str.upper().eq('LOW INCOME RENTAL')
print(raw['tax_class'].value_counts())
# Lot area: assessor PARCELAREA (sq ft); fall back to polygon area where missing.
poly_area = raw.geometry.to_crs(26915).area * 10.763910416709722
raw['lot_sqft'] = pd.to_numeric(raw['PARCELAREA'], errors='coerce').where(lambda s: s > 0, poly_area)
raw.loc[raw.geometry.isna(), 'lot_sqft'] = pd.to_numeric(raw['PARCELAREA'], errors='coerce')
raw['year_built'] = pd.to_numeric(raw['YEARBUILT'], errors='coerce').where(lambda s: s > 1800)
# TOTALUNITS is filled (>0) mainly for apartments and mixed-use buildings; 1-3 unit homes carry 0.
# Use the property type's unit count for those, and leave units unknown (NaN) for commercial
# and other non-residential parcels so the screen falls back to improvement/land value.
tot = pd.to_numeric(raw['TOTALUNITS'], errors='coerce')
by_type = pd.Series(np.nan, index=raw.index)
by_type[pt.str.contains('RES 1 UNIT|RESIDENTIAL 1 UNIT|FRATERNITY')] = 1
by_type[pt.str.contains('2 UNITS')] = 2
by_type[pt.str.contains('3 UNITS')] = 3
by_type[pt.str.startswith('VACANT LAND')] = 0
raw['units'] = tot.where(tot > 0, by_type)
print('units known:', round(raw['units'].notna().mean(), 4))
# Parcels with no county polygon get a point from the assessor X/Y (Hennepin County
# coordinate system, US feet: ESRI:103734? -> checked below against matched parcels).
print(raw['PROPERTYTYPE'].value_counts().head(12))""")

code("""# 2,409 assessor records (95% exempt public land: parks, city, MnDOT) have no county polygon.
# Place them with the assessor X/Y (Hennepin County coordinates, US feet) through an affine fit
# to matched parcels' interior points in UTM 15N (median error ~4 m); they get no lot polygon.
m = raw[raw.geometry.notna()].to_crs(26915)
c = m.geometry.representative_point()
ok = m['X'].between(4e5, 7e5) & m['Y'].between(5e4, 3e5)
A = np.c_[m.loc[ok, 'X'], m.loc[ok, 'Y'], np.ones(ok.sum())]
cx = np.linalg.lstsq(A, c.x[ok], rcond=None)[0]; cy = np.linalg.lstsq(A, c.y[ok], rcond=None)[0]
err = np.hypot(A @ cx - c.x[ok], A @ cy - c.y[ok])
print('affine fit error (m) p50/p90:', np.percentile(err, [50, 90]).round(1))
miss = raw.geometry.isna() & raw['X'].between(4e5, 7e5)
B = np.c_[raw.loc[miss, 'X'], raw.loc[miss, 'Y'], np.ones(miss.sum())]
pts = gpd.GeoSeries(gpd.points_from_xy(B @ cx, B @ cy), crs=26915, index=raw.index[miss]).to_crs(raw.crs)
raw.loc[miss, 'geometry'] = pts
print('points used for', int(miss.sum()), 'parcels without a polygon')""")

md("## 3. Standardize")
code("""FIELDS = {
    'parcel_id': 'PIN', 'land_value': 'LANDVALUE', 'improvement_value': 'BUILDINGVALUE',
    'lot_area_sqft': 'lot_sqft', 'land_use': 'PROPERTYTYPE', 'property_category': 'BUILDINGUSE',
    'year_built': 'year_built', 'existing_units': 'units', 'is_exempt': 'is_exempt',
    'is_condo': 'is_condo', 'zone_code': None, 'block_group': None,
    'tax_class': 'tax_class', 'is_subsidized': 'is_subsidized', 'project_id': None,
}
parcels = standardize(raw, FIELDS)
print(f'{len(parcels):,} parcels'); print(json.dumps(coverage(parcels), indent=1))""")

md("""### 3b. Project ids for multi-parcel apartment projects

A large building often sits on several tax parcels, and the assessor repeats the **building's
total** unit count on each one (e.g. The Archive, 198 units, on 4 PINs; Williams Expo, 372 units,
on 4). Recent 5+ unit parcels (built 2016-2025) with the same owner, year built and unit count
whose parcels lie within 300 m of each other get one `project_id` (the first PIN). The shared
backtest (`lvtbuild.backtest.merge_projects`) then merges them: lot, land and building values
summed, units taken once. Other parcels keep no project id.""")
code("""yb = parcels['year_built']; un = parcels['existing_units']
rec = parcels[(yb >= config.year - 10) & (yb < config.year) & (un >= 5)].copy()
rec['owner'] = raw.loc[rec.index, 'OWNERNAME'].fillna('').str.upper().str.strip()
parcels['project_id'] = pd.Series(pd.NA, index=parcels.index, dtype='string')
n_groups = n_rows = 0
for _, g in rec.groupby(['owner', 'year_built', 'existing_units']):
    if len(g) < 2:
        continue
    b = g.to_crs(26915).total_bounds
    if np.hypot(b[2] - b[0], b[3] - b[1]) > 300:   # scattered sites (e.g. MPHA 6-plexes) stay separate
        continue
    parcels.loc[g.index, 'project_id'] = g['parcel_id'].iloc[0]
    n_groups += 1; n_rows += len(g)
print(f'{n_groups} multi-parcel projects over {n_rows} parcel rows')
print('recent 5+ unit rows:', len(rec), '| subsidized (4d):', int(rec['is_subsidized'].fillna(False).sum()))""")

md("""## 4. Zoning

Minneapolis puts two districts on every lot: a **primary zoning district** (use: UN1-3, RM1-3,
CM1-4, DT1-2, PR1-2, TR1) and a **built form overlay district** (envelope: Interior 1-3,
Corridor 3/4/6, Transit 10-30, Core 50, Production, Parks). The zone code used here is the
pair, e.g. `UN3_BFC6`, from the union of the two city layers. The assessor's `ZONING` field
holds only the primary district name (and ~1,100 stale pre-2023 names), so it is not used.""")
code("""zlayer = build_zoning.combined_layer()
parcels = join_zoning(parcels, zlayer, zone_field='zone_code')
build_zoning.write_zone_codes(parcels['zone_code'], rules)
print(parcels['zone_source'].value_counts())
mr = match_report(parcels['zone_code'], rules)
mr['top_unmatched'] = {str(k): v for k, v in mr['top_unmatched'].items()}
print(json.dumps(mr, indent=1))
hz = ~parcels['land_use'].fillna('').str.upper().str.contains('CONDO|GARAGE|RAILROAD|UTILITY|COMMON AREA')
print('match rate excl. condo units/garages/rail/utility:',
      round(match_report(parcels.loc[hz, 'zone_code'], rules)['matched_share'], 4))""")

md("""## 5. Block groups and rents

Block groups: TIGER 2024 (LVTShift `get_census_blockgroups_from_ftp`, cached) and
`match_to_census_blockgroups`. Rents: ACS 2024 5-year B25064 median gross rent by block
group from the shared `lvtbuild.rents.fetch_block_group_rents`, with this city's `data/acs/`
folder as the summary-file cache.""")
code("""from lvt.census_utils import get_census_blockgroups_from_ftp, match_to_census_blockgroups
BG_PATH = Path('data/acs/bg_2024_27053.gpq')
if BG_PATH.exists():
    bgs = gpd.read_parquet(BG_PATH)
else:
    bgs = get_census_blockgroups_from_ftp('27053', year=2024)[['std_geoid', 'geometry']]
    bgs.to_parquet(BG_PATH)
has_geom = parcels.geometry.notna()
j = match_to_census_blockgroups(parcels.loc[has_geom, ['geometry']].to_crs(4326), bgs, join_type='left')
j = j[~j.index.duplicated()]
parcels['block_group'] = j['std_geoid'].reindex(parcels.index).astype('string')

from lvtbuild.rents import fetch_block_group_rents
bg_rents = fetch_block_group_rents('27053', 2024, cache_dir='data/acs')
city_bgs = parcels['block_group'].dropna().unique()
print('parcels with block group:', round(parcels['block_group'].notna().mean(), 4))
print('city block groups:', len(city_bgs), '| with a rent estimate:', int(bg_rents.reindex(city_bgs).notna().sum()))""")

md("## 6. Run")
code("""result = run_city(parcels, rules, config, costs, bg_rents=bg_rents)
print('calibration (measured by shared code):', result.calibration)
print(json.dumps(result.screen_counts, indent=1))
print('newly feasible stock (units):', result.stock)
for k, v in result.units_per_year.items():
    print(k, v)
print('threshold', result.assumptions.roc_threshold, '| assessed_to_cost used', round(result.assessed_to_cost, 3))
print('land millage', round(result.taxes.land_millage, 3), '| improvement millage', round(result.taxes.improvement_millage, 3))""")

md("## 7. Outputs")
code("""out = write_outputs(result, config, Path('outputs'))
print(headline(result))
print(Path('outputs/summary.md').read_text(encoding='utf-8'))""")

md("""## 8. Backtest (baseline, current taxes)

Recent projects: parcels with 5+ units built 2016-2025 (`year_built` in [2016, 2026)), merged by
`project_id`; exempt (public housing) and 4d affordable (`is_subsidized`) projects and hotels /
care facilities (`property_category`) are left out by the shared backtest. Each is put back to a vacant lot at today's assessed land value and run through the model.
Condominium buildings are recorded unit by unit, so they never reach 5 units on one parcel and
are not in the recent-project set.""")
code("""from lvtbuild.backtest import backtest
bt = backtest(parcels, rules, config, costs, bg_rents=bg_rents, window_years=10, min_units=5)
Path('outputs').mkdir(exist_ok=True)
json.dump({'recall': bt.recall, 'calibration': bt.calibration}, open('outputs/backtest.json', 'w'), indent=2, default=str)
bt.projects.to_csv('outputs/backtest_projects.csv', index=False)
print(json.dumps({'recall': bt.recall, 'calibration': bt.calibration}, indent=1, default=str))""")

code("""# Return on cost on the recent sites (as vacant) and on today's candidates.
print(bt.projects['roc_baseline'].describe(percentiles=[.1, .5, .9]).round(4))
roc_today = result.parcels.loc[result.parcels['candidate'], 'roc_baseline']
print('today candidates ROC:', roc_today.describe(percentiles=[.5, .9, .99]).round(4).to_dict())
print('candidates >= threshold / 5% / 4%:', int((roc_today >= result.assumptions.roc_threshold).sum()), int((roc_today >= .05).sum()), int((roc_today >= .04).sum()))""")

code("""# Context for the sanity checks: projects joined back to parcel attributes.
p = bt.projects.merge(parcels[['parcel_id', 'lot_area_sqft', 'land_value', 'land_use', 'block_group']],
                      on='parcel_id', how='left')
p.to_csv('outputs/backtest_projects_detail.csv', index=False)
print(p.groupby(p['zone_code'].str.split('_').str[1])['actual_units'].agg(['count', 'sum']).sort_values('sum', ascending=False))""")

nb["cells"] = C
nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, "model.ipynb")
print("wrote model.ipynb")
