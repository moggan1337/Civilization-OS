"""Example: how does redistribution trade off growth against inequality?

Sweeps the ``redistribution`` parameter and reports, for each setting, the
final GDP per capita, wealth inequality (Gini) and social unrest after 50
years. Run with::

    python examples/redistribution_experiment.py
"""

import os
import sys

# Allow running directly (`python examples/...py`) from a checkout without
# installing the package first.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from civos import Scenario, Simulation  # noqa: E402


def main() -> None:
    print(f"{'redistribution':>14}  {'gdp/capita':>11}  {'gini':>6}  {'unrest':>7}")
    print("-" * 46)
    for redistribution in (0.0, 0.25, 0.5, 0.75, 1.0):
        scenario = Scenario(
            name=f"redist_{redistribution}",
            seed=42,
            initial={"agents": 1500},
            params={"redistribution": redistribution},
        )
        result = Simulation(scenario).run(years=50)
        final = result.final
        print(
            f"{redistribution:>14.2f}  "
            f"{final['gdp_per_capita']:>11.3f}  "
            f"{final['gini']:>6.3f}  "
            f"{final['unrest']:>7.3f}"
        )


if __name__ == "__main__":
    main()
