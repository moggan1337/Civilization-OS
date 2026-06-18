<div align="center">

# 🌍 Civilization-OS

### A simulation engine for the future

*Model the coupled dynamics of an entire society — its economy, technology,
markets, social fabric and the people themselves — and run them forward
through time.*

[Overview](#overview) · [Quick start](#quick-start) · [The model](#the-model) ·
[Parameters](#parameter-reference) · [Metrics](#metrics-reference) ·
[CLI](#cli-reference) · [API](#python-api) · [Extending](#extending-the-engine)

</div>

---

## Table of contents

- [Overview](#overview)
- [Why this design](#why-this-design)
- [Quick start](#quick-start)
- [Core concepts](#core-concepts)
- [The model](#the-model)
  - [Technology](#-technology--endogenous-growth--breakthroughs)
  - [Economy](#-economy--cobb-douglas-production)
  - [Population](#-population--the-agent-based-human-layer)
  - [Markets](#-markets--fundamentals--sentiment)
  - [Society](#-society--inequality-cohesion-unrest-confidence)
- [Parameter reference](#parameter-reference)
- [Metrics reference](#metrics-reference)
- [CLI reference](#cli-reference)
- [Python API](#python-api)
- [Writing scenarios](#writing-scenarios)
- [Extending the engine](#extending-the-engine)
- [Reproducibility](#reproducibility)
- [Testing](#testing)
- [Project layout](#project-layout)
- [Interpreting results & caveats](#interpreting-results--caveats)
- [Roadmap](#roadmap)
- [FAQ](#faq)
- [License](#license)

---

## Overview

Civilization-OS (`civos`) is a sandbox for asking **"what if?"** about the
trajectory of a society and watching the consequences ripple across every
domain at once:

> *What happens to inequality and social cohesion if automation doubles
> productivity over twenty years? When does an asset bubble tip into a crash,
> and who absorbs the losses? Does redistribution buy stability — and at what
> cost to growth? How does an aging population reshape the labor market?*

It is built for **governments, businesses, investors and researchers** who need
to reason about plausible futures. It is **not a forecast** of any single
future — it is an engine for exploring how the futures branch.

```
================================================================
  CIVILIZATION-OS  ·  scenario: tech_boom
  Heavy R&D investment, fast diffusion, frequent breakthroughs.
  2025.0 → 2075.0   ·   seed 7   ·   51 ticks
================================================================

  Indicator                    Start           End
  ------------------------------------------------
  Population                   2,000         3,071
  GDP                          842.4      69,290.2
  GDP / capita                   0.4          22.7
  Real growth                  0.00%         8.05%
  Tech level                   1.000        11.991
  Breakthroughs                    0             3
  Market index                 100.0      18,000.5
  Inequality (Gini)            0.000         0.617
  Cohesion                     0.700         0.732
  Unrest                       0.000         0.183
  Wellbeing                    0.500         0.743

  TRENDS
  ------------------------------------------------------------
  GDP           ▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▂▂▂▂▂▂▂▃▃▃▄▄▅▅▅▆▇█
  Tech level    ▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▂▂▂▂▂▂▂▃▃▃▃▃▃▄▄▄▅▅▅▆▆▆▇▇█
  Market index  ▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▂▂▂▂▂▃▃▃▄▄▅▅▆▇█
  Wellbeing     ▁▇▇▇█▇▇▇▇▇▇▇▇▇▇▇▇▇▇▇▇▇▇▇▆▆▇▆▇▆▇▆▆▆▆▆▇▆▇▇
================================================================
```

---

## Why this design

The core bet of Civilization-OS is that interesting macro behavior —
recessions, bubbles, civil unrest, demographic transitions — **emerges from
interaction** rather than being scripted. So the engine is a **hybrid model**:

- An **agent-based layer** of heterogeneous households (the *human-behavior*
  core). Each has its own age, skill, wealth, risk appetite and consumption
  preference, and makes its own decisions every tick.
- A **macro layer** (production, prices, technology, asset markets, social
  indicators) whose state is *derived from* and *fed back into* those agents.

Micro choices aggregate into macro outcomes; macro conditions (wages,
unemployment, confidence, market returns) flow back down onto individuals.
**That feedback loop is the whole point.**

Three deliberate constraints keep it honest and usable:

| Principle | Why |
|---|---|
| **Pure standard library** | No numpy/pandas/plotting deps. Runs anywhere Python 3.9+ runs. |
| **Deterministic** | A given seed reproduces a run *exactly* — essential for comparison, debugging and tests. |
| **Extensible** | A subsystem is just a class with `setup`/`step`. New domains drop into the pipeline. |

---

## Quick start

No dependencies are required to **run** a simulation.

```bash
# Run a built-in scenario for 50 years and print a report
python -m civos run --builtin baseline --years 50

# Run a scenario file and export the full time series to CSV
python -m civos run --scenario scenarios/tech_boom.json --years 60 --csv out.csv

# Compare scenarios on a single metric
python -m civos compare baseline tech_boom inequality_spiral --metric gdp_per_capita

# List the built-in scenarios
python -m civos list
```

Install it as a package to get the `civos` console command and the test deps:

```bash
pip install -e ".[dev]"

civos run --builtin tech_boom --years 50
pytest
```

Requirements: **Python ≥ 3.9**. Runtime dependencies: **none**.

---

## Core concepts

| Concept | What it is |
|---|---|
| **`World`** | The complete mutable state of one civilization: the macro state of every subsystem, the list of household agents, the clock, the RNG and the event log. |
| **Tick** | One simulation step. Defaults to **one year** (`ticks_per_year` is configurable). |
| **`Subsystem`** | A domain model with `setup(world)` (once) and `step(world)` (each tick). The five built-ins run in a fixed order. |
| **`Household`** | An agent — a representative household with demographic state and stable behavioral traits. |
| **`Scenario`** | JSON-configurable initial conditions and parameters. Unspecified keys fall back to model defaults. |
| **`Simulation`** | Builds a `World` from a `Scenario` and drives the tick loop. |
| **`Result`** | The output of a run: the full per-tick metrics history plus the event log and final world. |

Each tick the subsystems run **in order**, each consuming what the previous
produced:

```
technology → economy → population → markets → society → (next tick)
     │           │           │          │         │
   sets        sets       reacts:     prices    observes everything;
   TFP A     Y, wages,    employs,    assets,   sets confidence + unrest
            inflation     consumes,   marks      that feed back next tick
                          invests     portfolios
```

Society runs last on purpose: it measures the results of everything else, then
emits the **confidence** and **unrest** signals that the other subsystems read
on the *following* tick — closing the loop.

---

## The model

Time step `dt = 1 / ticks_per_year` (so `dt = 1` for the default annual step).
All state variables are clamped to sane ranges so nothing diverges or goes
non-finite.

### 🔬 Technology — *endogenous growth + breakthroughs*

R&D spending (a share of GDP) accumulates into a depreciating stock of
knowledge that pushes the technology frontier `level` upward. Most progress is
gradual; rare **stochastic breakthroughs** jump the frontier. New technology
only matters once it **diffuses** into use, gated by an adoption term that
education accelerates.

```
investment      = rnd_intensity · GDP · dt
research_stock  = research_stock · (1 − knowledge_depreciation · dt) + investment
level          *= 1 + (base_tech_growth + research_yield · rnd_intensity) · dt
# breakthrough with probability  breakthrough_rate · (1 + 2·rnd_intensity) · dt
#   on fire:  level *= 1 + breakthrough_size · U(0.5, 2.0)
adoption       += tech_diffusion · (0.5 + education) · (1 − adoption) · dt
```

The realized **total factor productivity** handed to the economy discounts the
frontier by how much of it is actually adopted:
`A = level · (0.4 + 0.6 · adoption)`.

### 🏭 Economy — *Cobb-Douglas production*

Output is produced from capital `K`, effective labor `L` (employment weighted
by skill) and productivity `A`, with civil unrest acting as a drag:

```
L  = employed · average_skill
Y  = A · K^capital_share · L^(1 − capital_share) · (1 − unrest_output_drag · unrest)
```

Capital accumulates from the savings households funded last tick; factor prices
come from marginal products; inflation responds to the demand/supply gap with
inertia:

```
K            += (investment − capital_depreciation · K) · dt
wage          = (1 − capital_share) · Y / employed
interest_rate = capital_share · Y / K − capital_depreciation
gap           = (consumption + investment + tax_rate·Y_prev − Y_prev) / Y_prev
inflation     = 0.7 · inflation + 0.3 · (target_inflation + inflation_sensitivity · gap)
```

The government books a fiscal balance from `tax_rate` revenue minus
`govt_spending_ratio` spending.

### 👥 Population — *the agent-based human layer*

This is where the people live. Each tick:

1. **Demographics** — everyone ages; mortality rises with age (a Gompertz-like
   curve); births scale with the working-age population and `birth_rate`, and
   *fall* as education rises (a demographic transition).
2. **Employment** — the number of jobs is set by the economy's growth and
   society's confidence around a `natural_unemployment` floor; the
   **highest-skill** workers are hired first.
3. **Income & redistribution** — employed agents earn wages in proportion to
   skill; the government taxes income and returns a `redistribution` share as
   transfers (universal + targeted at the unemployed).
4. **Behavior** — each household chooses consumption via a marginal propensity
   that *rises with confidence and falls with wealth*, keeps at least
   subsistence, then allocates a fraction of wealth to markets based on its
   **risk appetite × confidence × market sentiment**.
5. **Skills** evolve: learning-by-doing while employed, atrophy while
   unemployed.

Aggregate consumption and savings flow back to the economy as next tick's
demand and investment.

### 📈 Markets — *fundamentals + sentiment*

A single asset index stands in for the financial market. Its **fundamental**
("fair value") tracks the earnings power of the economy; the traded **index**
is that fundamental revalued by **sentiment** — a behavioral premium driven by
confidence and price **momentum**.

```
fundamental *= 1 + (clamp(real_growth, −0.5, 0.5) + 0.01) · dt
target       = sentiment_gain · (confidence − 0.5) · (0.5 + avg_risk) + momentum_factor · last_return
sentiment    = sentiment_reversion · sentiment + (1 − sentiment_reversion) · target + noise
index        = fundamental · (1 + sentiment)
```

Momentum lets **bubbles** inflate. A stretched, euphoric market is fragile: the
more overvalued (and the more social unrest), the higher the chance of a
**crash** that snaps sentiment negative and wipes value off every household's
invested wealth.

### 🤝 Society — *inequality, cohesion, unrest, confidence*

Runs last, observing everything. It measures wealth **inequality** directly
from the agents (Gini), evolves **education** toward a target set by public
investment and prosperity, and updates the social state:

```
cohesion → 0.9 − gini − 0.8·unemployment + 0.3·education + 2·growth
pressure  = 0.8·gini + 0.7·unemployment + 0.4·inflation_pain − 0.6·cohesion
unrest   += unrest_rate · (pressure − unrest) · dt      # plus sudden eruptions
confidence = 0.7·confidence + 0.3·(0.5 + 3·growth − 0.6·unemployment
                                   − 0.7·unrest + 0.5·market_return)
```

**Confidence** and **unrest** are the channels through which the social mood
loops back into spending, hiring, markets and output on the next tick.

---

## Parameter reference

Set any of these under `"params"` in a scenario (or `"initial"` where noted).
Only specify what differs from the defaults.

### Initial conditions (`initial`)

| Key | Default | Meaning |
|---|---|---|
| `agents` | `2000` | Number of household agents to simulate. |
| `initial_wealth_mu` | `1.0` | Mean (log) of the starting wealth distribution. |
| `initial_wealth_sigma` | `0.8` | Spread of starting wealth → seeds initial inequality. |

### Technology

| Param | Default | Meaning |
|---|---|---|
| `tech_level` | `1.0` | Starting frontier index. |
| `rnd_intensity` | `0.02` | R&D spend as a share of GDP. |
| `tech_adoption` | `0.5` | Starting adoption (diffusion) level. |
| `research_yield` | `0.4` | How strongly R&D converts to frontier growth. |
| `base_tech_growth` | `0.005` | Baseline annual drift of the frontier. |
| `knowledge_depreciation` | `0.03` | Annual decay of the knowledge stock. |
| `tech_diffusion` | `0.12` | Speed adoption chases the frontier. |
| `breakthrough_rate` | `0.04` | Base annual probability of a breakthrough. |
| `breakthrough_size` | `0.04` | Base size of a breakthrough jump. |

### Economy

| Param | Default | Meaning |
|---|---|---|
| `capital_stock` | `3000.0` | Starting capital `K`. |
| `capital_share` | `0.35` | `α` in Cobb-Douglas (capital's share of output). |
| `capital_depreciation` | `0.06` | Annual capital depreciation. |
| `tax_rate` | `0.25` | Income tax rate. |
| `govt_spending_ratio` | `0.28` | Government spending as a share of GDP (fiscal balance). |
| `target_inflation` | `0.02` | Inflation anchor. |
| `inflation_sensitivity` | `0.3` | Inflation response to the demand/supply gap. |
| `unrest_output_drag` | `0.4` | Fraction of output destroyed at maximum unrest. |
| `investment_propensity` | `1.0` | Share of aggregate savings that becomes investment. |

### Population

| Param | Default | Meaning |
|---|---|---|
| `birth_rate` | `0.045` | Births per working-age person per year (pre-transition). |
| `natural_unemployment` | `0.05` | Structural unemployment floor. |
| `employment_sensitivity` | `1.2` | How strongly hiring responds to growth. |
| `redistribution` | `0.5` | Share of tax revenue returned as household transfers. |
| `subsistence` | `0.2` | Minimum consumption, as a multiple of the wage. |
| `skill_growth` | `0.05` | Learning-by-doing rate while employed. |
| `skill_decay` | `0.02` | Skill atrophy rate while unemployed. |

### Markets

| Param | Default | Meaning |
|---|---|---|
| `market_index` | `100.0` | Starting asset index. |
| `sentiment_gain` | `1.0` | How strongly confidence moves sentiment. |
| `momentum_factor` | `1.5` | Trend-chasing strength (drives bubbles). |
| `sentiment_reversion` | `0.6` | Mean-reversion inertia of sentiment. |
| `market_noise` | `0.03` | Std-dev of random sentiment shocks. |
| `crash_threshold` | `0.6` | Sentiment level above which crashes become possible. |
| `crash_sensitivity` | `0.2` | How crash probability scales with overvaluation. |

### Society

| Param | Default | Meaning |
|---|---|---|
| `education_index` | `0.5` | Starting education level (also seeds initial skills). |
| `cohesion` | `0.7` | Starting social cohesion. |
| `education_investment` | `0.4` | Public investment driving the education target. |
| `education_rate` | `0.1` | Speed education converges to its target. |
| `cohesion_rate` | `0.2` | Speed cohesion adjusts. |
| `unrest_rate` | `0.15` | Speed unrest tracks its pressure. |

---

## Metrics reference

Every tick the engine records a snapshot. These are the columns in the CSV
export and the keys available via `Result.series(key)`.

| Key | Domain | Meaning |
|---|---|---|
| `tick`, `year` | clock | Step index and decimal calendar year. |
| `population` | population | Total agents alive. |
| `labor_force`, `employed` | population | Working-age agents; of those, employed. |
| `unemployment_rate` | population | Share of the labor force without work. |
| `average_age`, `average_skill` | population | Population means. |
| `dependency_ratio` | population | Dependents per working-age person. |
| `births`, `deaths` | population | Flows this tick. |
| `gdp`, `gdp_per_capita` | economy | Output, total and per person. |
| `real_growth` | economy | Tick-over-tick real GDP growth. |
| `capital_stock`, `productivity` | economy | Capital `K` and TFP `A`. |
| `wage`, `interest_rate` | economy | Factor prices. |
| `price_level`, `inflation` | economy | Price index and its growth. |
| `tax_rate`, `govt_balance` | economy | Fiscal stance (balance as share of GDP). |
| `consumption`, `investment` | economy | Aggregate demand components. |
| `tech_level`, `research_stock` | technology | Frontier and accumulated knowledge. |
| `breakthroughs`, `tech_adoption` | technology | Cumulative jumps; diffusion level. |
| `market_index`, `market_fundamental` | markets | Traded price and fair value. |
| `market_sentiment`, `valuation_gap` | markets | Behavioral premium and over/undervaluation. |
| `market_return`, `volatility` | markets | Last-tick return and smoothed volatility. |
| `gini` | society | Wealth inequality (0 = equal, 1 = maximal). |
| `cohesion`, `unrest` | society | Social trust and civil-unrest pressure. |
| `education`, `wellbeing` | society | Education index and a composite wellbeing proxy. |
| `confidence` | society | Forward-looking optimism driving behavior. |

---

## CLI reference

```
python -m civos <command> [options]      # or `civos <command>` if installed
```

### `run` — simulate a single scenario

| Option | Default | Description |
|---|---|---|
| `--builtin NAME` | `baseline` | Use a built-in scenario (`baseline`, `tech_boom`, `inequality_spiral`). |
| `--scenario FILE` | — | Load a scenario from a JSON file (mutually exclusive with `--builtin`). |
| `--years N` | `50` | Years of simulated time. |
| `--csv PATH` | — | Write the full per-tick metrics history to CSV. |

```bash
python -m civos run --scenario scenarios/inequality_spiral.json --years 75 --csv spiral.csv
```

### `compare` — compare scenarios on one metric

```bash
python -m civos compare baseline tech_boom --years 50 --metric gini
```

Positional args are built-in names *or* paths to scenario files. Options:
`--years N` (default `50`), `--metric KEY` (default `gdp_per_capita`; any key
from the [metrics reference](#metrics-reference)).

### `list` — show built-in scenarios

```bash
python -m civos list
```

---

## Python API

```python
from civos import Simulation, Scenario

# 1. Build a scenario (from a builtin, a file, or in code)
scenario = Scenario.builtin("tech_boom")
# scenario = Scenario.load("scenarios/baseline.json")
# scenario = Scenario(name="custom", seed=1,
#                     initial={"agents": 1000},
#                     params={"tax_rate": 0.4, "redistribution": 0.8})

# 2. Run it
result = Simulation(scenario).run(years=50)

# 3. Inspect the results
print(result.final["gdp_per_capita"], result.final["gini"])
gdp_path = result.series("gdp")        # full time series of any metric
result.to_csv("run.csv")               # export everything

# 4. Read the narrative event log
for event in result.world.events.by_severity("notable", "critical"):
    print(event.year, event.message)
```

Step the world manually for fine-grained control (e.g. to inject a shock):

```python
sim = Simulation(Scenario.builtin("baseline"))
for _ in range(10):
    sim.step()
sim.world.params["tax_rate"] = 0.5    # policy change mid-run
for _ in range(40):
    snapshot = sim.step()
```

Render the text report yourself:

```python
from civos.reporting import render_report
print(render_report(result))
```

---

## Writing scenarios

A scenario is a small JSON file. Only specify what differs from the defaults;
everything else falls back to the model values in the
[parameter reference](#parameter-reference).

```json
{
  "name": "automation_shock",
  "description": "Rapid automation: high productivity, weak redistribution.",
  "seed": 21,
  "start_year": 2025,
  "ticks_per_year": 1,
  "initial": {
    "agents": 2000,
    "initial_wealth_sigma": 1.0
  },
  "params": {
    "rnd_intensity": 0.06,
    "breakthrough_rate": 0.08,
    "tech_diffusion": 0.3,
    "capital_share": 0.5,
    "redistribution": 0.2,
    "tax_rate": 0.18
  }
}
```

| Top-level key | Meaning |
|---|---|
| `name`, `description` | Labels shown in the report. |
| `seed` | RNG seed — controls the entire run's randomness. |
| `start_year` | Calendar year of tick 0. |
| `ticks_per_year` | Temporal resolution (e.g. `4` for quarterly). |
| `initial` | Initial-condition keys (see table above). |
| `params` | Dynamic parameters read by subsystems each tick. |

Unknown top-level keys are rejected, so typos fail loudly rather than being
silently ignored.

---

## Extending the engine

A subsystem is just a class with two methods. Add a new domain — climate,
energy, geopolitics, public health — and the loop runs it like the rest.

```python
from civos.subsystems.base import Subsystem
from civos.engine.world import World

class Climate(Subsystem):
    name = "climate"

    def setup(self, world: World) -> None:
        # read scenario params, initialize any custom state
        self.temperature = world.param("start_temp", 1.1)

    def step(self, world: World) -> None:
        # emissions scale with output; warming drags on productivity
        self.temperature += world.param("warming_rate", 0.02) * world.dt
        world.economy.productivity *= 1.0 - 0.01 * max(self.temperature - 1.5, 0.0)
        if self.temperature > 2.0:
            world.log("climate", "threshold",
                      "Crossed 2°C of warming.", severity="warning")
```

Insert it into the pipeline by editing `DEFAULT_ORDER` in
`civos/subsystems/__init__.py`, or build a custom `Simulation` that assembles
its own subsystem list. To expose new metrics, add fields to the relevant state
container in `civos/engine/state.py` and to `snapshot()` in
`civos/reporting/metrics.py`.

---

## Reproducibility

Every stochastic draw in the engine goes through a single seeded `Rng` owned by
the `World`. Nothing reaches for global random state. Consequently:

- The same scenario + seed produces a **bit-for-bit identical** run.
- Changing only the seed gives an independent sample of the same model.

This is enforced by tests (`test_determinism_same_seed`,
`test_different_seeds_diverge`) and is what makes scenario comparison and
Monte-Carlo ensembles meaningful.

---

## Testing

```bash
pip install -e ".[dev]"   # installs pytest
pytest                    # 24 tests
```

The suite covers the numerical helpers, every-tick invariants (population > 0,
GDP > 0, all social indices in `[0, 1]`, no NaNs/infs), determinism, scenario
loading/validation, the bundled scenario files, the report renderer and the
full CLI.

---

## Project layout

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
│   ├── technology.py  economy.py  population.py  markets.py  society.py
├── agents.py           # Household — the agent-based human layer
├── scenario.py         # Scenario: JSON-configurable inputs + built-ins
├── reporting/          # metrics snapshots + text report with sparklines
├── cli.py              # `civos run | compare | list`
└── utils.py            # dependency-free stats (gini, clamp, ...)
scenarios/              # baseline.json, tech_boom.json, inequality_spiral.json
examples/               # redistribution_experiment.py
tests/                  # pytest suite (invariants, determinism, CLI)
```

---

## Interpreting results & caveats

Civilization-OS is an **intentionally stylized** model. Read it accordingly:

- **It is not calibrated.** Equations are plausible and bounded, not fit to
  historical data. Absolute levels (e.g. "GDP = 4,535") are index values, not
  dollars. Focus on **directions, dynamics and relative comparisons** between
  scenarios.
- **It is a sandbox, not an oracle.** Use it to build intuition about feedback
  loops ("redistribution lowers inequality here, but watch what happens to
  investment"), not to predict 2075.
- **Randomness matters.** Run multiple seeds before drawing conclusions about
  rare events like crashes — a single run can be lucky or unlucky.
- **Agents are representative.** The default 2,000 agents are a *sample*; treat
  population counts as scaled indices, not headcounts.

A good workflow: fix a seed, change *one* parameter at a time, and compare —
exactly what `examples/redistribution_experiment.py` demonstrates.

---

## Roadmap

This is **v0.1** — a working, tested foundation that demonstrates the coupled
dynamics end to end. Natural next steps:

- [ ] **Calibration** against historical data.
- [ ] New subsystems: **climate/energy**, **geopolitics/trade**, **public health**.
- [ ] A first-class **policy/intervention API** for mid-run shocks.
- [ ] Richer heterogeneity: **firms** as agents, social networks, regions.
- [ ] **Monte-Carlo ensembles** with confidence bands and visualization.

Contributions and new scenarios are welcome.

---

## FAQ

**Does it need numpy / an internet connection / a GPU?**
No. Pure Python standard library, fully offline, CPU-only.

**Is this a forecast?**
No — it's a *what-if* engine. See [caveats](#interpreting-results--caveats).

**How long does a run take?**
A 50-year run with 2,000 agents takes well under a second.

**Can I add my own domain?**
Yes — see [Extending the engine](#extending-the-engine).

**How do I make runs reproducible?**
Set the `seed` in your scenario. Same seed → identical run.

---

## License

[MIT](LICENSE).
