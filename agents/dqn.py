"""PyTorch DQN / Double DQN / Dueling Double DQN agent for traffic signal control.

Supports:
- Vanilla DQN targets (Mnih et al., 2015) via `double_q=False`
- Double DQN targets (van Hasselt et al., 2016) via `double_q=True`
- Dueling Q-Network architecture (Wang et al., 2016; Liang et al., 2019) via `dueling=True`
- Exact Semi-MDP variable-step discounting gamma^(dt/5) via `semi_mdp=True`
- Standard fixed-step discounting gamma via `semi_mdp=False`
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim


class QNetwork(nn.Module):
    def __init__(self, state_dim: int = 10, hidden_dim: int = 64, action_dim: int = 2) -> None:
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(state_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, action_dim),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x)


class DuelingQNetwork(nn.Module):
    """Dueling network splitting value V(s) and advantage A(s, a) (Wang et al., 2016)."""

    def __init__(self, state_dim: int = 10, hidden_dim: int = 64, action_dim: int = 2) -> None:
        super().__init__()
        self.feature = nn.Sequential(
            nn.Linear(state_dim, hidden_dim),
            nn.ReLU(),
        )
        self.value_stream = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.ReLU(),
            nn.Linear(hidden_dim // 2, 1),
        )
        self.adv_stream = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.ReLU(),
            nn.Linear(hidden_dim // 2, action_dim),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        h = self.feature(x)
        v = self.value_stream(h)
        a = self.adv_stream(h)
        return v + (a - a.mean(dim=1, keepdim=True))


class ReplayBuffer:
    """Fast pre-allocated NumPy experience replay buffer."""

    def __init__(self, capacity: int, state_dim: int, seed: int = 42) -> None:
        self.capacity = capacity
        self.state_dim = state_dim
        self.ptr = 0
        self.size = 0
        self.rng = np.random.default_rng(seed)

        self.states = np.zeros((capacity, state_dim), dtype=np.float32)
        self.actions = np.zeros((capacity,), dtype=np.int64)
        self.rewards = np.zeros((capacity,), dtype=np.float32)
        self.next_states = np.zeros((capacity, state_dim), dtype=np.float32)
        self.dones = np.zeros((capacity,), dtype=np.float32)
        self.dts = np.zeros((capacity,), dtype=np.float32)

    def push(
        self,
        state: np.ndarray,
        action: int,
        reward: float,
        next_state: np.ndarray,
        done: bool,
        step_dt: int,
    ) -> None:
        self.states[self.ptr] = state
        self.actions[self.ptr] = action
        self.rewards[self.ptr] = reward
        self.next_states[self.ptr] = next_state
        self.dones[self.ptr] = 1.0 if done else 0.0
        self.dts[self.ptr] = float(step_dt)

        self.ptr = (self.ptr + 1) % self.capacity
        self.size = min(self.size + 1, self.capacity)

    def sample(self, batch_size: int):
        idx = self.rng.integers(0, self.size, size=batch_size)
        return (
            self.states[idx],
            self.actions[idx],
            self.rewards[idx],
            self.next_states[idx],
            self.dones[idx],
            self.dts[idx],
        )

    def __len__(self) -> int:
        return self.size


class DoubleDQNAgent:
    """Configurable DQN / Double-DQN / Dueling-Double-DQN controller."""

    def __init__(
        self,
        state_dim: int = 10,
        action_dim: int = 2,
        hidden_dim: int = 64,
        lr: float = 1e-3,
        gamma: float = 0.95,
        tau: float = 0.01,
        batch_size: int = 64,
        buffer_capacity: int = 40000,
        min_buffer: int = 500,
        eps_start: float = 1.0,
        eps_end: float = 0.04,
        eps_decay_episodes: int = 260,
        seed: int = 42,
        name: str = "Double-DQN",
        double_q: bool = True,
        dueling: bool = False,
        semi_mdp: bool = True,
    ) -> None:
        self.name = name
        self.state_dim = state_dim
        self.action_dim = action_dim
        self.hidden_dim = hidden_dim
        self.gamma = gamma
        self.tau = tau
        self.batch_size = batch_size
        self.min_buffer = min_buffer
        self.eps_start = eps_start
        self.eps_end = eps_end
        self.eps_decay_episodes = eps_decay_episodes
        self.epsilon = eps_start
        self.double_q = double_q
        self.dueling = dueling
        self.semi_mdp = semi_mdp

        self.rng = np.random.default_rng(seed)
        torch.manual_seed(seed)
        self.device = torch.device("cpu")

        net_cls = DuelingQNetwork if dueling else QNetwork
        self.online_net = net_cls(state_dim, hidden_dim, action_dim).to(self.device)
        self.target_net = net_cls(state_dim, hidden_dim, action_dim).to(self.device)
        self.target_net.load_state_dict(self.online_net.state_dict())
        self.target_net.eval()

        self.optimizer = optim.Adam(self.online_net.parameters(), lr=lr)
        self.loss_fn = nn.SmoothL1Loss()
        self.buffer = ReplayBuffer(buffer_capacity, state_dim, seed=seed)

    def reset(self, scenario: str | None = None) -> None:
        pass

    def select_action(self, state: np.ndarray, obs: Optional[dict] = None, training: bool = False) -> int:
        if training and self.rng.random() < self.epsilon:
            return int(self.rng.integers(0, self.action_dim))
        with torch.no_grad():
            s_t = torch.from_numpy(state).unsqueeze(0).to(self.device)
            q_vals = self.online_net(s_t)
            return int(torch.argmax(q_vals, dim=1).item())

    def get_q_values(self, state: np.ndarray) -> np.ndarray:
        with torch.no_grad():
            s_t = torch.from_numpy(state).unsqueeze(0).to(self.device)
            return self.online_net(s_t).squeeze(0).cpu().numpy()

    def store(
        self,
        state: np.ndarray,
        action: int,
        reward: float,
        next_state: np.ndarray,
        done: bool,
        step_dt: int,
    ) -> None:
        self.buffer.push(state, action, reward, next_state, done, step_dt)

    def train_step(self) -> Optional[float]:
        if len(self.buffer) < self.min_buffer:
            return None

        states, actions, rewards, next_states, dones, dts = self.buffer.sample(self.batch_size)

        s_t = torch.from_numpy(states).to(self.device)
        a_t = torch.from_numpy(actions).unsqueeze(1).to(self.device)
        r_t = torch.from_numpy(rewards).unsqueeze(1).to(self.device)
        ns_t = torch.from_numpy(next_states).to(self.device)
        d_t = torch.from_numpy(dones).unsqueeze(1).to(self.device)
        dt_t = torch.from_numpy(dts).unsqueeze(1).to(self.device)

        q_pred = self.online_net(s_t).gather(1, a_t)

        with torch.no_grad():
            if self.double_q:
                next_actions = self.online_net(ns_t).argmax(dim=1, keepdim=True)
                next_q = self.target_net(ns_t).gather(1, next_actions)
            else:
                next_q = self.target_net(ns_t).max(dim=1, keepdim=True).values

            if self.gamma > 0.0:
                if self.semi_mdp:
                    gamma_eff = torch.pow(torch.full_like(dt_t, self.gamma), dt_t / 5.0)
                else:
                    gamma_eff = torch.full_like(dt_t, self.gamma)
            else:
                gamma_eff = torch.zeros_like(dt_t)
            q_target = r_t + (1.0 - d_t) * gamma_eff * next_q

        loss = self.loss_fn(q_pred, q_target)
        self.optimizer.zero_grad()
        loss.backward()
        nn.utils.clip_grad_norm_(self.online_net.parameters(), max_norm=5.0)
        self.optimizer.step()

        with torch.no_grad():
            for p_target, p_online in zip(self.target_net.parameters(), self.online_net.parameters()):
                p_target.data.mul_(1.0 - self.tau).add_(self.tau * p_online.data)

        return float(loss.item())

    def decay_epsilon(self, episode: int) -> None:
        frac = min(1.0, episode / max(1, self.eps_decay_episodes))
        self.epsilon = self.eps_start + frac * (self.eps_end - self.eps_start)

    def save(self, path: str | Path) -> None:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        torch.save(
            {
                "online_state_dict": self.online_net.state_dict(),
                "target_state_dict": self.target_net.state_dict(),
                "state_dim": self.state_dim,
                "hidden_dim": self.hidden_dim,
                "action_dim": self.action_dim,
                "gamma": self.gamma,
                "name": self.name,
                "double_q": self.double_q,
                "dueling": self.dueling,
                "semi_mdp": self.semi_mdp,
            },
            path,
        )

    def load(self, path: str | Path) -> None:
        ckpt = torch.load(path, map_location=self.device, weights_only=True)
        dueling = ckpt.get("dueling", False)
        if dueling != self.dueling:
            self.dueling = dueling
            net_cls = DuelingQNetwork if dueling else QNetwork
            self.online_net = net_cls(self.state_dim, self.hidden_dim, self.action_dim).to(self.device)
            self.target_net = net_cls(self.state_dim, self.hidden_dim, self.action_dim).to(self.device)
        self.double_q = ckpt.get("double_q", True)
        self.semi_mdp = ckpt.get("semi_mdp", True)
        self.online_net.load_state_dict(ckpt["online_state_dict"])
        self.target_net.load_state_dict(ckpt["target_state_dict"])
        self.online_net.eval()
        self.target_net.eval()
        self.epsilon = 0.0
