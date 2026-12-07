"""Generate a classic black-and-white academic methodology framework diagram."""

from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle

OUT_PATHS = [
    Path(__file__).resolve().parent / "results" / "fig0_methodology_pipeline.png",
    Path(__file__).resolve().parent / "latex_proposal" / "figures" / "fig0_methodology_pipeline.png",
]


def draw_box(
    ax,
    x,
    y,
    w,
    h,
    title,
    body,
    highlight=False,
    body_size=8.8,
):
    edge_color = "#000000" if highlight else "#222222"
    lw = 2.0 if highlight else 1.25
    body_bg = "#f7f7f7" if highlight else "#ffffff"
    header_bg = "#1f1f1f" if highlight else "#e9e9e9"
    title_color = "#ffffff" if highlight else "#111111"

    # Outer frame
    card = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.02,rounding_size=0.10",
        facecolor=body_bg,
        edgecolor=edge_color,
        linewidth=lw,
        zorder=2,
    )
    ax.add_patch(card)

    # Header band
    hh = 0.40
    header = FancyBboxPatch(
        (x, y + h - hh),
        w,
        hh,
        boxstyle="round,pad=0.02,rounding_size=0.09",
        facecolor=header_bg,
        edgecolor=edge_color,
        linewidth=lw * 0.85,
        zorder=3,
    )
    ax.add_patch(header)
    # Square off bottom edge of header cleanly
    ax.add_patch(
        Rectangle(
            (x + 0.015, y + h - hh - 0.015),
            w - 0.03,
            0.12,
            facecolor=header_bg,
            edgecolor="none",
            zorder=3,
        )
    )
    # Crisp horizontal rule separating header and body
    ax.plot(
        [x - 0.01, x + w + 0.01],
        [y + h - hh - 0.015, y + h - hh - 0.015],
        color=edge_color,
        linewidth=1.0,
        zorder=4,
    )

    ax.text(
        x + w / 2,
        y + h - hh / 2 + 0.005,
        title,
        ha="center",
        va="center",
        fontsize=9.9,
        fontweight="bold",
        color=title_color,
        family="Arial",
        zorder=5,
    )
    ax.text(
        x + w / 2,
        y + (h - hh) / 2 - 0.01,
        body,
        ha="center",
        va="center",
        fontsize=body_size,
        linespacing=1.38,
        color="#111111",
        family="Arial",
        zorder=5,
    )


def draw_arrow(ax, p1, p2, color="#111111", rad=0.0, lw=1.6, ls="-"):
    arr = FancyArrowPatch(
        p1,
        p2,
        arrowstyle="-|>,head_length=7.2,head_width=4.3",
        connectionstyle=f"arc3,rad={rad}",
        color=color,
        linewidth=lw,
        linestyle=ls,
        zorder=6,
    )
    ax.add_patch(arr)


def main():
    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["font.sans-serif"] = ["Arial", "Helvetica"]
    plt.rcParams["mathtext.fontset"] = "dejavusans"

    fig, ax = plt.subplots(figsize=(14.0, 6.0), dpi=300)
    fig.patch.set_facecolor("#ffffff")
    ax.set_facecolor("#ffffff")
    ax.set_xlim(0, 14.0)
    ax.set_ylim(0, 6.0)
    ax.axis("off")

    # Stage 1 container: Closed-Loop RL Training
    stage1 = FancyBboxPatch(
        (0.18, 1.92),
        13.64,
        3.88,
        boxstyle="round,pad=0.04,rounding_size=0.14",
        facecolor="#fafafa",
        edgecolor="#555555",
        linewidth=1.2,
        linestyle="--",
        zorder=1,
    )
    ax.add_patch(stage1)
    ax.text(
        0.42,
        5.58,
        "Stage 1: Closed-Loop SemiMDP-DDQN Training Framework  (450 Episodes on Balanced, Asymmetric & Wave-Shift Regimes)",
        ha="left",
        va="center",
        fontsize=9.7,
        fontweight="bold",
        color="#111111",
        family="Arial",
        zorder=4,
    )

    # Top row 4 cards
    y_top = 3.80
    h_top = 1.50
    w_box = 2.95
    xs = [0.42, 3.82, 7.22, 10.62]

    draw_box(
        ax,
        xs[0],
        y_top,
        w_box,
        h_top,
        "1. HCM Traffic Simulator",
        "4-way 200 m lanes, 0.5 s physics\n"
        "1.6 s headway (~0.50 veh/s/lane)\n"
        "Zero-drop buffer & paired CRN",
        highlight=False,
    )

    draw_box(
        ax,
        xs[1],
        y_top,
        w_box,
        h_top,
        "2. Canonical 10-D State",
        "Active (Green) vs. Opposite (Red)\n"
        "Queues, approaching, max/sum wait\n"
        "Elapsed green & queue pressure",
        highlight=False,
    )

    draw_box(
        ax,
        xs[2],
        y_top,
        w_box,
        h_top,
        "3. SemiMDP-DDQN Policy",
        "MLP: 10 → 64 → 64 → 2 (ReLU)\n"
        "Outputs $Q(s,\\mathrm{KEEP}),\\ Q(s,\\mathrm{SWITCH})$\n"
        "$\\varepsilon$-greedy ($1.0 \\rightarrow 0.04$) / greedy eval",
        highlight=True,
    )

    draw_box(
        ax,
        xs[3],
        y_top,
        w_box,
        h_top,
        "4. Variable-Duration Action",
        "KEEP: +5 s green  ($\\Delta t = 5$ s)\n"
        "SWITCH: 3 s yellow + 5 s ($\\Delta t = 8$ s)\n"
        "Anti-starvation guard: max 60 s",
        highlight=False,
    )

    # Arrows between top row boxes
    for i in range(3):
        draw_arrow(
            ax,
            (xs[i] + w_box + 0.04, y_top + h_top / 2 - 0.12),
            (xs[i + 1] - 0.04, y_top + h_top / 2 - 0.12),
            color="#111111",
        )
    ax.text(3.60, y_top + h_top / 2 + 0.04, "$s_k$", ha="center", va="bottom", fontsize=9.2, color="#111111")
    ax.text(7.00, y_top + h_top / 2 + 0.04, "$Q(s,a)$", ha="center", va="bottom", fontsize=8.4, color="#111111")
    ax.text(10.40, y_top + h_top / 2 + 0.04, "$a_k$", ha="center", va="bottom", fontsize=9.2, color="#111111")

    # Feedback learning box inside Stage 1
    draw_box(
        ax,
        2.30,
        2.08,
        9.40,
        1.22,
        "5. Experience Replay & Duration-Aware Double-DQN Update",
        "Reward $r_k = -(\\mathrm{accrued\\ wait} / 50) - 0.5\\,\\mathbb{I}[\\mathrm{switch}] - \\mathrm{starvation}$   |   Replay Buffer: 40,000 (Batch 64)\n"
        "Semi-MDP Target:  $y_k = r_k + \\gamma^{\\Delta t_k / 5}\\, Q_{\\theta^-}(s_{k+1},\\ \\arg\\max_{a'} Q_{\\theta}(s_{k+1}, a'))$   |   Adam lr $= 10^{-3}$, Smooth-L1, $\\tau = 0.01$",
        highlight=True,
        body_size=8.7,
    )

    # Arrow from Box 4 down-left to Box 5 (transition tuple)
    ax.plot([12.10, 12.10, 11.74], [3.78, 2.66, 2.66], color="#111111", lw=1.6, zorder=4)
    draw_arrow(ax, (12.02, 2.66), (11.72, 2.66), color="#111111", lw=1.6)
    ax.text(
        12.22,
        3.22,
        "$(s_k, a_k, r_k,$\n$s_{k+1}, \\Delta t_k)$",
        ha="left",
        va="center",
        fontsize=8.5,
        color="#111111",
        family="Arial",
    )

    # Arrow from Box 5 up-left back to Box 1 (next environment step)
    ax.plot([2.28, 1.88, 1.88], [2.66, 2.66, 3.70], color="#111111", lw=1.5, zorder=4)
    draw_arrow(ax, (1.88, 3.50), (1.88, 3.78), color="#111111", lw=1.5)
    ax.text(1.76, 3.22, "Next\nstate", ha="right", va="center", fontsize=8.4, color="#111111", family="Arial")

    # Weight update arrow from Box 5 straight up to Box 3
    draw_arrow(ax, (8.70, 3.32), (8.70, 3.78), color="#000000", lw=1.7, ls="--")
    ax.text(
        8.84,
        3.55,
        "Update $\\theta,\\ \\theta^-$",
        ha="left",
        va="center",
        fontsize=8.8,
        fontweight="bold",
        color="#111111",
        family="Arial",
    )

    # Stage 2 container: Validation & Paired Evaluation
    stage2 = FancyBboxPatch(
        (0.18, 0.16),
        13.64,
        1.48,
        boxstyle="round,pad=0.04,rounding_size=0.14",
        facecolor="#fafafa",
        edgecolor="#555555",
        linewidth=1.2,
        linestyle="--",
        zorder=1,
    )
    ax.add_patch(stage2)
    ax.text(
        4.92,
        1.44,
        "Stage 2: Validation Selection, Paired Benchmark & Diagnostics  (Frozen Greedy Policies, $\\varepsilon = 0$)",
        ha="left",
        va="center",
        fontsize=9.4,
        fontweight="bold",
        color="#111111",
        family="Arial",
        zorder=4,
    )

    # Bottom row 3 cards
    y_bot = 0.28
    h_bot = 0.96
    draw_box(
        ax,
        0.42,
        y_bot,
        3.85,
        h_bot,
        "6. Validation Checkpointing",
        "Evaluate every 20 ep on seeds 9001–9003\nSelect lowest validation waiting time",
        highlight=False,
        body_size=8.6,
    )
    draw_box(
        ax,
        4.92,
        y_bot,
        4.35,
        h_bot,
        "7. 20-Seed Paired Evaluation (600 Episodes)",
        "Seeds 1000–1019 × 5 scenarios (3 seen + surge + $V/C > 1$)\nCompare Fixed-Time, Q-Learning, IntelliLight, 3DQN, Ours",
        highlight=False,
        body_size=8.5,
    )
    draw_box(
        ax,
        9.92,
        y_bot,
        3.65,
        h_bot,
        "8. Diagnostics & Visual Demos",
        "Wait, clearance, switches, policy heatmaps\n2D side-by-side videos & 3D Three.js replay",
        highlight=False,
        body_size=8.6,
    )

    draw_arrow(ax, (4.30, y_bot + h_bot / 2 - 0.10), (4.89, y_bot + h_bot / 2 - 0.10), color="#111111")
    draw_arrow(ax, (9.30, y_bot + h_bot / 2 - 0.10), (9.89, y_bot + h_bot / 2 - 0.10), color="#111111")

    # Connector from Stage 1 (Box 5) down to Stage 2 (Box 6)
    draw_arrow(ax, (2.85, 2.06), (2.85, 1.26), color="#111111", lw=1.8)
    ax.text(
        2.72,
        1.76,
        "Trained checkpoints",
        ha="right",
        va="center",
        fontsize=8.4,
        fontweight="bold",
        color="#111111",
        family="Arial",
    )

    plt.tight_layout(pad=0.15)
    for out in OUT_PATHS:
        out.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="#ffffff")
        print(f"Saved: {out}")
    plt.close(fig)


if __name__ == "__main__":
    main()
