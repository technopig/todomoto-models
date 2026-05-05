from dataclasses import dataclass, field
from typing import Literal


@dataclass
class MechanicHours:
    name: str  # "Senior 1", "Senior 2", "Junior"
    role: Literal["senior", "junior"]
    billable_hours: float
    wrenching_clock_hours: float
    admin_hours: float

    @property
    def efficiency(self) -> float:
        return (
            self.billable_hours / self.wrenching_clock_hours
            if self.wrenching_clock_hours > 0
            else 0.0
        )

    @property
    def total_clock_hours(self) -> float:
        return self.wrenching_clock_hours + self.admin_hours


@dataclass
class ShopWeek:
    total_revenue: float
    shop_expenses: float
    mechanics: list[MechanicHours]

    @property
    def distributable(self) -> float:
        return max(0.0, self.total_revenue - self.shop_expenses)

    @property
    def total_billable_hours(self) -> float:
        return sum(m.billable_hours for m in self.mechanics)

    @property
    def total_admin_hours(self) -> float:
        return sum(m.admin_hours for m in self.mechanics)


@dataclass
class PayResult:
    model_name: str
    pays: dict[str, float]  # {"Senior 1": 820.0, ...}
    retained: float
    notes: list[str] = field(default_factory=list)


@dataclass
class ModelBParams:
    alpha: float
    beta: float


@dataclass
class ModelCParams:
    base_draw: float


@dataclass
class ModelDParams:
    base_draw: float
    alpha: float
    beta: float


def model_a_pure_billable(week: ShopWeek) -> PayResult:
    """Pure billable hours split. Admin earns nothing."""
    distributable = week.distributable
    total_billable = week.total_billable_hours
    notes = []

    if total_billable == 0:
        # Fallback: all admin week, split equally
        per_person = distributable / 3
        pays = {m.name: per_person for m in week.mechanics}
        notes.append("No billable hours this week — split equally as fallback")
    else:
        pays = {}
        for mechanic in week.mechanics:
            share = (mechanic.billable_hours / total_billable) * distributable
            pays[mechanic.name] = share

    retained = distributable - sum(pays.values())
    return PayResult(model_name="Model A", pays=pays, retained=retained, notes=notes)


def model_b_hourly_rate(week: ShopWeek) -> PayResult:
    """Simple hourly: total distributable / total hours worked (all hours treated equally)."""
    distributable = week.distributable
    notes = []

    # Total hours = wrenching_clock_hours + admin_hours (all hours count the same)
    total_hours = sum(m.total_clock_hours for m in week.mechanics)

    if total_hours == 0:
        per_person = distributable / 3
        pays = {m.name: per_person for m in week.mechanics}
        notes.append("No hours logged — split equally")
    else:
        hourly_rate = distributable / total_hours
        pays = {}
        for mechanic in week.mechanics:
            pay = mechanic.total_clock_hours * hourly_rate
            pays[mechanic.name] = pay

    retained = max(0.0, distributable - sum(pays.values()))
    return PayResult(model_name="Model B", pays=pays, retained=retained, notes=notes)


def model_c_billable_admin_split(
    week: ShopWeek, params: ModelBParams
) -> PayResult:
    """Billable + Admin split with configurable alpha/beta."""
    distributable = week.distributable
    total_billable = week.total_billable_hours
    total_admin = week.total_admin_hours
    notes = []

    alpha = min(params.alpha, 1.0)
    beta = min(params.beta, 1.0 - alpha)

    billable_pool = alpha * distributable
    admin_pool = beta * distributable

    pays = {}

    # Billable portion
    if total_billable == 0:
        billable_per_person = billable_pool / 3
        for mechanic in week.mechanics:
            pays[mechanic.name] = billable_per_person
        notes.append("No billable hours — billable pool split equally")
    else:
        for mechanic in week.mechanics:
            pays[mechanic.name] = (
                mechanic.billable_hours / total_billable
            ) * billable_pool

    # Admin portion
    if total_admin == 0:
        admin_per_person = admin_pool / 3
        for mechanic in week.mechanics:
            pays[mechanic.name] += admin_per_person
        notes.append("No admin hours — admin pool split equally")
    else:
        for mechanic in week.mechanics:
            pays[mechanic.name] += (
                mechanic.admin_hours / total_admin
            ) * admin_pool

    retained = max(0.0, distributable - sum(pays.values()))
    return PayResult(model_name="Model C", pays=pays, retained=retained, notes=notes)


def model_d_base_plus_billable(week: ShopWeek, params: ModelCParams) -> PayResult:
    """Base draw + bonus split by billable hours."""
    distributable = week.distributable
    total_billable = week.total_billable_hours
    notes = []

    # Cap base draws
    max_base = distributable / 3
    actual_base = min(params.base_draw, max_base)

    if actual_base < params.base_draw:
        notes.append(
            f"Base draw capped at ${actual_base:.2f} (would exceed distributable)"
        )

    total_bases = actual_base * 3
    bonus_pool = max(0.0, distributable - total_bases)

    pays = {}

    # Everyone gets their base
    for mechanic in week.mechanics:
        pays[mechanic.name] = actual_base

    # Bonus splits by billable hours
    if total_billable == 0:
        bonus_per_person = bonus_pool / 3
        for mechanic in week.mechanics:
            pays[mechanic.name] += bonus_per_person
        notes.append("No billable hours — bonus pool split equally")
    else:
        for mechanic in week.mechanics:
            bonus = (mechanic.billable_hours / total_billable) * bonus_pool
            pays[mechanic.name] += bonus

    retained = max(0.0, distributable - sum(pays.values()))
    return PayResult(model_name="Model D", pays=pays, retained=retained, notes=notes)


def model_e_base_plus_split(week: ShopWeek, params: ModelDParams) -> PayResult:
    """Base draw + bonus split by billable and admin hours."""
    distributable = week.distributable
    total_billable = week.total_billable_hours
    total_admin = week.total_admin_hours
    notes = []

    # Cap base draws
    max_base = distributable / 3
    actual_base = min(params.base_draw, max_base)

    if actual_base < params.base_draw:
        notes.append(
            f"Base draw capped at ${actual_base:.2f} (would exceed distributable)"
        )

    total_bases = actual_base * 3
    bonus_pool = max(0.0, distributable - total_bases)

    alpha = min(params.alpha, 1.0)
    beta = min(params.beta, 1.0 - alpha)

    billable_bonus_pool = alpha * bonus_pool
    admin_bonus_pool = beta * bonus_pool

    pays = {}

    # Everyone gets their base
    for mechanic in week.mechanics:
        pays[mechanic.name] = actual_base

    # Billable bonus portion
    if total_billable == 0:
        billable_bonus_per_person = billable_bonus_pool / 3
        for mechanic in week.mechanics:
            pays[mechanic.name] += billable_bonus_per_person
        notes.append("No billable hours — billable bonus split equally")
    else:
        for mechanic in week.mechanics:
            bonus = (mechanic.billable_hours / total_billable) * billable_bonus_pool
            pays[mechanic.name] += bonus

    # Admin bonus portion
    if total_admin == 0:
        admin_bonus_per_person = admin_bonus_pool / 3
        for mechanic in week.mechanics:
            pays[mechanic.name] += admin_bonus_per_person
        notes.append("No admin hours — admin bonus split equally")
    else:
        for mechanic in week.mechanics:
            bonus = (mechanic.admin_hours / total_admin) * admin_bonus_pool
            pays[mechanic.name] += bonus

    retained = max(0.0, distributable - sum(pays.values()))
    return PayResult(model_name="Model E", pays=pays, retained=retained, notes=notes)


def model_f_equal_split(week: ShopWeek, ownership_shares: dict[str, float] | None = None) -> PayResult:
    """Equal split by ownership (default 1/3 each)."""
    distributable = week.distributable
    notes = []

    if ownership_shares is None:
        ownership_shares = {m.name: 1 / 3 for m in week.mechanics}

    pays = {name: distributable * share for name, share in ownership_shares.items()}

    retained = max(0.0, distributable - sum(pays.values()))
    return PayResult(model_name="Model F", pays=pays, retained=retained, notes=notes)


