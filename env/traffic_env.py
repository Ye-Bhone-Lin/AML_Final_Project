"""Deterministic 4-way signalized intersection simulator & RL environment.

Key engineering features:
- Paired Common Random Numbers (CRN): identical pre-generated vehicle arrival
  schedules across controllers for rigorous statistical comparison.
- Kinematic car-following with smooth acceleration/deceleration and zero overlap.
- Overflow entry buffer: if a lane backs up to 200m, arriving cars wait in an
  entry buffer rather than being silently dropped, so wait-time accounting stays
  100% honest even under oversaturated demand.
- Semi-MDP macro-steps: KEEP advances 5s of green; SWITCH advances 3s of yellow
  plus 5s of the new green phase (total 8s). Exact effective discount factor
  gamma^(dt / 5) can be computed from info["step_dt"].
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
import numpy as np

from .scenarios import LANES, SCENARIOS, generate_arrivals

PHASE_NS = 0  # North & South green; East & West red
PHASE_EW = 1  # East & West green; North & South red

ACTION_KEEP = 0
ACTION_SWITCH = 1


@dataclass
class Vehicle:
    vid: int
    lane: str
    spawn_time: float
    pos: float = 0.0           # meters from lane entry; stop line at ROAD_LEN
    speed: float = 8.0         # m/s
    wait_time: float = 0.0     # seconds spent stopped (speed < 0.5) before stop line
    cleared: bool = False
    clear_time: Optional[float] = None


class TrafficIntersectionEnv:
    """Single 4-way intersection environment supporting headless training & rendering."""

    ROAD_LEN = 200.0        # Entry (0m) to stop line (200m)
    INTERSECTION_LEN = 14.0 # Stop line (200m) to intersection exit (214m)
    EXIT_LEN = 280.0        # Visual exit boundary
    CAR_LEN = 4.5
    MIN_GAP = 2.5
    MIN_SPACING = CAR_LEN + MIN_GAP  # 7.0 m stopped center-to-center spacing
    TIME_HEADWAY = 1.6      # s (yields textbook HCM ~1800 veh/hr/lane saturation flow)
    MAX_SPEED = 12.0        # m/s (~43 km/h)
    ACCEL = 2.2             # m/s^2
    DECEL = 4.5             # m/s^2
    APPROACH_RANGE = 120.0  # sensor detection window upstream of stop line

    def __init__(
        self,
        scenario: str = "asymmetric",
        seed: int = 0,
        action_interval: int = 5,
        yellow_time: int = 3,
        max_green: int = 60,
        switch_penalty: float = 0.5,
        starvation_threshold: float = 60.0,
        starvation_weight: float = 0.05,
        record_frames: bool = False,
    ) -> None:
        self.scenario = scenario
        self.seed = seed
        self.action_interval = action_interval
        self.yellow_time = yellow_time
        self.max_green = max_green
        self.switch_penalty = switch_penalty
        self.starvation_threshold = starvation_threshold
        self.starvation_weight = starvation_weight
        self.record_frames = record_frames

        self.duration_s = SCENARIOS[scenario].duration_s
        self.phase: int = PHASE_NS
        self.is_yellow: bool = False
        self.time_s: int = 0
        self.elapsed_green: int = 0
        self.switches: int = 0
        self.next_vid: int = 0

        self.arrivals: Dict[int, List[str]] = {}
        self.lanes: Dict[str, List[Vehicle]] = {l: [] for l in LANES}
        self.overflow: Dict[str, List[Vehicle]] = {l: [] for l in LANES}
        self.all_vehicles: List[Vehicle] = []

        # Telemetry
        self.queue_history: List[int] = []
        self.ns_queue_history: List[int] = []
        self.ew_queue_history: List[int] = []
        self.wait_history: List[float] = []
        self.phase_history: List[int] = []
        self.frames: List[dict] = []

    def reset(
        self,
        scenario: Optional[str] = None,
        seed: Optional[int] = None,
        record_frames: Optional[bool] = None,
    ) -> np.ndarray:
        if scenario is not None:
            self.scenario = scenario
        if seed is not None:
            self.seed = seed
        if record_frames is not None:
            self.record_frames = record_frames

        self.duration_s = SCENARIOS[self.scenario].duration_s
        self.arrivals = generate_arrivals(self.scenario, self.seed)

        self.phase = PHASE_NS
        self.is_yellow = False
        self.time_s = 0
        self.elapsed_green = 0
        self.switches = 0
        self.next_vid = 0

        self.lanes = {l: [] for l in LANES}
        self.overflow = {l: [] for l in LANES}
        self.all_vehicles = []

        self.queue_history = []
        self.ns_queue_history = []
        self.ew_queue_history = []
        self.wait_history = []
        self.phase_history = []
        self.frames = []

        # Advance initial minimum green block so every episode starts after first 5s
        self._simulate_seconds(self.action_interval, yellow=False)
        return self.get_state()

    def _active_lanes(self) -> Tuple[str, str]:
        return ("N", "S") if self.phase == PHASE_NS else ("E", "W")

    def _opposite_lanes(self) -> Tuple[str, str]:
        return ("E", "W") if self.phase == PHASE_NS else ("N", "S")

    def _spawn_vehicles_at(self, t: int) -> None:
        for lane in self.arrivals.get(t, ()):
            v = Vehicle(vid=self.next_vid, lane=lane, spawn_time=float(t), pos=0.0, speed=8.0)
            self.next_vid += 1
            self.all_vehicles.append(v)
            self.overflow[lane].append(v)

        # Drain overflow buffer into physical lane whenever entry has safe spacing
        for lane in LANES:
            while self.overflow[lane]:
                lane_cars = self.lanes[lane]
                if not lane_cars or lane_cars[-1].pos >= self.MIN_SPACING:
                    entering = self.overflow[lane].pop(0)
                    entering.pos = 0.0
                    entering.speed = 6.0 if not lane_cars else min(6.0, lane_cars[-1].speed)
                    lane_cars.append(entering)
                else:
                    break

    def _step_physics_substep(self, dt: float) -> None:
        green_lanes = set() if self.is_yellow else set(self._active_lanes())
        stop_pos = self.ROAD_LEN - self.CAR_LEN * 0.5

        for lane in LANES:
            cars = self.lanes[lane]
            is_green = lane in green_lanes

            # Cars are ordered front-to-back (index 0 is furthest along road)
            for idx, car in enumerate(cars):
                # Distance to physical leader with realistic time-headway car-following
                max_target_speed = self.MAX_SPEED
                if idx > 0:
                    leader = cars[idx - 1]
                    gap = leader.pos - car.pos - self.CAR_LEN
                    if gap <= self.MIN_GAP:
                        max_target_speed = 0.0
                    else:
                        # Combine kinematic braking distance + driver reaction headway
                        headway_v = (gap - self.MIN_GAP) / self.TIME_HEADWAY
                        brake_v = np.sqrt(max(0.0, 2.0 * self.DECEL * (gap - self.MIN_GAP)))
                        max_target_speed = min(max_target_speed, headway_v, brake_v)

                # Stop-line constraint if vehicle has not yet crossed and light is not green
                if not car.cleared and not is_green:
                    dist_to_line = stop_pos - car.pos
                    if dist_to_line <= 0.5:
                        max_target_speed = 0.0
                    else:
                        stop_v = np.sqrt(max(0.0, 2.0 * self.DECEL * max(0.0, dist_to_line - 0.5)))
                        max_target_speed = min(max_target_speed, stop_v)

                # Update velocity smoothly within accel/decel limits
                if car.speed < max_target_speed:
                    car.speed = min(max_target_speed, car.speed + self.ACCEL * dt)
                else:
                    car.speed = max(max_target_speed, car.speed - self.DECEL * dt)

                new_pos = car.pos + car.speed * dt

                # Hard non-overlap & red-light stop guard
                if idx > 0:
                    max_pos = cars[idx - 1].pos - self.MIN_SPACING
                    if new_pos > max_pos:
                        new_pos = max_pos
                        car.speed = min(car.speed, cars[idx - 1].speed)

                if not car.cleared and not is_green and new_pos > stop_pos:
                    new_pos = stop_pos
                    car.speed = 0.0

                car.pos = new_pos

                # Mark vehicle as cleared once front crosses stop line
                if not car.cleared and car.pos >= self.ROAD_LEN:
                    car.cleared = True
                    car.clear_time = self.time_s + dt

                # Accumulate wait time for stopped vehicles before stop line
                if not car.cleared and car.speed < 0.5:
                    car.wait_time += dt

            # Overflow vehicles are also waiting at speed 0
            for ov_car in self.overflow[lane]:
                ov_car.wait_time += dt

            # Remove vehicles that have left the visual exit area
            self.lanes[lane] = [c for c in cars if c.pos <= self.EXIT_LEN]

    def _lane_metrics(self, lane: str) -> Tuple[int, int, float, float]:
        """Returns (queued_count, approaching_count, max_wait, sum_wait) for a lane."""
        queued = len(self.overflow[lane])
        approaching = 0
        max_wait = 0.0
        sum_wait = 0.0

        for ov in self.overflow[lane]:
            sum_wait += ov.wait_time
            if ov.wait_time > max_wait:
                max_wait = ov.wait_time

        for car in self.lanes[lane]:
            if car.cleared:
                continue
            if car.speed < 0.5:
                queued += 1
                sum_wait += car.wait_time
                if car.wait_time > max_wait:
                    max_wait = car.wait_time
            elif car.pos >= (self.ROAD_LEN - self.APPROACH_RANGE):
                approaching += 1
                if car.wait_time > 0.0:
                    sum_wait += car.wait_time
                    if car.wait_time > max_wait:
                        max_wait = car.wait_time

        return queued, approaching, max_wait, sum_wait

    def _pair_metrics(self, lanes: Tuple[str, str]) -> Tuple[int, int, float, float]:
        q0, a0, mw0, sw0 = self._lane_metrics(lanes[0])
        q1, a1, mw1, sw1 = self._lane_metrics(lanes[1])
        return q0 + q1, a0 + a1, max(mw0, mw1), sw0 + sw1

    def _snapshot_frame(self) -> dict:
        ns_q, _, ns_mw, _ = self._pair_metrics(("N", "S"))
        ew_q, _, ew_mw, _ = self._pair_metrics(("E", "W"))
        cars_snapshot = []
        for lane in LANES:
            for c in self.lanes[lane]:
                cars_snapshot.append((lane, c.pos, c.wait_time, c.cleared))
        cleared_total = sum(1 for v in self.all_vehicles if v.cleared)
        avg_wait_now = (
            float(np.mean([v.wait_time for v in self.all_vehicles]))
            if self.all_vehicles
            else 0.0
        )
        return {
            "time_s": self.time_s,
            "phase": self.phase,
            "is_yellow": self.is_yellow,
            "elapsed_green": self.elapsed_green,
            "ns_queue": ns_q,
            "ew_queue": ew_q,
            "ns_max_wait": ns_mw,
            "ew_max_wait": ew_mw,
            "cleared": cleared_total,
            "avg_wait": avg_wait_now,
            "switches": self.switches,
            "cars": cars_snapshot,
            "overflow": {l: len(self.overflow[l]) for l in LANES},
        }

    def _simulate_seconds(self, seconds: int, yellow: bool) -> float:
        """Advance simulation by `seconds` integer seconds; return accrued waiting veh-sec."""
        self.is_yellow = yellow
        accrued_wait = 0.0

        for _ in range(seconds):
            if self.time_s >= self.duration_s:
                break

            self._spawn_vehicles_at(self.time_s)
            # Two 0.5s physics substeps per second for smooth braking/acceleration
            self._step_physics_substep(0.5)
            self._step_physics_substep(0.5)

            self.time_s += 1
            if not yellow:
                self.elapsed_green += 1

            ns_q, _, _, _ = self._pair_metrics(("N", "S"))
            ew_q, _, _, _ = self._pair_metrics(("E", "W"))
            tot_q = ns_q + ew_q
            accrued_wait += tot_q

            self.queue_history.append(tot_q)
            self.ns_queue_history.append(ns_q)
            self.ew_queue_history.append(ew_q)
            self.phase_history.append(-1 if yellow else self.phase)
            if self.all_vehicles:
                self.wait_history.append(
                    float(np.mean([v.wait_time for v in self.all_vehicles]))
                )
            else:
                self.wait_history.append(0.0)

            if self.record_frames:
                self.frames.append(self._snapshot_frame())

        return accrued_wait

    def _near_platoon_count(self, lanes: Tuple[str, str], dist_m: float = 45.0) -> int:
        """Count moving vehicles within `dist_m` upstream of the stop line (for SOTL)."""
        count = 0
        min_pos = self.ROAD_LEN - dist_m
        for lane in lanes:
            for car in self.lanes[lane]:
                if not car.cleared and car.pos >= min_pos and car.speed >= 0.5:
                    count += 1
        return count

    def _intersection_delay_ratio(self) -> float:
        """IntelliLight delay metric D: sum over lanes of (1 - avg_speed / max_speed)."""
        total_delay = 0.0
        for lane in LANES:
            active = [c for c in self.lanes[lane] if not c.cleared]
            ov = len(self.overflow[lane])
            n_tot = len(active) + ov
            if n_tot == 0:
                continue
            avg_v = sum(c.speed for c in active) / n_tot
            total_delay += max(0.0, 1.0 - avg_v / self.MAX_SPEED)
        return total_delay

    def get_raw_observation(self) -> dict:
        curr_q, curr_app, curr_mw, curr_sw = self._pair_metrics(self._active_lanes())
        opp_q, opp_app, opp_mw, opp_sw = self._pair_metrics(self._opposite_lanes())
        ns_q, _, _, _ = self._pair_metrics(("N", "S"))
        ew_q, _, _, _ = self._pair_metrics(("E", "W"))
        return {
            "phase": self.phase,
            "elapsed_green": self.elapsed_green,
            "curr_queue": curr_q,
            "opp_queue": opp_q,
            "ns_queue": ns_q,
            "ew_queue": ew_q,
            "curr_approaching": curr_app,
            "opp_approaching": opp_app,
            "curr_near_platoon": self._near_platoon_count(self._active_lanes()),
            "curr_max_wait": curr_mw,
            "opp_max_wait": opp_mw,
            "curr_sum_wait": curr_sw,
            "opp_sum_wait": opp_sw,
            "total_queue": curr_q + opp_q,
            "total_sum_wait": curr_sw + opp_sw,
            "delay_ratio": self._intersection_delay_ratio(),
        }

    def get_state(self) -> np.ndarray:
        """Canonical active-vs-opposite normalized 10D continuous state vector."""
        obs = self.get_raw_observation()
        state = np.array(
            [
                min(obs["curr_queue"] / 25.0, 2.5),
                min(obs["opp_queue"] / 25.0, 2.5),
                min(obs["curr_approaching"] / 15.0, 2.0),
                min(obs["opp_approaching"] / 15.0, 2.0),
                min(obs["curr_max_wait"] / 60.0, 2.5),
                min(obs["opp_max_wait"] / 60.0, 2.5),
                min(obs["curr_sum_wait"] / 400.0, 3.0),
                min(obs["opp_sum_wait"] / 400.0, 3.0),
                min(obs["elapsed_green"] / float(self.max_green), 1.0),
                float(np.clip((obs["opp_queue"] - obs["curr_queue"]) / 20.0, -1.0, 1.0)),
            ],
            dtype=np.float32,
        )
        return state

    def step(self, action: int) -> Tuple[np.ndarray, float, bool, dict]:
        """Execute macro-action: 0=KEEP_GREEN (5s) or 1=SWITCH (3s yellow + 5s new green)."""
        obs_before = self.get_raw_observation()

        # Anti-starvation safety override: force switch if max_green reached & cross traffic waits
        forced_switch = False
        if (
            action == ACTION_KEEP
            and self.elapsed_green >= self.max_green
            and (obs_before["opp_queue"] > 0 or obs_before["opp_approaching"] > 0)
        ):
            action = ACTION_SWITCH
            forced_switch = True

        t_start = self.time_s
        accrued_wait = 0.0

        if action == ACTION_SWITCH:
            self.switches += 1
            accrued_wait += self._simulate_seconds(self.yellow_time, yellow=True)
            self.phase = PHASE_EW if self.phase == PHASE_NS else PHASE_NS
            self.elapsed_green = 0
            accrued_wait += self._simulate_seconds(self.action_interval, yellow=False)
        else:
            accrued_wait += self._simulate_seconds(self.action_interval, yellow=False)

        step_dt = max(1, self.time_s - t_start)
        obs_after = self.get_raw_observation()

        # Primary reward: negative vehicle-seconds of delay accrued during macro-step
        # plus explicit switch penalty and anti-starvation penalty
        max_wait_now = max(obs_after["curr_max_wait"], obs_after["opp_max_wait"])
        starv_pen = self.starvation_weight * max(0.0, max_wait_now - self.starvation_threshold)
        sw_pen = self.switch_penalty if action == ACTION_SWITCH else 0.0

        reward = -(accrued_wait / 50.0) - sw_pen - starv_pen
        done = self.time_s >= self.duration_s

        info = {
            "step_dt": step_dt,
            "accrued_wait": accrued_wait,
            "switched": action == ACTION_SWITCH,
            "forced_switch": forced_switch,
            "obs_before": obs_before,
            "obs": obs_after,
            "delta_wait": obs_before["total_sum_wait"] - obs_after["total_sum_wait"],
            "total_queue": obs_after["total_queue"],
            "delay_ratio": obs_after["delay_ratio"],
        }
        return self.get_state(), float(reward), done, info

    def get_episode_metrics(self) -> Dict[str, float]:
        """Compute comprehensive episode-level performance metrics."""
        total_spawned = len(self.all_vehicles)
        cleared = sum(1 for v in self.all_vehicles if v.cleared)
        waits = [v.wait_time for v in self.all_vehicles] if total_spawned else [0.0]

        return {
            "total_spawned": float(total_spawned),
            "throughput": float(cleared),
            "clearance_rate": float(cleared / total_spawned) if total_spawned else 1.0,
            "avg_wait_time": float(np.mean(waits)),
            "median_wait_time": float(np.median(waits)),
            "p95_wait_time": float(np.percentile(waits, 95)),
            "max_wait_time": float(np.max(waits)),
            "avg_queue": float(np.mean(self.queue_history)) if self.queue_history else 0.0,
            "max_queue": float(np.max(self.queue_history)) if self.queue_history else 0.0,
            "switches": float(self.switches),
        }
