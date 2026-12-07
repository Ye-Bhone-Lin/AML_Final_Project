"""Traffic demand scenarios and deterministic arrival-schedule generator.

Uses Common Random Numbers (CRN): given a (scenario_name, seed) pair, the exact
same vehicle arrival timestamps and approach assignments are pre-generated so
every controller is evaluated on identical traffic streams.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple
import numpy as np

LANES = ("N", "S", "E", "W")


@dataclass(frozen=True)
class TrafficSegment:
    """Piecewise-constant Poisson arrival rates (vehicles/sec) over [start_s, end_s)."""
    start_s: int
    end_s: int
    rates: Dict[str, float]  # keys: "N", "S", "E", "W"


@dataclass(frozen=True)
class ScenarioSpec:
    name: str
    title: str
    description: str
    duration_s: int
    segments: Tuple[TrafficSegment, ...]
    is_training_regime: bool = True


SCENARIOS: Dict[str, ScenarioSpec] = {
    "balanced": ScenarioSpec(
        name="balanced",
        title="Balanced Normal Flow",
        description="Symmetric moderate arrival rates across all four approaches.",
        duration_s=600,
        segments=(
            TrafficSegment(0, 600, {"N": 0.16, "S": 0.16, "E": 0.16, "W": 0.16}),
        ),
        is_training_regime=True,
    ),
    "asymmetric": ScenarioSpec(
        name="asymmetric",
        title="Asymmetric Rush Hour",
        description="Heavy N-S arterial rush hour with light E-W cross-street traffic.",
        duration_s=600,
        segments=(
            TrafficSegment(0, 600, {"N": 0.34, "S": 0.30, "E": 0.07, "W": 0.07}),
        ),
        is_training_regime=True,
    ),
    "wave_shift": ScenarioSpec(
        name="wave_shift",
        title="Dynamic Wave Shift",
        description="Dominant demand shifts mid-episode from N-S rush to E-W rush and back.",
        duration_s=600,
        segments=(
            TrafficSegment(0, 200, {"N": 0.35, "S": 0.32, "E": 0.06, "W": 0.06}),
            TrafficSegment(200, 400, {"N": 0.06, "S": 0.06, "E": 0.35, "W": 0.32}),
            TrafficSegment(400, 600, {"N": 0.30, "S": 0.28, "E": 0.10, "W": 0.10}),
        ),
        is_training_regime=True,
    ),
    "heavy_surge": ScenarioSpec(
        name="heavy_surge",
        title="Unseen Heavy Surge",
        description="Out-of-distribution pulsed heavy directional spikes never seen during training.",
        duration_s=600,
        segments=(
            TrafficSegment(0, 120, {"N": 0.24, "S": 0.24, "E": 0.20, "W": 0.20}),
            TrafficSegment(120, 300, {"N": 0.16, "S": 0.16, "E": 0.42, "W": 0.40}),
            TrafficSegment(300, 480, {"N": 0.42, "S": 0.40, "E": 0.16, "W": 0.16}),
            TrafficSegment(480, 600, {"N": 0.18, "S": 0.18, "E": 0.18, "W": 0.18}),
        ),
        is_training_regime=False,
    ),
    "oversaturated": ScenarioSpec(
        name="oversaturated",
        title="Oversaturated Demand (V/C > 1)",
        description="Total arrival rate exceeds physical intersection discharge capacity (failure limit).",
        duration_s=600,
        segments=(
            TrafficSegment(0, 600, {"N": 0.40, "S": 0.40, "E": 0.40, "W": 0.40}),
        ),
        is_training_regime=False,
    ),
}


def generate_arrivals(scenario_name: str, seed: int) -> Dict[int, List[str]]:
    """Pre-generate a deterministic map of {second -> list of lane spawns}.

    For each second t and lane l, arrivals are sampled from Poisson(rate),
    capped at 1 vehicle per lane per second to respect minimum entry headway.
    """
    if scenario_name not in SCENARIOS:
        raise ValueError(f"Unknown scenario '{scenario_name}'. Valid: {list(SCENARIOS)}")

    spec = SCENARIOS[scenario_name]
    rng = np.random.default_rng(seed)
    schedule: Dict[int, List[str]] = {}

    for seg in spec.segments:
        for t in range(seg.start_s, seg.end_s):
            spawns: List[str] = []
            for lane in LANES:
                rate = seg.rates[lane]
                # Bernoulli approximation of Poisson arrival per 1s slot (headway >= 1s)
                if rng.random() < (1.0 - np.exp(-rate)):
                    spawns.append(lane)
            if spawns:
                schedule[t] = spawns

    return schedule
