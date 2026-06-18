"""Command-line interface for Civilization-OS.

    civos run      [--scenario FILE | --builtin NAME] [--years N] [--csv OUT]
    civos compare  SCENARIO_A SCENARIO_B [...] [--years N]
    civos list     # list builtin scenarios

Run ``python -m civos --help`` for details.
"""

from __future__ import annotations

import argparse
import sys
from typing import List, Optional

from civos.scenario import Scenario
from civos.engine.simulation import Simulation
from civos.reporting.report import render_report, sparkline

_BUILTINS = ["baseline", "tech_boom", "inequality_spiral"]


def _load_scenario(path: Optional[str], builtin: Optional[str]) -> Scenario:
    if path:
        return Scenario.load(path)
    if builtin:
        return Scenario.builtin(builtin)
    return Scenario.builtin("baseline")


def _cmd_run(args: argparse.Namespace) -> int:
    scenario = _load_scenario(args.scenario, args.builtin)
    sim = Simulation(scenario)
    result = sim.run(years=args.years)
    print(render_report(result))
    if args.csv:
        result.to_csv(args.csv)
        print(f"\nWrote {len(result.history)} rows to {args.csv}")
    return 0


def _cmd_compare(args: argparse.Namespace) -> int:
    metric = args.metric
    results = []
    for name in args.scenarios:
        # A name resolves to a builtin if known, otherwise treated as a path.
        if name in _BUILTINS:
            scenario = Scenario.builtin(name)
        else:
            scenario = Scenario.load(name)
        result = Simulation(scenario).run(years=args.years)
        results.append((scenario.name, result))

    label_w = max(len(n) for n, _ in results) + 2
    print(f"\nComparison · metric: {metric} · {args.years:g} years\n")
    print(f"  {'scenario':<{label_w}}{'final':>14}  trend")
    print("  " + "-" * (label_w + 14 + 44))
    for name, result in results:
        series = result.series(metric)
        final = series[-1] if series else float("nan")
        print(f"  {name:<{label_w}}{final:>14,.3f}  {sparkline(series)}")
    print()
    return 0


def _cmd_list(args: argparse.Namespace) -> int:
    print("Builtin scenarios:\n")
    for name in _BUILTINS:
        scn = Scenario.builtin(name)
        print(f"  {name:<20} {scn.description}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="civos",
        description="Civilization-OS — a simulation engine for the future.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    run = sub.add_parser("run", help="run a single scenario")
    src = run.add_mutually_exclusive_group()
    src.add_argument("--scenario", help="path to a scenario JSON file")
    src.add_argument("--builtin", choices=_BUILTINS, help="use a builtin scenario")
    run.add_argument("--years", type=float, default=50.0, help="years to simulate")
    run.add_argument("--csv", help="write the metrics history to this CSV path")
    run.set_defaults(func=_cmd_run)

    cmp = sub.add_parser("compare", help="compare scenarios on one metric")
    cmp.add_argument("scenarios", nargs="+", help="builtin names or scenario files")
    cmp.add_argument("--years", type=float, default=50.0)
    cmp.add_argument("--metric", default="gdp_per_capita", help="metric to compare")
    cmp.set_defaults(func=_cmd_compare)

    lst = sub.add_parser("list", help="list builtin scenarios")
    lst.set_defaults(func=_cmd_list)

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv if argv is not None else sys.argv[1:])
    return args.func(args)


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
