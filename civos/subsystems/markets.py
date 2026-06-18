"""Markets: asset prices as fundamentals plus behavioral sentiment.

A single asset index stands in for the financial market. Its "fair value"
(``fundamental``) tracks the earnings power of the economy. The traded
``index`` is the fundamental marked up or down by *sentiment* — a
behavioral premium driven by confidence and price momentum. When sentiment
runs hot a bubble inflates; bubbles are fragile and can snap into a crash,
which wipes value off every household's invested wealth.
"""

from __future__ import annotations

from civos.subsystems.base import Subsystem
from civos.engine.world import World
from civos.utils import clamp, mean


class Markets(Subsystem):
    name = "markets"

    def setup(self, world: World) -> None:
        m = world.markets
        m.index = world.param("market_index", 100.0)
        m.fundamental = m.index
        m.sentiment = 0.0

    def step(self, world: World) -> None:
        m = world.markets
        eco = world.economy
        soc = world.society
        dt = world.dt

        prev_index = m.index
        m.crash = False

        # 1. Fundamentals drift with the real economy plus a baseline real
        #    return on capital (retained earnings).
        fundamental_growth = clamp(eco.real_growth, -0.5, 0.5) + 0.01
        m.fundamental *= 1.0 + fundamental_growth * dt
        m.fundamental = max(m.fundamental, 1.0)

        # 2. Sentiment: mean-reverting, but pushed by optimism and momentum.
        #    Momentum (chasing recent gains) is what lets bubbles form.
        avg_risk = mean([a.risk_appetite for a in world.agents]) or 0.5
        sentiment_gain = world.param("sentiment_gain", 1.0)
        momentum = world.param("momentum_factor", 1.5) * m.last_return
        target = sentiment_gain * (soc.confidence - 0.5) * (0.5 + avg_risk) + momentum
        reversion = world.param("sentiment_reversion", 0.6)
        noise = world.rng.normal(0.0, world.param("market_noise", 0.03))
        m.sentiment = clamp(
            reversion * m.sentiment + (1.0 - reversion) * target + noise, -0.9, 4.0
        )

        # 3. A stretched, euphoric market is fragile: the more overvalued and
        #    the more unrest, the higher the chance of a crash this tick.
        crash_threshold = world.param("crash_threshold", 0.6)
        if m.sentiment > crash_threshold:
            crash_prob = world.param("crash_sensitivity", 0.2) * (
                m.sentiment - crash_threshold
            ) + 0.2 * soc.unrest
            if world.rng.chance(crash_prob * dt):
                m.sentiment = -0.4 - 0.3 * world.rng.uniform(0.0, 1.0)
                m.crash = True

        # 4. Price = fundamentals revalued by sentiment.
        m.index = max(m.fundamental * (1.0 + m.sentiment), 1.0)
        m.valuation_gap = (m.index - m.fundamental) / m.fundamental
        m.last_return = (m.index - prev_index) / prev_index if prev_index > 0 else 0.0
        m.volatility = 0.7 * m.volatility + 0.3 * abs(m.last_return)

        if m.crash:
            world.log(
                self.name,
                "crash",
                f"Market crash: index fell {m.last_return * 100:.1f}%.",
                severity="critical",
            )

        # 5. Mark household portfolios to market.
        for agent in world.agents:
            agent.wealth = max(agent.wealth + agent.invested * m.last_return, 0.0)
