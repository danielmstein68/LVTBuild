"""Builds cities/college_station/model.ipynb. Run from cities/college_station: python make_notebook.py"""
from pathlib import Path

import nbformat as nbf

cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip()))  # noqa: E731
code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip()))  # noqa: E731

md("""
# LVTBuild: College Station, TX

Extra housing construction under a revenue-neutral 2:1 split-rate land value tax (LVTShift's
College Station reform), plus a baseline backtest. All config values and the zoning rules table are
**UNREVIEWED** (see `config.yaml`, `zoning/notes.md` and `backtest_notes.md`).
""")

md("## 1. Setup")
code("""
import sys; sys.path.insert(0, '../..')
from pathlib import Path
import json
import pandas as pd
import geopandas as gpd
from lvtbuild.lvtshift import use_lvtshift; use_lvtshift()
from lvtbuild.config import load_config
from lvtbuild.zoning import load_rules, join_zoning, match_report
from lvtbuild.parcels import standardize, coverage
from lvtbuild.inputs import load_base_costs
from lvtbuild.rents import fetch_zip_rents
from lvtbuild.history import city_history
from lvtbuild.run import run_city
from lvtbuild.report import write_outputs, headline
import prep_data as cs
CITY = 'college_station'
DATA = Path('data')
config, rules, costs = load_config(CITY), load_rules(CITY), load_base_costs()
print(config.name, config.year, len(rules), 'zones with rules')
""")

md("""
## 2. Load parcels

Same source as LVTShift's College Station notebook: the Brazos CAD **2025 certified parcel
shapefile** (`Public_Parcel_Boundary_certified.zip`), kept when a point inside the parcel falls in the
City of College Station limits (city GIS, OpenData_PDS layer 3). `Land_Val` / `Imprv_Val` are BCAD
market values; Texas taxes market value, so no conversion. See `prep_data.py`.

Added for LVTBuild (LVTShift's exemption logic is reused for full exemptions, `EX-X*`):
- **year_built**: BCAD's `yr_blt`. For big new buildings it runs 1-2 years ahead of the certificate of
  occupancy (BCAD values partly built work).
- **existing_units**: by BCAD state code (A* = 1, duplex/triplex/fourplex = 2-4). BCAD publishes **no
  unit counts** for apartments (state code B1), in the shapefile or the appraisal export, so they are
  estimated as gross living area / 975.6 sq ft, the model's own gross area per unit (800 / 0.82):
  *model-equivalent units*. Fraternity and sorority houses (B10) get no unit count.
- **is_subsidized**: BCAD's LIHTC appraisal neighborhood (`APT-LIHTC`) or a CHODO exemption.
- **project_id**: apartment accounts with one owner and year built are one project.
""")
code("""
raw = cs.build()
print(f'Parcels in city limits: {len(raw):,}')
print(raw['property_category'].value_counts().to_dict())
print('apartment accounts with estimated units:', int(raw['units_estimated'].sum()),
      '| subsidized:', int(raw['is_subsidized'].sum()), '| exempt:', int(raw['is_exempt'].sum()))
""")

md("## 3. Standardize")
code("""
FIELDS = {
    'parcel_id': 'parcel_id', 'land_value': 'Land_Val', 'improvement_value': 'Imprv_Val',
    'land_use': 'state_code', 'property_category': 'property_category', 'year_built': 'year_built',
    'existing_units': 'existing_units', 'is_exempt': 'is_exempt', 'is_condo': 'is_condo',
    'project_id': 'project_id', 'is_subsidized': 'is_subsidized', 'units_estimated': 'units_estimated',
}
parcels = standardize(raw, FIELDS)
pd.Series(coverage(parcels)).round(3)
""")

md("""
## 4. Zoning

City of College Station zoning layer (OpenData_PDS layer 17, base districts; overlays left out), joined
by a point inside each parcel. Rules: `zoning/rules.csv` (UDO, see `zoning/notes.md`).
""")
code("""
zoning = cs.zoning_layer()
parcels = join_zoning(parcels, zoning, zone_field='zone_code')
mr = match_report(parcels['zone_code'], rules)
print({k: v for k, v in mr.items() if k != 'top_unmatched'}); print(mr['top_unmatched'])
res_comm = parcels['property_category'].isin([
    'Single Family Residential', 'Townhome / Rowhouse', 'Condominium', 'Small Multi-Family (2-4 units)',
    'Large Multi-Family (5+ units)', 'Commercial', 'Vacant Land'])
print('residential+commercial matched share:',
      round(parcels.loc[res_comm, 'zone_code'].isin(set(rules.zone_code)).mean(), 4))
""")
code("""
# Where recent market-rate building happened (setup-zoning step 3), and zone_codes.csv.
hist = city_history(parcels, config.year)
by_zone = hist.projects.groupby('zone_code')['existing_units'].sum().sort_values(ascending=False)
mf = rules.set_index('zone_code')['multifamily_allowed']
print(pd.DataFrame({'units': by_zone, 'share': (by_zone / by_zone.sum()).round(3),
                    'cum': (by_zone / by_zone.sum()).cumsum().round(3), 'rules': by_zone.index.map(mf)}))
counts = parcels['zone_code'].value_counts()
names = zoning.drop_duplicates('zone_code').set_index('zone_code')['Description']
zc = pd.DataFrame({'zone_code': sorted(set(zoning['zone_code'].dropna()))})
zc['zone_name'] = zc['zone_code'].map(names)
zc['parcel_count'] = zc['zone_code'].map(counts).fillna(0).astype(int)
zc['in_rules_table'] = zc['zone_code'].isin(set(rules.zone_code))
zc['status_note'] = zc['zone_code'].map(mf).map(lambda v: f'multifamily {v}' if isinstance(v, str) else '')
zc['recent_units'] = zc['zone_code'].map(by_zone).fillna(0).astype(int)
zc.sort_values('parcel_count', ascending=False).to_csv('zoning/zone_codes.csv', index=False)
zc.sort_values('parcel_count', ascending=False)
""")

md("""
## 5. Block groups and rents

TIGER 2024 block groups joined with LVTShift's `match_to_census_blockgroups`. Rents: Zillow ZORI by
ZIP (`fetch_zip_rents`); BCAD's shapefile has no situs ZIP (only the owner's mailing ZIP), so each
parcel gets the ZIP covering most of its tract.
""")
code("""
from lvt.census_utils import match_to_census_blockgroups
bg = gpd.read_file('zip://' + str((DATA / 'acs' / 'tl_2024_48_bg.zip').resolve()))
bg = bg[bg['COUNTYFP'] == '041'][['GEOID', 'geometry']].rename(columns={'GEOID': 'std_geoid'})
pts = parcels[['geometry']].copy()
pts['geometry'] = parcels.geometry.representative_point()
joined = match_to_census_blockgroups(gpd.GeoDataFrame(pts, crs=parcels.crs), bg.to_crs(parcels.crs))
joined = joined[~joined.index.duplicated(keep='first')]
parcels['block_group'] = joined['std_geoid'].reindex(parcels.index).astype('string')
print('block group share', round(parcels['block_group'].notna().mean(), 4))
zip_rents = fetch_zip_rents()
zips = zip_rents.parcel_zips(parcels)
print('ZORI month', zip_rents.month, '| parcels by ZIP:', zips.value_counts().to_dict())
print('ZIP ZORI:', zip_rents.rents.reindex(sorted(zips.dropna().unique())).round(0).to_dict())
""")

md("## 6. Run (reform: 2:1 split rate)")
code("""
result = run_city(parcels, rules, config, costs, zip_rents=zip_rents)
print(result.taxes)
cal = result.calibration
print('assessed_to_cost:', round(cal.assessed_to_cost, 3), f'({cal.assessed_source}, {cal.assessed_projects} projects)')
print('largest recent project (size cap):', cal.max_project_units, f'({cal.max_project_source})')
print('market-rate units built per year:', cal.built_per_year, '| left out:', cal.left_out)
print('rent factor:', cal.rent_factor, cal.rent_source, cal.rent_projects, 'at bound:', cal.rent_at_bound)
print(result.screen_counts)
print('newly feasible (net):', result.stock)
print('feasible today (net):', result.baseline_stock)
print(result.units_per_year)
""")

md("## 7. Outputs")
code("""
out = write_outputs(result, config, Path('outputs'))
print(Path('outputs/summary.md').read_text(encoding='utf-8'))
""")
code("headline(result)")

md("""
## 8. Checks: recent projects and spot checks

Recent market-rate projects as the calibration sees them (model-equivalent units), and three newly
feasible parcels.
""")
code("""
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 40)
proj = hist.projects.copy()
info = raw.set_index('parcel_id')[['situs', 'file_as_na', 'living_are', 'hood_cd']]
proj = proj.join(info, on='parcel_id')
proj[['parcel_id', 'project_id', 'zone_code', 'year_built', 'existing_units', 'living_are',
      'improvement_value', 'land_value', 'lot_area_sqft', 'situs']].sort_values('existing_units', ascending=False)
""")
code("""
p = result.parcels
cols = ['parcel_id', 'zone_code', 'lot_area_sqft', 'land_value', 'improvement_value', 'existing_units',
        'property_category', 'zip_code', 'rent_per_unit_month', 'prototype', 'parking_type', 'units',
        'units_net', 'roc_baseline', 'roc_policy']
newly = p[p['newly_feasible'].astype(bool)]
print(len(newly), 'newly feasible parcels; threshold', round(result.assumptions.roc_threshold, 4))
print(newly.groupby('zone_code')['units_net'].agg(['count', 'sum']))
newly[cols].sample(min(3, len(newly)), random_state=0) if len(newly) else newly[cols]
""")

md("""
## 9. Backtest (baseline, current taxes)

Every 5+ unit project built 2016-2025, put back to a vacant lot: would the model find a project that
pencils today? And today's baseline feasible stock vs units actually built per year.
""")
code("""
from lvtbuild.backtest import backtest
bt = backtest(parcels, rules, config, costs, zip_rents=zip_rents, window_years=10, min_units=5)
json.dump({'recall': bt.recall, 'calibration': bt.calibration}, open('outputs/backtest.json', 'w'), indent=2, default=str)
bt.projects.to_csv('outputs/backtest_projects.csv', index=False)
print(json.dumps({'recall': bt.recall, 'calibration': bt.calibration}, indent=2, default=str))
""")

nb = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}})
out = Path(__file__).resolve().parent / "model.ipynb"
nbf.write(nb, out)
print("wrote", out)
