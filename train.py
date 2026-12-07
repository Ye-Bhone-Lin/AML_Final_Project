#!/usr/bin/env python3
"""Training pipeline for SmartTrafficRL + published literature RL baselines.

Trains 7 RL models under the same 3-regime training protocol and saves
checkpoints + per-episode CSV logs:

Proposed & Diagnostic Models:
  1. Tabular-Q (Abdulhai 2003)   : Discretized 5D Q-Table (600 episodes)
  2. Double-DQN (Ours, Semi-MDP) : Continuous 10D Semi-MDP Double DQN (450 episodes)
  3. DQN-Narrow (Ablation)       : Trained ONLY on 'balanced' traffic (300 episodes)
  4. DQN-Myopic (Ablation)       : gamma=0.0, no switch/starvation terms (300 episodes)

Published Literature RL Baselines (identical 450-episode budget & state budget):
  5. IntelliLight-2018 (Wei et al., KDD 2018)         : Vanilla DQN + composite L/D/W/C reward
  6. PressLight-2019 (Wei et al., KDD 2019)           : Vanilla DQN + negative pressure reward
  7. Liang-DuelingDDQN-2019 (Liang et al., TVT 2019)  : Dueling Double DQN + delta-wait reward
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path
from typing import Callable, List, Optional, Tuple
import numpy as np
import pandas as pd

from env import TrafficIntersectionEnv
from agents import (
    TabularQLearningAgent,
    DoubleDQNAgent,
    compute_intellilight_reward,
    compute_presslight_reward,
    compute_liang_reward,
    make_intellilight_agent,
    make_presslight_agent,
    make_liang_agent,
)

ROOT = Path(__file__).resolve().parent
CKPT_DIR = ROOT / "checkpoints"
TRAIN_REGIMES = ("balanced", "asymmetric", "wave_shift")
VAL_SEEDS = (9001, 9002, 9003)


def evaluate_validation(agent, scenarios=TRAIN_REGIMES, seeds=VAL_SEEDS) -> Tuple[float, float]:
    """Run deterministic validation suite; returns (mean_avg_wait, mean_max_wait)."""
    waits = []
    max_waits = []
    for scen in scenarios:
        for seed in seeds:
            env = TrafficIntersectionEnv(scenario=scen, seed=seed)
            state = env.reset()
            agent.reset(scen)
            done = False
            while not done:
                obs = env.get_raw_observation()
                action = agent.select_action(state, obs, training=False)
                state, _, done, _ = env.step(action)
            m = env.get_episode_metrics()
            waits.append(m["avg_wait_time"])
            max_waits.append(m["max_wait_time"])
    return float(np.mean(waits)), float(np.mean(max_waits))


def train_q_learning(episodes: int = 600, seed: int = 42) -> None:
    print(f"\n[1/7] Training Tabular Q-Learning (Abdulhai 2003 baseline, {episodes} episodes)...")
    t0 = time.time()
    agent = TabularQLearningAgent(
        alpha=0.18,
        alpha_min=0.02,
        gamma=0.95,
        eps_start=1.0,
        eps_end=0.04,
        eps_decay_episodes=int(episodes * 0.65),
        seed=seed,
    )
    rng = np.random.default_rng(seed)
    rows: List[dict] = []
    best_val_wait = float("inf")
    best_q = None

    for ep in range(1, episodes + 1):
        scen = TRAIN_REGIMES[(ep - 1) % len(TRAIN_REGIMES)]
        ep_seed = int(rng.integers(1, 50000))
        env = TrafficIntersectionEnv(scenario=scen, seed=ep_seed)
        state = env.reset()
        done = False
        ep_reward = 0.0
        td_errors = []

        while not done:
            obs = env.get_raw_observation()
            action = agent.select_action(state, obs, training=True)
            next_state, reward, done, info = env.step(action)
            next_obs = info["obs"]
            td = agent.update(obs, action, reward, next_obs, done, step_dt=info["step_dt"])
            td_errors.append(td)
            ep_reward += reward
            state = next_state

        agent.decay_schedules(ep, episodes)
        m = env.get_episode_metrics()

        val_wait = np.nan
        if ep % 25 == 0 or ep == episodes:
            val_wait, val_max_w = evaluate_validation(agent)
            if val_wait < best_val_wait:
                best_val_wait = val_wait
                best_q = agent.q_table.copy()
            if ep % 100 == 0 or ep == episodes:
                print(
                    f"  Ep {ep:4d}/{episodes} | eps={agent.epsilon:.2f} | "
                    f"val_wait={val_wait:5.2f}s (best={best_val_wait:5.2f}s) | "
                    f"val_maxW={val_max_w:5.1f}s | coverage={agent.state_coverage()*100:.1f}%"
                )

        rows.append(
            {
                "episode": ep,
                "scenario": scen,
                "reward": ep_reward,
                "avg_wait_time": m["avg_wait_time"],
                "max_wait_time": m["max_wait_time"],
                "max_queue": m["max_queue"],
                "switches": m["switches"],
                "epsilon": agent.epsilon,
                "mean_td_error": float(np.mean(td_errors)) if td_errors else 0.0,
                "val_wait": val_wait,
            }
        )

    if best_q is not None:
        agent.q_table = best_q
    agent.save(CKPT_DIR / "q_learning.npz")
    pd.DataFrame(rows).to_csv(CKPT_DIR / "q_learning_history.csv", index=False)
    print(f"  Done in {time.time() - t0:.1f}s | Best val avg wait: {best_val_wait:.2f}s")


def train_dqn_generic(
    agent: DoubleDQNAgent,
    save_prefix: str,
    regimes: Tuple[str, ...],
    episodes: int = 450,
    switch_penalty: float = 0.5,
    starvation_weight: float = 0.05,
    reward_fn: Optional[Callable[[dict], float]] = None,
    seed: int = 42,
    tag: str = "2/7",
) -> None:
    print(
        f"\n[{tag}] Training {agent.name} ({episodes} ep, double={agent.double_q}, "
        f"dueling={agent.dueling}, semi_mdp={agent.semi_mdp}, gamma={agent.gamma})..."
    )
    t0 = time.time()
    rng = np.random.default_rng(seed)
    rows: List[dict] = []
    best_val_wait = float("inf")
    best_path = CKPT_DIR / f"{save_prefix}.pt"

    for ep in range(1, episodes + 1):
        scen = regimes[(ep - 1) % len(regimes)]
        ep_seed = int(rng.integers(1, 50000))
        env = TrafficIntersectionEnv(
            scenario=scen,
            seed=ep_seed,
            switch_penalty=switch_penalty,
            starvation_weight=starvation_weight,
        )
        state = env.reset()
        done = False
        ep_reward = 0.0
        losses = []

        while not done:
            obs = env.get_raw_observation()
            action = agent.select_action(state, obs, training=True)
            next_state, env_reward, done, info = env.step(action)
            reward = reward_fn(info) if reward_fn is not None else env_reward
            agent.store(state, action, reward, next_state, done, step_dt=info["step_dt"])
            loss = agent.train_step()
            if loss is not None:
                losses.append(loss)
            ep_reward += reward
            state = next_state

        agent.decay_epsilon(ep)
        m = env.get_episode_metrics()

        val_wait = np.nan
        if ep % 20 == 0 or ep == episodes:
            val_wait, val_max_w = evaluate_validation(agent, scenarios=regimes)
            if val_wait < best_val_wait:
                best_val_wait = val_wait
                agent.save(best_path)
            if ep % 90 == 0 or ep == episodes:
                print(
                    f"  Ep {ep:4d}/{episodes} | eps={agent.epsilon:.2f} | "
                    f"loss={np.mean(losses) if losses else 0.0:.3f} | "
                    f"val_wait={val_wait:5.2f}s (best={best_val_wait:5.2f}s) | "
                    f"val_maxW={val_max_w:5.1f}s"
                )

        rows.append(
            {
                "episode": ep,
                "scenario": scen,
                "reward": ep_reward,
                "avg_wait_time": m["avg_wait_time"],
                "max_wait_time": m["max_wait_time"],
                "max_queue": m["max_queue"],
                "switches": m["switches"],
                "epsilon": agent.epsilon,
                "mean_loss": float(np.mean(losses)) if losses else np.nan,
                "val_wait": val_wait,
            }
        )

    if not best_path.exists():
        agent.save(best_path)
    pd.DataFrame(rows).to_csv(CKPT_DIR / f"{save_prefix}_history.csv", index=False)
    print(f"  Done in {time.time() - t0:.1f}s | Best val avg wait: {best_val_wait:.2f}s")


def main() -> None:
    parser = argparse.ArgumentParser(description="Train SmartTrafficRL and literature RL baselines")
    parser.add_argument(
        "--only-literature",
        action="store_true",
        help="Train only the 3 published literature RL baselines (IntelliLight, PressLight, Liang)",
    )
    args = parser.parse_args()

    CKPT_DIR.mkdir(parents=True, exist_ok=True)
    t_all = time.time()

    if not args.only_literature:
        train_q_learning(episodes=600, seed=42)

        train_dqn_generic(
            agent=DoubleDQNAgent(
                name="Double-DQN",
                gamma=0.95,
                eps_decay_episodes=int(450 * 0.60),
                min_buffer=400,
                seed=42,
            ),
            save_prefix="dqn_best",
            regimes=TRAIN_REGIMES,
            episodes=450,
            seed=42,
            tag="2/7",
        )

        train_dqn_generic(
            agent=DoubleDQNAgent(
                name="DQN-Narrow",
                gamma=0.95,
                eps_decay_episodes=int(300 * 0.60),
                min_buffer=400,
                seed=101,
            ),
            save_prefix="dqn_narrow",
            regimes=("balanced",),
            episodes=300,
            seed=101,
            tag="3/7",
        )

        train_dqn_generic(
            agent=DoubleDQNAgent(
                name="DQN-Myopic",
                gamma=0.0,
                eps_decay_episodes=int(300 * 0.60),
                min_buffer=400,
                seed=202,
            ),
            save_prefix="dqn_myopic",
            regimes=TRAIN_REGIMES,
            episodes=300,
            switch_penalty=0.0,
            starvation_weight=0.0,
            seed=202,
            tag="4/7",
        )

    # Published Literature RL Baselines (identical 450-episode budget & regimes)
    train_dqn_generic(
        agent=make_intellilight_agent(episodes=450, seed=301),
        save_prefix="intellilight_2018",
        regimes=TRAIN_REGIMES,
        episodes=450,
        reward_fn=compute_intellilight_reward,
        seed=301,
        tag="5/7",
    )

    train_dqn_generic(
        agent=make_presslight_agent(episodes=450, seed=302),
        save_prefix="presslight_2019",
        regimes=TRAIN_REGIMES,
        episodes=450,
        reward_fn=compute_presslight_reward,
        seed=302,
        tag="6/7",
    )

    train_dqn_generic(
        agent=make_liang_agent(episodes=450, seed=303),
        save_prefix="liang_2019",
        regimes=TRAIN_REGIMES,
        episodes=450,
        reward_fn=compute_liang_reward,
        seed=303,
        tag="7/7",
    )

    print(f"\nTraining complete in {time.time() - t_all:.1f}s.")


if __name__ == "__main__":
    main()
