"""Writes model.ipynb for Saint Paul (run: python make_notebook.py, then execute headless)."""
import nbformat as nbf

cells = []


def md(s):
    cells.append(nbf.v4.new_markdown_cell(s.strip()))


def code(s):
    cells.append(nbf.v4.new_code_cell(s.strip()))


md("""
# LVTBuild: Saint Paul, MN

Estimates extra housing from a land value tax shift in Saint Paul, and backtests the baseline
model against apartments actually built in the last 10 years. Config values are in `config.yaml`
and the zoning rules in `zoning/`; all are marked UNREVIEWED. Final run on the frozen model
(LVTBuild commit b28b418), re-run after the post-freeze shared-code fixes.

Saint Paul's rent stabilization ordinance (2021, amended) is not modeled; see `backtest_notes.md`.
""")
md("""
## 1. Setup
Load LVTShift (read only), the city config, the zoning rules and the national base costs.
""")
code("""
import sys; sys.path.insert(0, '../..')
from pathlib import Path
import json, time
import pandas as pd
import geopandas as gpd
import requests
from lvtbuild.lvtshift import use_lvtshift; use_lvtshift()
from lvtbuild.config import load_config
from lvtbuild.zoning import load_rules, join_zoning, match_report
from lvtbuild.parcels import standardize, coverage, lot_area_from_geometry
from lvtbuild.inputs import load_base_costs
from lvtbuild.rents import fetch_block_group_rents
from lvtbuild.run import run_city, assumptions_for
from lvtbuild.report import write_outputs, headline
from lvtbuild.backtest import backtest
import stp_classes as stp
CITY = 'st_paul'
FIPS = '27123'          # Ramsey County, MN
ACS_YEAR = 2024
DATA = Path('data'); DATA.mkdir(exist_ok=True)
config, rules, costs = load_config(CITY), load_rules(CITY), load_base_costs()
print(config.name, config.year, len(rules), 'zones with rules')
""")
md("""
## 2. Load parcels
Same source as the LVTShift St. Paul notebook: Ramsey County OpenData FeatureServer, layer 12
(Parcels), filtered to `SiteCityName = 'SAINT PAUL'`. Values are Minnesota estimated market value
(full market value): `EMVLand1` / `EMVBuilding1` are the 2025 assessment for taxes payable 2026,
the year of the tax rates in `config.yaml`. Cached in `data/`.
""")
code("""
PARCELS_URL = 'https://maps.co.ramsey.mn.us/arcgis/rest/services/OpenData/OpenData/FeatureServer/12'
ZONING_URL = 'https://services1.arcgis.com/9meaaHE3uiba0zr8/arcgis/rest/services/PrincipalZoning_TEST/FeatureServer/6'

def fetch_layer(url, where, page=1000):
    feats, off = [], 0
    while True:
        for attempt in range(5):
            try:
                r = requests.get(url + '/query', timeout=120, params=dict(
                    where=where, outFields='*', outSR=4326, f='geojson',
                    resultOffset=off, resultRecordCount=page, orderByFields='OBJECTID'))
                d = r.json(); break
            except Exception as e:
                print('retry', e); time.sleep(3)
        fs = d.get('features', [])
        feats += fs; off += len(fs)
        if len(fs) < page:
            break
    return gpd.GeoDataFrame.from_features(feats, crs='EPSG:4326')

RAW = DATA / 'ramsey_parcels_stpaul.gpq'
if RAW.exists():
    raw = gpd.read_parquet(RAW)
else:
    raw = fetch_layer(PARCELS_URL, "SiteCityName='SAINT PAUL'")
    raw.to_parquet(RAW)
raw = raw.sort_values('ParcelID').reset_index(drop=True)
print(len(raw), 'parcels;', raw['ParcelID'].nunique(), 'unique ids;',
      'EMV year', raw['EMVYear1'].mode()[0], 'tax year', raw['TaxYear1'].mode()[0])
""")
md("""
Derived fields:
- **Units**: `LivingUnit` counts dwellings only for residential land uses (hotels carry rooms in it).
- **Category**: LVTShift's St. Paul categories, with hotels, assisted living and nursing homes
  named so the backtest leaves them out.
- **Tax class** (`stp_classes.py`): Minnesota class from land use, homestead flag and class rate
  (TaxCapacity / EMVTotal). New buildings are class `apartment` (4a, 1.25%).
- **Subsidized**: rental parcels with class 4d(1) affordable units (class rate below 1.2%) or in a
  TIF district.
- **Project id**: one id for a building the assessor spread over several parcels (same owner, year
  built and repeated unit count of 20+, within 300 m).

No master or aggregate parcels: Ramsey gives each condo unit its own parcel and has no
condo-declaration parcel carrying the building's totals ('TOWNHOME - NON-TAX OUTLOT' parcels are
common land with token values, not aggregates).
""")
code("""
num = lambda c: pd.to_numeric(raw[c], errors='coerce')
lu = raw['LandUseCodeDescription'].fillna('').str.upper()

yb = num('YearBuilt')
raw['year_built_clean'] = yb.where(yb > 1800)

residential = lu.str.contains(r'APART|APT|DWELLING|RESID|CONDO|TOWNHOME|TWIN HOME|CO-OP|ASSISTED LIVING|FAMILY|FRATERNITY')
residential &= ~lu.str.contains('VACANT') & ~lu.str.contains('GARAGE|STORAGE|OFFICE|RETAIL')
units = num('LivingUnit')
raw['units_clean'] = units.where(residential & (units > 0))

psf = num('ParcelSquareFeet')
raw['lot_sqft'] = psf.where(psf > 0)

raw['condo_flag'] = lu.str.contains('CONDO') & ~lu.str.contains('OFFICE|RETAIL')
raw['exempt_flag'] = raw['TaxExemptYN'].eq('Y')

def categorize(d, bldg):
    # LVTShift St. Paul categories (cities/st_paul/model.ipynb, Step 4); hotels, assisted living
    # and nursing homes split out by name.
    if 'HOTEL' in d or 'MOTEL' in d: return 'Hotel'
    if 'ASSISTED LIVING' in d: return 'Assisted living'
    if 'NURSING' in d or 'NURSG' in d: return 'Nursing home'
    if 'VACANT' in d or bldg == 0:
        return 'Vacant Land'
    if any(x in d for x in ['SINGLE FAMILY', 'TWIN HOME', 'TOWNHOME']):
        return 'Single Family Residential'
    if any(x in d for x in ['TWO FAMILY', 'THREE FAMILY', 'FOURPLEX', 'APARTMENTS 4-6', '2ND RESID 4+ UNITS']):
        return 'Small Multi-Family (2-4 units)'
    if any(x in d for x in ['APARTMENTS 7-19', 'APARTMENTS 20-49', 'APARTMENTS 50-99', 'APT OR COMPLEX 100+']):
        return 'Large Multi-Family (5+ units)'
    if 'CONDO' in d: return 'Condominium'
    if 'MIXED' in d: return 'Mixed-Use'
    if any(x in d for x in ['RETAIL', 'STORE', 'SHOP', 'RESTAURANT', 'OFFICE',
                            'BANK', 'CLINIC', 'THEATER', 'SHOPPING CENTER', 'SUPERMARKET', 'AUTO DEALER']):
        return 'Commercial'
    if any(x in d for x in ['INDUSTRIAL', 'WAREHOUSE', 'MANUFACTURING', 'FACTORY', 'FOUNDERY', 'R&D', 'TRUCK TERMINAL']):
        return 'Industrial'
    if 'PARKING' in d: return 'Parking'
    if any(x in d for x in ['CHURCH', 'EXEMPT', 'RAILROAD', 'FRATERNITY', 'GOLF COURSE']):
        return 'Institutional / Special Use'
    return 'Other'
raw['category'] = [categorize(d, b) for d, b in zip(lu, num('EMVBuilding1').fillna(0))]

raw['tax_class'] = stp.tax_class(raw)
raw['subsidized_flag'] = stp.is_subsidized(raw)
raw['project'] = stp.project_ids(raw, raw['units_clean'], raw['year_built_clean'])
print(raw[['year_built_clean', 'units_clean', 'lot_sqft']].notna().mean().round(3).to_dict())
print('condo', int(raw['condo_flag'].sum()), 'exempt', int(raw['exempt_flag'].sum()),
      'subsidized', int(raw['subsidized_flag'].sum()),
      'multi-parcel projects', int(raw['project'].str.startswith('P-').sum()))
print(raw['tax_class'].value_counts().to_dict())
stp.measured_rates(raw, raw['tax_class']).round(2)
""")
md("""
## 3. Standardize
Map the county's columns onto the standard parcel table. Missing or zero lot areas are filled
from the parcel polygon.
""")
code("""
FIELDS = {
    'parcel_id': 'ParcelID',
    'land_value': 'EMVLand1',
    'improvement_value': 'EMVBuilding1',
    'lot_area_sqft': 'lot_sqft',
    'land_use': 'LandUseCodeDescription',
    'property_category': 'category',
    'year_built': 'year_built_clean',
    'existing_units': 'units_clean',
    'is_exempt': 'exempt_flag',
    'is_condo': 'condo_flag',
    'is_subsidized': 'subsidized_flag',
    'tax_class': 'tax_class',
    'project_id': 'project',
}
parcels = standardize(raw, FIELDS)
miss = parcels['lot_area_sqft'].isna() & parcels.geometry.notna()
if miss.any():
    parcels.loc[miss, 'lot_area_sqft'] = lot_area_from_geometry(parcels.loc[miss])
print(len(parcels), 'parcels; filled lot area from geometry:', int(miss.sum()))
coverage(parcels)
""")
md("""
## 4. Zoning
The parcel layer has no zone field, so each parcel gets the zone under a point inside it from the
city's current Principal Zoning layer. Zones with no rules row: CA (Capitol Area, zoned by the
state CAAPB) and PD (planned development). See `zoning/notes.md`.
""")
code("""
ZFILE = DATA / 'stpaul_zoning.gpq'
if ZFILE.exists():
    zoning = gpd.read_parquet(ZFILE)
else:
    zoning = fetch_layer(ZONING_URL, '1=1', page=2000)
    zoning.to_parquet(ZFILE)
zoning = zoning.to_crs(26915)
zoning['geometry'] = zoning.geometry.make_valid()
zoning['zone_code'] = zoning['Zoning'].astype('string').str.strip()
parcels = join_zoning(parcels, zoning, zone_field='zone_code')
mr = match_report(parcels['zone_code'], rules)
print({k: v for k, v in mr.items() if k != 'top_unmatched'})
rescom = parcels['property_category'].isin([
    'Single Family Residential', 'Small Multi-Family (2-4 units)', 'Large Multi-Family (5+ units)',
    'Condominium', 'Mixed-Use', 'Commercial', 'Vacant Land'])
mr_rc = match_report(parcels.loc[rescom, 'zone_code'], rules)
print('residential + commercial + vacant:', {k: v for k, v in mr_rc.items() if k != 'top_unmatched'})
mr['top_unmatched']
""")
md("""
## 5. Block groups and rents
Block groups from TIGERweb via LVTShift. Block-group rents are ACS 5-year median gross rent
(B25064) from the shared `fetch_block_group_rents`, cached in `data/`.
""")
code("""
BG = DATA / 'block_groups.parquet'
if BG.exists():
    bgs = gpd.read_parquet(BG)
else:
    from lvt.census_utils import get_census_blockgroups_shapefile
    bgs = get_census_blockgroups_shapefile(FIPS)
    bgs[['std_geoid', 'geometry']].to_parquet(BG)
    bgs = gpd.read_parquet(BG)
from lvt.census_utils import match_to_census_blockgroups
joined = match_to_census_blockgroups(parcels, bgs[['std_geoid', 'geometry']])
joined = joined[~joined.index.duplicated(keep='first')]
parcels['block_group'] = joined['std_geoid'].reindex(parcels.index).astype('string')
bg_rents = fetch_block_group_rents(FIPS, ACS_YEAR, cache_dir=DATA)
print('block group share', round(parcels['block_group'].notna().mean(), 4))
print(len(bg_rents), 'block groups,', int(bg_rents.notna().sum()), 'with rent; median', bg_rents.median())
print('parcels whose block group has a rent:',
      round(parcels['block_group'].isin(bg_rents.dropna().index).mean(), 4))
""")
md("""
## 6. Run
Screen every parcel, price each candidate under current taxes and the 4:1 split rate (within each
tax class), and turn the newly feasible stock into units per year. The city is calibrated from its
recent market-rate projects: assessed-to-cost, the largest recent project (the size cap) and the
units built per year.
""")
code("""
a = assumptions_for(config)
result = run_city(parcels, rules, config, costs, bg_rents=bg_rents)
print('threshold', a.roc_threshold)
print('calibration:', result.calibration)
print('baseline feasible (net units):', result.baseline_stock)
print(result.screen_counts)
print(result.stock)
print(result.units_per_year)
print('land / improvement millage:', round(result.taxes.land_millage, 3), round(result.taxes.improvement_millage, 3))
""")
md("## 7. Outputs")
code("""
out = write_outputs(result, config, Path('outputs'))
print(Path('outputs/summary.md').read_text(encoding='utf-8'))
""")
md("""
## 8. Backtest
Does the baseline model (current taxes) find where apartments of 5+ units were built in the last
10 years (2016-2025), and how does today's feasible stock compare with the units actually built
per year? Recent sites are re-run as vacant lots. Condo buildings are not in the list, because
each condo unit is its own parcel with one living unit.
""")
code("""
bt = backtest(parcels, rules, config, costs, bg_rents=bg_rents, window_years=10, min_units=5)
Path('outputs').mkdir(exist_ok=True)
json.dump({'recall': bt.recall, 'calibration': bt.calibration}, open('outputs/backtest.json', 'w'),
          indent=2, default=str)
bt.projects.to_csv('outputs/backtest_projects.csv', index=False)
print(json.dumps({'recall': bt.recall, 'calibration': bt.calibration}, indent=2, default=str))
""")
code("""
# Spot-check columns (descriptive only; not inputs to the model)
info = raw.drop_duplicates('ParcelID').set_index('ParcelID')
proj = bt.projects.copy()
pid = proj['parcel_id'].astype(str)
for col, src in [('address', 'SiteAddress'), ('tif', 'TIFDistrict'), ('land_use', 'LandUseCodeDescription')]:
    proj[col] = pid.map(info[src])
pv = parcels.drop_duplicates('parcel_id').set_index('parcel_id')
for col in ('lot_area_sqft', 'land_value', 'block_group'):
    proj[col] = pid.map(pv[col])
proj['rent'] = pid.map(result.parcels.drop_duplicates('parcel_id').set_index('parcel_id')['rent_per_unit_month'])
proj.to_csv('outputs/backtest_projects_detail.csv', index=False)
print(proj['exclude_reason'].fillna('candidate').value_counts())
proj.sort_values('roc_baseline', ascending=False)[['address', 'zone_code', 'year_built', 'actual_units',
    'model_units', 'model_prototype', 'rent', 'roc_baseline', 'roc_baseline_low_cost', 'exclude_reason']]
""")
code("""
# Census Building Permits Survey: 5+ unit units permitted in St. Paul, 2014-2025
bps = []
for y in range(2014, 2026):
    f = DATA / 'bps' / f'mw{y}a.txt'
    if not f.exists():
        f.parent.mkdir(exist_ok=True)
        f.write_bytes(requests.get(f'https://www2.census.gov/econ/bps/Place/Midwest%20Region/mw{y}a.txt', timeout=60).content)
    for line in f.read_text(encoding='latin-1').splitlines():
        p = line.split(',')
        if len(p) > 28 and p[0] == str(y) and p[1] == '27' and p[2] == '712600':
            bps.append({'year': y, 'bldgs_5plus': int(p[26]), 'units_5plus': int(p[27])})
bps = pd.DataFrame(bps).set_index('year')
built = proj.groupby('year_built')['actual_units'].agg(['size', 'sum']).rename(
    columns={'size': 'projects_built', 'sum': 'units_built'})
cmp_ = bps.join(built, how='left')
cmp_.to_csv('outputs/backtest_bps_compare.csv')
print(cmp_)
""")

nb = nbf.v4.new_notebook()
nb['cells'] = cells
nb['metadata']['kernelspec'] = {'name': 'python3', 'display_name': 'Python 3', 'language': 'python'}
nbf.write(nb, 'model.ipynb')
