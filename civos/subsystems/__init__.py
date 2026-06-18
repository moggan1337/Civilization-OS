"""The five coupled domain models of Civilization-OS.

Each subsystem is a small, self-contained model that reads the shared
:class:`~civos.engine.world.World`, advances its own domain by one tick and
writes the results back. They are deliberately ordered (see
``DEFAULT_ORDER``) because each consumes outputs the previous produced:

    technology -> economy -> population -> markets -> society

Society runs last because it measures and reacts to everything else, then
feeds ``confidence`` and ``unrest`` forward into the next tick.
"""

from civos.subsystems.base import Subsystem
from civos.subsystems.economy import Economy
from civos.subsystems.markets import Markets
from civos.subsystems.population import Population
from civos.subsystems.society import Society
from civos.subsystems.technology import Technology

DEFAULT_ORDER = [Technology, Economy, Population, Markets, Society]

__all__ = [
    "Subsystem",
    "Technology",
    "Economy",
    "Population",
    "Markets",
    "Society",
    "DEFAULT_ORDER",
]
