"""Render a run as a terminal report: headline table, trends and a timeline.

Everything here is plain text (Unicode block characters for sparklines) so
a report renders anywhere without plotting libraries.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, List, Sequence

if TYPE_CHECKING:  # avoid a circular import at runtime
    from civos.engine.simulation import Result

_SPARK_CHARS = "▁▂▃▄▅▆▇█"


def sparkline(values: Sequence[float], width: int = 40) -> str:
    """Render a numeric series as a compact Unicode sparkline."""
    if not values:
        return ""
    # Downsample to roughly `width` buckets so long runs stay readable.
    if len(values) > width:
        step = len(values) / width
        sampled = [values[int(i * step)] for i in range(width)]
    else:
        sampled = list(values)

    lo = min(sampled)
    hi = max(sampled)
    if hi - lo < 1e-12:
        return _SPARK_CHARS[0] * len(sampled)

    out = []
    for v in sampled:
        idx = int((v - lo) / (hi - lo) * (len(_SPARK_CHARS) - 1))
        out.append(_SPARK_CHARS[idx])
    return "".join(out)


def _fmt(value: float, kind: str) -> str:
    if kind == "pct":
        return f"{value * 100:6.2f}%"
    if kind == "int":
        return f"{int(round(value)):>10,}"
    if kind == "money":
        return f"{value:>12,.1f}"
    return f"{value:>10.3f}"


# (metric key, label, kind) for the headline summary.
_HEADLINE = [
    ("population", "Population", "int"),
    ("gdp", "GDP", "money"),
    ("gdp_per_capita", "GDP / capita", "money"),
    ("real_growth", "Real growth", "pct"),
    ("unemployment_rate", "Unemployment", "pct"),
    ("inflation", "Inflation", "pct"),
    ("tech_level", "Tech level", "num"),
    ("breakthroughs", "Breakthroughs", "int"),
    ("market_index", "Market index", "money"),
    ("gini", "Inequality (Gini)", "num"),
    ("cohesion", "Cohesion", "num"),
    ("unrest", "Unrest", "num"),
    ("education", "Education", "num"),
    ("wellbeing", "Wellbeing", "num"),
]

# Metrics shown as trend sparklines.
_TRENDS = [
    ("gdp", "GDP"),
    ("real_growth", "Real growth"),
    ("unemployment_rate", "Unemployment"),
    ("inflation", "Inflation"),
    ("tech_level", "Tech level"),
    ("market_index", "Market index"),
    ("gini", "Inequality"),
    ("unrest", "Unrest"),
    ("wellbeing", "Wellbeing"),
    ("confidence", "Confidence"),
]


def render_report(result: "Result", max_events: int = 12) -> str:
    """Produce the full text report for a finished run."""
    lines: List[str] = []
    scn = result.scenario
    first = result.history[0] if result.history else {}
    last = result.final

    width = 64
    lines.append("=" * width)
    lines.append(f"  CIVILIZATION-OS  ·  scenario: {scn.name}")
    if scn.description:
        lines.append(f"  {scn.description}")
    lines.append(
        f"  {first.get('year', '?')} → {last.get('year', '?')}"
        f"   ·   seed {scn.seed}   ·   {len(result.history)} ticks"
    )
    lines.append("=" * width)

    # Headline: start vs end.
    lines.append("")
    lines.append(f"  {'Indicator':<20}{'Start':>14}{'End':>14}")
    lines.append("  " + "-" * (20 + 28))
    for key, label, kind in _HEADLINE:
        if key not in last:
            continue
        start_s = _fmt(first.get(key, 0.0), kind)
        end_s = _fmt(last.get(key, 0.0), kind)
        lines.append(f"  {label:<20}{start_s:>14}{end_s:>14}")

    # Trends.
    lines.append("")
    lines.append("  TRENDS")
    lines.append("  " + "-" * (width - 4))
    for key, label in _TRENDS:
        series = result.series(key)
        if not series:
            continue
        lines.append(f"  {label:<14}{sparkline(series)}")

    # Notable events.
    if result.world is not None:
        notable = result.world.events.by_severity("notable", "warning", "critical")
        if notable:
            lines.append("")
            lines.append("  NOTABLE EVENTS")
            lines.append("  " + "-" * (width - 4))
            shown = notable[-max_events:]
            if len(notable) > max_events:
                lines.append(f"  … {len(notable) - max_events} earlier event(s)")
            for ev in shown:
                marker = {"critical": "✗", "warning": "!", "notable": "+"}.get(
                    ev.severity, "·"
                )
                lines.append(f"  {marker} {ev.year:7.1f}  {ev.message}")

    lines.append("")
    lines.append("=" * width)
    return "\n".join(lines)
