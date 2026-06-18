# Civilization-OS

**A simulation engine for the future.**

Civilization-OS (`civos`) models a society as a set of coupled, interacting
systems — its **economy**, **technology**, **markets**, **social fabric**, and
the **people** themselves — and runs them forward through time. It is built to
explore questions that span domains:

> *What happens to inequality and social cohesion if a wave of automation
> doubles productivity over twenty years? When does an asset bubble become a
> crash, and who absorbs the losses? Does redistribution buy stability, and at
> what cost to growth?*

It is meant as a sandbox for **governments, businesses, investors and
researchers** to reason about plausible futures — not a forecast of any single
one, but an engine for asking "what if?" and watching the consequences ripple
across an entire civilization.

```
================================================================
  CIVILIZATION-OS  ·  scenario: tech_boom
  Heavy R&D investment, fast diffusion, frequent breakthroughs.
  2025.0 → 2075.0   ·   seed 7   ·   51 ticks
================================================================

  Indicator                    Start           End
  ------------------------------------------------
  GDP / capita                   0.4           6.3
  Real growth                  0.00%         5.10%
  Tech level                   1.000         5.640
  Market index                 100.0       2,140.7
  Inequality (Gini)            0.000         0.623
  Wellbeing                    0.500         0.690
  ...
```

---

## Why this design

The core bet of Civilization-OS is that interesting macro behavior —
recessions, bubbles, unrest, demographic transitions — **emerges from the
interaction** of simple subsystems rather than being scripted. So the engine is
a **hybrid model**:

- An **agent-based layer** of heterogeneous households (the "human behavior"
  core). Each has its own age, skill, wealth, risk appetite and consumption
  preference, and makes its own decisions each tick.
- A **macro layer** (production, prices, technology, asset markets, social
  indicators) whose state is *derived from* and *fed back into* those agents.

Micro choices aggregate into macro outcomes; macro conditions (wages,
unemployment, confidence, market returns) flow back down onto individuals. That
feedback loop is the whole point.

The engine is **pure Python standard library** — no numpy, no pandas, no
plotting deps — so any run is reproducible and portable. A given seed always
produces an identical run.

---

## Install & run

No dependencies are required to run a simulation.

```bash
# Run a built-in scenario for 50 years and print a report
python -m civos run --builtin baseline --years 50

# Run a scenario from a file and export the full time series
python -m civos run --scenario scenarios/tech_boom.json --years 60 --csv out.csv

# Compare scenarios on a single metric
python -m civos compare baseline tech_boom inequality_spiral --metric gdp_per_capita

# List the built-in scenarios
python -m civos list
```

Optionally install it as a package (provides a `civos` console command and
`pytest` for the test suite):

```bash
pip install -e ".[dev]"
civos run --builtin tech_boom --years 50
pytest
```

---

## The model

Each tick (one year by default) the five subsystems run **in a fixed order**,
each consuming what the previous produced:

```
technology → economy → population → markets → society → (loop)
```

### 🔬 Technology — *endogenous growth + breakthroughs*
R&D spending (a share of GDP) accumulates into a stock of knowledge that pushes
the technology frontier up. Progress is mostly gradual, punctuated by rare
**stochastic breakthroughs** that jump the frontier. New tech only matters once
it **diffuses** into use, gated by an adoption term that education accelerates.
Output: total factor productivity for the economy.

### 🏭 Economy — *Cobb-Douglas production*
Output is `Y = A · Kᵅ · L¹⁻ᵅ`, produced from capital `K`, effective labor `L`
(employment × skill) and productivity `A`. The economy sets wages and the
return on capital from marginal products, accumulates capital from the savings
households funded last tick, runs an inflation rule off the demand/supply gap,
and books the government's fiscal balance. Civil unrest is a drag on output.

### 👥 Population — *the agent-based human layer*
The people. Each tick the model ages everyone, handles births and deaths
(birth rates fall as the society gets richer — a demographic transition),
matches workers to the jobs the economy will fund (the most skilled hired
first), pays wages, capital income and government transfers, and then lets each
household **behaviorally decide** how much to consume, save and put at risk in
markets. Skills grow with employment and atrophy without it. These choices
aggregate back into consumption, investment and the workforce.

### 📈 Markets — *fundamentals + sentiment*
A single asset index whose "fair value" tracks the economy's earnings power,
marked up or down by **sentiment** — a behavioral premium driven by confidence
and price momentum. Momentum lets **bubbles** form; stretched, euphoric markets
are fragile and can snap into a **crash** that wipes value off every
household's invested wealth.

### 🤝 Society — *inequality, cohesion, unrest, confidence*
Runs last, observing everything else. It measures wealth **inequality** (Gini),
tracks social **cohesion** (eroded by inequality and joblessness, rebuilt by
education and broad growth), builds **unrest** pressure that can erupt suddenly,
and forms forward-looking **confidence** — the behavioral signal that loops back
into spending, hiring and markets next tick.

---

## Architecture

```
civos/
├── engine/
│   ├── world.py        # World: the complete mutable state of a civilization
│   ├── state.py        # typed macro-state containers per subsystem
│   ├── simulation.py   # Simulation orchestrator + Result (time series)
│   ├── rng.py          # seedable, deterministic randomness
│   └── events.py       # narrative event log
├── subsystems/
│   ├── base.py         # the Subsystem contract (setup / step)
│   ├── technology.py   economy.py   population.py   markets.py   society.py
├── agents.py           # Household — the agent-based human layer
├── scenario.py         # Scenario: JSON-configurable inputs + built-ins
├── reporting/          # metrics snapshots + text report with sparklines
├── cli.py              # `civos run | compare | list`
└── utils.py            # dependency-free stats (gini, clamp, ...)
scenarios/              # baseline.json, tech_boom.json, inequality_spiral.json
tests/                  # pytest suite (invariants, determinism, CLI)
```

The engine is **extensible by design**: a subsystem is just a class with
`setup(world)` and `step(world)`. Drop a new one (climate, energy,
geopolitics, ...) into the pipeline and the loop runs it like the rest.

### Use it as a library

```python
from civos import Simulation, Scenario

scenario = Scenario.builtin("tech_boom")
result = Simulation(scenario).run(years=50)

print(result.final["gdp_per_capita"], result.final["gini"])
gdp_path = result.series("gdp")          # full time series of any metric
result.to_csv("run.csv")                 # export everything
```

---

## Scenarios

A scenario is a small JSON file describing initial conditions and the
parameters that govern the dynamics. You only need to specify what differs from
the model defaults.

```json
{
  "name": "tech_boom",
  "seed": 7,
  "initial": { "agents": 2000 },
  "params": {
    "rnd_intensity": 0.07,
    "breakthrough_rate": 0.09,
    "tech_diffusion": 0.25,
    "education_investment": 0.7
  }
}
```

Built-in presets: **`baseline`** (a stable mixed economy), **`tech_boom`**
(aggressive R&D and fast diffusion), **`inequality_spiral`** (low taxes and
redistribution with capital-biased growth).

---

## Status & roadmap

This is **v0.1** — a working, tested foundation that demonstrates the coupled
dynamics end to end. The model is intentionally stylized; equations are
plausible and bounded rather than empirically calibrated.

Natural next steps:

- **Calibration** of parameters against historical data.
- Additional subsystems: **climate/energy**, **geopolitics/trade**, **public
  health**.
- A **policy/intervention API** to apply shocks and policies mid-run.
- Richer agent heterogeneity (firms as agents, social networks).
- Ensemble/Monte-Carlo runs with confidence bands, and visualization.

Contributions and new scenarios welcome.

## License

MIT.
