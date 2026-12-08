"""Fixed pro forma assumptions.

These are not user knobs. The only user-facing sliders are the capitalization
share (theta), the feasibility threshold, and the land release scenario.
Every default below carries its source so a methods writeup can cite it.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Assumptions:
    # Costs
    soft_cost_share: float = 0.35
    """Soft costs as a share of hard cost. RAND (Liu & Ward 2026)."""

    labor_share: float = 0.45
    """Share of hard cost that is labor and scales with local wages; materials held flat.
    Chosen value; see design doc section 10."""

    cost_band: float = 0.15
    """Hard costs are run at +/- this share to report a range."""

    # Operations
    vacancy: float = 0.05
    """Vacancy and collection loss. RAND (Liu & Ward 2026)."""

    opex_share: float = 0.27
    """Operating expenses, excluding property tax, as a share of rent-only effective
    gross income. NAA Survey of Operating Income & Expenses, 2020 (p.7) and 2021 (p.6),
    market-rate properties: 26.6-27.2%. (RAND's 35% excludes property tax too, but is
    unsourced; see data/defaults/fix_round_research.md.)"""

    other_income_share: float = 0.06
    """Other income (parking, pet, amenity fees) as a share of gross potential rent.
    NAA 2020 (p.4): 6-8% for new garden properties; low end used."""

    # Building
    efficiency: float = 0.82
    """Rentable / gross floor area. Standard practice, range 0.80-0.85."""

    unit_size_sqft: float = 800.0
    """Average net unit size. Standard practice, range 700-900."""

    # Exit stairs (see prototypes.fit_prototype)
    single_stair_max_stories: int = 3
    single_stair_max_units_per_story: int = 4
    """A building may have a single exit stair only up to 3 stories with at most 4
    dwelling units per story (sprinklered Group R-2). Minnesota Rules 1305.1006 subp. 5
    (Minnesota State Building Code, 2018 IBC as amended 2020), IBC section 1006.3.3 and
    Table 1006.3.3(1). Larger buildings need two stairs. A 4-story single-stair amendment
    is slated for the 2026 Minnesota Building Code but is not in the published rules
    (docs/minnesota_development_law.md)."""

    second_stair_sqft: float = 194.0
    """Floor area per story taken by a second exit stair: about 18 m2 of extra core.
    Tall Buildings Media, "Second stairs: understanding the impact on tall building
    design" (London residential study). `efficiency` (0.82) describes the usual
    two-stair building; a single-stair building gets this area back as rentable floor:
    efficiency + second_stair_sqft / floor plate. On a 4-unit floor (about 3,900 sq ft)
    that is +5 points, in line with the CMHC Housing Supply Challenge single-stair
    prototypes (+4.0% on a 40 ft lot, +6.3% on a 50 ft lot, singlestair.ca) and Harvard
    JCHS (+9% on a Boston plan)."""

    single_stair_max_efficiency: float = 0.90
    """Ceiling on a single-stair building's efficiency, so very small floor plates
    (where 194 sq ft is a large share) don't get implausible gains. Chosen value."""

    # Feasibility
    roc_threshold: float = 0.06
    """Return on cost needed to build when no cap rate is known. Each city's threshold is
    its cap rate + `roc_spread`. Not a slider: the headline uses the conversion curve,
    where moving the threshold only shifts every margin, which the level absorbs. It
    still marks "feasible" in reports and picks among options (best_option)."""

    roc_spread: float = 0.01
    """Development spread over the local cap rate. Terner Center Making It Pencil 2019
    (p.9) and 2023 (pp.7, 15); AvalonBay Q4 2019 and Q4 2025 calls: 0.5-2.0 points,
    about 1.0 typical."""

    # Capitalization (slider)
    theta: float = 0.5
    """Share of the extra land tax's present value that comes off land prices.
    Contested in the literature (0 to 1). User slider."""

    cap_rate: float = 0.055
    """Discount rate r used to capitalize the tax change, and the base of the
    feasibility threshold. Default only; each city config sets a sourced Class A /
    new-construction multifamily cap rate for its metro (not an all-class average)."""

    # Candidate screen
    recent_construction_years: int = 15
    """Parcels built within this many years are not candidates. Chosen value."""

    underbuilt_share: float = 0.5
    """A parcel is underbuilt if its existing units are below this share of what
    the tallest fitting prototype holds. Chosen value."""

    max_improvement_to_land: float = 1.5
    """Where existing units are unknown: underbuilt if improvement value is below
    this multiple of land value. Measured on the metro panel (2021-2025 rolls, parcels in
    apartment zones, cities/metro/outputs/lost_events.json): parcels whose building was
    worth 1-1.5x their land got a new 5+ unit permit at 0.84 per 1,000 a year, above the
    candidate average (about 0.55); at 1.5-2x the rate fell to 0.16, and above 3x to
    0.07-0.15. So 1.5 keeps the redevelopment sites the old cutoff (1.0) left out and
    stops where building on them becomes rare."""

    parking_cost_per_space: float = 33_300.0
    """Structured parking, national median per space. WGI 2026 Parking Structure Cost
    Outlook, via BD+C (Sept 4, 2026). Low-rise buildings park on the surface instead
    when the lot has room (see prototypes.with_parking)."""

    surface_parking_cost_per_space: float = 10_000.0
    """Surface parking per space, urban, 2022 dollars. VTPI, Comprehensive Parking
    Supply, Cost and Pricing Analysis (Apr 2026), Table 11 p.21."""

    surface_parking_sqft_per_space: float = 330.0
    """Lot area per surface space including aisles. VTPI (Apr 2026) p.15 (range 250-350)."""

    rent_index_bounds: tuple[float, float] = (0.9, 1.25)
    """Neighborhood rent = city new-build rent x (block-group median / city median),
    clipped to these bounds. The lower bound is 0.9 because a new building's rent is
    set mostly by new-building competition, not by the older stock around it; the
    backtest (round 2, tuning cities) showed 0.7 underpriced new buildings in
    lower-rent neighborhoods. The upper bound is 1.25 because the city figure is
    already a new-build rent (ZORI x 1.10); at 1.5, high-rent and student areas drove
    most newly feasible parcels (final run: 68% in St. Paul). Chosen value."""

    zip_rent_index_bounds: tuple[float, float] = (0.75, 1.5)
    """Neighborhood rent = city new-build rent x (ZIP ZORI / city average ZORI),
    clipped to these bounds. Wider than the block-group bounds because ZORI is
    already a rent on listed units, close to what a new building competes with.
    The clip only guards against thin-sample ZIPs: across the ten backtest cities
    (Oct 2026 ZORI) candidate parcels' index ran 0.75-1.25 (10th-90th percentile);
    the top clip touched 0-6% of candidates per city, the bottom 0-11%. Chosen value."""

    rent_calibration_share: float = 0.5
    """Rent level calibration: the city's new-build rent is scaled so that this share
    of its recent market-rate projects, re-run as vacant lots at base cost under
    today's taxes, clear the threshold. They were built, so they penciled; 0.5 puts
    the typical recent project at the margin, leaving room for projects that
    needed land bought cheaply years ago or other advantages the model can't see.
    The factor absorbs errors in rent, cost and cap rate together, so today's
    margin matches the city's revealed building; the reform's effect still comes
    from the tax change alone. Chosen value."""

    rent_calibration_min_projects: int = 5
    """Fewest recent projects (that fit the zoning rules) needed to calibrate the
    rent level; with fewer, the Zillow-based rent is used as is. Chosen value."""

    rent_factor_bounds: tuple[float, float] = (0.5, 2.0)
    """Calibrated rent factor is kept within these bounds; hitting one is flagged in
    the summary, since it means costs, cap rate or the project data are badly off.
    Chosen value."""

    subsidized_affordable_share: float = 0.5
    """A recent project counts as income-restricted, not market-rate, when at least this
    share of its value is on the affordable tax class (Minnesota 4d; parcel column
    `affordable_share`). In Minneapolis and St. Paul permits 2016-2025 the share is
    nearly all-or-nothing: buildings are either almost wholly 4d (LIHTC and similar) or
    under 25% 4d (market-rate buildings with some 4d units), so the cut only needs to
    split those two groups. Projects in TIF districts count as market-rate. Chosen value."""

    demolition_cost: float = 0.0
    """Flat demolition cost per parcel with a building. Unsourced placeholder (0)."""

    # Units per year: conversion curve (see conversion.py)
    conversion_slope: float = 0.168
    """Shared slope of the conversion curve: log change in a parcel's yearly chance of
    being built per percentage point of margin, holding vacancy, project size and land
    value per square foot fixed (0.168: each extra point makes building about 1.18x as
    likely). Fitted on the whole seven-county Twin Cities metro (lvtbuild.metro,
    cities/metro/fit_slope.py): one observation per candidate parcel per year,
    2021-2025, priced on that year's Met Council parcel roll, built = a new market-rate
    5+ unit permit that year; city and year terms; errors clustered by parcel. 275,499
    parcel-years in the 47 cities with building, 152 built (vacant public land included
    with its own term, and the 1.5x underbuilt cutoff); priced with the Twin Cities hard
    costs (data/twin_cities/base_costs.csv). Out of sample (fit on early years, predict
    later permits) the evidence is mixed: margin helps predict 2024-2025 from 2021-2023
    but not 2023-2025 from 2021-2022 (cities/metro/accuracy_tests.md). Without the land-value term
    the slope is -0.02 (0.14): free rent data can't tell one block from the next, so the
    margin counted expensive (sought-after) land only as a cost
    (cities/metro/investigation.md). Earlier four-city pool of time backtests: 0.12
    (0.086). Refit with `python fit_slope.py --refit` in cities/metro."""

    conversion_slope_se: float = 0.103
    """Standard error of the shared slope (metro fit, clustered by parcel)."""

    conversion_slope_between_city_sd: float = 0.15
    """How much the true slope varies between cities (per point of margin). Not
    estimated: the metro fit has one slope, and splitting it is too noisy to tell (the
    two core cities differ from the suburbs by -0.04, se 0.22). 0.15 is a chosen floor
    carried over from the multi-city pool; it widens the range for a city without its
    own estimate (conversion.blended_se). Minneapolis and St. Paul are in the fitted
    sample, so a case could be made for 0."""

    conversion_vacant: float = 1.96
    """Shared conversion-curve term for vacant lots: log chance, vacant vs with a building
    (1.96: about 7x as likely). Metro fit, se 0.20. (Four-city pool before: 0.80.)"""

    conversion_log_size: float = 0.81
    """Shared conversion-curve term per log of the net new units the model fits on the lot
    (a lot holding twice the units is about 1.75x as likely to be built). Metro fit,
    se 0.05. (Four-city pool before: 0.48.)"""

    conversion_log_land_psf: float = 0.63
    """Shared conversion-curve term per log of assessed land value per square foot of lot:
    how sought-after the location is (twice the land value a foot, about 1.55x as likely
    to be built). Metro fit, se 0.08. Held at today's land value in both runs. (The fit's
    public-land term, -0.78, se 0.41, isn't used by the city runs, which leave exempt
    land out.)"""

    conversion_margin_bounds: tuple[float, float] = (-6.0, 4.0)
    """Margins (points of return on cost above the threshold) are clipped to these
    bounds before the curve is applied, so the exponential curve isn't extrapolated
    far beyond where building was observed. Chosen value."""

    recent_pace_years: int = 2
    """Years of recent building behind the summary's second, labeled estimate "at today's
    market". The headline is set to the city's pace over the last ten years (a normal
    market); permits in both cities fell sharply after 2022 (Minneapolis: 2,343 market-rate
    units a year in 2016-2022, 90 in 2024-2025), so the summary also shows the same curve
    set to the last two years' pace. The headline scales exactly with the pace, so the
    second estimate is the headline x (recent pace / ten-year pace). Chosen value."""

    responsiveness: float = 1.0
    """User slider: multiplies the conversion slope. Above 1, building responds more
    sharply to how well projects pencil (so the reform's effect is larger); below 1,
    less. The level is re-set after scaling, so today's pace is unchanged."""

    split_rate_effect_pp_per_decade: float | None = 5.0
    """Ceiling on extra housing-unit growth at a 4:1 land:building ratio, in percentage
    points per decade. Scaled by (ratio - 1) / 3 for other ratios (see flow.py).
    Banzhaf & Lavery, "How 'Smart' is the Split-Rate Property Tax?", Lincoln Institute
    WP08HB1 (2008), Table 4: split-rate dummy 0.054 / 0.051 (about 5 points per decade
    for the average split-rate city, ratio about 4:1, p.10). Their ratio model gives
    0.0063 per unit of ratio (about 2 points at 4:1), so 5 points is a ceiling, not a
    point estimate. Published as J. Urban Econ. 67(2), 2010. None = report uncapped."""

    split_rate_reference_ratio: float = 4.0
    """Land:building ratio of the average split-rate city in Banzhaf & Lavery (p.10)."""


DEFAULT = Assumptions()
