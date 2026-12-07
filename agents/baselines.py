"""Classical traffic engineering and published non-RL adaptive baselines.

Implements standard baselines widely used across the traffic signal RL literature:
1. FixedTimerAgent (Fixed-25s)         : Standard static 25s/25s pre-timed control.
2. WebsterAgent (Webster, 1958)        : Classical optimal cycle length & green-split
                                         formula C0 = (1.5L + 5) / (1 - Y).
3. SOTLAgent (Cools et al., 2013)      : Self-Organizing Traffic Lights (kappa integral
                                         threshold theta + min green + platoon guard).
4. MaxPressureAgent (Varaiya, 2013)    : Decentralized Max-Pressure phase selection.
5. ReactiveActuatedAgent               : Simple rule-based threshold baseline.
"""

from __future__ import annotations

from typing import Dict, Tuple
from env.scenarios import SCENARIOS
from env.traffic_env import ACTION_KEEP, ACTION_SWITCH, PHASE_NS


class FixedTimerAgent:
    """Standard pre-timed traffic light alternating every `green_duration` seconds."""

    def __init__(self, green_duration: int = 25) -> None:
        self.green_duration = green_duration
        self.name = "FixedTime"

    def reset(self, scenario: str | None = None) -> None:
        pass

    def select_action(self, state, obs: dict, training: bool = False) -> int:
        if obs["elapsed_green"] >= self.green_duration:
            return ACTION_SWITCH
        return ACTION_KEEP


class WebsterAgent:
    """Webster's Optimal Fixed-Time Signal Control (Webster, 1958).

    Computes optimal cycle length C0 = (1.5 * L + 5) / (1 - Y) and proportional
    effective green splits g_i = (C0 - L) * (y_i / Y) from average scenario
    critical lane flow ratios y_i = q_i / s_i (with HCM saturation flow s = 0.50 veh/s
    and total cycle lost time L = 6s for 2 phases x 3s yellow).

    Because Webster's formula is static over the episode, it excels on stationary
    asymmetric traffic when demand ratios are known, but cannot adapt dynamically
    when dominant directions reverse mid-episode (wave_shift / heavy_surge).
    """

    def __init__(
        self,
        saturation_flow: float = 0.50,
        lost_time: float = 6.0,
        min_green: int = 10,
        max_cycle: int = 100,
    ) -> None:
        self.saturation_flow = saturation_flow
        self.lost_time = lost_time
        self.min_green = min_green
        self.max_cycle = max_cycle
        self.name = "Webster-1958"
        self.g_ns = 25
        self.g_ew = 25

    def _compute_splits(self, scenario: str) -> Tuple[int, int]:
        spec = SCENARIOS[scenario]
        total_dur = float(spec.duration_s)
        avg_rates: Dict[str, float] = {"N": 0.0, "S": 0.0, "E": 0.0, "W": 0.0}
        for seg in spec.segments:
            w = (seg.end_s - seg.start_s) / total_dur
            for lane, rate in seg.rates.items():
                avg_rates[lane] += w * rate

        # Critical lane volume per phase (max of opposing pair)
        y_ns = max(avg_rates["N"], avg_rates["S"]) / self.saturation_flow
        y_ew = max(avg_rates["E"], avg_rates["W"]) / self.saturation_flow
        Y = y_ns + y_ew

        if Y >= 0.90:
            c0 = float(self.max_cycle)
        else:
            c0 = (1.5 * self.lost_time + 5.0) / max(0.10, 1.0 - Y)
            c0 = max(2.0 * self.min_green + self.lost_time, min(float(self.max_cycle), c0))

        eff_green = max(2.0 * self.min_green, c0 - self.lost_time)
        g_ns = eff_green * (y_ns / max(1e-6, Y))
        g_ew = eff_green * (y_ew / max(1e-6, Y))

        # Round to nearest 5s macro-step within [min_green, 60]
        g_ns_i = int(max(self.min_green, min(60, round(g_ns / 5.0) * 5)))
        g_ew_i = int(max(self.min_green, min(60, round(g_ew / 5.0) * 5)))
        return g_ns_i, g_ew_i

    def reset(self, scenario: str | None = None) -> None:
        if scenario is not None and scenario in SCENARIOS:
            self.g_ns, self.g_ew = self._compute_splits(scenario)

    def select_action(self, state, obs: dict, training: bool = False) -> int:
        target = self.g_ns if obs["phase"] == PHASE_NS else self.g_ew
        if obs["elapsed_green"] >= target:
            return ACTION_SWITCH
        return ACTION_KEEP


class SOTLAgent:
    """Self-Organizing Traffic Lights (Cools, Gershenson & D'Hooghe, 2013; Gershenson, 2005).

    Maintains a cumulative red-phase integral kappa += opp_queue * dt_step.
    Switches once:
      1. Minimum green time phi_min has elapsed, AND
      2. Red accumulation reaches threshold kappa >= theta, AND
      3. No small active platoon (0 < near_platoon < mu) is about to be cut off
         (unless kappa exceeds 2 * theta to prevent starvation).
    """

    def __init__(
        self,
        theta: float = 55.0,
        phi_min: int = 10,
        mu: int = 3,
        dt_step: float = 5.0,
    ) -> None:
        self.theta = theta
        self.phi_min = phi_min
        self.mu = mu
        self.dt_step = dt_step
        self.name = "SOTL-2013"
        self.kappa = 0.0
        self.last_phase: int | None = None

    def reset(self, scenario: str | None = None) -> None:
        self.kappa = 0.0
        self.last_phase = None

    def select_action(self, state, obs: dict, training: bool = False) -> int:
        phase = obs["phase"]
        if self.last_phase is None or phase != self.last_phase:
            self.kappa = 0.0
            self.last_phase = phase

        # Accumulate waiting-vehicle integral on the red approaches
        self.kappa += float(obs["opp_queue"]) * self.dt_step

        if obs["elapsed_green"] < self.phi_min:
            return ACTION_KEEP

        if self.kappa >= self.theta:
            near_platoon = int(obs.get("curr_near_platoon", 0))
            # Platoon protection rule: avoid splitting a small moving platoon unless backlog is urgent
            if 0 < near_platoon < self.mu and self.kappa < 2.0 * self.theta:
                return ACTION_KEEP
            self.kappa = 0.0
            return ACTION_SWITCH

        return ACTION_KEEP


class MaxPressureAgent:
    """Max-Pressure Traffic Signal Control (Varaiya, 2013).

    Computes phase pressure P(p) = sum_{in} q(l) - sum_{out} q(m). For an isolated
    intersection with free exits, P(NS) = q_N + q_S and P(EW) = q_E + q_W.
    At each decision point after `min_green`, selects the phase with strictly
    higher pressure (with small tie/hysteresis margin to avoid zero-gain yellow loss).
    """

    def __init__(self, min_green: int = 10, hysteresis: int = 1) -> None:
        self.min_green = min_green
        self.hysteresis = hysteresis
        self.name = "MaxPressure-2013"

    def reset(self, scenario: str | None = None) -> None:
        pass

    def select_action(self, state, obs: dict, training: bool = False) -> int:
        if obs["elapsed_green"] < self.min_green:
            return ACTION_KEEP
        p_curr = int(obs["curr_queue"])
        p_opp = int(obs["opp_queue"])
        if p_opp > p_curr + self.hysteresis:
            return ACTION_SWITCH
        return ACTION_KEEP


class ReactiveActuatedAgent:
    """Simple rule-based actuated baseline (AML Reactive Control equivalent)."""

    def __init__(
        self,
        queue_margin: int = 3,
        min_hold: int = 10,
        max_opp_wait: float = 35.0,
    ) -> None:
        self.queue_margin = queue_margin
        self.min_hold = min_hold
        self.max_opp_wait = max_opp_wait
        self.name = "Reactive-Actuated"

    def reset(self, scenario: str | None = None) -> None:
        pass

    def select_action(self, state, obs: dict, training: bool = False) -> int:
        curr_q = obs["curr_queue"]
        opp_q = obs["opp_queue"]
        curr_app = obs["curr_approaching"]
        opp_mw = obs["opp_max_wait"]
        elapsed = obs["elapsed_green"]

        if curr_q == 0 and curr_app == 0 and opp_q > 0:
            return ACTION_SWITCH
        if opp_q > 0 and opp_mw >= self.max_opp_wait:
            return ACTION_SWITCH
        if elapsed >= self.min_hold and (opp_q - curr_q) >= self.queue_margin:
            return ACTION_SWITCH
        return ACTION_KEEP
