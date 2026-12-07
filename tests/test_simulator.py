"""Unit tests verifying traffic simulator invariants & paired CRN fairness."""

from __future__ import annotations

import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from env import TrafficIntersectionEnv, generate_arrivals, SCENARIOS
from agents import FixedTimerAgent, WebsterAgent, SOTLAgent, MaxPressureAgent, ReactiveActuatedAgent


def test_deterministic_crn_arrivals() -> None:
    a1 = generate_arrivals("wave_shift", seed=1234)
    a2 = generate_arrivals("wave_shift", seed=1234)
    assert a1 == a2, "Arrival schedule must be 100% deterministic for the same seed."

    # Verify all published non-RL baselines face identical spawned vehicle counts
    counts = []
    for agent in (
        FixedTimerAgent(25),
        WebsterAgent(),
        SOTLAgent(),
        MaxPressureAgent(),
        ReactiveActuatedAgent(),
    ):
        env = TrafficIntersectionEnv(scenario="asymmetric", seed=1234)
        state = env.reset()
        agent.reset("asymmetric")
        done = False
        while not done:
            action = agent.select_action(state, env.get_raw_observation(), training=False)
            state, _, done, _ = env.step(action)
        counts.append(env.get_episode_metrics()["total_spawned"])
    assert len(set(counts)) == 1, f"Spawned counts diverged: {counts}"


def test_non_overlapping_vehicles_and_valid_state() -> None:
    env = TrafficIntersectionEnv(scenario="heavy_surge", seed=77)
    state = env.reset()
    assert state.shape == (10,)
    assert np.all(np.isfinite(state))

    done = False
    while not done:
        state, reward, done, info = env.step(0)
        assert np.all(np.isfinite(state))
        assert np.isfinite(reward)
        for lane, cars in env.lanes.items():
            for i in range(1, len(cars)):
                spacing = cars[i - 1].pos - cars[i].pos
                assert spacing >= env.MIN_SPACING - 1e-4, (
                    f"Car overlap detected on lane {lane}: spacing={spacing:.3f}"
                )


def test_all_scenarios_run_cleanly() -> None:
    for scen in SCENARIOS:
        env = TrafficIntersectionEnv(scenario=scen, seed=42)
        env.reset()
        done = False
        while not done:
            _, _, done, _ = env.step(0)
        m = env.get_episode_metrics()
        assert m["total_spawned"] > 0
        assert 0.0 <= m["clearance_rate"] <= 1.0


if __name__ == "__main__":
    test_deterministic_crn_arrivals()
    test_non_overlapping_vehicles_and_valid_state()
    test_all_scenarios_run_cleanly()
    print("All simulator invariant tests PASSED.")
