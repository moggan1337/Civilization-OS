"""The human-behavior layer: household agents.

Civilization-OS is a hybrid model. Macro variables (GDP, price levels,
tech) are tracked as aggregates, but the *people* are simulated as a
population of heterogeneous :class:`Household` agents. Their individual
decisions — how much to consume, how much risk to take in markets, how
they respond to hardship — aggregate into the macro outcomes, and macro
conditions feed back onto them. This is what lets the engine express
"human behavior" rather than just accounting identities.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Household:
    """A representative household agent.

    Attributes are a mix of *state* (age, wealth, employment) and stable
    *behavioral traits* (risk appetite, consumption preference) that make
    the population heterogeneous.
    """

    agent_id: int

    # --- demographic / economic state ---
    age: float = 30.0
    skill: float = 0.5            # human capital, 0..1, raises effective labor
    employed: bool = True
    income: float = 0.0           # most recent period income
    wealth: float = 0.0           # accumulated net worth
    invested: float = 0.0         # portion of wealth held in market assets

    # --- behavioral traits (relatively stable over a lifetime) ---
    risk_appetite: float = 0.5    # propensity to hold risky assets, 0..1
    consumption_pref: float = 0.7 # baseline fraction of income consumed, 0..1

    # --- transient bookkeeping for the current tick ---
    consumption: float = field(default=0.0, repr=False)

    @property
    def is_working_age(self) -> bool:
        return 16.0 <= self.age < 65.0

    @property
    def is_dependent(self) -> bool:
        return self.age < 16.0 or self.age >= 65.0
