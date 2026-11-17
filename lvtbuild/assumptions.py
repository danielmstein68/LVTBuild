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

    opex_share: float = 0.35
    """Operating expenses, excluding property tax, as a share of effective gross income.
    RAND (Liu & Ward 2026)."""

    # Building
    efficiency: float = 0.82
    """Rentable / gross floor area. Standard practice, range 0.80-0.85."""

    unit_size_sqft: float = 800.0
    """Average net unit size. Standard practice, range 700-900."""

    # Feasibility (slider)
    roc_threshold: float = 0.06
    """Return on cost needed to build. RAND (Liu & Ward 2026). User slider."""

    # Capitalization (slider)
    theta: float = 0.5
    """Share of the extra land tax's present value that comes off land prices.
    Contested in the literature (0 to 1). User slider."""

    cap_rate: float = 0.055
    """Discount rate r used to capitalize the land tax change.
    Placeholder; replace with a local cap-rate survey value per city."""


DEFAULT = Assumptions()
