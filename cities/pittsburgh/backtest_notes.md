# Pittsburgh backtest notes (2026-11-23)

**Status: stopped at step 2 (parcels).** UNREVIEWED.

## Why
The brief says to stop if the public data has no year built for the buildings that matter. In Pittsburgh's free parcel data, 5+ unit apartment buildings have no year built and no unit count.

- Source: WPRDC Allegheny County Property Assessments, CKAN resource `65855e14-549e-4992-b5be-d629afc676fa` (TAXYEAR 2026, as of 2026-10-30), filtered to MUNICODE 101-132 (City of Pittsburgh).
- `YEARBLT`, `STORIES`, `TOTALROOMS` and `BEDROOMS` are filled only for residential-class cards (single family, 2-4 family, rowhouse, townhouse, condo). Apartment buildings are commercial class, and for them these fields are almost always blank:

| USECODE | Description | City parcels | With YEARBLT | Latest YEARBLT |
|---|---|---|---|---|
| 401 | APART: 5-19 UNITS | 1,296 | 19 | 1950 |
| 402 | APART: 20-39 UNITS | 179 | 2 | 1920 |
| 403 | APART: 40+ UNITS | 210 | 0 | - |
| 404 | RETL/APT'S OVER | 1,427 | 30 | 1984 |

- Unit count: there is no unit field. The use code gives only a size band (5-19 / 20-39 / 40+), so 5+ unit buildings can be told apart, but the exact unit count can't be.
- Spot check: 8 large apartment buildings permitted 2020-2023 (for example 0049E00132000000, a 5-story building with 343 units; 0002L00037000000, 12 stories; 0028F00322000000, a high-rise) all carry USECODE 403 with YEARBLT and STORIES blank.
- In short, the recent projects the backtest needs can't be found from the assessment file. Filling in year built or unit counts would mean guessing.

## Possible substitute (not used; needs a decision)
- WPRDC "PLI Permits" (resource `f4d1177a-f597-4c32-8cbf-7885f56253f6`) has 3,222 + 301 + 1,177 permits marked new construction. Each has `parcel_num` and `issue_date`, but they start 2019-06-03, which is only about 6.5 years, not 10. There is no unit field. Units appear only sometimes, in the free-text `work_description` (e.g. "CONSTRUCTION OF 5 STORY APARTMENT BUILDING WITH 343 UNITS"); many large projects give none. The permit date is a start date, not a completion date.
- Older monthly "PLI Permit Summary" XLSX files (2012-2023, dataset `city-of-pittsburgh-building-permit-summary`) were not inspected. They might carry a unit column.
- Another option is the Allegheny County Real Estate Portal per-parcel pages, which may show commercial building details. That would mean scraping about 1,700 pages, so it wasn't attempted.

## Other facts gathered (for whoever resumes)
- City parcels in the assessment file: 142,395 (MUNICODE 101-132). The zoning setup in `zoning/` is complete (it validated in the Nov 2026 trial). Zones come from a spatial join to PGHWebZoning `zon_new`.
- Assessed values are 2012 base-year values (COUNTY/LOCAL/FAIRMARKET are equal on the sample record). They need a common-level-ratio conversion to market value before use. Not done.
- Pittsburgh taxed land at a higher rate than buildings (a split-rate tax) until 2001, when it went back to a single rate. The exact final ratio wasn't sourced here. A backtest window of 2016-2025 falls entirely under the single rate.
