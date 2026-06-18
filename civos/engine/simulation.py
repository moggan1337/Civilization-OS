"""The simulation orchestrator and its result object.

:class:`Simulation` turns a :class:`~civos.scenario.Scenario` into a living
:class:`~civos.engine.world.World`: it seeds the population, wires up the
subsystems and runs the tick loop, recording a metrics snapshot after every
step. The returned :class:`Result` is the full time series plus the event
log and the final world state.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional

from civos.agents import Household
from civos.engine.world import World
from civos.engine.rng import Rng
from civos.reporting.metrics import snapshot
from civos.scenario import Scenario
from civos.subsystems import DEFAULT_ORDER
from civos.subsystems.population import Population
from civos.utils import clamp


@dataclass
class Result:
    """Everything a finished run produces."""

    scenario: Scenario
    history: List[Dict[str, float]] = field(default_factory=list)
    world: Optional[World] = None

    def series(self, key: str) -> List[float]:
        """Extract one metric across every recorded tick."""
        return [row[key] for row in self.history if key in row]

    @property
    def final(self) -> Dict[str, float]:
        return self.history[-1] if self.history else {}

    def to_csv(self, path: str) -> None:
        """Write the full metrics history to a CSV file."""
        import csv

        if not self.history:
            return
        # Union of keys keeps the header stable even if rows differ.
        fieldnames = list(self.history[0].keys())
        with open(path, "w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(self.history)


class Simulation:
    """Builds a world from a scenario and advances it tick by tick."""

    def __init__(self, scenario: Optional[Scenario] = None) -> None:
        self.scenario = scenario or Scenario.builtin("baseline")
        self.world = self._bootstrap(self.scenario)
        # Instantiate the subsystem pipeline and run one-time setup in order.
        self.subsystems = [cls() for cls in DEFAULT_ORDER]
        for sub in self.subsystems:
            sub.setup(self.world)

    # ------------------------------------------------------------------ #
    # construction
    # ------------------------------------------------------------------ #
    def _bootstrap(self, scenario: Scenario) -> World:
        rng = Rng(scenario.seed)
        world = World(
            rng=rng,
            params=dict(scenario.params),
            start_year=scenario.start_year,
            ticks_per_year=scenario.ticks_per_year,
        )

        n_agents = int(scenario.init("agents", 2000))
        edu = world.param("education_index", 0.5)
        wealth_mu = world.param("initial_wealth_mu", 1.0)
        wealth_sigma = world.param("initial_wealth_sigma", 0.8)

        agents: List[Household] = []
        for i in range(n_agents):
            # Ages drawn to give a plausible, slightly young population pyramid.
            age = clamp(abs(rng.normal(38.0, 22.0)), 0.0, 95.0)
            skill = clamp(rng.normal(edu, 0.15), 0.05, 1.0)
            # Lognormal-ish starting wealth seeds realistic initial inequality.
            wealth = 2.718281828 ** rng.normal(wealth_mu, wealth_sigma)
            agents.append(
                Household(
                    agent_id=i,
                    age=age,
                    skill=skill,
                    employed=True,
                    wealth=wealth,
                    risk_appetite=clamp(rng.normal(0.5, 0.2), 0.0, 1.0),
                    consumption_pref=clamp(rng.normal(0.7, 0.12), 0.3, 0.98),
                )
            )
        world.agents = agents

        # Seed initial macro aggregates so the first production step is sane.
        Population()._aggregate(world)
        return world

    # ------------------------------------------------------------------ #
    # execution
    # ------------------------------------------------------------------ #
    def step(self) -> Dict[str, float]:
        """Advance the world by exactly one tick and return its snapshot."""
        self.world.tick += 1
        for sub in self.subsystems:
            sub.step(self.world)
        return snapshot(self.world)

    def run(self, years: float = 50.0, record_initial: bool = True) -> Result:
        """Run for ``years`` of simulated time and return the full Result."""
        result = Result(scenario=self.scenario, world=self.world)
        if record_initial:
            result.history.append(snapshot(self.world))

        ticks = int(round(years * self.world.ticks_per_year))
        for _ in range(ticks):
            result.history.append(self.step())
        return result
