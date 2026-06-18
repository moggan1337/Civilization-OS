"""Scenarios: the configurable inputs to a simulation.

A :class:`Scenario` is a named bundle of initial conditions and parameters.
Scenarios are plain JSON on disk so they can be authored, diffed and shared
without touching code. ``Scenario.builtin`` exposes a couple of baked-in
presets so the engine is useful out of the box.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict


@dataclass
class Scenario:
    """A complete description of a world's starting point and dynamics.

    ``initial`` seeds macro state and the population; ``params`` carries the
    behavioral/structural coefficients that subsystems read each tick.
    Unspecified keys fall back to model defaults, so a scenario file only
    needs to state what it changes.
    """

    name: str = "unnamed"
    description: str = ""
    seed: int = 42
    start_year: float = 2025.0
    ticks_per_year: int = 1

    initial: Dict[str, float] = field(default_factory=dict)
    params: Dict[str, float] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict) -> "Scenario":
        known = {
            "name",
            "description",
            "seed",
            "start_year",
            "ticks_per_year",
            "initial",
            "params",
        }
        unknown = set(data) - known
        if unknown:
            raise ValueError(f"Unknown scenario keys: {sorted(unknown)}")
        return cls(
            name=data.get("name", "unnamed"),
            description=data.get("description", ""),
            seed=int(data.get("seed", 42)),
            start_year=float(data.get("start_year", 2025.0)),
            ticks_per_year=int(data.get("ticks_per_year", 1)),
            initial=dict(data.get("initial", {})),
            params=dict(data.get("params", {})),
        )

    @classmethod
    def load(cls, path: str | Path) -> "Scenario":
        path = Path(path)
        with path.open("r", encoding="utf-8") as fh:
            return cls.from_dict(json.load(fh))

    def to_dict(self) -> Dict:
        return {
            "name": self.name,
            "description": self.description,
            "seed": self.seed,
            "start_year": self.start_year,
            "ticks_per_year": self.ticks_per_year,
            "initial": self.initial,
            "params": self.params,
        }

    def init(self, name: str, default: float) -> float:
        return float(self.initial.get(name, default))

    @classmethod
    def builtin(cls, name: str = "baseline") -> "Scenario":
        """Return a baked-in scenario by name (no file needed)."""
        presets = {
            "baseline": cls(
                name="baseline",
                description="A stable mixed economy as a reference path.",
            ),
            "tech_boom": cls(
                name="tech_boom",
                description="Aggressive R&D investment and fast diffusion.",
                params={
                    "rnd_intensity": 0.06,
                    "breakthrough_rate": 0.08,
                    "tech_diffusion": 0.25,
                },
            ),
            "inequality_spiral": cls(
                name="inequality_spiral",
                description="Low redistribution and capital-biased growth.",
                params={
                    "tax_rate": 0.12,
                    "redistribution": 0.1,
                    "capital_share": 0.45,
                },
            ),
        }
        if name not in presets:
            raise KeyError(
                f"Unknown builtin scenario '{name}'. "
                f"Available: {sorted(presets)}"
            )
        return presets[name]
