"""The :class:`Subsystem` contract.

A subsystem advances one domain of the world by a single tick. Keeping the
interface this small (``setup`` once, ``step`` per tick) makes the engine
extensible: drop in a new ``Subsystem`` subclass — climate, geopolitics,
energy — and the simulation loop will run it like the rest.
"""

from __future__ import annotations

from civos.engine.world import World


class Subsystem:
    """Base class for all domain models.

    Subclasses set :attr:`name` and override :meth:`step` (and optionally
    :meth:`setup`). The constructor receives the :class:`~civos.scenario.Scenario`
    so a model can read its parameters once at build time.
    """

    name: str = "subsystem"

    def setup(self, world: World) -> None:
        """Initialize subsystem state from the world. Called once, in order,
        after the population is seeded. Default: no-op."""

    def step(self, world: World) -> None:  # pragma: no cover - abstract
        """Advance this domain by one tick, mutating ``world`` in place."""
        raise NotImplementedError
