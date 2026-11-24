"""Cost channel pro forma: return on cost before and after the tax shift.

Follows the RAND impact-fee method (Liu & Ward 2026). The tax shift enters in
two places:

1. The property tax line in NOI: the new building is taxed under the current
   system in one run and under the split-rate reform in the other
   (`lvtbuild.taxes`, including any cap).
2. The acquisition cost: the parcel's price changes by theta times the present
   value of the change in the tax on the parcel as it stands today. For a
   vacant lot that is the extra land tax; for a lot with a building, the
   building's tax cut offsets part of it.

Acquisition cost is land plus the existing building's value plus demolition,
not land alone, so working buildings aren't bought for the price of their dirt.

Modeling choices worth knowing:
- The new building is assessed at `assessed_to_cost` x its hard + soft cost
  (measured per city from recent buildings; assessors rarely value new
  apartments at full cost), less any abatement share.
- Taxes are levied on today's assessed land value in both runs, as in
  LVTShift; capitalization changes what the developer pays, not the tax base.
- Rents are today's market rents in both runs. Pass-through to renters is an
  outcome of new supply, not an input to feasibility.
"""

from dataclasses import dataclass

from .assumptions import DEFAULT, Assumptions
from .taxes import TaxSystem, current_tax, reform_tax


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


def acquisition_cost(
    land_value: float,
    existing_improvement_value: float,
    delta_parcel_tax: float,
    theta: float,
    cap_rate: float,
) -> float:
    """Price of the parcel as it stands: land + building - theta x (delta annual tax / r).

    Floored at zero. At theta = 0 the price is unchanged; at theta = 1 the buyer
    is fully compensated for the change in the parcel's tax.
    """
    if cap_rate <= 0:
        raise ValueError("cap_rate must be positive")
    return max(0.0, land_value + existing_improvement_value - theta * delta_parcel_tax / cap_rate)


def total_development_cost(
    hard_psf: float,
    gross_sqft: float,
    acquisition: float,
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
        + acquisition
        + impact_fees
    )


def net_operating_income(
    rent_per_unit_month: float,
    units: int,
    property_tax: float,
    a: Assumptions = DEFAULT,
) -> float:
    """Rent less vacancy and operating expenses, plus other income, less property tax.

    NOI = GPR x (1 - vacancy) x (1 - opex) + GPR x other income - tax
    """
    gpr = rent_per_unit_month * units * 12
    return gpr * (1 - a.vacancy) * (1 - a.opex_share) + gpr * a.other_income_share - property_tax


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
    taxes: TaxSystem,
    existing_improvement_value: float = 0.0,
    demolition: float = 0.0,
    parking_spaces: float = 0.0,
    cost_per_space: float = 0.0,
    impact_fees: float = 0.0,
    assessed_to_cost: float = 1.0,
    abatement_share: float = 0.0,
    new_building_class=None,
    parcel_class=None,
    a: Assumptions = DEFAULT,
) -> ProjectResult:
    """Return on cost for one project under current taxes and under the reform.

    `assessed_to_cost`: assessed value of a new building / its development cost.
    `abatement_share`: average share of the building's tax abated (0 = none).
    `new_building_class` / `parcel_class`: tax classes of the finished building
    and of the parcel as it stands today (see `lvtbuild.taxes`).
    """
    hard = hard_psf * gross_sqft
    building_value = hard * (1 + a.soft_cost_share) * assessed_to_cost

    def tdc(acq: float) -> float:
        return total_development_cost(
            hard_psf, gross_sqft, acq,
            parking_spaces, cost_per_space, demolition, impact_fees, a,
        )

    def abated(tax_fn) -> float:
        # The abatement removes a share of the tax due on the building, after any
        # cap; it doesn't lower the value the cap is measured against.
        full = float(tax_fn(land_value, building_value, taxes, new_building_class))
        land_only = float(tax_fn(land_value, 0.0, taxes, new_building_class))
        return full - abatement_share * max(0.0, full - land_only)

    # Baseline: today's taxes, today's price.
    tax_base = abated(current_tax)
    tdc_base = tdc(land_value + existing_improvement_value)
    roc_base = net_operating_income(rent_per_unit_month, units, tax_base, a) / tdc_base

    # Reform: split rates on the new building; the parcel's price capitalizes
    # the change in its tax as it stands today.
    tax_pol = abated(reform_tax)
    delta_parcel_tax = float(
        reform_tax(land_value, existing_improvement_value, taxes, parcel_class)
        - current_tax(land_value, existing_improvement_value, taxes, parcel_class)
    )
    acq = acquisition_cost(land_value, existing_improvement_value, delta_parcel_tax,
                           a.theta, a.cap_rate)
    tdc_pol = tdc(acq)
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
