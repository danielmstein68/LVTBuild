"""Writes cities/phoenix/model.ipynb. Run from cities/phoenix: python make_notebook.py"""
import nbformat as nbf

nb = nbf.v4.new_notebook()
cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s))
code = lambda s: cells.append(nbf.v4.new_code_cell(s))

md("""# Phoenix, AZ: LVTBuild model and baseline backtest

**UNREVIEWED.** Every config value and the zoning rules table were assembled by an agent and have not been
checked by a person. See `config.yaml`, `zoning/notes.md` and `backtest_notes.md`.

Reform: 4:1 split rate (LVTShift `phoenix`), applied here to the full property tax rate on a new apartment
building, not just the city primary levy LVTShift models.

Round 2 (Nov 23 2026): re-run on the revised shared code (surface parking, low-rise prototype, density caps
shrink the building, HUD cost index, ZORI rent, measured assessed-to-cost ratio, Arizona class rates).

Round 3 (Nov 23 2026): Class A cap rate (5.0%), walk-up base cost and HUD walk-up/elevator indexes in the
shared code, rent floor 0.9x, shared `merge_projects` unit rule and `fetch_block_group_rents(cache_dir=...)`.

Final run (frozen model, commit b28b418): cap rate by the SKILL.md rule from the latest Northmarq report
(Q3 2026, ~6%); `assessed_to_cost` removed from the config, so `run_city` measures it from recent buildings.""")

md("## 1. Setup")
code("""import sys; sys.path.insert(0, '../..')
import json
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
from lvtbuild.lvtshift import use_lvtshift; use_lvtshift()
from lvtbuild.config import load_config
from lvtbuild.zoning import load_rules, join_zoning, match_report
from lvtbuild.parcels import standardize, coverage
from lvtbuild.inputs import load_base_costs
from lvtbuild.rents import fetch_block_group_rents
from lvtbuild.run import run_city
from lvtbuild.report import write_outputs, headline
CITY = 'phoenix'
config, rules, costs = load_config(CITY), load_rules(CITY), load_base_costs()
Path('outputs').mkdir(exist_ok=True)""")

md("""## 2. Load parcels

LVTShift's Phoenix notebook joins the Maricopa County Assessor **Secured Master** tax roll to Assessor parcel
geometry on APN. Its local files don't exist here, so `prepare_data.py` downloads the same Secured Master
(plus the Apartment Master and the county parcel shapefile) from the Assessor's free data downloads and keeps
parcels whose interior point lies inside the City of Phoenix limits. Everything is cached in `data/`.""")
code("""from prepare_data import prepare
geom, sm, am, zlayer = prepare()
geom = geom.drop_duplicates('APN')
for c in ['LandValue', 'ImprovementValue', 'FCV', 'LPV', 'AssessedLPV']:
    sm[c] = pd.to_numeric(sm[c], errors='coerce')
print(f'{len(geom):,} parcel polygons inside city limits; {len(sm):,} Secured Master rows (county)')""")

md("""### Units on multi-parcel apartment complexes

The Secured Master repeats a complex's total unit count on every parcel of the complex. The Apartment
Master groups those parcels into an economic unit (`EconUnit`). Units are split across the parcels of each
economic unit in proportion to improvement value (equal shares if none has a building value).""")
code("""econ = am[['LeadParcel', 'EconUnit', 'NumUnits']].drop_duplicates('LeadParcel').copy()
econ['econ_units'] = pd.to_numeric(econ['NumUnits'], errors='coerce')
econ = econ.merge(sm[['FolioKey', 'ImprovementValue']], left_on='LeadParcel', right_on='FolioKey', how='left')
tot = econ.groupby('EconUnit')['ImprovementValue'].transform('sum')
n = econ.groupby('EconUnit')['LeadParcel'].transform('size')
share = np.where(tot > 0, econ['ImprovementValue'].fillna(0) / tot.where(tot > 0, 1), 1 / n)
econ['alloc_units'] = np.round(econ['econ_units'] * share)
sm = sm.merge(econ[['LeadParcel', 'EconUnit', 'alloc_units', 'econ_units']], left_on='FolioKey', right_on='LeadParcel', how='left')
sm['units'] = sm['alloc_units'].where(sm['EconUnit'].notna(), pd.to_numeric(sm['NumUnits'], errors='coerce'))
print('economic units:', econ['EconUnit'].nunique(), '| parcels in them:', len(econ))""")

md("""### Assessor value to market value

Arizona's Full Cash Value (FCV) runs below sale prices. The ratio is measured from the same file: median
FCV / sale price for single-family (PUC 01xx) sales since January 2025 inside the city. Land and improvement
FCV are divided by it to get market values.""")
code("""raw = geom.merge(sm, left_on='APN', right_on='FolioKey', how='inner')
print(f'{len(raw):,} parcels with a tax-roll record ({len(raw)/len(geom):.2%} of polygons)')
sp = pd.to_numeric(raw['SalePrice'], errors='coerce')
sd = pd.to_datetime(raw['SaleDate'], errors='coerce')
sales = raw[(sd >= '2025-01-01') & (sp > 50_000) & (raw['FCV'] > 0) & raw['PUC'].str.startswith('01')]
MV_RATIO = float((sales['FCV'] / sp[sales.index]).median())
print(f'FCV / sale price: median {MV_RATIO:.3f} over {len(sales):,} single-family sales')
raw['land_mv'] = raw['LandValue'] / MV_RATIO
raw['impr_mv'] = raw['ImprovementValue'] / MV_RATIO""")

md("""### Categories, flags, year built and units

PUC mapping copied from LVTShift's Phoenix notebook. Exempt = PUC 90-99 (government, religious,
charitable), as in LVTShift. Condo = PUC 07xx. Single-family PUC 01xx carry one unit.""")
code("""def phoenix_category(puc):
    p = (puc or '').strip(); p2, p3 = p[:2], p[:3]
    if p2 == '00': return 'Vacant Land'
    if p2 in ('01', '87'): return 'Single Family Residential'
    if p2 == '07': return 'Condominium'
    if p2 == '03':
        return 'Small Multi-Family (2-4 units)' if p3 in ('031', '032', '033', '034') else 'Large Multi-Family (5+ units)'
    if p2 in ('02', '08', '85'): return 'Other Residential'
    if p2 in ('04', '05', '06'): return 'Hotel'
    if p2 in ('11', '12', '13', '14', '15'): return 'Retail / General Commercial'
    if p2 == '16': return 'Office / Commercial Condo'
    if p2 == '27': return 'Transportation - Parking'
    if p2 in ('10', '17', '18', '19', '20', '21', '22', '23', '24', '25', '26', '28', '30'): return 'Other Commercial'
    if p2 in ('37', '38'): return 'Industrial'
    if p2 in tuple(f'{i:02d}' for i in range(40, 50)): return 'Agricultural'
    if p2 in tuple(f'{i:02d}' for i in range(50, 70)): return 'Other Commercial'
    if p2 in tuple(f'{i:02d}' for i in range(90, 100)): return 'Exempt'
    return 'Other'

raw['PUC'] = raw['PUC'].fillna('')
raw['category'] = raw['PUC'].map(phoenix_category)
raw['exempt'] = raw['PUC'].str[:2].isin([f'{i:02d}' for i in range(90, 100)])
raw['condo'] = raw['PUC'].str[:2] == '07'
yb = pd.to_numeric(raw['ConstrYear'], errors='coerce')
raw['year_built'] = yb.where(yb > 1800)
raw['existing_units'] = raw['units'].where(raw['units'].notna(),
                                           np.where(raw['PUC'].str[:2] == '01', 1.0, np.nan))
print(raw['category'].value_counts().to_string())""")

md("""### Tax class, project id, subsidized flag

- `tax_class`: Arizona legal class (1 commercial, 2 vacant/ag/non-profit, 3 owner-occupied, 4 rental, ...),
  the first class listed in the Secured Master `LandClass`. Each class's rate is in `config.yaml`.
- `project_id`: the Apartment Master economic unit, so a complex spread over several parcels is one project
  in the backtest; otherwise the parcel number.
- `is_subsidized`: within 30 m of a project in HUD's LIHTC database whose placed-in-service year is within two
  years of the parcel's construction year (and every parcel of the same economic unit). HUD's file covers
  projects placed in service through 2020, so later tax-credit projects are not flagged.""")
code("""raw['tax_class'] = raw['LandClass'].fillna('').str.extract(r'^\\s*\\d+%\\s*([0-9])')[0]
raw['project_id'] = np.where(raw['EconUnit'].notna(), 'EU' + raw['EconUnit'].astype(str), raw['APN'].astype(str))
from prepare_data import lihtc
L = lihtc()
L = L[L['LAT'].notna() & L['LON'].notna()]
L = gpd.GeoDataFrame(L, geometry=gpd.points_from_xy(L['LON'], L['LAT']), crs=4326)
utm = raw.estimate_utm_crs()
poly = raw.loc[raw.geometry.notna() & ~raw.geometry.is_empty, ['APN', 'year_built', 'geometry']]
hit = gpd.sjoin_nearest(L.to_crs(utm), poly.to_crs(utm),
                        max_distance=30, distance_col='dist')
pis = pd.to_numeric(hit['YR_PIS'], errors='coerce')
hit = hit[(pis < 3000) & ((hit['year_built'] - pis).abs() <= 2)]
eu = raw.loc[raw['APN'].isin(hit['APN']), 'EconUnit'].dropna()
raw['subsidized'] = raw['APN'].isin(hit['APN']) | raw['EconUnit'].isin(eu)
print(raw['tax_class'].value_counts(dropna=False).to_string())
print(f"LIHTC projects: {len(L)}; matched to a parcel built near the placed-in-service year: {hit['PROJECT'].nunique()}; "
      f"parcels flagged: {int(raw['subsidized'].sum())}")
print(hit[['PROJECT', 'YR_PIS', 'N_UNITS', 'APN', 'year_built']].to_string())""")

md("## 3. Standardize")
code("""FIELDS = {
    'parcel_id': 'APN', 'land_value': 'land_mv', 'improvement_value': 'impr_mv',
    'land_use': 'PUC', 'property_category': 'category', 'year_built': 'year_built',
    'existing_units': 'existing_units', 'is_exempt': 'exempt', 'is_condo': 'condo',
    'tax_class': 'tax_class', 'project_id': 'project_id', 'is_subsidized': 'subsidized',
}
parcels = standardize(raw, FIELDS)
print(len(parcels)); print(json.dumps(coverage(parcels), indent=1))""")

md("""## 4. Zoning

City of Phoenix zoning layer (maps.phoenix.gov, Public/Zoning), spatial join on a point inside each parcel.
Walkable Urban parcels are coded by transect (e.g. `WU T5:5`). PUD, PAD-n and PCD parcels have no rules row:
their standards come from each case's own development narrative.""")
code("""parcels = join_zoning(parcels, zlayer, 'zone_code')
rep = match_report(parcels['zone_code'], rules)
print({k: v for k, v in rep.items() if k != 'top_unmatched'}); print(rep['top_unmatched'])
resi_comm = parcels['property_category'].isin([
    'Vacant Land', 'Single Family Residential', 'Condominium', 'Small Multi-Family (2-4 units)',
    'Large Multi-Family (5+ units)', 'Other Residential', 'Retail / General Commercial',
    'Office / Commercial Condo', 'Other Commercial', 'Transportation - Parking'])
rep_rc = match_report(parcels.loc[resi_comm, 'zone_code'], rules)
print('residential + commercial parcels matched:', round(rep_rc['matched_share'], 4))

zc = parcels['zone_code'].astype('string')
special = {
    'PUD': zc.eq('PUD'), 'PAD-n': zc.str.startswith('PAD-', na=False), 'PCD': zc.eq('PCD'),
    'Walkable Urban (WU)': zc.str.startswith('WU ', na=False), 'Downtown Code (DTC)': zc.str.startswith('DTC-', na=False),
}
special_shares = {k: {'parcels': int(m.sum()), 'share': round(float(m.mean()), 4)} for k, m in special.items()}
print(json.dumps(special_shares, indent=1))

# zone_codes.csv: every code on the map with its parcel count and status
names = zlayer.drop_duplicates('zone_code').set_index('zone_code')['GEN_ZONE']
counts = zc.value_counts()
in_rules = set(rules['zone_code'])
def status(c):
    if c in in_rules:
        return 'rules row'
    if c == 'PUD' or c.startswith('PAD-') or c == 'PCD':
        return 'planned development: standards set per case narrative; not modeled'
    if c.startswith('DTC-'):
        return 'Downtown Code: height and density set by parcel-level regulating maps (Sec. 1202) not available as GIS; not modeled'
    return 'not in rules table (no residential rules extracted)'
zcodes = sorted(set(zlayer['zone_code'].dropna()) | set(counts.index))
zone_codes = pd.DataFrame({'zone_code': zcodes})
zone_codes['zone_name'] = zone_codes['zone_code'].map(names)
zone_codes['parcel_count'] = zone_codes['zone_code'].map(counts).fillna(0).astype(int)
zone_codes['in_rules_table'] = zone_codes['zone_code'].isin(in_rules)
zone_codes['status_note'] = zone_codes['zone_code'].map(status)
zone_codes.sort_values('parcel_count', ascending=False).to_csv('zoning/zone_codes.csv', index=False)
json.dump({'all': {k: v for k, v in rep.items() if k != 'top_unmatched'},
           'residential_commercial': {k: v for k, v in rep_rc.items() if k != 'top_unmatched'},
           'top_unmatched': {str(k): int(v) for k, v in rep['top_unmatched'].items()},
           'special_districts': special_shares},
          open('outputs/zoning_match.json', 'w'), indent=2)""")

md("""## 5. Block groups and rents

Direct spatial join to TIGER 2024 block groups. Rents: ACS 2020-2024 5-year median gross rent (B25064) by
block group, from the shared `fetch_block_group_rents`, with the Census table-based summary file cached in
`data/sources/` (used when LVTShift's Census API key is rejected).""")
code("""bg = gpd.read_file('zip://data/sources/tl_2024_04_bg.zip')
bg = bg[bg['COUNTYFP'] == '013'][['GEOID', 'geometry']]
pts = gpd.GeoDataFrame(index=parcels.index, geometry=parcels.geometry.representative_point(), crs=parcels.crs)
hit = gpd.sjoin(pts, bg.to_crs(parcels.crs), how='left', predicate='within')
hit = hit[~hit.index.duplicated()]
parcels['block_group'] = hit['GEOID'].astype('string')
print('block group matched:', round(parcels['block_group'].notna().mean(), 4))

bg_rents = fetch_block_group_rents('04013', 2024, cache_dir='data/sources')
print(f'{bg_rents.notna().sum()} of {len(bg_rents)} Maricopa block groups have a median gross rent')""")

md("""### Check: the tax rate in config

Recomputes `current_millage` from the parcel data and the county's 2026 rates by tax area code.""")
code("""import re
rows = []
for line in open('data/sources/tax_rate_2026.txt', encoding='utf-8'):
    m = re.match(r'^(\\d{6}) (.*) (\\d+\\.\\d{4}) (\\d+\\.\\d{4}) (\\d+\\.\\d{4})\\s*$', line.strip())
    if m:
        rows.append((m.group(1), float(m.group(3)), float(m.group(5))))
tac = pd.DataFrame(rows, columns=['tac', 'primary', 'secondary'])
x = raw.merge(tac, left_on='TaxAreaCode', right_on='tac', how='left')
new_apts = x[x['PUC'].str[:3].isin(['035', '036', '037', '038', '039']) & x['year_built'].between(2016, 2025)
             & (x['units'] >= 5) & (x['FCV'] > 0) & x['tac'].notna()]
eff = (new_apts['primary'] + new_apts['secondary']) / 100 * new_apts['AssessedLPV'] / new_apts['FCV'] * 1000
print(f'{len(new_apts)} new apartment parcels; nominal rate median {(new_apts.primary + new_apts.secondary).median():.3f} per $100 assessed')
print(f'per $1,000 FCV: median {eff.median():.3f}; per $1,000 market: {eff.median() * MV_RATIO:.2f} (config {config.current_millage.value})')""")

md("""### Check: class rates in config; assessed-to-cost measured by the shared code

Class rates: value-weighted (primary + secondary) x AssessedLPV / FCV x 0.810 per $1,000 market value, by
legal class, over taxable parcels; owner-occupied class 3 uses the residential primary rate.

Assessed-to-cost is not set in the config: the shared `measure_assessed_to_cost` takes recent (last 10 years,
skipping the last year) 5+ unit projects merged by `project_id` that are not exempt, subsidized or non-housing
(`city_history`), median improvement market value per unit, over the model's wood-frame development cost per unit.""")
code("""res_rate = {}
for line in open('data/sources/tax_rate_2026.txt', encoding='utf-8'):
    m = re.match(r'^(\\d{6}) (.*) (\\d+\\.\\d{4}) (\\d+\\.\\d{4}) (\\d+\\.\\d{4})\\s*$', line.strip())
    if m:
        res_rate[m.group(1)] = float(m.group(4))
t = x[x['tac'].notna() & (x['FCV'] > 0) & x['tax_class'].notna() & ~x['exempt']].copy()
prim = np.where(t['tax_class'] == '3', t['TaxAreaCode'].map(res_rate), t['primary'])
t['tax'] = (prim + t['secondary']) / 100 * t['AssessedLPV']
g = t.groupby('tax_class').agg(parcels=('tax', 'size'), tax=('tax', 'sum'), fcv=('FCV', 'sum'))
g['per_1000_market'] = (g['tax'] / g['fcv'] * 1000 * MV_RATIO).round(2)
g['config'] = g.index.map(config.class_millage)
print(g[['parcels', 'per_1000_market', 'config']].to_string())

from lvtbuild.run import measure_assessed_to_cost, assumptions_for
from lvtbuild.history import city_history
hist = city_history(parcels, config.year)
ratio, n_bldg = measure_assessed_to_cost(hist.projects, config, costs, assumptions_for(config))
print(f'measured assessed_to_cost {ratio:.3f} over {n_bldg} recent market-rate projects; '
      f'largest recent project {hist.max_project_units} units; built per year {hist.built_per_year:,.0f}')""")

md("## 6. Run")
code("""result = run_city(parcels, rules, config, costs, bg_rents=bg_rents)
print(result.calibration)
print(result.screen_counts)
print(result.baseline_stock)
print(result.stock)
for k, v in result.units_per_year.items():
    print(k, v)""")

md("## 7. Outputs")
code("""out = write_outputs(result, config, Path('outputs'))
print(open(Path('outputs') / 'summary.md', encoding='utf-8').read())""")

md("""## 8. Backtest (baseline, current taxes)

Where: every 5+ unit project built 2016-2025, merged by `project_id` (Apartment Master economic unit), put
back to a vacant lot. Hotels, exempt (PUC 90-99) and LIHTC-flagged projects are left out. How much: today's
baseline feasible stock vs units actually built per year. Section 2 split each complex's units across its
parcels, so the shared `merge_projects` sums them back to the complex total.""")
code("""from lvtbuild.backtest import backtest
bt_parcels = parcels
bt = backtest(bt_parcels, rules, config, costs, bg_rents=bg_rents, window_years=10, min_units=5)
json.dump({'recall': bt.recall, 'calibration': bt.calibration}, open('outputs/backtest.json', 'w'), indent=2, default=str)
bt.projects.to_csv('outputs/backtest_projects.csv', index=False)
print(json.dumps({'recall': bt.recall, 'calibration': bt.calibration}, indent=1, default=str))""")

md("""### Backtest detail for the notes

Each project with its lot area, address and model fit (from the vacant-lot run inside `backtest`).""")
code("""from lvtbuild.backtest import recent_projects
rp = recent_projects(bt_parcels, config.year, 10, 5)
info = rp[['parcel_id', 'project_id', 'lot_area_sqft', 'land_value', 'block_group']]
detail = bt.projects.merge(info, on='parcel_id', how='left').merge(
    raw[['APN', 'SitusAddress', 'PUC']], left_on='parcel_id', right_on='APN', how='left').drop(columns='APN')
detail.to_csv('outputs/backtest_projects_detail.csv', index=False)
print(detail.groupby(detail['zone_code'].fillna('none'))[['actual_units']].agg(['count', 'sum'])
      .sort_values(('actual_units', 'sum'), ascending=False).head(15))
print(detail.groupby('model_prototype')['roc_baseline'].describe())""")

nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, "model.ipynb")
