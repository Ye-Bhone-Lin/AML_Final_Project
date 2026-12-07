"""Generate a bold, highly legible black-and-white method flowchart for SemiMDP-DDQN."""

from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon, FancyArrowPatch

OUT_PATHS = [
    Path(__file__).resolve().parent / "results" / "fig0_methodology_pipeline.png",
    Path(__file__).resolve().parent / "latex_proposal" / "figures" / "fig0_methodology_pipeline.png",
]


def draw_terminator(ax, cx, cy, w, h, text):
    patch = FancyBboxPatch(
        (cx - w / 2, cy - h / 2),
        w,
        h,
        boxstyle=f"round,pad=0.0,rounding_size={h / 2}",
        facecolor="#111111",
        edgecolor="#000000",
        linewidth=2.0,
        zorder=3,
    )
    ax.add_patch(patch)
    ax.text(
        cx, cy, text,
        ha="center", va="center", fontsize=13.5, fontweight="bold",
        color="#ffffff", family="Arial", zorder=4,
    )


def draw_process(ax, cx, cy, w, h, text, highlight=False, fontsize=12.0):
    bg = "#e6e6e6" if highlight else "#ffffff"
    lw = 2.6 if highlight else 1.8
    patch = FancyBboxPatch(
        (cx - w / 2, cy - h / 2),
        w,
        h,
        boxstyle="square,pad=0.0",
        facecolor=bg,
        edgecolor="#000000",
        linewidth=lw,
        zorder=3,
    )
    ax.add_patch(patch)
    ax.text(
        cx, cy, text,
        ha="center", va="center", fontsize=fontsize, linespacing=1.28,
        fontweight="bold" if highlight else "normal",
        color="#000000", family="Arial", zorder=4,
    )


def draw_io(ax, cx, cy, w, h, text, slant=0.18, fontsize=12.0):
    pts = [
        (cx - w / 2 + slant, cy + h / 2),
        (cx + w / 2 + slant, cy + h / 2),
        (cx + w / 2 - slant, cy - h / 2),
        (cx - w / 2 - slant, cy - h / 2),
    ]
    patch = Polygon(pts, closed=True, facecolor="#ffffff", edgecolor="#000000", linewidth=1.8, zorder=3)
    ax.add_patch(patch)
    ax.text(
        cx, cy, text,
        ha="center", va="center", fontsize=fontsize, linespacing=1.25,
        color="#000000", family="Arial", zorder=4,
    )


def draw_diamond(ax, cx, cy, w, h, text, fontsize=11.8):
    pts = [
        (cx, cy + h / 2),
        (cx + w / 2, cy),
        (cx, cy - h / 2),
        (cx - w / 2, cy),
    ]
    patch = Polygon(pts, closed=True, facecolor="#ffffff", edgecolor="#000000", linewidth=1.9, zorder=3)
    ax.add_patch(patch)
    ax.text(
        cx, cy, text,
        ha="center", va="center", fontsize=fontsize, fontweight="bold",
        linespacing=1.18, color="#000000", family="Arial", zorder=4,
    )


def draw_poly_arrow(ax, pts, lw=2.0):
    if len(pts) > 2:
        xs = [p[0] for p in pts[:-1]]
        ys = [p[1] for p in pts[:-1]]
        ax.plot(xs, ys, color="#000000", linewidth=lw, solid_joinstyle="miter", zorder=2)
    arr = FancyArrowPatch(
        pts[-2],
        pts[-1],
        arrowstyle="-|>,head_length=8.2,head_width=5.0",
        color="#000000",
        linewidth=lw,
        zorder=5,
    )
    ax.add_patch(arr)


def main():
    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["font.sans-serif"] = ["Arial", "Helvetica"]
    plt.rcParams["mathtext.fontset"] = "dejavusans"

    # Compact physical canvas (11.2 x 4.25 in) so 12-13.5 pt text stays big & crisp on A4!
    fig, ax = plt.subplots(figsize=(11.2, 4.25), dpi=300)
    fig.patch.set_facecolor("#ffffff")
    ax.set_facecolor("#ffffff")
    ax.set_xlim(0.0, 12.55)
    ax.set_ylim(-0.02, 4.42)
    ax.axis("off")

    ym = 2.38  # main centerline

    # 1. Start
    draw_terminator(ax, 0.54, ym, 0.96, 0.52, "Start")

    # 2. 10-D State (I/O)
    draw_io(ax, 2.15, ym, 1.66, 0.96, "10-D State $s_k$\n(Green vs. Red)", slant=0.16, fontsize=11.6)

    # 3. SemiMDP-DDQN Policy
    draw_process(
        ax, 4.22, ym, 1.88, 0.96,
        "SemiMDP-DDQN\nEstimate $Q_{\\theta}(s_k, a)$",
        highlight=True,
        fontsize=11.6,
    )

    # 4. Decision: SWITCH?
    draw_diamond(ax, 6.32, ym, 1.72, 1.24, "SWITCH?\n(or $\\geq 60$ s)", fontsize=11.2)

    # 4a. KEEP branch (top)
    draw_process(
        ax, 6.32, 3.92, 2.38, 0.78,
        "KEEP: +5 s Green\n($\\Delta t_k = 5$ s)",
        fontsize=11.6,
    )

    # 4b. SWITCH branch (bottom)
    draw_process(
        ax, 6.32, 0.84, 2.52, 0.78,
        "SWITCH: 3 s Yellow\n+ 5 s Green ($\\Delta t_k = 8$ s)",
        fontsize=11.2,
    )

    # 5. Reward & Semi-MDP Double-DQN Update
    draw_process(
        ax, 8.68, ym, 2.12, 1.06,
        "Reward $r_k$ &\n$\\gamma^{\\Delta t_k/5}$ Double-DQN\nUpdate",
        highlight=True,
        fontsize=11.5,
    )

    # 6. Decision: Done?
    draw_diamond(ax, 10.68, ym, 1.12, 0.98, "Done?", fontsize=11.6)

    # 7. End
    draw_terminator(ax, 12.00, ym, 0.88, 0.52, "End")

    # --- Clean bold orthogonal arrows ---
    draw_poly_arrow(ax, [(1.02, ym), (1.32, ym)])
    draw_poly_arrow(ax, [(2.98, ym), (3.28, ym)])
    draw_poly_arrow(ax, [(5.16, ym), (5.46, ym)])

    # SWITCH? -> No (up) -> KEEP -> Update
    draw_poly_arrow(ax, [(6.32, ym + 0.62), (6.32, 3.53)])
    ax.text(6.46, 3.24, "No", ha="left", va="center", fontsize=11.5, fontweight="bold", family="Arial")
    draw_poly_arrow(ax, [(6.32 + 1.19, 3.92), (8.68, 3.92), (8.68, ym + 0.53)])

    # SWITCH? -> Yes (down) -> SWITCH -> Update
    draw_poly_arrow(ax, [(6.32, ym - 0.62), (6.32, 1.23)])
    ax.text(6.46, 1.52, "Yes", ha="left", va="center", fontsize=11.5, fontweight="bold", family="Arial")
    draw_poly_arrow(ax, [(6.32 + 1.26, 0.84), (8.68, 0.84), (8.68, ym - 0.53)])

    # Update -> Done? -> Yes -> End
    draw_poly_arrow(ax, [(9.74, ym), (10.12, ym)])
    draw_poly_arrow(ax, [(11.24, ym), (11.56, ym)])
    ax.text(11.38, ym + 0.22, "Yes", ha="center", va="bottom", fontsize=11.2, fontweight="bold", family="Arial")

    # Done? -> No (bottom return loop cleanly below SWITCH box) -> bottom of State
    draw_poly_arrow(
        ax,
        [(10.68, ym - 0.49), (10.68, 0.14), (2.15, 0.14), (2.15, ym - 0.48)]
    )
    ax.text(10.82, 1.38, "No", ha="left", va="center", fontsize=11.5, fontweight="bold", family="Arial")
    ax.text(3.75, 0.23, "Next decision step ($s_{k+1}$)", ha="center", va="bottom",
            fontsize=11.0, fontstyle="italic", color="#000000", family="Arial")

    plt.tight_layout(pad=0.08)
    for out in OUT_PATHS:
        out.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="#ffffff")
        print(f"Saved: {out}")
    plt.close(fig)


if __name__ == "__main__":
    main()
