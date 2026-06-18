"""Typed state containers for each subsystem.

These dataclasses hold the *macro* state that subsystems read and mutate
each tick. Keeping them in one place (rather than as loose dict keys)
gives us autocomplete, type checking and a single source of truth for the
shape of the world.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class PopulationState:
    """Aggregate demographics, derived each tick from the agent population."""

    population: int = 0
    labor_force: int = 0          # working-age agents seeking work
    employed: int = 0
    unemployment_rate: float = 0.0
    average_age: float = 0.0
    dependency_ratio: float = 0.0  # dependents / working-age
    average_skill: float = 0.5
    births: int = 0
    deaths: int = 0


@dataclass
class EconomyState:
    """The macro economy: a Cobb-Douglas production model."""

    gdp: float = 0.0
    gdp_per_capita: float = 0.0
    real_growth: float = 0.0
    capital_stock: float = 1.0
    productivity: float = 1.0     # total factor productivity (driven by tech)
    wage: float = 1.0             # wage per unit of effective labor
    price_level: float = 1.0
    inflation: float = 0.0
    interest_rate: float = 0.03
    tax_rate: float = 0.25
    govt_balance: float = 0.0     # surplus(+)/deficit(-) as share of GDP
    investment: float = 0.0
    consumption: float = 0.0


@dataclass
class TechnologyState:
    """The technology frontier and the research that pushes it."""

    level: float = 1.0            # index; raises economic productivity
    research_stock: float = 0.0   # accumulated knowledge capital
    rnd_intensity: float = 0.02   # R&D spend as a share of GDP
    breakthroughs: int = 0        # count of discrete innovation jumps
    adoption: float = 0.5         # 0..1 diffusion of frontier tech into use


@dataclass
class MarketState:
    """A stylized financial market with fundamentals and sentiment."""

    index: float = 100.0          # asset price index
    fundamental: float = 100.0    # earnings-justified "fair value"
    sentiment: float = 0.0        # behavioral premium, -1..1
    valuation_gap: float = 0.0    # (index - fundamental) / fundamental
    last_return: float = 0.0
    volatility: float = 0.05
    crash: bool = False           # True on a tick where a crash triggers


@dataclass
class SocietyState:
    """The social fabric: inequality, cohesion, unrest, education."""

    gini: float = 0.0             # wealth inequality, 0..1
    cohesion: float = 0.7         # social trust / stability, 0..1
    unrest: float = 0.0           # civil unrest pressure, 0..1
    education_index: float = 0.5  # 0..1
    wellbeing: float = 0.5        # composite life-satisfaction proxy, 0..1
    confidence: float = 0.5       # forward-looking optimism, 0..1 (drives behavior)
