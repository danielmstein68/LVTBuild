# College Station: data notes, calibration and backtests

**UNREVIEWED.** Test city for the tool. Nothing here was tuned to move the headline.

## Data

- **Parcels:** BCAD 2025 certified parcel shapefile (same file as LVTShift's notebook), 28,104 accounts inside the city limits. Values are BCAD market values (`Land_Val`, `Imprv_Val`; Texas taxes market value).
- **Year built:** BCAD `yr_blt`. For big new buildings it runs 1-2 years ahead of the certificate of occupancy (BCAD values partly built work): The Standard 2016 vs CO Jan 2019, Aspire (711 University) 2016 vs CO Nov 2018, Lark (510 Wellborn) 2016 vs CO Nov 2017, Rev (315 College Main) 2021 vs CO Nov 2023, OTTO (401 First) 2022 vs CO Aug 2024 (COs from the city's "Northgate High Rise Growth" page).
- **Unit counts: BCAD publishes none for apartments.** Searched: the certified shapefile (fields `living_are`, `ImpCnt`, `imprv_unit` = value per sq ft), and the 2025 PACS appraisal export: APPRAISAL_IMPROVEMENT_INFO (type, state code, value), APPRAISAL_IMPROVEMENT_DETAIL (segment type, class, year built, area, value) and APPRAISAL_IMPROVEMENT_DETAIL_ATTR (features: bedrooms, plumbing, roof... recorded for houses, not apartments). The city GIS (parcels, existing land use, new development layers) has no unit counts either, and no free apartment inventory for the city was found.
  - Apartments (state code B1, 183 accounts with floor area) get **model-equivalent units = gross living area / 975.6 sq ft** (the model's 800 sq ft unit / 0.82 efficiency). Same basis as the model's projects, so assessed value per unit, the size cap and the pace are comparable with what the model builds.
  - Check against published counts: conventional apartments come out close (LIHTC Terrace Pines 92 vs 100 units, Huntington 112 vs 120). **By-the-bed student buildings come out about 1.5x their unit counts** (median of 9 Northgate towers 1.51x; range 0.93x OTTO to 2.2x The Rise), because their units average about 3 bedrooms and 1,500 gross sq ft. In bedrooms they are close to 1 model unit per 2 beds.
  - Duplex-fourplex codes get 2-4 units, houses 1. Fraternity/sorority houses (B10) get no count, so they are not counted as apartment projects.
- **Subsidized:** BCAD's LIHTC appraisal neighborhood (`hood_cd = APT-LIHTC`, 8 accounts) or a CHODO exemption. HUD's LIHTC list for the city (7 projects) adds none.
- **Exempt:** `EX-X*` exemptions (LVTShift's rule), including TAMU System housing and public-facility-corporation deals (Texas Essential Housing PFC, 1711 Harvey Mitchell, 2011-2012).
- **Projects:** apartment accounts with the same owner and year built are one project (e.g. 2415 Junction Boys, three accounts).

## Calibration (2026 run)

| Check | Value |
|---|---|
| Market-rate units built per year 2016-2025 (model-equivalent units) | 614 (479 in by-right zones) |
| Census permits, 5+ unit buildings, College Station place, 2016-2025 (BPS annual place files) | 4,998 units = 500 per year (898, 1201, 543, 159, 655, 310, 73, 277, 427, 455) |
| Largest recent project (size cap) | 476 model units: The Standard, 315 Boyett (published: 302 units, 938 beds); a real building |
| Assessed-to-cost | 0.41 (28 projects) |
| Rent factor | 1.11 x the Zillow-based $1,930 ($2,146), from 19 projects; not at a bound |

The pace in model units (614) runs above permits (500) as expected from the ~1.5x student-unit effect: in real units recent building is roughly 400-450 a year, below permits, which also count exempt, LIHTC and university-district buildings and projects still under construction.

## Baseline backtest (outputs/backtest.json)

28 recent market-rate projects: 68% in by-right zones (all of those fit a prototype), 39% pencil at base costs and 68% at low costs; median model/actual units 1.19.

## Backtest over time (outputs/time_test/, `time_test.py`)

- **Earlier roll:** BCAD's November 2019 parcel shapefile (same building fields as today's, no values) joined to the 2019 certified values from BCAD's 2019 appraisal export (APPRAISAL_INFO.TXT). 25,927 accounts inside today's city limits, 25,617 with a 2019 value.
- **Zoning:** `zoning/as_of_2019/` (today's map minus polygons rezoned 2020 or later, which are left out; today's rules marked inferred because the 2019 UDO text could not be found).
- **Result: too little building to test.** 8 market-rate projects (2,351 model units) finished 2019-2025 by BCAD year built; 6 matched to 2019 parcels; 3 were on candidate parcels and none on a parcel the model called feasible in 2019 (125 of 650 candidates were feasible, all barely: 0-1 point). 3 projects sat on parcels rezoned after 2019. No city slope (needs 10 projects on candidate parcels), so nothing was added to `config.yaml`.
- The window is short because BCAD's year built runs ahead of completion and recent building is concentrated in a few very large projects.

## How the tool treats by-the-bed student housing

Not special-cased. A student building enters as its floor area in 800 sq ft model units, at Zillow's all-homes rent per unit (ZIP-scaled; 77840 near campus gets 1.12x the city average), with parking at the per-unit rate recorded in the rules. The rent calibration (1.11) is fitted mostly on student projects, so it absorbs the difference between per-bed rents and per-unit ZORI. The model never builds a 4-bedroom by-the-bed unit, and the parking rule per bedroom is reduced to one value per 800 sq ft unit.
