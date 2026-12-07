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

## The bill's form: HF 161 / SF 1422 (2025-2026), HF 1342 (2023-2024)

None enacted; HF 161 and SF 1422 stayed in committee, and a reintroduction is reported
for the January 2027 session (MinnPost, November 2026). Each lets a city create a
land-value taxation district by ordinance and reallocate the whole bill of every
taxing jurisdiction in it (including the state general levy and fiscal disparities),
revenue-neutral within the district, by applying **uniform rates to one or more of four
bases** (proposed Minn. Stat. 428A.32): net tax capacity; referendum market value; land
market value; or market value excluding improvements made after a set date. Land and
improvements can be appealed separately (428A.34).

So a district can't impose "land 4x building within each class" literally. The natural
form is a rate on net tax capacity plus a rate on land market value:
tax = a x class rate x (land + building) + b x land. Choosing b = 3 a x (apartment class
rate) gives apartments exactly 4:1; other classes get a different ratio because the land
rate ignores class.

| New apartment, per $1,000 | Within-class 4:1 (the model) | Two-base, apartments 4:1 (the bill) |
|---|---|---|
| Minneapolis land / building | 39.78 / 9.94 | 39.41 / 9.85 |
| St. Paul land / building | 51.69 / 12.92 | 50.96 / 12.74 |

For new apartments the difference is about 1%: the land-weighted average class rate
(Minneapolis 18.63, St. Paul 20.22) is close to the apartment rate. It is larger for
existing homes: under the bill a home's land pays the apartment-level land rate rather
than a homestead-scaled one, so the tax rise on single-family lots, and the fall in
their price, is bigger, which makes redeveloping them somewhat more attractive. The model
keeps the within-class split (LVTShift's); modeling the bill's two-base form exactly is
a follow-up if the 2027 bill keeps these bases.
