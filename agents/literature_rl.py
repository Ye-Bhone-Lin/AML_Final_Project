"""Faithful reward formulations & constructors for published traffic-RL papers.

Allows direct apple-to-apple comparison against peer-reviewed RL methods on the
exact same intersection simulator and 20 held-out paired seeds:

1. IntelliLight-DQN (Wei et al., KDD 2018):
   Standard DQN (Mnih et al., 2015) with composite weighted reward combining
   queue length L, delay ratio D, cumulative waiting time W, and switch cost C:
     R_IntelliLight = -(w_L * L + w_D * D + w_W * W + w_C * C)

2. PressLight-DQN (Wei et al., KDD 2019):
   Standard DQN grounded in Max-Pressure theory with negative intersection
   pressure reward (for an isolated intersection with free exits, P_i = sum q_in):
     R_PressLight = -|P_i| / 10.0

3. Dueling-DDQN-dW (Liang et al., IEEE TVT 2019):
   Dueling Double DQN architecture (V(s) + A(s,a) - mean(A)) trained with the
   waiting-time difference reward between consecutive decision steps:
     R_Liang = (W_{t-1} - W_t) / 50.0
"""

from __future__ import annotations

from .dqn import DoubleDQNAgent


def compute_intellilight_reward(info: dict) -> float:
    """Wei et al. (KDD 2018) composite weighted negative congestion + switch penalty."""
    obs = info["obs"]
    queue_term = float(obs["total_queue"]) / 10.0
    delay_term = float(info["delay_ratio"])
    wait_term = float(obs["total_sum_wait"]) / 200.0
    switch_term = 1.0 if info["switched"] else 0.0
    return -(0.25 * queue_term + 0.25 * delay_term + 0.25 * wait_term + 0.50 * switch_term)


def compute_presslight_reward(info: dict) -> float:
    """Wei et al. (KDD 2019) negative absolute intersection pressure reward."""
    # Isolated intersection: outgoing downstream queues = 0 -> pressure = sum incoming queues
    pressure = float(info["total_queue"])
    return -(pressure / 10.0)


def compute_liang_reward(info: dict) -> float:
    """Liang et al. (IEEE TVT 2019) cumulative waiting-time difference W_{t-1} - W_t."""
    return float(info["delta_wait"]) / 50.0


def make_intellilight_agent(episodes: int = 450, seed: int = 301) -> DoubleDQNAgent:
    return DoubleDQNAgent(
        state_dim=10,
        action_dim=2,
        hidden_dim=64,
        lr=1e-3,
        gamma=0.90,
        tau=0.01,
        batch_size=64,
        buffer_capacity=40000,
        min_buffer=400,
        eps_start=1.0,
        eps_end=0.04,
        eps_decay_episodes=int(episodes * 0.60),
        seed=seed,
        name="IntelliLight",
        double_q=False,
        dueling=False,
        semi_mdp=False,
    )


def make_presslight_agent(episodes: int = 450, seed: int = 302) -> DoubleDQNAgent:
    return DoubleDQNAgent(
        state_dim=10,
        action_dim=2,
        hidden_dim=64,
        lr=1e-3,
        gamma=0.90,
        tau=0.01,
        batch_size=64,
        buffer_capacity=40000,
        min_buffer=400,
        eps_start=1.0,
        eps_end=0.04,
        eps_decay_episodes=int(episodes * 0.60),
        seed=seed,
        name="PressLight-2019",
        double_q=False,
        dueling=False,
        semi_mdp=False,
    )


def make_liang_agent(episodes: int = 450, seed: int = 303) -> DoubleDQNAgent:
    return DoubleDQNAgent(
        state_dim=10,
        action_dim=2,
        hidden_dim=64,
        lr=1e-3,
        gamma=0.95,
        tau=0.01,
        batch_size=64,
        buffer_capacity=40000,
        min_buffer=400,
        eps_start=1.0,
        eps_end=0.04,
        eps_decay_episodes=int(episodes * 0.60),
        seed=seed,
        name="3DQN",
        double_q=True,
        dueling=True,
        semi_mdp=False,
    )
