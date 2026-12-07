# Check: LVTBuild's reform rates against LVTShift's split

2026-12-07. LVTShift's own function (`lvt.lvt_utils.model_split_rate_tax`) run on the
same county data as its city notebooks, compared with the rates in each LVTBuild summary.

## How each splits the bill

- **LVTShift**: each parcel's tax capacity (market value x Minnesota class rate) is split
  into land and building parts by the building's share of market value; one pair of
  rates (land 4x building) per dollar of tax capacity is solved so total revenue equals
  today's full bill (all jurisdictions, including school referendum levies). TIF parcels
  and parcels with no tax are left out of the solve.
- **LVTBuild** (`taxes.revenue_neutral_factor`): each class's measured bill per $1,000 of
  market value (`config.class_millage`) times one factor f on buildings and 4f on land,
  solved so the sum over taxable parcels is unchanged. TIF parcels are included.

Both make every parcel's reform tax proportional to its class rate x (4 x land + building),
so they agree in structure; they differ in the class rates used and the tax base.

## New apartment building (class 4a), per $1,000 of market value

| | Current | Reform land | Reform building |
|---|---|---|---|
| St. Paul, LVTShift method | 21.20 | 51.61 | 12.90 |
| St. Paul, LVTBuild | 20.97 | 51.69 | 12.92 |
| Minneapolis, LVTShift method | 19.82 | 42.18 | 10.55 |
| Minneapolis, LVTBuild | 18.99 | 39.78 | 9.94 |

- St. Paul: within 0.2%.
- Minneapolis: the revenue-neutral factor is nearly the same (reform building / current:
  0.532 vs 0.523). The gap is the starting rate: LVTShift's is the city-wide bill per
  dollar of tax capacity, which includes the state general levy and fiscal disparities
  that only commercial property pays, so it overstates an apartment's rate; LVTBuild's is
  what new apartments actually pay (median observed bill). On that basis the building
  rate cut is 9.05 per $1,000 (LVTShift method 9.27, 2% more) and the land rate rise 20.79
  (22.36, 7% more).

No change made: LVTBuild's rates are the better ones for apartments, and the split
itself matches. If the reform is legislated as a split of tax-capacity levies only, the
school referendum levies (market-value based, about 1.4 of Minneapolis's 18.99 and 2.8
of St. Paul's 20.97 per $1,000) would stay a flat tax on buildings; neither model does
that today.

Minneapolis tax capacity fields: Hennepin County LAND_PROPERTY layer (NET_TC1-4,
LAND_MV1-4, BLDG_MV1-4, TOT_NET_TAX, TIF_PROJECT_NO), cached in
cities/minneapolis/data/hennepin_tc.parquet. St. Paul: the Ramsey County layer the city
notebook already uses.
