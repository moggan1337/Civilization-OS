"""Economy: a Cobb-Douglas production model with capital accumulation.

Output is produced from capital and effective labor, scaled by the total
factor productivity that the technology subsystem supplies::

    Y = A * K^alpha * L^(1 - alpha)

The economy sets factor prices (wages, the return on capital), accumulates
capital from the savings households decided last tick, runs a simple
inflation rule off the demand/supply gap, and books the government's
fiscal balance. Civil unrest acts as a drag on realized output.

Employment itself is *not* decided here — the economy publishes growth and
prices, and the population subsystem reacts by hiring and spending.
"""

from __future__ import annotations

from civos.subsystems.base import Subsystem
from civos.engine.world import World
from civos.utils import clamp, growth_rate, safe_div


class Economy(Subsystem):
    name = "economy"

    def setup(self, world: World) -> None:
        eco = world.economy
        eco.capital_stock = world.param("capital_stock", 3000.0)
        eco.price_level = 1.0
        eco.tax_rate = world.param("tax_rate", 0.25)
        eco.gdp = self._produce(world)
        eco.gdp_per_capita = safe_div(eco.gdp, max(world.population.population, 1))

    def step(self, world: World) -> None:
        eco = world.economy
        pop = world.population
        dt = world.dt

        alpha = world.param("capital_share", 0.35)
        depreciation = world.param("capital_depreciation", 0.06)

        # 1. Capital accumulates from the investment households funded last
        #    tick, net of depreciation.
        eco.capital_stock += (eco.investment - depreciation * eco.capital_stock) * dt
        eco.capital_stock = max(eco.capital_stock, 1.0)

        # 2. Production.
        prev_gdp = eco.gdp
        output = self._produce(world)
        # Civil unrest destroys output and deters activity.
        output *= 1.0 - world.param("unrest_output_drag", 0.4) * world.society.unrest
        eco.gdp = output
        eco.real_growth = growth_rate(output, prev_gdp)
        eco.gdp_per_capita = safe_div(output, max(pop.population, 1))

        # 3. Factor prices from marginal products.
        eco.wage = (1.0 - alpha) * safe_div(output, max(pop.employed, 1))
        eco.interest_rate = clamp(
            alpha * safe_div(output, eco.capital_stock) - depreciation, -0.05, 0.5
        )

        # 4. Inflation from the (lagged) demand/supply gap, with inertia.
        #    Government is assumed to spend what it taxes, so demand follows
        #    the C + I + G identity and the gap stays centered near zero
        #    unless households genuinely over- or under-spend capacity.
        eco.tax_rate = world.param("tax_rate", eco.tax_rate)
        revenue = eco.tax_rate * prev_gdp
        demand = eco.consumption + eco.investment + revenue
        gap = safe_div(demand - prev_gdp, max(prev_gdp, 1.0))
        target = world.param("target_inflation", 0.02)
        sensitivity = world.param("inflation_sensitivity", 0.3)
        eco.inflation = clamp(
            0.7 * eco.inflation + 0.3 * (target + sensitivity * gap), -0.1, 0.4
        )
        eco.price_level *= 1.0 + eco.inflation * dt

        # 5. Government fiscal balance (as a share of GDP).
        govt_spending = world.param("govt_spending_ratio", 0.28) * output
        eco.govt_balance = safe_div(eco.tax_rate * output - govt_spending, output)

    @staticmethod
    def _produce(world: World) -> float:
        """Cobb-Douglas output from current capital, labor and productivity."""
        eco = world.economy
        pop = world.population
        alpha = world.param("capital_share", 0.35)
        effective_labor = max(pop.employed * pop.average_skill, 1.0)
        return eco.productivity * (eco.capital_stock ** alpha) * (
            effective_labor ** (1.0 - alpha)
        )
