#!/usr/bin/env python3
"""Focused 20-seed benchmark comparing our Semi-MDP Double DQN against the
closest published RL methods and a simple baseline (Common Random Numbers).

Core 5 Controllers:
  1. FixedTime           : Pre-timed baseline (25s/25s)
  2. Q-Learning          : Abdulhai et al. (2003) / Watkins & Dayan (1992)
  3. IntelliLight        : Wei et al. (KDD 2018) — composite-reward DQN
  4. 3DQN                : Liang et al. (IEEE TVT 2019) — Double Dueling DQN + delta-W
  5. SemiMDP-DDQN (Ours) : Proposed Semi-MDP Double DQN (accrued delay + switch/starvation)

Diagnostic Ablation (used in Failure Analysis only):
  6. DQN-Myopic         : gamma=0, no switch/starvation penalty
"""

from __future__ import annotations

import os
os.environ.setdefault("MPLCONFIGDIR", "/tmp/mpl_smarttraffic")

from pathlib import Path
from typing import Dict, List, Tuple
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from env import TrafficIntersectionEnv, SCENARIOS
from agents import (
    FixedTimerAgent,
    TabularQLearningAgent,
    DoubleDQNAgent,
)

ROOT = Path(__file__).resolve().parent
CKPT_DIR = ROOT / "checkpoints"
RES_DIR = ROOT / "results"

EVAL_SEEDS = list(range(1000, 1020))  # 20 held-out paired seeds
SCENARIO_ORDER = ["balanced", "asymmetric", "wave_shift", "heavy_surge", "oversaturated"]

CORE_AGENTS = [
    "FixedTime",
    "Q-Learning",
    "IntelliLight",
    "3DQN",
    "SemiMDP-DDQN (Ours)",
]
ALL_AGENTS = CORE_AGENTS + ["DQN-Myopic"]

PALETTE = {
    "FixedTime": "#64748b",
    "Q-Learning": "#38bdf8",
    "IntelliLight": "#0284c7",
    "3DQN": "#6366f1",
    "SemiMDP-DDQN (Ours)": "#10b981",
    "DQN-Myopic": "#ef4444",
}


def load_agents() -> Dict[str, object]:
    agents: Dict[str, object] = {
        "FixedTime": FixedTimerAgent(green_duration=25),
    }

    q_agent = TabularQLearningAgent()
    q_agent.load(CKPT_DIR / "q_learning.npz")
    agents["Q-Learning"] = q_agent

    intelli = DoubleDQNAgent(name="IntelliLight", double_q=False, dueling=False, semi_mdp=False)
    intelli.load(CKPT_DIR / "intellilight_2018.pt")
    agents["IntelliLight"] = intelli

    liang = DoubleDQNAgent(name="3DQN", double_q=True, dueling=True, semi_mdp=False)
    liang.load(CKPT_DIR / "liang_2019.pt")
    agents["3DQN"] = liang

    dqn = DoubleDQNAgent(name="SemiMDP-DDQN (Ours)")
    dqn.load(CKPT_DIR / "dqn_best.pt")
    agents["SemiMDP-DDQN (Ours)"] = dqn

    dqn_myopic = DoubleDQNAgent(name="DQN-Myopic", gamma=0.0)
    dqn_myopic.load(CKPT_DIR / "dqn_myopic.pt")
    agents["DQN-Myopic"] = dqn_myopic

    return agents


def run_episode(agent, scenario: str, seed: int) -> Tuple[dict, TrafficIntersectionEnv]:
    env = TrafficIntersectionEnv(scenario=scenario, seed=seed)
    state = env.reset()
    agent.reset(scenario)
    done = False
    while not done:
        obs = env.get_raw_observation()
        action = agent.select_action(state, obs, training=False)
        state, _, done, _ = env.step(action)
    return env.get_episode_metrics(), env


def run_benchmark(agents: Dict[str, object]) -> pd.DataFrame:
    rows: List[dict] = []
    for scen in SCENARIO_ORDER:
        print(f"Benchmarking {scen} ({len(EVAL_SEEDS)} seeds x {len(ALL_AGENTS)} models)...")
        for seed in EVAL_SEEDS:
            for name in ALL_AGENTS:
                metrics, _ = run_episode(agents[name], scen, seed)
                row = {"scenario": scen, "seed": seed, "agent": name}
                row.update(metrics)
                rows.append(row)
    return pd.DataFrame(rows)


def build_summary(raw_df: pd.DataFrame) -> pd.DataFrame:
    agg = (
        raw_df.groupby(["scenario", "agent"], sort=False)
        .agg(
            avg_wait_mean=("avg_wait_time", "mean"),
            avg_wait_std=("avg_wait_time", "std"),
            max_wait_mean=("max_wait_time", "mean"),
            max_queue_mean=("max_queue", "mean"),
            avg_queue_mean=("avg_queue", "mean"),
            throughput_mean=("throughput", "mean"),
            clearance_mean=("clearance_rate", "mean"),
            switches_mean=("switches", "mean"),
        )
        .reset_index()
    )

    fixed_map = (
        agg[agg["agent"] == "FixedTime"]
        .set_index("scenario")["avg_wait_mean"]
        .to_dict()
    )
    agg["wait_reduction_vs_fixed_pct"] = agg.apply(
        lambda r: 100.0 * (fixed_map[r["scenario"]] - r["avg_wait_mean"]) / fixed_map[r["scenario"]],
        axis=1,
    )
    return agg


def setup_style() -> None:
    plt.rcParams.update(
        {
            "font.family": "Arial",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.alpha": 0.25,
            "figure.facecolor": "white",
            "axes.facecolor": "white",
        }
    )


def plot_learning_curves() -> None:
    histories = [
        ("Q-Learning", CKPT_DIR / "q_learning_history.csv", "o-"),
        ("IntelliLight", CKPT_DIR / "intellilight_2018_history.csv", "^-"),
        ("3DQN", CKPT_DIR / "liang_2019_history.csv", "D-"),
        ("SemiMDP-DDQN (Ours)", CKPT_DIR / "dqn_best_history.csv", "s-"),
    ]

    fig, axes = plt.subplots(1, 2, figsize=(12.8, 4.6), dpi=220)

    ax = axes[0]
    for name, path, _ in histories:
        df = pd.read_csv(path)
        roll = df["avg_wait_time"].rolling(30, min_periods=1).mean()
        lw = 2.6 if name == "SemiMDP-DDQN (Ours)" else 1.8
        ax.plot(df["episode"], roll, label=name, color=PALETTE[name], lw=lw)
    ax.set_title("Training Avg Wait Time (30-Episode Moving Avg)", fontsize=11.3, fontweight="bold")
    ax.set_xlabel("Training Episode")
    ax.set_ylabel("Mean Vehicle Waiting Time (s)")
    ax.legend(frameon=True, fontsize=9.0)

    ax = axes[1]
    for name, path, marker in histories:
        df = pd.read_csv(path).dropna(subset=["val_wait"])
        lw = 2.6 if name == "SemiMDP-DDQN (Ours)" else 1.7
        ms = 5.0 if name == "SemiMDP-DDQN (Ours)" else 4.0
        ax.plot(df["episode"], df["val_wait"], marker, label=name, color=PALETTE[name], lw=lw, ms=ms)
    ax.set_title("Validation Avg Wait Time (3 Regimes x 3 Seeds)", fontsize=11.3, fontweight="bold")
    ax.set_xlabel("Training Episode")
    ax.set_ylabel("Validation Mean Waiting Time (s)")
    ax.legend(frameon=True, fontsize=9.0)

    plt.tight_layout()
    fig.savefig(RES_DIR / "fig1_learning_curves.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def plot_scenario_comparison(summary: pd.DataFrame) -> None:
    ops_scenarios = ["balanced", "asymmetric", "wave_shift", "heavy_surge"]
    labels = [
        "Balanced\nNormal Flow",
        "Asymmetric\nRush Hour",
        "Dynamic\nWave Shift",
        "Unseen\nHeavy Surge",
    ]

    fig, axes = plt.subplots(1, 2, figsize=(14.0, 5.1), dpi=220)
    x = np.arange(len(ops_scenarios))
    width = 0.16

    # Panel A: Avg Wait Time
    ax = axes[0]
    for i, agent_name in enumerate(CORE_AGENTS):
        sub = summary[(summary["agent"] == agent_name) & (summary["scenario"].isin(ops_scenarios))]
        sub = sub.set_index("scenario").loc[ops_scenarios]
        offset = (i - 2.0) * width
        bars = ax.bar(
            x + offset,
            sub["avg_wait_mean"],
            width=width,
            yerr=sub["avg_wait_std"],
            capsize=2.5,
            label=agent_name,
            color=PALETTE[agent_name],
            edgecolor="white",
            linewidth=0.6,
        )
        if agent_name == "SemiMDP-DDQN (Ours)":
            for b, std_v, pct in zip(bars, sub["avg_wait_std"], sub["wait_reduction_vs_fixed_pct"]):
                ax.text(
                    b.get_x() + b.get_width() / 2,
                    b.get_height() + std_v + 0.6,
                    f"-{pct:.0f}%",
                    ha="center",
                    va="bottom",
                    fontsize=8.3,
                    fontweight="bold",
                    color="#065f46",
                )

    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9.3)
    ax.set_ylim(0, ax.get_ylim()[1] * 1.09)
    ax.set_ylabel("Average Vehicle Waiting Time (s)")
    ax.set_title("Average Waiting Time Across Operational Scenarios (20 Seeds)", fontsize=11, fontweight="bold")
    ax.legend(frameon=True, fontsize=8.4)

    # Panel B: Peak Queue Length
    ax = axes[1]
    for i, agent_name in enumerate(CORE_AGENTS):
        sub = summary[(summary["agent"] == agent_name) & (summary["scenario"].isin(ops_scenarios))]
        sub = sub.set_index("scenario").loc[ops_scenarios]
        offset = (i - 2.0) * width
        ax.bar(
            x + offset,
            sub["max_queue_mean"],
            width=width,
            label=agent_name,
            color=PALETTE[agent_name],
            edgecolor="white",
            linewidth=0.6,
        )

    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9.3)
    ax.set_ylabel("Peak Total Queue Length (vehicles)")
    ax.set_title("Peak Queue Buildup Across Operational Scenarios (20 Seeds)", fontsize=11, fontweight="bold")
    ax.legend(frameon=True, fontsize=8.4)

    plt.tight_layout()
    fig.savefig(RES_DIR / "fig2_scenario_comparison.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def plot_wave_shift_dynamics(agents: Dict[str, object]) -> None:
    fig, ax = plt.subplots(figsize=(11.8, 4.8), dpi=220)
    seed = 1000

    for name in CORE_AGENTS:
        _, env = run_episode(agents[name], "wave_shift", seed)
        t = np.arange(1, len(env.queue_history) + 1)
        smooth_q = pd.Series(env.queue_history).rolling(8, min_periods=1).mean()
        lw = 2.7 if name == "SemiMDP-DDQN (Ours)" else 1.7
        ls = "--" if name == "FixedTime" else "-"
        ax.plot(
            t,
            smooth_q,
            label=f"{name} ({env.get_episode_metrics()['avg_wait_time']:.1f}s)",
            color=PALETTE[name],
            lw=lw,
            linestyle=ls,
        )

    ax.axvline(200, color="#334155", linestyle=":", lw=1.4)
    ax.axvline(400, color="#334155", linestyle=":", lw=1.4)
    ymin, ymax = ax.get_ylim()
    ax.set_ylim(ymin, ymax * 1.18)
    top_y = ymax * 1.09
    ax.text(100, top_y, "Phase 1: Heavy N-S Rush", ha="center", fontsize=9.5, fontweight="bold", color="#334155")
    ax.text(300, top_y, "Phase 2: Sudden Shift -> E-W Rush", ha="center", fontsize=9.5, fontweight="bold", color="#b91c1c")
    ax.text(500, top_y, "Phase 3: Shift Back -> N-S Rush", ha="center", fontsize=9.5, fontweight="bold", color="#334155")

    ax.set_title("Real-Time Queue Adaptation During Dynamic Wave Shift (Seed 1000)", fontsize=11.3, fontweight="bold")
    ax.set_xlabel("Simulation Time (seconds)")
    ax.set_ylabel("Total Stopped Vehicles (8s Moving Avg)")
    ax.legend(loc="upper right", bbox_to_anchor=(1.0, 0.87), frameon=True, fontsize=8.8)

    plt.tight_layout()
    fig.savefig(RES_DIR / "fig3_wave_shift_dynamics.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def plot_failure_analysis(summary: pd.DataFrame, agents: Dict[str, object]) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(13.2, 4.8), dpi=220)

    # Panel A: Unseen Heavy Surge Stress Test (Closest RL Methods + Myopic Ablation)
    ax = axes[0]
    comp_agents = [
        "SemiMDP-DDQN (Ours)",
        "IntelliLight",
        "3DQN",
        "Q-Learning",
        "FixedTime",
        "DQN-Myopic",
    ]
    sub = summary[(summary["scenario"] == "heavy_surge") & (summary["agent"].isin(comp_agents))].set_index("agent").loc[comp_agents]
    colors = [PALETTE[a] for a in comp_agents]
    bars = ax.bar(np.arange(len(comp_agents)), sub["avg_wait_mean"], yerr=sub["avg_wait_std"], capsize=3, color=colors, width=0.58)
    for b, std_v, sw, mw in zip(bars, sub["avg_wait_std"], sub["switches_mean"], sub["max_wait_mean"]):
        ax.text(
            b.get_x() + b.get_width() / 2,
            b.get_height() + std_v + 0.5,
            f"sw:{sw:.0f}\nmaxW:{mw:.0f}s",
            ha="center",
            va="bottom",
            fontsize=7.8,
        )
    ax.set_xticks(np.arange(len(comp_agents)))
    ax.set_xticklabels(["SemiMDP\nDDQN (Ours)", "IntelliLight", "3DQN", "Q-Learning", "FixedTime\n(25s)", "DQN-Myopic\n(γ=0)"], fontsize=8.3)
    ax.set_ylabel("Avg Waiting Time (s)")
    ax.set_ylim(0, float((sub["avg_wait_mean"] + sub["avg_wait_std"]).max()) * 1.24)
    ax.set_title("Analysis 1: Unseen Heavy Surge (Generalization & Myopic Failure)", fontsize=10.6, fontweight="bold")

    # Panel B: Physical Oversaturation (V/C > 1)
    ax = axes[1]
    for name in CORE_AGENTS:
        _, env = run_episode(agents[name], "oversaturated", 1000)
        t = np.arange(1, len(env.queue_history) + 1)
        lw = 2.5 if name == "SemiMDP-DDQN (Ours)" else 1.7
        ls = "--" if name == "FixedTime" else "-"
        ax.plot(
            t,
            env.queue_history,
            label=f"{name} ({env.get_episode_metrics()['avg_wait_time']:.0f}s)",
            color=PALETTE[name],
            lw=lw,
            linestyle=ls,
        )
    ax.set_title("Analysis 2: Physical Oversaturation (All Deep RL Models Over-Switch)", fontsize=10.6, fontweight="bold")
    ax.set_xlabel("Simulation Time (s)")
    ax.set_ylabel("Total Queued Vehicles")
    ax.legend(frameon=True, fontsize=8.4, loc="upper left")

    plt.tight_layout()
    fig.savefig(RES_DIR / "fig4_failure_analysis.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def _compute_advantage_grid(agent: DoubleDQNAgent) -> np.ndarray:
    grid_vals = np.arange(0, 26)
    adv = np.zeros((len(grid_vals), len(grid_vals)), dtype=np.float32)
    for i, opp_q in enumerate(grid_vals):
        for j, curr_q in enumerate(grid_vals):
            opp_mw = min(opp_q * 2.5, 60.0)
            curr_mw = min(curr_q * 1.5, 40.0)
            state = np.array(
                [
                    min(curr_q / 25.0, 2.5),
                    min(opp_q / 25.0, 2.5),
                    min(2.0 / 15.0, 2.0),
                    min(2.0 / 15.0, 2.0),
                    min(curr_mw / 60.0, 2.5),
                    min(opp_mw / 60.0, 2.5),
                    min((curr_q * curr_mw * 0.5) / 400.0, 3.0),
                    min((opp_q * opp_mw * 0.5) / 400.0, 3.0),
                    15.0 / 60.0,
                    float(np.clip((opp_q - curr_q) / 20.0, -1.0, 1.0)),
                ],
                dtype=np.float32,
            )
            q = agent.get_q_values(state)
            adv[i, j] = q[1] - q[0]
    return adv


def plot_policy_heatmap(ours: DoubleDQNAgent, liang: DoubleDQNAgent) -> None:
    """Compare learned decision boundaries: SemiMDP-DDQN (Ours) vs 3DQN (Liang et al., 2019)."""
    adv_ours = _compute_advantage_grid(ours)
    adv_liang = _compute_advantage_grid(liang)

    fig, axes = plt.subplots(1, 2, figsize=(12.6, 5.4), dpi=220)
    panels = [
        (axes[0], adv_ours, "SemiMDP-DDQN (Ours): Accrued Delay + Switch Cost"),
        (axes[1], adv_liang, "3DQN: Waiting-Time Diff (ΔW)"),
    ]

    for ax, adv, title in panels:
        vmax = max(abs(adv.min()), abs(adv.max()), 0.5)
        im = ax.imshow(adv, origin="lower", cmap="RdBu_r", vmin=-vmax, vmax=vmax, aspect="auto")
        if adv.min() < 0 < adv.max():
            ax.contour(adv, levels=[0.0], colors="black", linewidths=2.0)
        cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
        cbar.set_label("Q(SWITCH) - Q(KEEP)", fontsize=9.0)
        ax.set_xlabel("Active Green Direction Queue (vehicles)")
        ax.set_ylabel("Waiting Red Direction Queue (vehicles)")
        ax.set_title(title, fontsize=10.5, fontweight="bold")
        ax.text(
            19, 3, "KEEP GREEN", color="white", fontweight="bold", ha="center", fontsize=8.8,
            bbox=dict(boxstyle="round,pad=0.28", fc="#1d4ed8", alpha=0.85),
        )
        ax.text(
            5, 21, "SWITCH", color="white", fontweight="bold", ha="center", fontsize=8.8,
            bbox=dict(boxstyle="round,pad=0.28", fc="#b91c1c", alpha=0.85),
        )

    plt.tight_layout()
    fig.savefig(RES_DIR / "fig5_policy_heatmap.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def plot_literature_matrix(summary: pd.DataFrame) -> None:
    """Focused 5-model x 5-scenario head-to-head summary matrix."""
    piv_wait = summary.pivot(index="agent", columns="scenario", values="avg_wait_mean").loc[
        CORE_AGENTS, SCENARIO_ORDER
    ]
    piv_pct = summary.pivot(index="agent", columns="scenario", values="wait_reduction_vs_fixed_pct").loc[
        CORE_AGENTS, SCENARIO_ORDER
    ]

    norm_vals = np.zeros_like(piv_wait.values, dtype=float)
    for j in range(piv_wait.shape[1]):
        col = piv_wait.values[:, j]
        norm_vals[:, j] = (col - col.min()) / max(1e-6, col.max() - col.min())

    fig, ax = plt.subplots(figsize=(10.5, 4.4), dpi=220)
    ax.imshow(norm_vals, cmap="RdYlGn_r", aspect="auto", vmin=0.0, vmax=1.0, alpha=0.82)

    col_labels = [
        "Balanced\nNormal",
        "Asymmetric\nRush Hour",
        "Dynamic\nWave Shift",
        "Unseen\nHeavy Surge",
        "Oversaturated\n(Capacity Limit)",
    ]
    ax.set_xticks(np.arange(len(SCENARIO_ORDER)))
    ax.set_xticklabels(col_labels, fontsize=9.8, fontweight="bold")
    ax.set_yticks(np.arange(len(CORE_AGENTS)))
    ax.set_yticklabels(CORE_AGENTS, fontsize=10.0)
    for lbl in ax.get_yticklabels():
        if lbl.get_text() == "SemiMDP-DDQN (Ours)":
            lbl.set_fontweight("bold")
            lbl.set_color("#065f46")

    for i in range(piv_wait.shape[0]):
        for j in range(piv_wait.shape[1]):
            w_val = piv_wait.values[i, j]
            p_val = piv_pct.values[i, j]
            is_best = np.isclose(w_val, piv_wait.values[:, j].min())
            pct_txt = "base" if i == 0 else (f"-{p_val:.0f}%" if p_val >= 0 else f"+{-p_val:.0f}%")
            ax.text(
                j,
                i,
                f"{w_val:.2f}s\n({pct_txt})",
                ha="center",
                va="center",
                fontsize=9.0,
                fontweight="bold" if (is_best or i == len(CORE_AGENTS) - 1) else "normal",
                color="#0f172a",
            )

    ax.axhline(0.5, color="#0f172a", lw=1.5)
    ax.axhline(3.5, color="#0f172a", lw=1.8)
    ax.grid(False)
    ax.set_title("Head-to-Head Comparison: Published RL Baselines vs. SemiMDP-DDQN (Ours)", fontsize=11.3, fontweight="bold", pad=11)

    plt.tight_layout()
    fig.savefig(RES_DIR / "fig6_literature_matrix.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def write_markdown_summary(summary: pd.DataFrame) -> None:
    lines = ["# SmartTrafficRL — Focused 20-Seed Benchmark (Closest Published RL Baselines)\n"]
    for scen in SCENARIO_ORDER:
        spec = SCENARIOS[scen]
        lines.append(f"## {spec.title} (`{scen}`)\n")
        lines.append(f"_{spec.description}_\n")
        lines.append(
            "| Controller | Avg Wait (s) | vs Fixed | Max Wait (s) | Peak Queue | Throughput | Switches |"
        )
        lines.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: |")
        sub = summary[summary["scenario"] == scen]
        for _, r in sub.iterrows():
            sign = "+" if r["wait_reduction_vs_fixed_pct"] < 0 else "-"
            pct_str = "baseline" if r["agent"] == "FixedTime" else f"{sign}{abs(r['wait_reduction_vs_fixed_pct']):.1f}%"
            lines.append(
                f"| {r['agent']} | {r['avg_wait_mean']:.2f} ± {r['avg_wait_std']:.2f} | "
                f"{pct_str} | {r['max_wait_mean']:.1f} | {r['max_queue_mean']:.1f} | "
                f"{r['throughput_mean']:.1f} ({r['clearance_mean']*100:.1f}%) | {r['switches_mean']:.1f} |"
            )
        lines.append("")
    (RES_DIR / "benchmark_summary.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    RES_DIR.mkdir(parents=True, exist_ok=True)
    setup_style()
    agents = load_agents()

    raw_df = run_benchmark(agents)
    summary = build_summary(raw_df)

    raw_df.to_csv(RES_DIR / "benchmark_raw.csv", index=False)
    summary.to_csv(RES_DIR / "benchmark_summary.csv", index=False)
    write_markdown_summary(summary)

    print("\nGenerating focused 5-model plots...")
    plot_learning_curves()
    plot_scenario_comparison(summary)
    plot_wave_shift_dynamics(agents)
    plot_failure_analysis(summary, agents)
    plot_policy_heatmap(agents["SemiMDP-DDQN (Ours)"], agents["3DQN"])
    plot_literature_matrix(summary)

    print("\n=== FOCUSED BENCHMARK SUMMARY (Mean Avg Wait Time in Seconds) ===")
    piv = summary.pivot(index="scenario", columns="agent", values="avg_wait_mean").loc[SCENARIO_ORDER, ALL_AGENTS]
    print(piv.round(2).to_string())
    print(f"\nSaved all CSVs and 6 clean figures to: {RES_DIR}")


if __name__ == "__main__":
    main()
