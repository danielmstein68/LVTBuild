"""Cost channel pro forma: return on cost before and after the tax shift.

Follows the RAND impact-fee method (Liu & Ward 2026). The tax shift enters in
two places:

1. The property tax line in NOI: the building is taxed at the improvement
   millage and the land at the land millage, instead of one uniform rate.
2. The land line in total development cost: land prices fall by theta times
   the present value of the extra annual land tax.

Millage is per $1,000 of value, matching LVTShift's standard export
(`land_millage`, `improvement_millage`).

Modeling choices worth knowing:
- The new building's assessed value is its hard + soft cost.
- The land tax is levied on today's assessed land value in both runs, as in
  LVTShift; capitalization changes what the developer pays, not the tax base.
- Rents are today's market rents in both runs. Pass-through to renters is an
  outcome of new supply, not an input to feasibility.
"""

from dataclasses import dataclass

from .assumptions import DEFAULT, Assumptions


@dataclass(frozen=True)
class TaxRates:
    """Millage rates per $1,000 of value."""

    current: float
    """Today's uniform rate on land and buildings."""
    land: float
    """Land rate under the reform (LVTShift `land_millage`)."""
    improvement: float
    """Building rate under the reform (LVTShift `improvement_millage`)."""


def hard_cost_per_sqft(
    base: float,
    wage_index: float = 1.0,
    union_factor: float = 1.0,
    a: Assumptions = DEFAULT,
) -> float:
    """National base cost scaled by local wages on the labor share only.

    hard = base x (labor_share x wage_index + (1 - labor_share)) x union_factor
    """
    return base * (a.labor_share * wage_index + (1 - a.labor_share)) * union_factor


def annual_property_tax(
    land_value: float,
    building_value: float,
    land_millage: float,
    improvement_millage: float,
) -> float:
    return (land_value * land_millage + building_value * improvement_millage) / 1000.0


def capitalized_land_value(
    land_value: float,
    delta_land_tax: float,
    theta: float,
    cap_rate: float,
) -> float:
    """Land price after the shift: land - theta x (delta annual land tax / r).

    Floored at zero. At theta = 0 the price is unchanged; at theta = 1 the buyer
    is fully compensated for the higher land tax.
    """
    if cap_rate <= 0:
        raise ValueError("cap_rate must be positive")
    return max(0.0, land_value - theta * delta_land_tax / cap_rate)


def total_development_cost(
    hard_psf: float,
    gross_sqft: float,
    land_cost: float,
    parking_spaces: float = 0.0,
    cost_per_space: float = 0.0,
    demolition: float = 0.0,
    impact_fees: float = 0.0,
    a: Assumptions = DEFAULT,
) -> float:
    hard = hard_psf * gross_sqft
    return (
        hard
        + a.soft_cost_share * hard
        + parking_spaces * cost_per_space
        + demolition
        + land_cost
        + impact_fees
    )


def net_operating_income(
    rent_per_unit_month: float,
    units: int,
    property_tax: float,
    a: Assumptions = DEFAULT,
) -> float:
    """Gross rent less vacancy, operating expenses, then property tax."""
    gross = rent_per_unit_month * units * 12
    return gross * (1 - a.vacancy) * (1 - a.opex_share) - property_tax


@dataclass(frozen=True)
class ProjectResult:
    roc_baseline: float
    roc_policy: float
    tdc_baseline: float
    tdc_policy: float
    tax_baseline: float
    tax_policy: float
    feasible_baseline: bool
    feasible_policy: bool

    @property
    def newly_feasible(self) -> bool:
        return self.feasible_policy and not self.feasible_baseline


def evaluate_project(
    *,
    land_value: float,
    gross_sqft: float,
    units: int,
    rent_per_unit_month: float,
    hard_psf: float,
    rates: TaxRates,
    parking_spaces: float = 0.0,
    cost_per_space: float = 0.0,
    demolition: float = 0.0,
    impact_fees: float = 0.0,
    a: Assumptions = DEFAULT,
) -> ProjectResult:
    """Return on cost for one project under current taxes and under the reform."""
    hard = hard_psf * gross_sqft
    building_value = hard * (1 + a.soft_cost_share)

    def tdc(land_cost: float) -> float:
        return total_development_cost(
            hard_psf, gross_sqft, land_cost,
            parking_spaces, cost_per_space, demolition, impact_fees, a,
        )

    # Baseline: one rate on everything, land at today's value.
    tax_base = annual_property_tax(land_value, building_value, rates.current, rates.current)
    tdc_base = tdc(land_value)
    roc_base = net_operating_income(rent_per_unit_month, units, tax_base, a) / tdc_base

    # Reform: split rates, land price capitalizes the extra land tax.
    tax_pol = annual_property_tax(land_value, building_value, rates.land, rates.improvement)
    delta_land_tax = land_value * (rates.land - rates.current) / 1000.0
    land_cost = capitalized_land_value(land_value, delta_land_tax, a.theta, a.cap_rate)
    tdc_pol = tdc(land_cost)
    roc_pol = net_operating_income(rent_per_unit_month, units, tax_pol, a) / tdc_pol

    return ProjectResult(
        roc_baseline=roc_base,
        roc_policy=roc_pol,
        tdc_baseline=tdc_base,
        tdc_policy=tdc_pol,
        tax_baseline=tax_base,
        tax_policy=tax_pol,
        feasible_baseline=roc_base >= a.roc_threshold,
        feasible_policy=roc_pol >= a.roc_threshold,
    )
