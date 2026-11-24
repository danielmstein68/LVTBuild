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

    # Feasibility (slider)
    roc_threshold: float = 0.06
    """Return on cost needed to build when no cap rate is known. Each city's threshold is
    its cap rate + `roc_spread` unless the user sets this slider explicitly."""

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

    max_improvement_to_land: float = 1.0
    """Where existing units are unknown: underbuilt if improvement value is below
    this multiple of land value. Chosen value; common underutilization proxy."""

    parking_cost_per_space: float = 33_300.0
    """Structured parking, national median per space. WGI 2026 Parking Structure Cost
    Outlook, via BD+C (Sept 4, 2026). Low-rise buildings park on the surface instead
    when the lot has room (see prototypes.with_parking)."""

    surface_parking_cost_per_space: float = 10_000.0
    """Surface parking per space, urban, 2022 dollars. VTPI, Comprehensive Parking
    Supply, Cost and Pricing Analysis (Apr 2026), Table 11 p.21."""

    surface_parking_sqft_per_space: float = 330.0
    """Lot area per surface space including aisles. VTPI (Apr 2026) p.15 (range 250-350)."""

    rent_index_bounds: tuple[float, float] = (0.9, 1.5)
    """Neighborhood rent = city new-build rent x (block-group median / city median),
    clipped to these bounds. The lower bound is 0.9 because a new building's rent is
    set mostly by new-building competition, not by the older stock around it; the
    backtest (round 2, tuning cities) showed 0.7 underpriced new buildings in
    lower-rent neighborhoods. Chosen value."""

    demolition_cost: float = 0.0
    """Flat demolition cost per parcel with a building. Unsourced placeholder (0)."""

    # Units per year
    build_out_years: int = 10
    """Years over which the newly feasible stock is built. Chosen value; matches the
    per-decade framing of the split-rate evidence."""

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
