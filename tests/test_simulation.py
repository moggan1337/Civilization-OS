"""End-to-end tests for the simulation engine."""

import math

import pytest

from civos.engine.simulation import Simulation
from civos.scenario import Scenario


@pytest.fixture
def quick_scenario():
    # Small population keeps the tests fast but still exercises every path.
    return Scenario(name="test", seed=1, initial={"agents": 300})


def test_run_produces_history(quick_scenario):
    result = Simulation(quick_scenario).run(years=20)
    # record_initial adds one row on top of the simulated ticks.
    assert len(result.history) == 21
    assert result.history[0]["year"] == 2025.0
    assert result.final["year"] == 2045.0


def test_invariants_hold_every_tick(quick_scenario):
    result = Simulation(quick_scenario).run(years=30)
    for row in result.history:
        assert row["population"] > 0
        assert row["gdp"] > 0
        assert 0.0 <= row["unemployment_rate"] <= 1.0
        assert 0.0 <= row["gini"] <= 1.0
        assert 0.0 <= row["cohesion"] <= 1.0
        assert 0.0 <= row["unrest"] <= 1.0
        assert 0.0 <= row["education"] <= 1.0
        # No NaNs/infs should ever leak out of the model.
        for value in row.values():
            assert math.isfinite(value)


def test_determinism_same_seed(quick_scenario):
    a = Simulation(quick_scenario).run(years=25)
    b = Simulation(quick_scenario).run(years=25)
    assert a.series("gdp") == b.series("gdp")
    assert a.series("market_index") == b.series("market_index")


def test_different_seeds_diverge():
    s1 = Scenario(name="a", seed=1, initial={"agents": 300})
    s2 = Scenario(name="b", seed=999, initial={"agents": 300})
    r1 = Simulation(s1).run(years=25)
    r2 = Simulation(s2).run(years=25)
    assert r1.series("market_index") != r2.series("market_index")


def test_economy_grows_over_time(quick_scenario):
    result = Simulation(quick_scenario).run(years=40)
    start = result.history[1]["gdp_per_capita"]
    end = result.final["gdp_per_capita"]
    # A stable baseline economy should be richer per-capita after 40 years.
    assert end > start


def test_tech_boom_outpaces_baseline():
    base = Simulation(Scenario.builtin("baseline")).run(years=40)
    boom = Simulation(Scenario.builtin("tech_boom")).run(years=40)
    assert boom.final["tech_level"] > base.final["tech_level"]


def test_step_advances_clock(quick_scenario):
    sim = Simulation(quick_scenario)
    assert sim.world.tick == 0
    sim.step()
    assert sim.world.tick == 1
