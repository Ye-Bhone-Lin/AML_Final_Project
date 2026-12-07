#!/usr/bin/env python3
"""Export real simulation rollouts + live Q-values for the Three.js 3D prototype.

Runs all 5 core controllers on paired seed 1000 across all 5 scenarios and saves
compact per-scenario JSON files under `web_3d/data/<scenario>.json` for 60 FPS
interpolated 3D rendering in the browser.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List
import numpy as np

from env import TrafficIntersectionEnv, SCENARIOS, PHASE_NS
from env.scenarios import LANES
from agents import FixedTimerAgent, TabularQLearningAgent, DoubleDQNAgent

ROOT = Path(__file__).resolve().parent
CKPT_DIR = ROOT / "checkpoints"
OUT_DIR = ROOT / "web_3d" / "data"

LANE_TO_IDX = {l: i for i, l in enumerate(LANES)}  # N:0, S:1, E:2, W:3
SEED = 1000


def load_core_agents() -> Dict[str, object]:
    agents: Dict[str, object] = {
        "fixed": FixedTimerAgent(green_duration=25),
    }

    q_agent = TabularQLearningAgent()
    q_agent.load(CKPT_DIR / "q_learning.npz")
    agents["qlearning"] = q_agent

    intelli = DoubleDQNAgent(name="IntelliLight", double_q=False, dueling=False, semi_mdp=False)
    intelli.load(CKPT_DIR / "intellilight_2018.pt")
    agents["intellilight"] = intelli

    liang = DoubleDQNAgent(name="3DQN", double_q=True, dueling=True, semi_mdp=False)
    liang.load(CKPT_DIR / "liang_2019.pt")
    agents["liang"] = liang

    dqn = DoubleDQNAgent(name="SemiMDP-DDQN (Ours)")
    dqn.load(CKPT_DIR / "dqn_best.pt")
    agents["dqn"] = dqn

    return agents


def query_q_values(agent, state: np.ndarray, obs: dict):
    if isinstance(agent, DoubleDQNAgent):
        q = agent.get_q_values(state)
        return [round(float(q[0]), 3), round(float(q[1]), 3)]
    if isinstance(agent, TabularQLearningAgent):
        idx = agent.discretize(obs)
        q = agent.q_table[idx]
        return [round(float(q[0]), 3), round(float(q[1]), 3)]
    return None


def capture_controller_replay(agent, scenario: str, seed: int = SEED) -> dict:
    """Run one full episode capturing 1 Hz vehicle states + live Q-values."""
    env = TrafficIntersectionEnv(scenario=scenario, seed=seed, record_frames=False)
    state = env.reset(record_frames=False)
    agent.reset(scenario)

    # Monkey-patch _snapshot_frame to attach vehicle IDs & speed cleanly
    frames: List[dict] = []
    last_q = [None]
    last_action = [0]

    orig_sim = env._simulate_seconds

    def wrapped_sim(seconds: int, yellow: bool) -> float:
        env.is_yellow = yellow
        accrued = 0.0
        for _ in range(seconds):
            if env.time_s >= env.duration_s:
                break
            env._spawn_vehicles_at(env.time_s)
            env._step_physics_substep(0.5)
            env._step_physics_substep(0.5)
            env.time_s += 1
            if not yellow:
                env.elapsed_green += 1

            ns_q, _, _, _ = env._pair_metrics(("N", "S"))
            ew_q, _, _, _ = env._pair_metrics(("E", "W"))
            tot_q = ns_q + ew_q
            accrued += tot_q
            env.queue_history.append(tot_q)
            env.ns_queue_history.append(ns_q)
            env.ew_queue_history.append(ew_q)
            env.phase_history.append(-1 if yellow else env.phase)

            avg_w = float(np.mean([v.wait_time for v in env.all_vehicles])) if env.all_vehicles else 0.0
            env.wait_history.append(avg_w)
            cleared = sum(1 for v in env.all_vehicles if v.cleared)

            # Compact visible vehicle list: [vid, lane_idx, pos, speed, wait_time]
            cars = []
            for lane in LANES:
                li = LANE_TO_IDX[lane]
                for c in env.lanes[lane]:
                    if 70.0 <= c.pos <= 285.0:
                        cars.append([
                            c.vid,
                            li,
                            round(c.pos, 2),
                            round(c.speed, 1),
                            round(c.wait_time, 1),
                        ])

            frames.append({
                "t": env.time_s,
                "p": env.phase,
                "y": 1 if env.is_yellow else 0,
                "eg": env.elapsed_green,
                "nq": ns_q,
                "eq": ew_q,
                "aw": round(avg_w, 2),
                "cl": cleared,
                "sw": env.switches,
                "ov": [len(env.overflow[l]) for l in LANES],
                "q": last_q[0],
                "act": last_action[0],
                "c": cars,
            })
        return accrued

    # Re-run cleanly from t=0 with wrapped recorder
    env = TrafficIntersectionEnv(scenario=scenario, seed=seed, record_frames=False)
    env._simulate_seconds = wrapped_sim
    state = env.reset(record_frames=False)
    agent.reset(scenario)

    done = False
    while not done:
        obs = env.get_raw_observation()
        last_q[0] = query_q_values(agent, state, obs)
        action = agent.select_action(state, obs, training=False)
        last_action[0] = int(action)
        state, _, done, _ = env.step(action)

    metrics = env.get_episode_metrics()
    return {
        "name": agent.name,
        "summary": {k: round(float(v), 2) for k, v in metrics.items()},
        "frames": frames,
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    agents = load_core_agents()

    manifest = {
        "seed": SEED,
        "controllers": [
            {"key": "fixed", "name": "FixedTime", "tag": "Pre-timed Baseline (25s)"},
            {"key": "qlearning", "name": "Q-Learning", "tag": "Abdulhai et al. (2003)"},
            {"key": "intellilight", "name": "IntelliLight", "tag": "Wei et al. (KDD 2018)"},
            {"key": "liang", "name": "3DQN", "tag": "Liang et al. (IEEE TVT 2019)"},
            {"key": "dqn", "name": "SemiMDP-DDQN (Ours)", "tag": "Proposed Semi-MDP Double DQN"},
        ],
        "scenarios": [],
    }

    for scen_key, spec in SCENARIOS.items():
        print(f"Exporting 3D replay data for scenario: {scen_key}...")
        scen_payload = {
            "key": scen_key,
            "title": spec.title,
            "description": spec.description,
            "duration_s": spec.duration_s,
            "segments": [
                {"start": seg.start_s, "end": seg.end_s, "rates": seg.rates}
                for seg in spec.segments
            ],
            "controllers": {},
        }
        for ctrl_key, agent in agents.items():
            replay = capture_controller_replay(agent, scen_key, SEED)
            scen_payload["controllers"][ctrl_key] = replay
            print(
                f"  {ctrl_key:13s} -> {len(replay['frames'])} frames | "
                f"avg_wait={replay['summary']['avg_wait_time']:5.2f}s | "
                f"switches={replay['summary']['switches']:.0f}"
            )

        out_path = OUT_DIR / f"{scen_key}.json"
        out_path.write_text(json.dumps(scen_payload, separators=(",", ":")), encoding="utf-8")
        size_mb = out_path.stat().st_size / (1024 * 1024)
        print(f"  Saved {out_path.name} ({size_mb:.2f} MB)")

        manifest["scenarios"].append({
            "key": scen_key,
            "title": spec.title,
            "description": spec.description,
            "file": f"data/{scen_key}.json",
        })

    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"\nAll 3D replay bundles exported cleanly to {OUT_DIR}")


if __name__ == "__main__":
    main()
