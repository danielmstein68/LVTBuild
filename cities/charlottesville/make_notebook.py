"""Writes model.ipynb for Charlottesville. Run: python make_notebook.py (from this folder)."""
import nbformat as nbf

cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip()))
code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip()))

md("""
# LVTBuild: Charlottesville, VA

Estimates extra housing from a land value tax shift in Charlottesville, and backtests the baseline
model against apartments actually built in the last 10 years. Config values are in `config.yaml`
and the zoning rules in `zoning/`; all are marked UNREVIEWED.

Charlottesville is an independent city, so the city levy is the whole real estate bill. The
Development Code (adopted 2023-12-18) requires 10% affordable units at 60% AMI in projects of 10+
units outside the R- districts; the model does not price that (see `backtest_notes.md`).
""")

md("## 1. Setup\nLoad LVTShift (read only), the city config, the zoning rules and the national base costs.")
code("""
import sys; sys.path.insert(0, '../..')
from pathlib import Path
import json, math
import numpy as np
import pandas as pd
import geopandas as gpd
import requests
from lvtbuild.lvtshift import use_lvtshift; use_lvtshift()
from lvtbuild.config import load_config
from lvtbuild.zoning import load_rules, join_zoning, match_report
from lvtbuild.parcels import standardize, coverage, lot_area_from_geometry
from lvtbuild.inputs import load_base_costs
from lvtbuild.rents import fetch_block_group_rents
from lvtbuild.run import run_city
from lvtbuild.report import write_outputs, headline
import cville_data
CITY = 'charlottesville'
FIPS = '51540'          # Charlottesville city, VA (county equivalent)
ACS_YEAR = 2024
DATA = Path('data'); DATA.mkdir(exist_ok=True)
config, rules, costs = load_config(CITY), load_rules(CITY), load_base_costs()
print(config.name, config.year, len(rules), 'zones with rules')
""")

md("""
## 2. Load parcels
Same sources as the LVTShift Charlottesville notebook (City of Charlottesville GIS, OpenData_2
tables and OpenData_1 parcel polygons), fetched and cached by `cville_data.py`:

- Layer 20 (base data, active parcels): `StateCode`, `TaxType`, **`Zone`** (current Development
  Code districts), `Acreage`, `GPIN`.
- Layer 2 (assessments), tax year 2026: `LandValue`, `ImprovementValue`. Virginia assesses at 100%
  of fair market value, so no conversion.
- Layers 17 / 34 (residential / commercial building details): `YearBuilt`, `UseCode`. Apartments
  are commercial class; their records carry a year built and a unit band (1-10, 11-20, over 20).
  Layer 34 is used instead of 19 because 19 errors on paged queries (same table).
- OpenData_1 layer 76 (address points): **unit counts** (the assessor tables have no unit count).
- Layer 21 (building permits through May 2023): new 5+ unit building permits with CO dates fill
  year built where the assessor has no building record yet.
- OpenData_1 layer 43: parcel polygons, joined on `GPIN`.
""")
code("""
d = cville_data.load_all('2026')
base, assess, res, com, addr, permits, geom = (d[k] for k in ['base', 'assess', 'res', 'com', 'addr', 'permits', 'geom'])
for k, v in d.items():
    print(f'{k:8s}', v.shape)
pn = lambda s: s.astype('string').str.strip().str.upper()
base['PN'] = pn(base['ParcelNumber'])
assess['PN'] = pn(assess['ParcelNumber'])
raw = base.merge(assess.drop_duplicates('PN')[['PN', 'LandValue', 'ImprovementValue', 'TotalValue']], on='PN', how='left')
print(len(raw), 'active parcels;', raw['LandValue'].notna().mean().round(4), 'with a 2026 assessment')
""")

md("""
### Use code and year built
One parcel can have several building records. The use code follows LVTShift (residential detail
first, else commercial). Year built is the newest year among the parcel's **residential-type**
records (apartments, mixed retail with residential units, dwellings), else among all its records.
Zero or pre-1800 years are treated as missing.
""")
code("""
RES_USES = r'Apartment|Single Family|Duplex|Triplex|Quadplex|Condo|Res Units|Dormitor|Fraternity|Group Care|Townhouse'
recs = pd.concat([res.assign(src='res'), com.assign(src='com')], ignore_index=True)
recs['PN'] = pn(recs['ParcelNumber'])
recs['yb'] = pd.to_numeric(recs['YearBuilt'], errors='coerce')
recs.loc[(recs['yb'] < 1800) | (recs['yb'] > 2026), 'yb'] = np.nan
recs['res_type'] = recs['UseCode'].fillna('').str.contains(RES_USES, case=False)
yb_res = recs[recs['res_type']].groupby('PN')['yb'].max()
yb_all = recs.groupby('PN')['yb'].max()
use_res = res.assign(PN=pn(res['ParcelNumber'])).drop_duplicates('PN').set_index('PN')['UseCode']
use_com = com.assign(PN=pn(com['ParcelNumber'])).drop_duplicates('PN').set_index('PN')['UseCode']
band = com.assign(PN=pn(com['ParcelNumber']))
band = band[band['UseCode'].str.startswith('Apartments', na=False)].groupby('PN')['UseCode'].first()
raw['UseCode'] = raw['PN'].map(use_res).fillna(raw['PN'].map(use_com))
raw['apt_band'] = raw['PN'].map(band)
raw['yb_assessor'] = raw['PN'].map(yb_res).fillna(raw['PN'].map(yb_all))
print('year built from assessor records:', raw['yb_assessor'].notna().mean().round(3))
""")

md("""
### Units from address points
The city's address points list each dwelling unit address (e.g. `853 W MAIN ST APT 101`) with the
parcel number. A parcel's unit count is its number of distinct residential addresses; on
apartment-class parcels (state code 3.0 Multi-Family, an apartment use code or mixed retail with
residential units) addresses with a unit number count too, because some apartment buildings' unit
addresses are typed Commercial (e.g. 853 W Main St). Suites, lots and building addresses are not
units. Parcels with no residential address fall back to the unit count their use code implies
(single family 1, duplex 2, triplex 3, quadplex 4). Where the count is below the floor of the
assessor's apartment band (11-20 or over 20 units), the band floor is used and flagged.
""")
code("""
addr['PN'] = pn(addr['ParcelIDNumber'])
addr['has_unit'] = addr['AddressUnit'].fillna('').str.strip().ne('') & ~addr['AddressUnitType'].fillna('').str.strip().isin(['STE', 'LOT', 'BLDG'])
res_addr = addr[addr['AddressUseType'].eq('Residential')].groupby('PN')['FullAddress'].nunique()
unit_addr = addr[addr['has_unit'] & addr['AddressUseType'].isin(['Residential', 'Commercial', ''])].groupby('PN')['FullAddress'].nunique()
apt_class = (raw['StateCode'].str.startswith('3.0', na=False) | raw['apt_band'].notna()
             | raw['UseCode'].fillna('').str.contains('Apartment|Res Units', case=False)).fillna(False).astype(bool)
u_res = raw['PN'].map(res_addr).astype('float64')
u_unit = raw['PN'].map(unit_addr).astype('float64')
units = u_res.copy()
units[apt_class] = pd.concat([u_res[apt_class], u_unit[apt_class]], axis=1).max(axis=1)
IMPLIED = {'Single Family': 1, 'Single Family Attached': 1, 'Duplex': 2, 'Triplex': 3, 'Quadplex': 4}
implied = raw['UseCode'].map(IMPLIED).astype('float64')
units = units.where(units > 0).fillna(implied)
raw['units_source'] = np.where(u_res.gt(0) | (apt_class & u_unit.gt(0)), 'address_points',
                               np.where(implied.notna(), 'use_code', 'none'))
floor = raw['apt_band'].map({'Apartments 11-20 Units': 11, 'Apartments over 20 units': 21}).astype('float64')
low = (floor.notna() & (units.isna() | (units < floor))).astype(bool)
units[low] = floor[low]
raw.loc[low, 'units_source'] = 'band_floor'
raw['units_clean'] = units
print(raw['units_source'].value_counts().to_dict())
chk = raw[raw['apt_band'].notna()].groupby('apt_band')['units_clean'].describe()[['count', '25%', '50%', '75%']]
chk
""")

md("""
### Year built fallback from building permits
Some recent apartment buildings have no assessor building record yet (e.g. 1337 Carlton Ave, 54
units, CO 2016), and some keep the year of an older building on the same parcel (e.g. 418 17th St
NW: assessor 1993, new 4-story apartment building with CO 2018). Where the parcel has a
'C105 - Five or more family' new-building permit with a certificate of occupancy, and the assessor
has no year or an earlier one, the CO year is used. The unit count then covers every building on
the parcel, old and new. Permits without a CO date are not used.
""")
code("""
p = permits[permits['SubType'].str.contains('C105', na=False)].drop_duplicates('PermitNumber').copy()
p['PN'] = pn(p['ParcelNumber'])
p['co_year'] = pd.to_datetime(p['COIssuedDate'], unit='ms', errors='coerce').dt.year
co = p.dropna(subset=['co_year']).groupby('PN')['co_year'].max()
co_y = raw['PN'].map(co)
fill = co_y.notna() & (raw['yb_assessor'].isna() | (co_y > raw['yb_assessor']))
raw['year_built_clean'] = raw['yb_assessor']
raw.loc[fill, 'year_built_clean'] = co_y[fill]
raw['yb_source'] = np.where(fill, 'permit_co', np.where(raw['yb_assessor'].notna(), 'assessor', 'none'))
print('filled from permit CO:', int(fill.sum()))
raw.loc[fill, ['PN', 'StreetNumber', 'StreetName', 'StateCode', 'yb_assessor', 'year_built_clean', 'units_clean']]
""")

md("""
### Geometry, lot area, flags and categories
Lot area is the assessor's `Acreage` x 43,560 where positive; otherwise the polygon area, but only
where the parcel has its own polygon (condo units share their building's polygon and acreage 0).
Exempt = `TaxType` not 'Taxable'. Condo = condominium use codes (units, common areas and the
regime's main record). Categories follow LVTShift's `assign_category`.
""")
code("""
g = geom.copy()
g['GPIN_key'] = pd.to_numeric(g['GPIN'], errors='coerce')
g = g.dropna(subset=['GPIN_key']).drop_duplicates('GPIN_key')
raw['GPIN_key'] = pd.to_numeric(raw['GPIN'], errors='coerce')
raw = raw.merge(g[['GPIN_key', 'geometry']], on='GPIN_key', how='left')
raw = gpd.GeoDataFrame(raw, geometry='geometry', crs='EPSG:4326')
print('with geometry:', raw.geometry.notna().mean().round(4))

shared = raw['GPIN_key'].duplicated(keep=False)
acre = pd.to_numeric(raw['Acreage'], errors='coerce')
raw['lot_sqft'] = (acre * 43560).where(acre > 0)
need = raw['lot_sqft'].isna() & raw.geometry.notna() & ~shared
raw.loc[need, 'lot_sqft'] = lot_area_from_geometry(raw.loc[need])
print('lot area from polygon:', int(need.sum()), '| missing:', int(raw['lot_sqft'].isna().sum()))

CONDO = ['Condominium', 'Condominium (Commercial)', 'Condo Main', 'Condo Common Area']
raw['condo_flag'] = raw['UseCode'].isin(CONDO)
raw['exempt_flag'] = raw['TaxType'].ne('Taxable')

# LVTShift cities/charlottesville/model.ipynb, Step 3 (assign_category), plus its vacant override
LARGE_MF = ['APARTMENT', 'APTS', 'APT ', 'MULTI FAMILY', 'MULTIFAMILY', 'GARDEN APT', 'HIGH RISE', 'MID RISE']
SMALL_MF = ['DUPLEX', 'TWO FAMILY', 'TRIPLEX', 'QUADPLEX', 'FOUR FAMILY']
SF = ['SINGLE FAMILY', 'ROWHOUSE', 'TOWNHOUSE', 'CONDO', 'CONDOMINIUM', 'DETACHED']
def category(tax_type, state, use, impr, land):
    if tax_type != 'Taxable':
        return 'Exempt'
    u, s = str(use or '').upper(), str(state or '').upper()
    if impr <= 0 and land > 0:
        return 'Vacant Land'
    if 'PARKING' in u or 'GARAGE' in u: return 'Transportation - Parking'
    if any(k in u for k in LARGE_MF): return 'Large Multi-Family (5+ units)'
    if any(k in u for k in SMALL_MF): return 'Small Multi-Family (2-4 units)'
    if any(k in u for k in SF): return 'Single Family Residential'
    if 'VACANT' in u: return 'Vacant Land'
    if s.startswith('1.'): return 'Single Family Residential'
    if s.startswith('3.'): return 'Large Multi-Family (5+ units)'
    if s.startswith('4.'): return 'Commercial'
    return 'Other'
raw['category'] = [category(t, s, u, i, l) for t, s, u, i, l in
                   zip(raw['TaxType'], raw['StateCode'], raw['UseCode'], raw['ImprovementValue'].fillna(0), raw['LandValue'].fillna(0))]
# Units that are not apartments: name them so the model's NOT_HOUSING filter (hotel, motel, nursing,
# assisted, care, hospital) leaves them out of the backtest and the assessed-to-cost measurement.
nh = raw['UseCode'].fillna('').str.contains(r'Hotel|Motel|Nursing|Assisted|Group Care|Hospital', case=False) & raw['TaxType'].eq('Taxable')
raw.loc[nh, 'category'] = 'Non-housing units: ' + raw.loc[nh, 'UseCode']
print(raw['category'].value_counts().to_dict())
print(raw[['year_built_clean', 'units_clean', 'lot_sqft']].notna().mean().round(3).to_dict())
""")

md("""
### Subsidized projects
`is_subsidized` marks income-restricted projects, which a market-rate pro forma is not meant to find:

- **HUD LIHTC database** (HUD eGIS open data layer `LIHTC`, projects with city Charlottesville, VA;
  placed in service through 2020): the parcel containing each project point, or the nearest parcel
  within 30 m when the point falls outside every polygon.
- **Carlton Views II and III** (1333 and 1339 Carlton Ave, 2021): income-restricted (60% AMI) senior
  apartments of Piedmont Housing Alliance, placed in service after the HUD file ends (Affordable
  Housing Online listings for Carlton Views II and III). Carlton Views I (1337 Carlton Ave) is in the
  HUD file.

Public housing (Charlottesville Redevelopment and Housing Authority) is tax exempt and already left out
as exempt. No master or aggregate parcels need dropping: condo main and common-area records carry no
or token ($0-$100 land) values.
""")
code("""
LIHTC = DATA / 'lihtc' / 'cville_lihtc.json'
if not LIHTC.exists():
    LIHTC.parent.mkdir(exist_ok=True)
    LIHTC.write_bytes(requests.get(
        'https://services.arcgis.com/VTyQ9soqVukalItT/arcgis/rest/services/LIHTC/FeatureServer/0/query'
        '?where=PROJ_ST%3D%27VA%27+AND+UPPER(PROJ_CTY)%3D%27CHARLOTTESVILLE%27&outFields=*&f=json'
        '&returnGeometry=true&outSR=4326&resultRecordCount=2000', timeout=300).content)
lf = pd.DataFrame([f['attributes'] for f in json.load(open(LIHTC))['features']])
lpts = gpd.GeoDataFrame(lf[['PROJECT', 'PROJ_ADD', 'N_UNITS', 'YR_PIS']],
                        geometry=gpd.points_from_xy(lf['LON'], lf['LAT']), crs='EPSG:4326')
own = raw.geometry.notna() & raw['GPIN_key'].notna() & ~raw['GPIN_key'].duplicated(keep=False)
polys = raw.loc[own, ['PN', 'geometry']]
utm = polys.estimate_utm_crs()
hit = gpd.sjoin(lpts.to_crs(utm), polys.to_crs(utm), how='left', predicate='within')
miss = hit['PN'].isna().values
near = gpd.sjoin_nearest(lpts[miss].to_crs(utm), polys.to_crs(utm), how='left', max_distance=30)
lihtc_pn = set(hit['PN'].dropna()) | set(near['PN'].dropna())
NAMED = {'560043100': 'Carlton Views II', '560043000': 'Carlton Views III'}
raw['subsidized_flag'] = raw['PN'].isin(lihtc_pn | set(NAMED))
print(len(lf), 'LIHTC projects,', len(lihtc_pn), 'parcels matched; named:', NAMED)
print('subsidized parcels:', int(raw['subsidized_flag'].sum()))
raw.loc[raw['subsidized_flag'], ['PN', 'StreetNumber', 'StreetName', 'year_built_clean', 'units_clean', 'TaxType']]
""")

md("## 3. Standardize\nMap the city's columns onto the standard parcel table. All parcels are inside the city (the data is the city's own assessment roll).")
code("""
FIELDS = {
    'parcel_id': 'PN',
    'land_value': 'LandValue',
    'improvement_value': 'ImprovementValue',
    'lot_area_sqft': 'lot_sqft',
    'land_use': 'UseCode',
    'property_category': 'category',
    'year_built': 'year_built_clean',
    'existing_units': 'units_clean',
    'is_exempt': 'exempt_flag',
    'is_condo': 'condo_flag',
    'is_subsidized': 'subsidized_flag',
    'zone_code': 'Zone',
}
# No project_id: unit counts come from each parcel's own unit addresses, so no building's units are
# repeated across parcels, and each recent building sits on one parcel.
parcels = standardize(raw, FIELDS)
print(len(parcels), 'parcels')
coverage(parcels)
""")

md("""
## 4. Zoning
The base data carries the current Development Code district on every parcel (`Zone`), so the zone
is an attribute join; no spatial join is needed. Only CV (Civic) forbids housing; R-A and RN-A
allow at most 3 and 1 dwellings per lot. See `zoning/notes.md`.
""")
code("""
parcels = join_zoning(parcels)
mr = match_report(parcels['zone_code'], rules)
print({k: v for k, v in mr.items() if k != 'top_unmatched'})
print(parcels['zone_source'].value_counts().to_dict())
rescom = parcels['property_category'].isin(['Single Family Residential', 'Small Multi-Family (2-4 units)',
    'Large Multi-Family (5+ units)', 'Commercial', 'Vacant Land', 'Transportation - Parking'])
mr_rc = match_report(parcels.loc[rescom, 'zone_code'], rules)
print('residential + commercial + vacant:', {k: v for k, v in mr_rc.items() if k != 'top_unmatched'})
zc = parcels['zone_code'].fillna('(none)').value_counts().rename('parcel_count').reset_index()
zc.columns = ['zone_code', 'parcel_count']
rr = rules.set_index('zone_code')
zc['zone_name'] = zc['zone_code'].map(rr['zone_name'])
zc['in_rules_table'] = zc['zone_code'].isin(rr.index).map({True: 'yes', False: 'no'})
zc['status_note'] = ('multifamily: ' + zc['zone_code'].map(rr['multifamily_allowed']).fillna('')).where(zc['in_rules_table'].eq('yes'), 'no rules row')
zc[['zone_code', 'zone_name', 'parcel_count', 'in_rules_table', 'status_note']].to_csv('zoning/zone_codes.csv', index=False)
zc
""")

md("""
## 5. Block groups and rents
Block groups from TIGERweb via LVTShift. Rents are ACS 2020-2024 5-year median gross rent (B25064)
by block group, from the shared `fetch_block_group_rents` (Census API if the key works, otherwise
the free table-based summary file, cached in `data/acs/`).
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
has_geom = parcels.geometry.notna()
joined = match_to_census_blockgroups(parcels[has_geom], bgs[['std_geoid', 'geometry']])
joined = joined[~joined.index.duplicated(keep='first')]
parcels['block_group'] = joined['std_geoid'].reindex(parcels.index).astype('string')
print('block group share', round(parcels['block_group'].notna().mean(), 4))
""")
code("""
# Shared helper: tries LVTShift's Census API call, falls back to the ACS summary file cached in data/acs/
bg_rents = fetch_block_group_rents(FIPS, ACS_YEAR, cache_dir=DATA / 'acs')
print(len(bg_rents), 'block groups,', int(bg_rents.notna().sum()), 'with rent; median', bg_rents.median())
print('parcels whose block group has a rent:', round(parcels['block_group'].isin(bg_rents.dropna().index).mean(), 4))
""")

md("## 6. Run\nScreen every parcel, price each candidate under current taxes and the 4:1 split rate, and turn the newly feasible stock into units per year.")
code("""
result = run_city(parcels, rules, config, costs, bg_rents=bg_rents)
print(result.screen_counts)
print(result.stock)
print(result.units_per_year)
print('land / improvement millage:', round(result.taxes.land_millage, 3), round(result.taxes.improvement_millage, 3))
print('calibration:', result.calibration)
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
per year? Recent sites are re-run as vacant lots. Condo buildings are not in the recent-project
list, because each condo unit is its own parcel. Exempt, subsidized (LIHTC) and non-housing
projects are left out of the recall test by the shared code.
""")
code("""
from lvtbuild.backtest import backtest
bt = backtest(parcels, rules, config, costs, bg_rents=bg_rents, window_years=10, min_units=5)
Path('outputs').mkdir(exist_ok=True)
json.dump({'recall': bt.recall, 'calibration': bt.calibration}, open('outputs/backtest.json','w'), indent=2, default=str)
bt.projects.to_csv('outputs/backtest_projects.csv', index=False)
print(json.dumps({'recall': bt.recall, 'calibration': bt.calibration}, indent=2, default=str))
""")
code("""
# Extra columns for spot checks (not part of the shared backtest output)
info = pd.DataFrame({'parcel_id': parcels['parcel_id'].values,
                     'address': (raw['StreetNumber'].astype(str) + ' ' + raw['StreetName'].astype(str)).values,
                     'lot_area_sqft': parcels['lot_area_sqft'].values, 'land_value': parcels['land_value'].values,
                     'land_use': parcels['land_use'].values, 'block_group': parcels['block_group'].values,
                     'units_source': raw['units_source'].values, 'yb_source': raw['yb_source'].values})
proj = bt.projects.merge(info.drop_duplicates('parcel_id'), on='parcel_id', how='left')
rent = result.parcels.drop_duplicates('parcel_id').set_index('parcel_id')['rent_per_unit_month']
proj['rent'] = proj['parcel_id'].map(rent).round()
proj.to_csv('outputs/backtest_projects_detail.csv', index=False)
print(proj['exclude_reason'].fillna('candidate').value_counts())
print(proj.groupby('zone_code').agg(n=('actual_units', 'size'), units=('actual_units', 'sum'),
                                    feasible=('feasible_baseline', 'sum'), feasible_low=('feasible_baseline_low_cost', 'sum')))
proj.sort_values('roc_baseline')
""")
code("""
# Recent 5+ unit projects left out of the recall test (exempt, subsidized, not housing)
from lvtbuild.backtest import recent_projects
rp = recent_projects(parcels, config.year, 10, 5)
left = (rp['is_exempt'].fillna(False).astype(bool) | rp['is_subsidized'].fillna(False).astype(bool)
        | rp['property_category'].astype('string').str.contains('Non-housing', na=False))
rp.loc[left, ['parcel_id', 'zone_code', 'year_built', 'existing_units', 'land_use', 'property_category', 'is_exempt', 'is_subsidized']]
""")
code("""
# Today's candidates and the newly feasible parcels
cand = result.parcels[result.parcels['candidate']]
print(cand[['roc_baseline', 'roc_policy', 'roc_baseline_low_cost', 'roc_policy_low_cost']].describe().round(4))
nf = result.parcels[result.parcels['newly_feasible'].astype(bool)]
print(nf.groupby('zone_code').agg(parcels=('parcel_id', 'size'), units=('units', 'sum')))
nf.sort_values('units', ascending=False)[['parcel_id', 'zone_code', 'lot_area_sqft', 'land_value', 'improvement_value',
    'property_category', 'prototype', 'units', 'rent_per_unit_month', 'roc_baseline', 'roc_policy']].head(15)
""")
code("""
# Census Building Permits Survey: 5+ unit units permitted in Charlottesville, VA, 2014-2025
bps = []
for y in range(2014, 2026):
    f = DATA / 'bps' / f'so{y}a.txt'
    if not f.exists():
        f.parent.mkdir(exist_ok=True)
        f.write_bytes(requests.get(f'https://www2.census.gov/econ/bps/Place/South%20Region/so{y}a.txt', timeout=60).content)
    for line in f.read_text(encoding='latin-1').splitlines():
        q = line.split(',')
        if len(q) > 28 and q[0] == str(y) and q[1] == '51' and q[16].strip() == 'Charlottesville':
            bps.append({'year': y, 'bldgs_5plus': int(q[26]), 'units_5plus': int(q[27])})
bps = pd.DataFrame(bps).set_index('year')
built = proj.groupby('year_built')['actual_units'].agg(['size', 'sum']).rename(columns={'size': 'projects_built', 'sum': 'units_built'})
cmp_ = bps.join(built, how='left')
cmp_.to_csv('outputs/backtest_bps_compare.csv')
print(cmp_)
print('BPS 5+ units permitted 2016-2025:', int(bps.loc[2016:2025, 'units_5plus'].sum()),
      '| 2014-2023:', int(bps.loc[2014:2023, 'units_5plus'].sum()),
      '| assessor units built 2016-2025:', int(proj['actual_units'].sum()))
""")

nb = nbf.v4.new_notebook()
nb['cells'] = cells
nb['metadata'] = {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'}}
nbf.write(nb, 'model.ipynb')
print('wrote model.ipynb with', len(cells), 'cells')
