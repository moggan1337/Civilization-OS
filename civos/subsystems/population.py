"""Population: the agent-based human-behavior core.

This is where individual people live. Each tick the model ages the
population, handles births and deaths, matches workers to the jobs the
economy is willing to fund, pays out wages / capital income / government
transfers, and then lets each household *decide* — behaviorally — how much
to consume, save and risk in markets.

Those micro decisions are aggregated back up into the macro variables the
rest of the engine consumes: total consumption, national investment,
employment and the skill of the workforce.
"""

from __future__ import annotations

from typing import List

from civos.agents import Household
from civos.subsystems.base import Subsystem
from civos.engine.world import World
from civos.utils import clamp, mean


class Population(Subsystem):
    name = "population"

    def step(self, world: World) -> None:
        self._demographics(world)
        self._employment(world)
        self._income_and_behavior(world)
        self._aggregate(world)

    # ------------------------------------------------------------------ #
    # demographics
    # ------------------------------------------------------------------ #
    def _demographics(self, world: World) -> None:
        dt = world.dt
        agents = world.agents
        survivors: List[Household] = []
        deaths = 0

        for agent in agents:
            agent.age += dt
            # Mortality rises with age (a smooth Gompertz-like curve).
            annual_p = clamp(0.0008 * (1.06 ** max(agent.age - 30.0, 0.0)), 0.0, 0.6)
            if world.rng.chance(annual_p * dt):
                deaths += 1
                continue
            survivors.append(agent)

        # Births scale with the working-age population and the birth rate,
        # which falls as the society gets richer/more educated (demographic
        # transition).
        working_age = sum(1 for a in survivors if a.is_working_age)
        base_birth = world.param("birth_rate", 0.045)
        transition = 1.0 - 0.5 * world.society.education_index
        expected_births = base_birth * transition * working_age * dt
        births = int(expected_births) + (
            1 if world.rng.chance(expected_births - int(expected_births)) else 0
        )

        next_id = (max((a.agent_id for a in survivors), default=0)) + 1
        inherited_skill = world.society.education_index
        for i in range(births):
            survivors.append(
                Household(
                    agent_id=next_id + i,
                    age=0.0,
                    skill=clamp(world.rng.normal(inherited_skill, 0.1), 0.05, 1.0),
                    employed=False,
                    risk_appetite=clamp(world.rng.normal(0.5, 0.2), 0.0, 1.0),
                    consumption_pref=clamp(world.rng.normal(0.7, 0.12), 0.3, 0.98),
                )
            )

        world.agents = survivors
        world.population.births = births
        world.population.deaths = deaths

    # ------------------------------------------------------------------ #
    # employment
    # ------------------------------------------------------------------ #
    def _employment(self, world: World) -> None:
        """Match workers to jobs. The economy's growth and society's
        confidence set how many jobs exist; the most skilled get them."""
        eco = world.economy
        labor_force = [a for a in world.agents if a.is_working_age]

        natural_unemployment = world.param("natural_unemployment", 0.05)
        sensitivity = world.param("employment_sensitivity", 1.2)
        cyclical = sensitivity * eco.real_growth + 0.1 * (world.society.confidence - 0.5)
        target_rate = clamp(1.0 - natural_unemployment + cyclical, 0.55, 0.99)

        num_jobs = int(round(target_rate * len(labor_force)))
        # Hire the highest-skill workers first.
        labor_force.sort(key=lambda a: a.skill, reverse=True)
        for i, agent in enumerate(labor_force):
            agent.employed = i < num_jobs

        # Non-working-age agents are never "employed".
        for agent in world.agents:
            if not agent.is_working_age:
                agent.employed = False

    # ------------------------------------------------------------------ #
    # income, redistribution and behavioral choices
    # ------------------------------------------------------------------ #
    def _income_and_behavior(self, world: World) -> None:
        eco = world.economy
        soc = world.society
        agents = world.agents
        dt = world.dt

        employed = [a for a in agents if a.employed]
        avg_skill = mean([a.skill for a in employed]) or 1.0

        # Wages are distributed in proportion to skill, so the wage bill
        # equals economy.wage * (number employed) but is spread unequally.
        gross_incomes = {}
        for agent in agents:
            if agent.employed:
                gross_incomes[agent.agent_id] = eco.wage * (agent.skill / avg_skill)
            else:
                gross_incomes[agent.agent_id] = 0.0

        total_labor_income = sum(gross_incomes.values())
        tax_rate = eco.tax_rate
        total_tax = tax_rate * total_labor_income

        # Government returns part of revenue to households as transfers; the
        # rest funds (non-redistributive) public services.
        redistribution = world.param("redistribution", 0.5)
        transfer_pool = redistribution * total_tax
        n = max(len(agents), 1)
        universal = 0.5 * transfer_pool / n
        unemployed = [a for a in agents if not a.employed and a.age >= 16.0]
        welfare_each = (
            0.5 * transfer_pool / len(unemployed) if unemployed else 0.0
        )

        subsistence = world.param("subsistence", 0.2) * max(eco.wage, 0.01)

        for agent in agents:
            gross = gross_incomes[agent.agent_id]
            transfer = universal
            if not agent.employed and agent.age >= 16.0:
                transfer += welfare_each
            capital_income = eco.interest_rate * max(agent.wealth - agent.invested, 0.0)

            disposable = gross * (1.0 - tax_rate) + transfer + capital_income
            agent.income = disposable

            # Behavioral consumption: marginal propensity to consume rises
            # with optimism and falls with wealth (the rich save more).
            mpc = clamp(
                agent.consumption_pref * (0.8 + 0.4 * soc.confidence), 0.3, 0.98
            )
            desired = mpc * max(disposable, 0.0)
            # Everyone needs at least subsistence, dipping into wealth if poor.
            consumption = max(desired, min(subsistence, agent.wealth + disposable))
            consumption = min(consumption, agent.wealth + disposable)
            agent.consumption = consumption

            agent.wealth = max(agent.wealth + disposable - consumption, 0.0)

            # Skill evolves: learning-by-doing while employed (pulled toward
            # the education frontier), atrophy while unemployed.
            if agent.employed:
                agent.skill += world.param("skill_growth", 0.05) * (
                    soc.education_index - agent.skill
                ) * dt
            else:
                agent.skill -= world.param("skill_decay", 0.02) * agent.skill * dt
            agent.skill = clamp(agent.skill, 0.05, 1.0)

            # Portfolio choice: how much wealth to put at risk in markets.
            target_frac = clamp(
                agent.risk_appetite
                * (0.4 + 0.6 * soc.confidence)
                * (1.0 + 0.5 * world.markets.sentiment),
                0.0,
                0.95,
            )
            agent.invested = target_frac * agent.wealth

        # Aggregate household flows back to the macro economy.
        total_consumption = sum(a.consumption for a in agents)
        aggregate_savings = sum(
            max(a.income - a.consumption, 0.0) for a in agents
        )
        eco.consumption = total_consumption
        eco.investment = aggregate_savings * world.param("investment_propensity", 1.0)

    # ------------------------------------------------------------------ #
    # aggregation
    # ------------------------------------------------------------------ #
    def _aggregate(self, world: World) -> None:
        agents = world.agents
        pop = world.population

        working_age = [a for a in agents if a.is_working_age]
        employed = [a for a in working_age if a.employed]
        dependents = sum(1 for a in agents if a.is_dependent)

        pop.population = len(agents)
        pop.labor_force = len(working_age)
        pop.employed = len(employed)
        pop.unemployment_rate = (
            1.0 - len(employed) / len(working_age) if working_age else 0.0
        )
        pop.average_age = mean([a.age for a in agents])
        pop.average_skill = mean([a.skill for a in employed]) or mean(
            [a.skill for a in agents]
        )
        pop.dependency_ratio = dependents / max(len(working_age), 1)
