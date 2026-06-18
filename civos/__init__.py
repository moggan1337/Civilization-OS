"""Civilization-OS — a simulation engine for the future.

Civilization-OS (``civos``) models the coupled dynamics of a society:
its population, economy, technology, financial markets and social fabric.
It combines an agent-based household layer (the "human behavior" core)
with a macro-economic model, so that micro decisions aggregate into
macro outcomes and macro conditions feed back onto individual agents.

The package is intentionally dependency-free (Python standard library
only) so a simulation can be run anywhere::

    python -m civos run --scenario scenarios/baseline.json --years 50

See ``civos.engine.simulation.Simulation`` for the orchestrator and
``civos.subsystems`` for the individual models.
"""

from civos.engine.simulation import Simulation
from civos.engine.world import World
from civos.scenario import Scenario

__all__ = ["Simulation", "World", "Scenario", "__version__"]

__version__ = "0.1.0"
