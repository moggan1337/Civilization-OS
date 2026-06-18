"""Flatten the world into a metrics record, one per tick.

A run produces a time series of these records. Keeping the snapshot in one
place means reporting, CSV export and tests all agree on what a "metric"
is and what it's called.
"""

from __future__ import annotations

from typing import Dict

from civos.engine.world import World


# Display labels / units for the headline metrics, used by reporting.
METRIC_LABELS: Dict[str, str] = {
    "year": "Year",
    "population": "Population",
    "unemployment_rate": "Unemployment",
    "gdp": "GDP",
    "gdp_per_capita": "GDP / capita",
    "real_growth": "Real growth",
    "inflation": "Inflation",
    "wage": "Wage",
    "interest_rate": "Interest rate",
    "tech_level": "Tech level",
    "breakthroughs": "Breakthroughs",
    "tech_adoption": "Tech adoption",
    "market_index": "Market index",
    "market_sentiment": "Sentiment",
    "valuation_gap": "Valuation gap",
    "gini": "Inequality (Gini)",
    "cohesion": "Cohesion",
    "unrest": "Unrest",
    "education": "Education",
    "wellbeing": "Wellbeing",
    "confidence": "Confidence",
}


def snapshot(world: World) -> Dict[str, float]:
    """Capture the headline metrics of the world at the current tick."""
    eco = world.economy
    pop = world.population
    tech = world.technology
    mkt = world.markets
    soc = world.society

    return {
        "tick": world.tick,
        "year": round(world.year, 3),
        # population
        "population": pop.population,
        "labor_force": pop.labor_force,
        "employed": pop.employed,
        "unemployment_rate": pop.unemployment_rate,
        "average_age": pop.average_age,
        "dependency_ratio": pop.dependency_ratio,
        "average_skill": pop.average_skill,
        "births": pop.births,
        "deaths": pop.deaths,
        # economy
        "gdp": eco.gdp,
        "gdp_per_capita": eco.gdp_per_capita,
        "real_growth": eco.real_growth,
        "capital_stock": eco.capital_stock,
        "productivity": eco.productivity,
        "wage": eco.wage,
        "price_level": eco.price_level,
        "inflation": eco.inflation,
        "interest_rate": eco.interest_rate,
        "tax_rate": eco.tax_rate,
        "govt_balance": eco.govt_balance,
        "consumption": eco.consumption,
        "investment": eco.investment,
        # technology
        "tech_level": tech.level,
        "research_stock": tech.research_stock,
        "breakthroughs": tech.breakthroughs,
        "tech_adoption": tech.adoption,
        # markets
        "market_index": mkt.index,
        "market_fundamental": mkt.fundamental,
        "market_sentiment": mkt.sentiment,
        "valuation_gap": mkt.valuation_gap,
        "market_return": mkt.last_return,
        "volatility": mkt.volatility,
        # society
        "gini": soc.gini,
        "cohesion": soc.cohesion,
        "unrest": soc.unrest,
        "education": soc.education_index,
        "wellbeing": soc.wellbeing,
        "confidence": soc.confidence,
    }
