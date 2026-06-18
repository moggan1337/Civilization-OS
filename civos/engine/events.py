"""A lightweight event log.

Subsystems emit human-readable events (a breakthrough, a market crash, a
wave of unrest) as the simulation runs. The log is both a narrative of the
run and a structured record that reporting can summarize.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List


@dataclass
class Event:
    tick: int
    year: float
    source: str          # subsystem name, e.g. "technology"
    kind: str            # short machine label, e.g. "breakthrough"
    message: str         # human-readable description
    severity: str = "info"  # info | notable | warning | critical


@dataclass
class EventLog:
    events: List[Event] = field(default_factory=list)

    def emit(
        self,
        tick: int,
        year: float,
        source: str,
        kind: str,
        message: str,
        severity: str = "info",
    ) -> None:
        self.events.append(Event(tick, year, source, kind, message, severity))

    def by_severity(self, *severities: str) -> List[Event]:
        wanted = set(severities)
        return [e for e in self.events if e.severity in wanted]

    def __len__(self) -> int:  # pragma: no cover - trivial
        return len(self.events)
