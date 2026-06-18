"""Society: inequality, cohesion, unrest, education and confidence.

Society runs last each tick because it *observes* the outcomes of all the
other domains and translates them into social conditions: how unequal
wealth has become (the Gini coefficient), how much social trust holds the
system together, how much civil unrest is building, and how the population
feels about the future. That forward-looking ``confidence`` — together with
``unrest`` — is the channel through which the social mood loops back into
spending, hiring, markets and output on the next tick.
"""

from __future__ import annotations

from civos.subsystems.base import Subsystem
from civos.engine.world import World
from civos.utils import clamp, gini


class Society(Subsystem):
    name = "society"

    def setup(self, world: World) -> None:
        soc = world.society
        soc.education_index = world.param("education_index", 0.5)
        soc.cohesion = world.param("cohesion", 0.7)
        soc.confidence = 0.5
        # Reference prosperity for normalizing later (set after first output).
        self._gpc0 = max(world.economy.gdp_per_capita, 1e-6)

    def step(self, world: World) -> None:
        soc = world.society
        eco = world.economy
        pop = world.population
        dt = world.dt

        unemployment = pop.unemployment_rate
        real_growth = clamp(eco.real_growth, -0.1, 0.1)

        # 1. Wealth inequality, measured directly from the agents.
        soc.gini = gini(a.wealth for a in world.agents)

        # 2. Education drifts toward a target set by public investment and
        #    prosperity (richer societies sustain more schooling).
        prosperity = clamp(eco.gdp_per_capita / self._gpc0 - 1.0, 0.0, 1.0)
        edu_target = clamp(
            0.30 + 0.5 * world.param("education_investment", 0.4) + 0.3 * prosperity,
            0.0,
            1.0,
        )
        soc.education_index += world.param("education_rate", 0.1) * (
            edu_target - soc.education_index
        ) * dt
        soc.education_index = clamp(soc.education_index, 0.0, 1.0)

        # 3. Social cohesion: eroded by inequality and joblessness, rebuilt by
        #    education and broad-based growth.
        cohesion_target = clamp(
            0.9
            - 1.0 * soc.gini
            - 0.8 * unemployment
            + 0.3 * soc.education_index
            + 2.0 * real_growth,
            0.0,
            1.0,
        )
        soc.cohesion += world.param("cohesion_rate", 0.2) * (
            cohesion_target - soc.cohesion
        ) * dt
        soc.cohesion = clamp(soc.cohesion, 0.0, 1.0)

        # 4. Unrest builds from inequality, unemployment and high inflation,
        #    and is held down by cohesion. Pressure can also erupt suddenly.
        inflation_pain = max(eco.inflation - 0.04, 0.0) * 5.0
        pressure = clamp(
            0.8 * soc.gini
            + 0.7 * unemployment
            + 0.4 * inflation_pain
            - 0.6 * soc.cohesion,
            0.0,
            1.0,
        )
        soc.unrest += world.param("unrest_rate", 0.15) * (pressure - soc.unrest) * dt
        if pressure > 0.5 and world.rng.chance((pressure - 0.5) * 0.5 * dt + 0.02):
            spike = world.rng.uniform(0.1, 0.3)
            soc.unrest = clamp(soc.unrest + spike, 0.0, 1.0)
            world.log(
                self.name,
                "unrest",
                f"Civil unrest flares up (pressure {pressure:.2f}).",
                severity="warning",
            )
        soc.unrest = clamp(soc.unrest, 0.0, 1.0)

        # 5. Composite wellbeing.
        soc.wellbeing = clamp(
            0.3
            + 0.3 * soc.education_index
            + 0.3 * (1.0 - unemployment)
            - 0.3 * soc.gini
            - 0.4 * soc.unrest
            + 1.5 * real_growth,
            0.0,
            1.0,
        )

        # 6. Forward-looking confidence — the behavioral signal everyone acts
        #    on next tick. Smoothed so the mood has momentum.
        confidence_target = clamp(
            0.5
            + 3.0 * real_growth
            - 0.6 * unemployment
            - 0.7 * soc.unrest
            + 0.5 * world.markets.last_return,
            0.0,
            1.0,
        )
        soc.confidence = 0.7 * soc.confidence + 0.3 * confidence_target
