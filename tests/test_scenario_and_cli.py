"""Tests for scenario loading, reporting and the CLI."""

import json

import pytest

from civos.cli import main
from civos.engine.simulation import Simulation
from civos.reporting.report import render_report, sparkline
from civos.scenario import Scenario


def test_scenario_roundtrip(tmp_path):
    scn = Scenario(name="rt", seed=5, params={"tax_rate": 0.3})
    path = tmp_path / "s.json"
    path.write_text(json.dumps(scn.to_dict()))
    loaded = Scenario.load(path)
    assert loaded.name == "rt"
    assert loaded.params["tax_rate"] == 0.3


def test_scenario_rejects_unknown_keys():
    with pytest.raises(ValueError):
        Scenario.from_dict({"name": "x", "bogus": 1})


def test_builtin_unknown_raises():
    with pytest.raises(KeyError):
        Scenario.builtin("does_not_exist")


def test_bundled_scenarios_load_and_run():
    for name in ("baseline", "tech_boom", "inequality_spiral"):
        scn = Scenario.load(f"scenarios/{name}.json")
        result = Simulation(scn).run(years=10)
        assert result.history


def test_sparkline_length_and_chars():
    line = sparkline([1, 2, 3, 4, 5, 4, 3, 2, 1])
    assert len(line) == 9
    assert sparkline([]) == ""
    # Flat series renders as the lowest block.
    assert set(sparkline([3, 3, 3])) == {"▁"}


def test_render_report_contains_headlines():
    result = Simulation(Scenario(initial={"agents": 200})).run(years=10)
    report = render_report(result)
    assert "CIVILIZATION-OS" in report
    assert "GDP" in report
    assert "TRENDS" in report


def test_cli_run_builtin(capsys):
    code = main(["run", "--builtin", "baseline", "--years", "5"])
    assert code == 0
    assert "CIVILIZATION-OS" in capsys.readouterr().out


def test_cli_run_csv(tmp_path, capsys):
    out = tmp_path / "history.csv"
    code = main(["run", "--builtin", "baseline", "--years", "5", "--csv", str(out)])
    assert code == 0
    assert out.exists()
    assert len(out.read_text().splitlines()) == 7  # header + 6 rows


def test_cli_compare(capsys):
    code = main(["compare", "baseline", "tech_boom", "--years", "5", "--metric", "gdp"])
    assert code == 0
    assert "Comparison" in capsys.readouterr().out


def test_cli_list(capsys):
    code = main(["list"])
    assert code == 0
    assert "baseline" in capsys.readouterr().out
