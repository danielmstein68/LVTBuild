"""Builds cities/tulsa/model.ipynb. Run from cities/tulsa: python make_notebook.py"""
from pathlib import Path

import nbformat as nbf

cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip()))  # noqa: E731
code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip()))  # noqa: E731

md("""
# Tulsa, OK: LVTBuild

How much housing a revenue-neutral 4:1 land value tax shift would build in Tulsa, plus a
**baseline backtest** of the model against apartments actually built in the last 10 years.

All inputs are **UNREVIEWED** (see `config.yaml`, `zoning/notes.md`, `backtest_notes.md`).
Raw downloads are made by `fetch_data.py` and cached in `data/`.
""")

md("## 1. Setup")
code("""
import sys; sys.path.insert(0, '../..')
import json, subprocess, zipfile
from pathlib import Path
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
CITY = 'tulsa'
DATA = Path('data')
config, rules, costs = load_config(CITY), load_rules(CITY), load_base_costs()
print(config.current_millage.value, config.reform_ratio.value, len(rules))
""")

md("""
## 2. Load parcels

Three free public sources, joined on the 14-digit parcel number:

| Source | What it gives | Vintage |
|---|---|---|
| INCOG `Parcels_TulsaCo` FeatureServer (same layer as LVTShift's tulsa model) | geometry, land / improvement fair cash value, account type, property type | loaded Nov 2026 |
| City of Tulsa `ResidentialParcels` (assessor extract) | year built, total units, for residential-type accounts incl. many apartment complexes | loaded Feb 2026 |
| Tulsa County Parcels (assessor CAMA extract hosted by Tulsa County Highways) | year built, total units, use code, for every account | loaded Feb 2023 |

The INCOG layer has no year built or unit count, so those come from the two assessor
extracts: the 2026 city extract where it has the parcel, else the 2023 county extract.
Apartments built in 2023-2025 that the assessor books as commercial and that are missing from
the city's residential extract have no year built here (see `backtest_notes.md`).

**Values.** `TotalLandValue` / `TotalImpValue` are the assessor's *fair cash value* (market
value). Oklahoma's 11% assessment ratio is applied only in the tax rate (`config.yaml`:
134.01 mills x 11% = 14.741 per $1,000 of market value), so no conversion of the values is needed.
""")
code("""
if not (DATA / 'incog_parcels.parquet').exists():
    subprocess.run([sys.executable, 'fetch_data.py'], check=True)
inc = gpd.read_parquet(DATA / 'incog_parcels.parquet')
limits = gpd.read_parquet(DATA / 'city_limits.parquet')
print(f'INCOG county parcels: {len(inc):,}')

# Filter to the City of Tulsa limits (parcel's interior point inside the city polygon).
pts = gpd.GeoDataFrame(geometry=inc.geometry.representative_point(), crs=inc.crs)
inside = gpd.sjoin(pts, limits[['geometry']].to_crs(inc.crs), how='inner', predicate='within').index.unique()
gdf = inc.loc[inside].copy()
gdf = gdf[gdf.geometry.notna() & ~gdf.geometry.is_empty]
# Polygons with no ParcelNo carry no assessor record (right-of-way, unlinked shapes).
gdf = gdf[gdf['ParcelNo'].notna()]
gdf['ParcelNo'] = gdf['ParcelNo'].astype('string').str.strip()
print(f'Parcels inside city limits (Tulsa County part): {len(gdf):,}; unique ParcelNo {gdf.ParcelNo.nunique():,}')
""")
code("""
# Assessor extracts: year built and unit counts.
city = pd.read_parquet(DATA / 'city_residential_2026.parquet')
city['ParcelNo'] = city['ParcelNo'].astype('string').str.strip()
city = city.sort_values('UnitsTotal', ascending=False).drop_duplicates('ParcelNo')
tch = pd.read_parquet(DATA / 'tch_cama_2023.parquet')
tch['PARCELNB'] = tch['PARCELNB'].astype('string').str.strip()
tch = tch.sort_values('UNIT_TOTAL', ascending=False).drop_duplicates('PARCELNB')

gdf = gdf.merge(city[['ParcelNo', 'YearBuilt', 'UnitsTotal', 'UseCode', 'BusinessName']].rename(
    columns={'UseCode': 'city_use'}), on='ParcelNo', how='left')
gdf = gdf.merge(tch[['PARCELNB', 'YRBLT', 'UNIT_TOTAL', 'USECODE', 'CDE_OCC', 'BLTASOCCDE', 'BUSINESSNA']].rename(
    columns={'PARCELNB': 'ParcelNo', 'USECODE': 'tch_use'}), on='ParcelNo', how='left')
print('matched to city 2026 extract:', round(gdf.YearBuilt.notna().mean(), 3),
      '| matched to county 2023 extract:', round(gdf.YRBLT.notna().mean(), 3))
""")
code("""
for c in ['TotalLandValue', 'TotalImpValue', 'TotalAcctValue', 'TaxableValue']:
    gdf[c] = pd.to_numeric(gdf[c], errors='coerce').fillna(0).clip(lower=0)
has_bldg = gdf['TotalImpValue'] > 0

# Year built: city 2026 extract first, else county 2023 extract. Blank when no building now.
yb_city = pd.to_numeric(gdf['YearBuilt'], errors='coerce').where(lambda s: s > 1700)
yb_tch = pd.to_numeric(gdf['YRBLT'], errors='coerce').where(lambda s: s > 1700)
gdf['year_built'] = yb_city.fillna(yb_tch).where(has_bldg)

# Units: only meaningful for residential accounts. The county extract's unit fields on
# commercial non-residential accounts count other things (parking spaces, beds, sq ft).
RES_USE = {'Apartments', 'LIHTC', 'MULTI UNIT', 'Section 8', 'Mixed-Use', 'RES', 'Townhome'}
RES_PT = {'Residential', 'Condo', 'Townhouse', 'Duplex', 'Triplex', 'Multiple Unit', 'Mobile Home'}
occ = (gdf['CDE_OCC'].fillna('') + ' ' + gdf['BLTASOCCDE'].fillna('')).str.lower()
senior_apts = gdf['tch_use'].eq('Senior') & occ.str.contains('apartment|senior citizens')
dorm_or_care = occ.str.contains('dormitor|nursing|assisted|elderly|convlsnt|hospital')
is_res = (gdf['PropertyType'].isin(RES_PT) | gdf['tch_use'].isin(RES_USE) | gdf['city_use'].isin(RES_USE)
          | senior_apts) & ~dorm_or_care
u_city = pd.to_numeric(gdf['UnitsTotal'], errors='coerce').where(lambda s: s > 0)
u_tch = pd.to_numeric(gdf['UNIT_TOTAL'], errors='coerce').where(lambda s: s > 0)
units = u_city.fillna(u_tch)
# Single-family style accounts with no unit count are one unit.
one = gdf['PropertyType'].isin({'Residential', 'Condo', 'Townhouse', 'Mobile Home'}) & units.isna()
units = units.mask(one, 1.0)
gdf['existing_units'] = units.where(is_res & has_bldg)
gdf.loc[~has_bldg, 'existing_units'] = 0.0

gdf['is_exempt'] = gdf['AcctType'].fillna('').isin(['Exempt', 'Exempt Com', 'Exempt Res', 'Exempt Ag'])
gdf['is_condo'] = gdf['PropertyType'].fillna('').eq('Condo')

def categorize(pt, at):
    pt, at = (pt or '').strip(), (at or '').strip()
    if pt == 'Residential': return 'Single Family Residential'
    if pt == 'Condo': return 'Condominium'
    if pt == 'Townhouse': return 'Townhome / Rowhouse'
    if pt in ('Duplex', 'Triplex'): return 'Small Multi-Family (2-4 units)'
    if pt == 'Multiple Unit': return 'Large Multi-Family (5+ units)'
    if pt == 'Mobile Home': return 'Other Residential'
    if pt == 'Industrial': return 'Industrial'
    if pt == 'Agricultural' or at in ('Agricultural', 'Comm Ag'): return 'Agricultural'
    if pt == 'Commercial': return 'Large Multi-Family (5+ units)' if at == 'Comm Res' else 'Commercial'
    return 'Other'
gdf['PROPERTY_CATEGORY'] = [categorize(p, a) for p, a in zip(gdf['PropertyType'].fillna(''), gdf['AcctType'].fillna(''))]
gdf.loc[~has_bldg, 'PROPERTY_CATEGORY'] = 'Vacant Land'
# Hotels and care facilities by use code, so the backtest leaves them out.
uses = gdf['UseCode'].fillna('') + '|' + gdf['city_use'].fillna('') + '|' + gdf['tch_use'].fillna('')
gdf.loc[uses.str.contains('Hotel|Motel', regex=True) & has_bldg, 'PROPERTY_CATEGORY'] = 'Hotel / Motel'
gdf.loc[uses.str.contains(r'Senior-AL|Senior-SN|Healthcare', regex=True) & has_bldg, 'PROPERTY_CATEGORY'] = 'Nursing / Assisted Living'

# Subsidized: the assessor's LIHTC and Section 8 use codes (INCOG, city 2026 or county 2023 extract).
# Sitting in a tax increment district is NOT counted: TIF pays for public improvements and does not
# lower the project's own bill, and district membership doesn't show a project was assisted.
gdf['is_subsidized'] = uses.str.contains(r'LIHTC|Section 8', regex=True)

# Project id: the assessor's business (complex) name plus year built, so a complex spread over
# several parcels counts once in the backtest. Only multi-unit accounts are named, and 'PV-<n>'
# codes are ignored: they are plat/valuation-area codes the assessor puts on hundreds of unrelated
# houses, duplexes and townhouses across the city, not complex names. Everything else is its own project.
raw_name = gdf['BusinessName'].fillna(gdf['BUSINESSNA']).astype('string').str.upper().str.strip()
name = raw_name.str.replace(r' *[(].*?[)]', '', regex=True).str.replace(r'[^A-Z0-9 ]', '', regex=True).str.strip()
name = name.where(name.str.len() > 0)
multi_acct = (gdf['existing_units'] >= 2) & ~gdf['PropertyType'].isin(['Residential', 'Condo', 'Mobile Home'])
name = name.where(multi_acct & ~raw_name.str.match(r'^PV-?[0-9]').fillna(False))
yb = gdf['year_built'].astype('Int64').astype('string')
gdf['project_id'] = (name + ' ' + yb).fillna(gdf['ParcelNo'])
print('subsidized parcels:', int(gdf['is_subsidized'].sum()))

gdf['zone_code'] = pd.NA
print(gdf['PROPERTY_CATEGORY'].value_counts().to_string())
""")

md("## 3. Standardize")
code("""
FIELDS = {
    'parcel_id': 'ParcelNo', 'land_value': 'TotalLandValue', 'improvement_value': 'TotalImpValue',
    'land_use': 'PropertyType', 'property_category': 'PROPERTY_CATEGORY', 'year_built': 'year_built',
    'existing_units': 'existing_units', 'is_exempt': 'is_exempt', 'is_condo': 'is_condo',
    'zone_code': 'zone_code', 'project_id': 'project_id', 'is_subsidized': 'is_subsidized',
}
parcels = standardize(gdf, FIELDS)
print(f'{len(parcels):,} parcels')
pd.Series(coverage(parcels)).round(3)
""")

md("""
## 4. Zoning

City of Tulsa `TulsaZoning_OpenData` layer (field `ZONE_TYPE`), joined by the zone under each
parcel's interior point. Rules: `zoning/rules.csv` from the Tulsa Zoning Code as effective
Oct 26, 2026 (UNREVIEWED). PUD and other overlays are not applied.
""")
code("""
zoning = gpd.read_parquet(DATA / 'zoning.parquet')
zoning['ZONE_TYPE'] = zoning['ZONE_TYPE'].astype('string').str.strip()
parcels = join_zoning(parcels, zoning, zone_field='ZONE_TYPE')
mr = match_report(parcels['zone_code'], rules)
print({k: v for k, v in mr.items() if k != 'top_unmatched'}); print(mr['top_unmatched'])
res_comm = ~parcels['property_category'].isin(['Vacant Land', 'Industrial', 'Agricultural', 'Other'])
print('residential+commercial matched share:',
      round(parcels.loc[res_comm, 'zone_code'].isin(set(rules.zone_code)).mean(), 3))
""")
code("""
# zone_codes.csv: every zone code on the map with parcel counts.
counts = parcels['zone_code'].value_counts()
names = rules.set_index('zone_code')['zone_name']
zc = pd.DataFrame({'zone_code': sorted(set(zoning['ZONE_TYPE'].dropna()))})
zc['zone_name'] = zc['zone_code'].map(names)
zc['parcel_count'] = zc['zone_code'].map(counts).fillna(0).astype(int)
zc['in_rules_table'] = zc['zone_code'].isin(set(rules.zone_code))
note = {'RS': 'Not a district in the current code (old symbol on the map); no rules row.',
        'CO-16': 'Not a district symbol in the current code (likely CO with a case suffix); no rules row.'}
zc['status_note'] = zc['zone_code'].map(note).fillna(
    zc['zone_code'].map(rules.set_index('zone_code')['multifamily_allowed']).map(
        lambda v: f'multifamily {v}' if isinstance(v, str) else ''))
zc.sort_values('parcel_count', ascending=False).to_csv('zoning/zone_codes.csv', index=False)
zc.sort_values('parcel_count', ascending=False).head(25)
""")

md("""
## 5. Block groups and rents

Block groups: TIGER 2024 block groups, joined by interior point. Rents: ACS 2020-2024 5-year
B25064 (median gross rent) by block group from the Census table-based summary file (there is no
working Census API key). `lvtbuild.rents.fetch_block_group_rents` caches that file in this
city's `data/acs/` folder (already downloaded there), so nothing is written outside this city's folder.
""")
code("""
bg = gpd.read_file('zip://' + str((DATA / 'acs' / 'tl_2024_40_bg.zip').resolve()))
bg = bg[bg['COUNTYFP'] == '143'][['GEOID', 'geometry']]
pts = gpd.GeoDataFrame(geometry=parcels.geometry.representative_point(), crs=parcels.crs).to_crs(bg.crs)
hit = gpd.sjoin(pts, bg, how='left', predicate='within')
hit = hit[~hit.index.duplicated()]
parcels['block_group'] = hit['GEOID'].astype('string')
print('block group share:', round(parcels['block_group'].notna().mean(), 4))

from lvtbuild.rents import fetch_block_group_rents
bg_rents = fetch_block_group_rents('40143', 2024, cache_dir=DATA / 'acs')
print(f'{bg_rents.notna().sum()} of {len(bg_rents)} Tulsa County block groups have a median rent; '
      f'median {bg_rents.median():.0f}')
""")

md("## 6. Run (reform)")
code("""
result = run_city(parcels, rules, config, costs, bg_rents=bg_rents)
print(result.screen_counts)
print(result.stock)
print({k: (round(v.annual), v.cap, v.cap_binds) for k, v in result.units_per_year.items()})
print('land / improvement millage:', round(result.taxes.land_millage, 3), round(result.taxes.improvement_millage, 3))
print('calibration:', result.calibration)
print({k: (v.method, v.stock, v.uncapped) for k, v in result.units_per_year.items()})
print('baseline stock:', result.baseline_stock)
""")

md("## 7. Outputs")
code("""
write_outputs(result, config, Path('outputs'))
print(Path('outputs/summary.md').read_text(encoding='utf-8'))
""")

md("""
## 8. Backtest

Baseline only (current taxes): do the apartments of 5+ units built in the last 10 years
(year built 2016-2025) sit where the model finds a feasible project, and how does today's
baseline feasible stock compare with units actually built per year?
""")
code("""
from lvtbuild.backtest import backtest
bt = backtest(parcels, rules, config, costs, bg_rents=bg_rents, window_years=10, min_units=5)
Path('outputs').mkdir(exist_ok=True)
json.dump({'recall': bt.recall, 'calibration': bt.calibration}, open('outputs/backtest.json', 'w'), indent=2, default=str)
bt.projects.to_csv('outputs/backtest_projects.csv', index=False)
print(json.dumps({'recall': bt.recall, 'calibration': bt.calibration}, indent=2, default=str))
""")
code("""
# Which option wins at today's sites (best baseline return), and how many recent sites use surface parking.
pick = bt.projects[['parcel_id', 'zone_code', 'actual_units', 'model_units', 'model_prototype',
                    'roc_baseline', 'roc_baseline_low_cost']]
print('threshold:', round(result.assumptions.roc_threshold, 4))
pick.sort_values('roc_baseline', ascending=False).round(4)
""")
code("""
# Context for the spot checks: the recent projects with lot size, block-group rent and source.
p = bt.projects.merge(parcels[['parcel_id', 'lot_area_sqft', 'land_value', 'block_group']].drop_duplicates('parcel_id'),
                      on='parcel_id', how='left')
p.sort_values('actual_units', ascending=False)
""")

nb = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}})
out = Path(__file__).resolve().parent / "model.ipynb"
nbf.write(nb, out)
print("wrote", out)
