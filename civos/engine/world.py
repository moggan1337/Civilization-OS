"""The :class:`World` — the complete mutable state of a civilization.

Everything a subsystem needs to read or write lives here: the macro state
of each domain, the population of household agents, the RNG, the clock and
the event log. Subsystems receive the ``World`` each tick and mutate it in
place; the :class:`~civos.engine.simulation.Simulation` owns the loop.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List

from civos.agents import Household
from civos.engine.events import EventLog
from civos.engine.rng import Rng
from civos.engine.state import (
    EconomyState,
    MarketState,
    PopulationState,
    SocietyState,
    TechnologyState,
)


@dataclass
class World:
    """Container for all simulation state.

    The ``start_year`` and ``ticks_per_year`` define the calendar; ``tick``
    counts elapsed steps. ``params`` carries scenario knobs that subsystems
    look up by name.
    """

    rng: Rng
    params: Dict[str, float] = field(default_factory=dict)

    # calendar
    start_year: float = 2025.0
    ticks_per_year: int = 1
    tick: int = 0

    # the human-behavior layer
    agents: List[Household] = field(default_factory=list)

    # macro state per subsystem
    population: PopulationState = field(default_factory=PopulationState)
    economy: EconomyState = field(default_factory=EconomyState)
    technology: TechnologyState = field(default_factory=TechnologyState)
    markets: MarketState = field(default_factory=MarketState)
    society: SocietyState = field(default_factory=SocietyState)

    events: EventLog = field(default_factory=EventLog)

    @property
    def year(self) -> float:
        """Current decimal calendar year."""
        return self.start_year + self.tick / self.ticks_per_year

    @property
    def dt(self) -> float:
        """Length of one tick in years."""
        return 1.0 / self.ticks_per_year

    def param(self, name: str, default: float) -> float:
        """Look up a scenario parameter, falling back to ``default``."""
        return float(self.params.get(name, default))

    def log(
        self, source: str, kind: str, message: str, severity: str = "info"
    ) -> None:
        """Convenience wrapper to emit an event stamped with the clock."""
        self.events.emit(self.tick, self.year, source, kind, message, severity)
