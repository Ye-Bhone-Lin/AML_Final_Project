#!/usr/bin/env python3
"""Side-by-side 4-way intersection visual demo & MP4 video exporter.

Renders two controllers running on the EXACT SAME deterministic car arrival
schedule (Fixed-25s on the left vs. Double-DQN on the right), with vehicles
color-coded by waiting time (green -> amber -> red), live traffic lights,
queue counters, overflow indicators, and dynamic traffic-wave banners.

Usage:
  # Export HD MP4 videos + static PNG snapshots for report & slides:
  python3 visualize.py

  # Launch an interactive live window on your screen:
  python3 visualize.py --scenario wave_shift --interactive
"""

from __future__ import annotations

import os
os.environ.setdefault("MPLCONFIGDIR", "/tmp/mpl_smarttraffic")

import argparse
from pathlib import Path
from typing import Dict, List, Tuple
import numpy as np
import matplotlib

from env import TrafficIntersectionEnv, SCENARIOS, PHASE_NS
from agents import (
    FixedTimerAgent,
    WebsterAgent,
    SOTLAgent,
    MaxPressureAgent,
    ReactiveActuatedAgent,
    TabularQLearningAgent,
    DoubleDQNAgent,
)

ROOT = Path(__file__).resolve().parent
CKPT_DIR = ROOT / "checkpoints"
RES_DIR = ROOT / "results"


def build_agent(agent_key: str):
    if agent_key == "fixed":
        return FixedTimerAgent(25)
    if agent_key == "webster":
        return WebsterAgent()
    if agent_key == "sotl":
        return SOTLAgent()
    if agent_key == "maxpressure":
        return MaxPressureAgent()
    if agent_key == "reactive":
        return ReactiveActuatedAgent()
    if agent_key == "qlearning":
        a = TabularQLearningAgent()
        a.load(CKPT_DIR / "q_learning.npz")
        return a
    if agent_key == "intellilight":
        a = DoubleDQNAgent(name="IntelliLight", double_q=False, dueling=False, semi_mdp=False)
        a.load(CKPT_DIR / "intellilight_2018.pt")
        return a
    if agent_key == "presslight":
        a = DoubleDQNAgent(name="PressLight", double_q=False, dueling=False, semi_mdp=False)
        a.load(CKPT_DIR / "presslight_2019.pt")
        return a
    if agent_key == "liang":
        a = DoubleDQNAgent(name="3DQN", double_q=True, dueling=True, semi_mdp=False)
        a.load(CKPT_DIR / "liang_2019.pt")
        return a
    if agent_key == "dqn":
        a = DoubleDQNAgent(name="SemiMDP-DDQN (Ours)")
        a.load(CKPT_DIR / "dqn_best.pt")
        return a
    if agent_key == "dqn_narrow":
        a = DoubleDQNAgent(name="DQN-Narrow")
        a.load(CKPT_DIR / "dqn_narrow.pt")
        return a
    if agent_key == "dqn_myopic":
        a = DoubleDQNAgent(name="DQN-Myopic", gamma=0.0)
        a.load(CKPT_DIR / "dqn_myopic.pt")
        return a
    raise ValueError(f"Unknown agent key: {agent_key}")


def record_episode(agent, scenario: str, seed: int) -> Tuple[List[dict], dict]:
    env = TrafficIntersectionEnv(scenario=scenario, seed=seed, record_frames=True)
    state = env.reset(record_frames=True)
    agent.reset(scenario)
    done = False
    while not done:
        obs = env.get_raw_observation()
        action = agent.select_action(state, obs, training=False)
        state, _, done, _ = env.step(action)
    return env.frames, env.get_episode_metrics()


def car_to_xy(lane: str, pos: float) -> Tuple[float, float, float, float]:
    """Map lane coordinate `pos` (0..280m, stop line at 200m) to 2D canvas (x, y, w, h).

    Canvas spans [-110, 110] x [-110, 110], intersection box [-12, 12] x [-12, 12].
    Vehicles visible on approach for pos in [95, 280] (~105m upstream of stop line).
    """
    # Distance relative to stop line (0 at stop line, negative upstream, positive past stop line)
    rel = pos - 200.0
    lane_off = 5.5
    if lane == "N":  # Approaches from top (y > 0), moves downward (-y)
        x = -lane_off
        y = 12.0 - rel
        return x - 2.1, y - 3.0, 4.2, 6.0
    if lane == "S":  # Approaches from bottom (y < 0), moves upward (+y)
        x = lane_off
        y = -12.0 + rel
        return x - 2.1, y - 3.0, 4.2, 6.0
    if lane == "E":  # Approaches from right (x > 0), moves left (-x)
        x = 12.0 - rel
        y = lane_off
        return x - 3.0, y - 2.1, 6.0, 4.2
    # lane == "W": Approaches from left (x < 0), moves right (+x)
    x = -12.0 + rel
    y = -lane_off
    return x - 3.0, y - 2.1, 6.0, 4.2


def wait_color(wait_s: float) -> str:
    if wait_s < 5.0:
        return "#22c55e"  # emerald green (flowing)
    if wait_s < 18.0:
        return "#facc15"  # amber (moderate wait)
    if wait_s < 35.0:
        return "#f97316"  # orange (heavy wait)
    return "#ef4444"      # crimson (congested / starving)


def wave_banner(scenario: str, t: int) -> str:
    if scenario == "wave_shift":
        if t < 200:
            return "Active Demand Wave: HEAVY N-S RUSH"
        if t < 400:
            return "Active Demand Wave: SUDDEN SHIFT -> HEAVY E-W RUSH"
        return "Active Demand Wave: SHIFT BACK -> HEAVY N-S RUSH"
    if scenario == "asymmetric":
        return "Active Demand Wave: HEAVY N-S ARTERIAL vs LIGHT E-W"
    if scenario == "heavy_surge":
        if t < 120:
            return "Unseen Stress Test: Moderate Warmup"
        if t < 300:
            return "Unseen Stress Test: HEAVY E-W SPIKE"
        if t < 480:
            return "Unseen Stress Test: HEAVY N-S SPIKE"
        return "Unseen Stress Test: Recovery Cooldown"
    if scenario == "oversaturated":
        return "PHYSICAL OVERSATURATION (Arrival > Capacity)"
    return "Active Demand Wave: Balanced Normal Traffic"


def draw_intersection(ax, frame: dict, title: str, accent: str) -> None:
    from matplotlib.patches import Rectangle, Circle

    ax.clear()
    ax.set_xlim(-108, 108)
    ax.set_ylim(-108, 108)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_facecolor("#f8fafc")
    for spine in ax.spines.values():
        spine.set_edgecolor("#cbd5e1")
        spine.set_linewidth(1.2)

    # Light architectural city blocks
    for bx in (-108, 12):
        for by in (-108, 12):
            ax.add_patch(Rectangle((bx, by), 96, 96, facecolor="#eef2f6", edgecolor="#cbd5e1", lw=1.0))

    # Sleek charcoal asphalt roads
    ax.add_patch(Rectangle((-12, -108), 24, 216, facecolor="#475569", edgecolor="none"))
    ax.add_patch(Rectangle((-108, -12), 216, 24, facecolor="#475569", edgecolor="none"))

    # Center dashed lane dividers
    ax.plot([0, 0], [12, 108], color="#e2e8f0", ls="--", lw=1.1, alpha=0.8)
    ax.plot([0, 0], [-108, -12], color="#e2e8f0", ls="--", lw=1.1, alpha=0.8)
    ax.plot([12, 108], [0, 0], color="#e2e8f0", ls="--", lw=1.1, alpha=0.8)
    ax.plot([-108, -12], [0, 0], color="#e2e8f0", ls="--", lw=1.1, alpha=0.8)

    # Stop lines
    ax.plot([-11.5, -0.5], [12, 12], color="white", lw=2.3)
    ax.plot([0.5, 11.5], [-12, -12], color="white", lw=2.3)
    ax.plot([12, 12], [0.5, 11.5], color="white", lw=2.3)
    ax.plot([-12, -12], [-11.5, -0.5], color="white", lw=2.3)

    # Traffic lights with dark bezel for crisp contrast on white/light background
    ns_color = "#facc15" if (frame["is_yellow"] and frame["phase"] == PHASE_NS) else (
        "#22c55e" if frame["phase"] == PHASE_NS else "#ef4444"
    )
    ew_color = "#facc15" if (frame["is_yellow"] and frame["phase"] != PHASE_NS) else (
        "#22c55e" if frame["phase"] != PHASE_NS else "#ef4444"
    )

    for (lx, ly, col) in [
        (-15.5, 15.5, ns_color),
        (15.5, -15.5, ns_color),
        (15.5, 15.5, ew_color),
        (-15.5, -15.5, ew_color),
    ]:
        ax.add_patch(Circle((lx, ly), 3.3, facecolor=col, edgecolor="#0f172a", lw=1.2, zorder=5))

    # Draw vehicles
    for lane, pos, wait_s, cleared in frame["cars"]:
        if pos < 100.0 or pos > 295.0:
            continue
        x, y, w, h = car_to_xy(lane, pos)
        if -108 <= x <= 108 and -108 <= y <= 108:
            ax.add_patch(
                Rectangle(
                    (x, y),
                    w,
                    h,
                    facecolor=wait_color(wait_s),
                    edgecolor="#0f172a",
                    lw=0.65,
                    zorder=4,
                )
            )

    # Approach labels (centered on dashed divider — never overlapped by vehicles)
    ax.text(0, 99, "N", color="#ffffff", ha="center", va="center", fontsize=8.5, fontweight="bold", zorder=5)
    ax.text(0, -100, "S", color="#ffffff", ha="center", va="center", fontsize=8.5, fontweight="bold", zorder=5)
    ax.text(99, 0, "E", color="#ffffff", ha="center", va="center", fontsize=8.5, fontweight="bold", zorder=5)
    ax.text(-99, 0, "W", color="#ffffff", ha="center", va="center", fontsize=8.5, fontweight="bold", zorder=5)

    # Overflow badges placed cleanly on adjacent city blocks (zero car overlap)
    ov = frame["overflow"]
    ov_box = dict(boxstyle="round,pad=0.25", facecolor="#fef2f2", edgecolor="#dc2626", lw=0.9, alpha=0.95)
    if ov["N"]:
        ax.text(16, 98, f"N +{ov['N']}", color="#b91c1c", ha="left", va="center", fontsize=8.0, fontweight="bold", bbox=ov_box, zorder=6)
    if ov["S"]:
        ax.text(16, -98, f"S +{ov['S']}", color="#b91c1c", ha="left", va="center", fontsize=8.0, fontweight="bold", bbox=ov_box, zorder=6)
    if ov["E"]:
        ax.text(102, 19, f"E +{ov['E']}", color="#b91c1c", ha="right", va="center", fontsize=8.0, fontweight="bold", bbox=ov_box, zorder=6)
    if ov["W"]:
        ax.text(-102, -19, f"W +{ov['W']}", color="#b91c1c", ha="left", va="center", fontsize=8.0, fontweight="bold", bbox=ov_box, zorder=6)

    # Crisp light HUD Box (top-left)
    phase_lbl = "YELLOW" if frame["is_yellow"] else ("N-S GREEN" if frame["phase"] == PHASE_NS else "E-W GREEN")
    hud = (
        f"Signal: {phase_lbl} ({frame['elapsed_green']}s)\n"
        f"NS Queue: {frame['ns_queue']:2d} | EW Queue: {frame['ew_queue']:2d}\n"
        f"Avg Wait: {frame['avg_wait']:5.1f}s\n"
        f"Cleared:  {frame['cleared']:3d} | Switches: {frame['switches']:2d}"
    )
    ax.text(
        -103,
        103,
        hud,
        ha="left",
        va="top",
        fontsize=8.6,
        family="Arial",
        color="#0f172a",
        bbox=dict(boxstyle="round,pad=0.48", facecolor="#ffffff", edgecolor=accent, alpha=0.96, lw=1.6),
        zorder=6,
    )

    ax.set_title(title, fontsize=11.8, fontweight="bold", color=accent, pad=8)


def render_side_by_side(
    scenario: str,
    left_key: str = "fixed",
    right_key: str = "dqn",
    seed: int = 1000,
    output_mp4: Path | None = None,
    snapshot_png: Path | None = None,
    snapshot_second: int = 320,
    interactive: bool = False,
    frame_stride: int = 2,
    fps: int = 12,
) -> None:
    if not interactive:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.animation import FuncAnimation, FFMpegWriter
    plt.rcParams["font.family"] = "Arial"

    left_agent = build_agent(left_key)
    right_agent = build_agent(right_key)

    left_frames, left_m = record_episode(left_agent, scenario, seed)
    right_frames, right_m = record_episode(right_agent, scenario, seed)
    n_frames = min(len(left_frames), len(right_frames))

    fig, (ax_l, ax_r) = plt.subplots(1, 2, figsize=(12.2, 6.4), dpi=130)
    fig.patch.set_facecolor("#ffffff")

    sup_title = fig.suptitle("", color="#0f172a", fontsize=12.5, fontweight="bold", y=0.98)
    legend_text = (
        "Vehicle Color = Waiting Time:   "
        "[Green <5s]   [Yellow 5-18s]   [Orange 18-35s]   [Red >35s]"
    )
    fig.text(0.5, 0.015, legend_text, ha="center", color="#475569", fontsize=9.0)

    def update(frame_idx: int):
        lf = left_frames[frame_idx]
        rf = right_frames[frame_idx]
        t_s = lf["time_s"]
        sup_title.set_text(
            f"{SCENARIOS[scenario].title}  |  t = {t_s:3d}s / 600s  |  {wave_banner(scenario, t_s)}"
        )
        draw_intersection(ax_l, lf, f"Baseline: {left_agent.name}", "#334155")
        draw_intersection(ax_r, rf, f"{right_agent.name}", "#047857")

    # Save static keyframe snapshot for report/slides
    if snapshot_png is not None:
        snap_idx = min(max(0, snapshot_second - 1), n_frames - 1)
        update(snap_idx)
        plt.tight_layout(rect=[0, 0.04, 1, 0.93])
        fig.savefig(snapshot_png, dpi=180, facecolor=fig.get_facecolor())
        print(f"Saved snapshot: {snapshot_png}")

    indices = list(range(0, n_frames, frame_stride))
    anim = FuncAnimation(fig, update, frames=indices, interval=int(1000 / fps), repeat=False)
    plt.tight_layout(rect=[0, 0.04, 1, 0.93])

    if interactive:
        plt.show()
    elif output_mp4 is not None:
        writer = FFMpegWriter(fps=fps, metadata={"title": f"SmartTrafficRL - {scenario}"}, bitrate=2200)
        anim.save(str(output_mp4), writer=writer, savefig_kwargs={"facecolor": fig.get_facecolor()})
        print(
            f"Saved video: {output_mp4}  "
            f"[{left_agent.name}: {left_m['avg_wait_time']:.2f}s vs "
            f"{right_agent.name}: {right_m['avg_wait_time']:.2f}s]"
        )

    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description="SmartTrafficRL side-by-side visualizer & video exporter")
    parser.add_argument("--scenario", default="all", help="Scenario name or 'all' to export default demo pack")
    parser.add_argument("--left", default="fixed", help="Left controller key (fixed/reactive/qlearning/dqn/dqn_narrow/dqn_myopic)")
    parser.add_argument("--right", default="dqn", help="Right controller key")
    parser.add_argument("--seed", type=int, default=1000)
    parser.add_argument("--interactive", action="store_true", help="Open interactive window instead of exporting MP4")
    args = parser.parse_args()

    RES_DIR.mkdir(parents=True, exist_ok=True)

    if args.interactive:
        scen = "wave_shift" if args.scenario == "all" else args.scenario
        render_side_by_side(scen, args.left, args.right, args.seed, interactive=True)
        return

    if args.scenario == "all":
        render_side_by_side(
            "asymmetric",
            left_key="fixed",
            right_key="dqn",
            seed=1000,
            output_mp4=RES_DIR / "demo_asymmetric_fixed_vs_dqn.mp4",
            snapshot_png=RES_DIR / "demo_snapshot_asymmetric.png",
            snapshot_second=350,
            frame_stride=2,
            fps=12,
        )
        render_side_by_side(
            "wave_shift",
            left_key="fixed",
            right_key="dqn",
            seed=1000,
            output_mp4=RES_DIR / "demo_wave_shift_fixed_vs_dqn.mp4",
            snapshot_png=RES_DIR / "demo_snapshot_wave_shift.png",
            snapshot_second=340,
            frame_stride=2,
            fps=12,
        )
        render_side_by_side(
            "oversaturated",
            left_key="fixed",
            right_key="dqn",
            seed=1000,
            output_mp4=RES_DIR / "demo_failure_oversaturated.mp4",
            snapshot_png=RES_DIR / "demo_snapshot_oversaturated.png",
            snapshot_second=480,
            frame_stride=3,
            fps=12,
        )
    else:
        render_side_by_side(
            args.scenario,
            left_key=args.left,
            right_key=args.right,
            seed=args.seed,
            output_mp4=RES_DIR / f"demo_{args.scenario}_{args.left}_vs_{args.right}.mp4",
            snapshot_png=RES_DIR / f"demo_snapshot_{args.scenario}.png",
        )


if __name__ == "__main__":
    main()
