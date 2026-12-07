"""Tabular Q-Learning agent with coarse state discretization.

Directly extends the tabular Q-learning approach studied in AML, using a
semi-MDP discount factor gamma^(dt / 5) to account for 5s KEEP vs. 8s SWITCH
macro-steps. Discretization caps queue bins at 9+ vehicles, illustrating the
classic tabular discretization bottleneck during extreme surges.
"""

from __future__ import annotations

from pathlib import Path
from typing import Tuple
import numpy as np


class TabularQLearningAgent:
    """Discretized 5D state Q-Table controller (576 states x 2 actions)."""

    # State dimensions:
    # (curr_q_bin[4], opp_q_bin[4], opp_wait_bin[4], curr_app_bin[3], elapsed_bin[3])
    STATE_SHAPE = (4, 4, 4, 3, 3)
    NUM_ACTIONS = 2

    def __init__(
        self,
        alpha: float = 0.15,
        alpha_min: float = 0.02,
        gamma: float = 0.95,
        eps_start: float = 1.0,
        eps_end: float = 0.04,
        eps_decay_episodes: int = 350,
        seed: int = 42,
    ) -> None:
        self.name = "Q-Learning"
        self.alpha_init = alpha
        self.alpha = alpha
        self.alpha_min = alpha_min
        self.gamma = gamma
        self.eps_start = eps_start
        self.eps_end = eps_end
        self.eps_decay_episodes = eps_decay_episodes
        self.epsilon = eps_start
        self.rng = np.random.default_rng(seed)

        # Optimistic/zero initialization works smoothly with negative delay rewards
        self.q_table = np.zeros(self.STATE_SHAPE + (self.NUM_ACTIONS,), dtype=np.float64)
        self.visit_counts = np.zeros(self.STATE_SHAPE + (self.NUM_ACTIONS,), dtype=np.int64)

    @staticmethod
    def _bin_queue(q: int) -> int:
        if q == 0:
            return 0
        if q <= 3:
            return 1
        if q <= 8:
            return 2
        return 3  # Saturates for 9+ cars (discretization bottleneck)

    @staticmethod
    def _bin_wait(w: float) -> int:
        if w < 10.0:
            return 0
        if w < 25.0:
            return 1
        if w < 45.0:
            return 2
        return 3

    @staticmethod
    def _bin_approaching(a: int) -> int:
        if a == 0:
            return 0
        if a <= 3:
            return 1
        return 2

    @staticmethod
    def _bin_elapsed(e: int) -> int:
        if e < 15:
            return 0
        if e < 30:
            return 1
        return 2

    def discretize(self, obs: dict) -> Tuple[int, int, int, int, int]:
        return (
            self._bin_queue(int(obs["curr_queue"])),
            self._bin_queue(int(obs["opp_queue"])),
            self._bin_wait(float(obs["opp_max_wait"])),
            self._bin_approaching(int(obs["curr_approaching"])),
            self._bin_elapsed(int(obs["elapsed_green"])),
        )

    def reset(self, scenario: str | None = None) -> None:
        pass

    def select_action(self, state, obs: dict, training: bool = False) -> int:
        if training and self.rng.random() < self.epsilon:
            return int(self.rng.integers(0, self.NUM_ACTIONS))
        idx = self.discretize(obs)
        q_vals = self.q_table[idx]
        if q_vals[0] == q_vals[1]:
            return 0
        return int(np.argmax(q_vals))

    def update(
        self,
        obs: dict,
        action: int,
        reward: float,
        next_obs: dict,
        done: bool,
        step_dt: int = 5,
    ) -> float:
        s = self.discretize(obs)
        ns = self.discretize(next_obs)
        self.visit_counts[s + (action,)] += 1

        gamma_eff = self.gamma ** (step_dt / 5.0)
        target = reward if done else reward + gamma_eff * float(np.max(self.q_table[ns]))
        td_error = target - self.q_table[s + (action,)]
        self.q_table[s + (action,)] += self.alpha * td_error
        return abs(td_error)

    def decay_schedules(self, episode: int, total_episodes: int) -> None:
        frac = min(1.0, episode / max(1, self.eps_decay_episodes))
        self.epsilon = self.eps_start + frac * (self.eps_end - self.eps_start)
        a_frac = min(1.0, episode / max(1, total_episodes))
        self.alpha = self.alpha_init + a_frac * (self.alpha_min - self.alpha_init)

    def state_coverage(self) -> float:
        visited = np.sum(np.sum(self.visit_counts, axis=-1) > 0)
        return float(visited / np.prod(self.STATE_SHAPE))

    def save(self, path: str | Path) -> None:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        np.savez(path, q_table=self.q_table, visit_counts=self.visit_counts)

    def load(self, path: str | Path) -> None:
        data = np.load(path)
        self.q_table = data["q_table"]
        if "visit_counts" in data:
            self.visit_counts = data["visit_counts"]
        self.epsilon = 0.0
