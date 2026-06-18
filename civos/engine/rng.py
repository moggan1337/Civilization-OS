"""Deterministic, seedable randomness.

Every stochastic draw in Civilization-OS goes through a single ``Rng``
instance owned by the :class:`~civos.engine.world.World`. Seeding it makes
an entire run reproducible, which matters for scenario comparison,
debugging and regression tests.
"""

from __future__ import annotations

import random
from typing import Sequence


class Rng:
    """A thin, explicit wrapper over :class:`random.Random`.

    We wrap rather than use the module-level functions so that nothing in
    the engine can accidentally reach for global RNG state and break
    determinism.
    """

    def __init__(self, seed: int = 0) -> None:
        self.seed = seed
        self._random = random.Random(seed)

    def uniform(self, low: float = 0.0, high: float = 1.0) -> float:
        return self._random.uniform(low, high)

    def normal(self, mu: float = 0.0, sigma: float = 1.0) -> float:
        return self._random.gauss(mu, sigma)

    def chance(self, probability: float) -> bool:
        """True with the given probability (clamped to [0, 1])."""
        if probability <= 0.0:
            return False
        if probability >= 1.0:
            return True
        return self._random.random() < probability

    def randint(self, low: int, high: int) -> int:
        return self._random.randint(low, high)

    def choice(self, seq: Sequence):
        return self._random.choice(seq)

    def shuffle(self, seq: list) -> None:
        self._random.shuffle(seq)
