"""Writes model.ipynb for Spokane. Run: python make_notebook.py"""
import nbformat as nbf

nb = nbf.v4.new_notebook()
C = []
md = lambda s: C.append(nbf.v4.new_markdown_cell(s))
code = lambda s: C.append(nbf.v4.new_code_cell(s))

md("""# LVTBuild: Spokane, WA

Estimates extra housing construction under a land value tax shift in Spokane, and backtests the baseline
(current taxes) against apartments actually built in the last 10 years. Post-freeze re-run (shared code after b28b418: proportional headline, net units, project size cap).

All config values and the zoning rules table are **UNREVIEWED** (see `config.yaml`, `zoning/notes.md`, `backtest_notes.md`).

## 1. Setup""")
code("""import sys; sys.path.insert(0, '../..'); sys.path.insert(0, '.')
from pathlib import Path
import json
import pandas as pd
import geopandas as gpd
from lvtbuild.lvtshift import use_lvtshift; use_lvtshift()
from lvtbuild.config import load_config
from lvtbuild.zoning import load_rules, join_zoning, match_report
from lvtbuild.parcels import standardize, coverage
from lvtbuild.inputs import load_base_costs
from lvtbuild.rents import fetch_block_group_rents
from lvtbuild.run import run_city, assumptions_for, calibrate
from lvtbuild.report import write_outputs, headline
from lvtbuild.backtest import backtest
import spokane_data as sd
CITY = 'spokane'
config, rules, costs = load_config(CITY), load_rules(CITY), load_base_costs()
config.current_millage.value, config.cap_rate.value, config.rent_per_unit_month.value, config.abatement_share.value""")

md("""## 2. Load parcels

The LVTShift Spokane model reads the Spokane County Assessor `Parcels` layer (services1.arcgis.com/ozNll27nt9ZtPWOn).
That layer has land value, total assessed value, taxable value and exemption codes, but no year built or unit count.
Those come from the Assessor's parcel data file downloads (`comm_impr_info` for apartment buildings, `res_impr_info`
for dwellings). Washington assesses at 100% of true and fair value (RCW 84.40.030), so no conversion is needed.

Parcels are kept if a point inside the parcel falls inside the City of Spokane limits (county `City_Boundaries` layer).
Spokane has no master or condo-declaration parcels that aggregate others (no duplicate parcel ids; condo units are
their own small polygons), so nothing is dropped for that.

`sd.prepare_parcels` (in `spokane_data.py`) adds the LVTBuild columns. Its rules, in short:
- only finished buildings (`pct_complete` = 100) count toward units and year built;
- apartment records with no unit count get building sq ft / the median sq ft per unit of records with a count in
  the same vintage band (flag `units_estimated`);
- `project_id` = street address without unit number; `is_subsidized` = DOR (nonprofit / low-income, RCW 84.36) or
  GOVT exemption; `property_category` marks institutional lodging and senior-care buildings as care;
- `mfte_share` = MFTE (code MFUH) exempt amount / building value, used to check `abatement_share`.""")
code("""raw = sd.county_parcels_in_city_bbox()
city = sd.city_boundary().to_crs(raw.crs)
inside = raw.geometry.representative_point().within(city.geometry.union_all())
raw = raw[inside].copy()
print('parcels in bbox -> in city:', int(inside.size), '->', len(raw))
raw = raw.sort_values('OBJECTID').drop_duplicates('PID_NUM')
print('unique PID_NUM:', len(raw), '| building-only parcels:', int((raw['bldg_only_flag'] == 'Y').sum()))
raw, prep_notes = sd.prepare_parcels(raw)
print(json.dumps(prep_notes, indent=1))
raw['prop_use_desc'].value_counts().head(12)""")

md("## 3. Standardize")
code("""FIELDS = dict(parcel_id='PID_NUM', land_value='land_value', improvement_value='improvement_value',
              land_use='prop_use_desc', property_category='property_category', year_built='year_built',
              existing_units='existing_units', is_exempt='is_exempt', is_condo='is_condo',
              project_id='project_id', is_subsidized='is_subsidized')
parcels = standardize(raw, FIELDS)
parcels['tax_code_area'] = raw['tax_code_area'].values
parcels['units_estimated'] = raw['units_estimated'].values
parcels['mfte_share'] = raw['mfte_share'].values
parcels['exmp_code'] = raw['exmp_code'].values
coverage(parcels)""")

md("""## 4. Zoning

City of Spokane zoning layer (FeatureServer/5, edited 2026-11-10). The zone code used is `ZoneLabel`, which carries the
map height suffix (e.g. `GC-70`, `RHD-55`) or the center type for Center & Corridor zones (e.g. `CC1-DC`).""")
code("""zl = sd.zoning_layer()
zl['zone_code'] = zl['ZoneLabel'].str.strip()
parcels['zone_code'] = pd.NA
parcels = join_zoning(parcels, zl, 'zone_code')
rep = match_report(parcels['zone_code'], rules)
rep['top_unmatched'] = {str(k): v for k, v in rep['top_unmatched'].items()}
print(json.dumps(rep, indent=1, default=str))""")

md("""## 5. Block groups and rents

Block groups by spatial join to TIGER block groups with LVTShift's `match_to_census_blockgroups`. Rents are ACS
2020-2024 5-year median gross rent (B25064) by block group from `fetch_block_group_rents` (Census API, or the
table-based summary file cached in `data/acs/` when the API key is rejected).""")
code("""from lvt.census_utils import get_census_blockgroups_shapefile, match_to_census_blockgroups
bg_cache = sd.DATA / 'blockgroups_53063.parquet'
if bg_cache.exists():
    bgs = gpd.read_parquet(bg_cache)
else:
    bgs = get_census_blockgroups_shapefile('53063'); bgs.to_parquet(bg_cache)
pts = gpd.GeoDataFrame({'i': parcels.index}, index=parcels.index, geometry=parcels.geometry.representative_point(), crs=parcels.crs)
m = match_to_census_blockgroups(pts, bgs)
geo_col = 'std_geoid' if 'std_geoid' in m.columns else 'GEOID'
m = m.drop_duplicates('i').set_index('i')
parcels['block_group'] = m[geo_col].reindex(parcels.index).astype('string')
bg_rents = fetch_block_group_rents('53063', 2024, cache_dir=sd.DATA / 'acs')
print('parcels with block group:', parcels['block_group'].notna().mean().round(4),
      '| with a rent estimate:', parcels['block_group'].isin(bg_rents.dropna().index).mean().round(4))""")

md("""## 6. Input checks

`assessed_to_cost` is not in the config: `calibrate` measures it from recent market-rate projects (merged by
`project_id`, skipping buildings finished in the last year), along with the largest recent project (the model's
project size cap) and market-rate units built per year (the headline's pace).
`abatement_share` (MFTE) is checked against the same kind of buildings.""")
code("""a = assumptions_for(config)
cal = calibrate(parcels, config, costs, a)
print(json.dumps(vars(cal), indent=1, default=str))
yb, units = parcels['year_built'], parcels['existing_units']
mk = (yb.between(config.year - 10, config.year - 1) & (units >= 5) & (parcels['improvement_value'] > 0)
      & ~parcels['is_exempt'].fillna(False).astype(bool) & ~parcels['is_subsidized'].fillna(False).astype(bool)
      & ~parcels['property_category'].str.contains('care', na=False))
s = parcels.loc[mk, 'mfte_share']
print('MFTE check:', int(mk.sum()), 'buildings;', int((parcels.loc[mk, 'exmp_code'] == 'MFUH').sum()), 'with MFUH;',
      'mean exempt share', round(s.mean(), 3), '| median', round(s.median(), 3),
      '| value-weighted', round((s * parcels.loc[mk, 'improvement_value']).sum() / parcels.loc[mk, 'improvement_value'].sum(), 3))""")

md("## 7. Run (reform)")
code("""result = run_city(parcels, rules, config, costs, bg_rents=bg_rents, calibration=cal)
print('assessed_to_cost used:', round(result.assessed_to_cost, 3))
print(result.screen_counts)
print('newly feasible (net):', result.stock)
print('feasible today (net):', result.baseline_stock)
{k: {**vars(v), 'cap_binds': v.cap_binds} for k, v in result.units_per_year.items()}""")

md("## 8. Outputs")
code("""out_dir = Path('outputs')
write_outputs(result, config, out_dir)
print(headline(result))
print((out_dir / 'summary.md').read_text(encoding='utf-8'))""")

md("""## 9. Backtest

Baseline only (current taxes). Recall: do recent 5+ unit projects (built 2016-2025) sit on sites the model would
find feasible as vacant lots? Calibration: today's baseline feasible stock vs actual units built per year.""")
code("""bt = backtest(parcels, rules, config, costs, bg_rents=bg_rents, window_years=10, min_units=5)
json.dump({'recall': bt.recall, 'calibration': bt.calibration}, open(out_dir / 'backtest.json', 'w'), indent=2, default=str)
proj = bt.projects.copy()
info = parcels[['parcel_id', 'project_id', 'lot_area_sqft', 'land_value', 'land_use', 'units_estimated']].drop_duplicates('parcel_id')
proj = proj.merge(info, on='parcel_id', how='left')
proj.to_csv(out_dir / 'backtest_projects.csv', index=False)
print(json.dumps(bt.recall, indent=1, default=str)); print(json.dumps(bt.calibration, indent=1, default=str))""")
code("""diag = {
    'parcels': len(parcels),
    'coverage': coverage(parcels),
    'prep': prep_notes,
    'calibration': vars(cal),
    'projects_units_estimated': int(proj['units_estimated'].fillna(False).astype(bool).sum()),
    'recent_by_year': proj.assign(year_built=proj['year_built'].astype(str)).groupby('year_built')['actual_units'].agg(['count', 'sum']).to_dict(),
    'recent_by_zone': proj.assign(zone_code=proj['zone_code'].astype(str)).groupby('zone_code')['actual_units'].agg(['count', 'sum']).sort_values('sum', ascending=False).head(15).to_dict(),
}
json.dump(diag, open(out_dir / 'backtest_diagnostics.json', 'w'), indent=1, default=str)
proj.sort_values('actual_units', ascending=False).head(25)""")

nb["cells"] = C
nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, "model.ipynb")
print("wrote model.ipynb")
