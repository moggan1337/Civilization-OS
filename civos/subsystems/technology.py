"""Technology: endogenous growth with stochastic breakthroughs.

R&D spending (a share of GDP) accumulates into a stock of knowledge that
pushes the technology frontier upward. Most progress is gradual, but the
model also fires discrete *breakthroughs* — rare jumps that reset the pace
of growth. Newly invented technology only matters once it *diffuses*, so an
adoption term gates how much of the frontier the economy actually uses.

Runs first each tick: its output (``economy.productivity``) is the total
factor productivity the economy will produce with.
"""

from __future__ import annotations

from civos.subsystems.base import Subsystem
from civos.engine.world import World
from civos.utils import clamp


class Technology(Subsystem):
    name = "technology"

    def setup(self, world: World) -> None:
        tech = world.technology
        tech.level = world.param("tech_level", 1.0)
        tech.rnd_intensity = world.param("rnd_intensity", 0.02)
        tech.adoption = world.param("tech_adoption", 0.5)
        # Prime the economy's productivity so tick 0 has something to work with.
        world.economy.productivity = self._effective_productivity(world)

    def step(self, world: World) -> None:
        tech = world.technology
        dt = world.dt

        research_yield = world.param("research_yield", 0.4)
        base_growth = world.param("base_tech_growth", 0.005)
        depreciation = world.param("knowledge_depreciation", 0.03)
        diffusion = world.param("tech_diffusion", 0.12)

        gdp = max(world.economy.gdp, 1.0)

        # 1. R&D investment accumulates as knowledge capital (which decays).
        investment = tech.rnd_intensity * gdp * dt
        tech.research_stock = tech.research_stock * (1 - depreciation * dt) + investment

        # 2. Frontier advances: a steady drift plus an endogenous component
        #    that scales with how research-intensive the economy is.
        endogenous = research_yield * tech.rnd_intensity
        tech.level *= 1.0 + (base_growth + endogenous) * dt

        # 3. Stochastic breakthroughs — rare, with outsized impact. More
        #    research raises their likelihood.
        rate = world.param("breakthrough_rate", 0.04) * (1.0 + 2.0 * tech.rnd_intensity)
        if world.rng.chance(rate * dt):
            size = world.param("breakthrough_size", 0.04)
            jump = size * (0.5 + world.rng.uniform(0.0, 1.5))
            tech.level *= 1.0 + jump
            tech.breakthroughs += 1
            world.log(
                self.name,
                "breakthrough",
                f"Technological breakthrough (+{jump * 100:.1f}% frontier).",
                severity="notable",
            )

        # 4. Diffusion: adoption chases the frontier, accelerated by education.
        edu_boost = 0.5 + world.society.education_index
        tech.adoption += diffusion * edu_boost * (1.0 - tech.adoption) * dt
        tech.adoption = clamp(tech.adoption, 0.0, 1.0)

        # 5. Hand the realized productivity to the economy.
        world.economy.productivity = self._effective_productivity(world)

    @staticmethod
    def _effective_productivity(world: World) -> float:
        """Frontier level discounted by how much of it is actually in use."""
        tech = world.technology
        return tech.level * (0.4 + 0.6 * tech.adoption)
