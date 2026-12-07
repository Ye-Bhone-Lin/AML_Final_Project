"""Build a clean, minimalist 12-slide 16:9 PowerPoint presentation (.pptx)
with embedded animated GIF demos for KMUTT Applied Machine Learning.

Design system: Smart Urban Traffic & Signal Control theme — pure white (#FFFFFF)
and light road-mist (#F4F6F8) canvas, Asphalt Slate (#1E293B) roadway headers with
dashed highway lane dividers, and a restrained 3-lens traffic signal motif
(Green #16A34A, Amber #D97706, Red #DC2626) used strictly with traffic semantics.
Pure Arial typography.

Outputs:
  SmartTrafficRL/deliverables/AML_Project_Presentation.pptx
  SmartTrafficRL/deliverables/AML_Project_Presentation_Traffic_Theme.pptx
"""

from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from PIL import Image

ROOT = Path(__file__).resolve().parent
RES = ROOT / "results"
FIG = ROOT / "latex_proposal" / "figures"
OUT_PPTX = ROOT / "deliverables" / "AML_Project_Presentation.pptx"
OUT_PPTX_TRAFFIC = ROOT / "deliverables" / "AML_Project_Presentation_Traffic_Theme.pptx"

# Smart Urban Traffic & Signal Control palette (high-contrast academic clarity)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
SOFT_BG = RGBColor(0xF4, 0xF6, 0xF8)
ALT_ROW = RGBColor(0xF1, 0xF5, 0xF9)
BORDER = RGBColor(0xCB, 0xD5, 0xE1)
ASPHALT = RGBColor(0x1E, 0x29, 0x3B)
ASPHALT_MID = RGBColor(0x33, 0x41, 0x55)
INK = RGBColor(0x1E, 0x29, 0x3B)
MUTED = RGBColor(0x47, 0x55, 0x69)
LIGHT_TXT = RGBColor(0x64, 0x74, 0x8B)
DARK_GRAY = RGBColor(0x33, 0x41, 0x55)

# Restrained semantic traffic signal colors
SIG_GREEN = RGBColor(0x16, 0xA3, 0x4A)
GREEN_DARK = RGBColor(0x15, 0x80, 0x3D)
GREEN_SOFT = RGBColor(0xF0, 0xFD, 0xF4)

SIG_AMBER = RGBColor(0xD9, 0x77, 0x06)
AMBER_DASH = RGBColor(0xF5, 0x9E, 0x0B)
AMBER_SOFT = RGBColor(0xFF, 0xFB, 0xEB)

SIG_RED = RGBColor(0xDC, 0x26, 0x26)
RED_DARK = RGBColor(0xB9, 0x1C, 0x1C)
RED_SOFT = RGBColor(0xFE, 0xF2, 0xF2)

LENS_MUTED = RGBColor(0x47, 0x55, 0x69)

# Primary slate accent + semantic highlight aliases
ACCENT = ASPHALT
ACCENT_SOFT = GREEN_SOFT

FONT = "Arial"
TOTAL_SLIDES = 12


def set_bg(slide, color=WHITE):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill=SOFT_BG, line=BORDER, line_pt=0.9, rounded=False):
    st = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(st, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        shp.adjustments[0] = 0.05
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(line_pt)
    return shp


def add_text(
    slide, x, y, w, h, text="", size=14, bold=False, italic=False,
    color=INK, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, ls=1.18
):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = ls
    if text:
        r = p.add_run()
        r.text = text
        r.font.name = FONT
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
    return tb


def add_bullets(slide, x, y, w, h, items, size=14, space_after=10, ls=1.22):
    """Minimal crisp bullets: each item is str or (bold_lead, rest)."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = ls

        rb = p.add_run()
        rb.text = "•  "
        rb.font.name = FONT
        rb.font.size = Pt(size)
        rb.font.bold = True
        rb.font.color.rgb = GREEN_DARK

        if isinstance(item, tuple):
            lead, rest = item
            r1 = p.add_run()
            r1.text = lead
            r1.font.name = FONT
            r1.font.size = Pt(size)
            r1.font.bold = True
            r1.font.color.rgb = INK

            r2 = p.add_run()
            r2.text = rest
            r2.font.name = FONT
            r2.font.size = Pt(size)
            r2.font.color.rgb = MUTED
        else:
            r1 = p.add_run()
            r1.text = item
            r1.font.name = FONT
            r1.font.size = Pt(size)
            r1.font.color.rgb = INK
    return tb


def add_picture_fit(slide, img_path: Path, x, y, max_w, max_h, border=True):
    with Image.open(img_path) as im:
        iw, ih = im.size
    aspect = iw / ih
    if aspect >= max_w / max_h:
        w = max_w
        h = w / aspect
    else:
        h = max_h
        w = h * aspect
    px = x + (max_w - w) / 2.0
    py = y + (max_h - h) / 2.0
    if border:
        add_rect(slide, px - 0.03, py - 0.03, w + 0.06, h + 0.06, fill=WHITE, line=BORDER, line_pt=0.8)
    return slide.shapes.add_picture(str(img_path), Inches(px), Inches(py), Inches(w), Inches(h))


def add_signal_badge(slide, x, y, active="green", vertical=False):
    """Compact 3-lens traffic signal motif (Red / Amber / Green)."""
    if vertical:
        add_rect(slide, x, y, 0.28, 0.78, fill=ASPHALT, line=ASPHALT_MID, line_pt=0.8, rounded=True)
        specs = [("red", SIG_RED, y + 0.07), ("amber", SIG_AMBER, y + 0.30), ("green", SIG_GREEN, y + 0.53)]
        for key, col, ly in specs:
            shp = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x + 0.05), Inches(ly), Inches(0.18), Inches(0.18))
            shp.fill.solid()
            shp.fill.fore_color.rgb = col if active == key else LENS_MUTED
            shp.line.fill.background()
    else:
        add_rect(slide, x, y, 0.88, 0.30, fill=ASPHALT, line=ASPHALT_MID, line_pt=0.8, rounded=True)
        specs = [("red", SIG_RED, x + 0.09), ("amber", SIG_AMBER, x + 0.35), ("green", SIG_GREEN, x + 0.61)]
        for key, col, lx in specs:
            shp = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(lx), Inches(y + 0.06), Inches(0.18), Inches(0.18))
            shp.fill.solid()
            shp.fill.fore_color.rgb = col if active == key else LENS_MUTED
            shp.line.fill.background()


def add_dashed_lane_rule(slide, x, y, width, color=BORDER, dash_w=0.22, gap_w=0.14, h=0.016):
    """Subtle dashed highway lane divider."""
    cx = x
    end_x = x + width
    while cx < end_x - 0.02:
        seg = min(dash_w, end_x - cx)
        add_rect(slide, cx, y, seg, h, fill=color, line=None)
        cx += dash_w + gap_w


def add_chrome(slide, num, section, title, signal="green"):
    set_bg(slide, WHITE)
    # Asphalt Slate top roadway bar with subtle dashed highway lane markings
    add_rect(slide, 0, 0, 13.333, 0.095, fill=ASPHALT, line=None)
    add_dashed_lane_rule(slide, 0.18, 0.041, 12.97, color=AMBER_DASH, dash_w=0.34, gap_w=0.26, h=0.014)

    # Compact 3-lens traffic signal badge (top-right, clear of headline)
    add_signal_badge(slide, 11.80, 0.24, active=signal, vertical=False)

    # Section label + crisp 1-line headline
    sec_color = RED_DARK if signal == "red" else (SIG_AMBER if signal == "amber" else GREEN_DARK)
    add_text(slide, 0.65, 0.22, 10.5, 0.26, section.upper(), size=10, bold=True, color=sec_color)
    add_text(slide, 0.65, 0.48, 10.95, 0.52, title, size=22.0, bold=True, color=INK, ls=1.08)
    add_dashed_lane_rule(slide, 0.65, 1.07, 12.03, color=BORDER, dash_w=0.24, gap_w=0.12, h=0.014)

    # Minimal footer
    add_rect(slide, 0.65, 7.06, 12.03, 0.010, fill=BORDER, line=None)
    add_text(
        slide, 0.65, 7.12, 9.5, 0.26,
        "KMUTT · Computer Engineering  |  Applied Machine Learning  |  SemiMDP-DDQN",
        size=9.5, color=LIGHT_TXT
    )
    add_text(slide, 11.4, 7.12, 1.28, 0.26, f"{num} / {TOTAL_SLIDES}", size=9.5, bold=True, color=MUTED, align=PP_ALIGN.RIGHT)


def style_cell(cell, text, size=10.5, bold=False, color=INK, bg=None, align=PP_ALIGN.CENTER):
    if bg is not None:
        cell.fill.solid()
        cell.fill.fore_color.rgb = bg
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.margin_left = Inches(0.08)
    cell.margin_right = Inches(0.08)
    cell.margin_top = Inches(0.05)
    cell.margin_bottom = Inches(0.05)
    tf = cell.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color


def add_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text.strip()


def build():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: TITLE (Smart Urban Traffic Theme)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    set_bg(s, WHITE)
    # Left asphalt roadway stripe with white dashed center-lane markings
    add_rect(s, 0, 0, 0.34, 7.5, fill=ASPHALT, line=None)
    cy = 0.22
    while cy < 7.15:
        add_rect(s, 0.155, cy, 0.030, 0.32, fill=WHITE, line=None)
        cy += 0.58

    # Minimalist 3-lens vertical traffic signal housing badge at top-right
    add_signal_badge(s, 12.35, 0.60, active="green", vertical=True)

    logo = RES / "kmutt_logo.png"
    if logo.exists():
        add_picture_fit(s, logo, 0.90, 0.60, 1.28, 1.28, border=False)

    add_text(s, 2.40, 0.72, 9.5, 0.36, "King Mongkut's University of Technology Thonburi (KMUTT)", size=15, bold=True, color=INK)
    add_text(s, 2.40, 1.08, 9.5, 0.30, "Faculty of Engineering  ·  Department of Computer Engineering", size=12.5, color=MUTED)
    add_text(s, 2.40, 1.40, 9.5, 0.28, "Applied Machine Learning — Final Project Presentation", size=11.5, bold=True, color=GREEN_DARK)

    add_dashed_lane_rule(s, 0.90, 2.22, 11.6, color=BORDER, dash_w=0.28, gap_w=0.14, h=0.016)

    add_text(
        s, 0.90, 2.55, 11.6, 1.40,
        "SemiMDP-DDQN: Duration-Aware Deep Reinforcement\nLearning for Adaptive Traffic Signal Control",
        size=29.5, bold=True, color=INK, ls=1.20
    )
    add_text(
        s, 0.90, 4.15, 11.4, 0.48,
        "Semi-Markov Decision Process Double Deep Q-Network for Variable-Duration Surges",
        size=15.0, color=MUTED
    )

    add_dashed_lane_rule(s, 0.90, 5.12, 11.6, color=BORDER, dash_w=0.28, gap_w=0.14, h=0.014)
    add_text(s, 0.90, 5.40, 7.5, 0.34, "Ye Bhone Lin  (Student ID: 69070701715)", size=14, bold=True, color=INK)
    add_text(s, 0.90, 5.80, 7.5, 0.32, "Instructor: Asst. Prof. Dr. Jumpol Polvichai", size=13, color=MUTED)
    add_text(s, 0.90, 6.20, 7.5, 0.30, "December 2026", size=12, color=LIGHT_TXT)

    add_notes(s, """
[0:00–0:25 | Intro]
Good day Asst. Prof. Dr. Jumpol. I am Ye Bhone Lin, student ID 69070701715, from the Department of Computer Engineering at KMUTT.
Today I present my Applied Machine Learning project: SemiMDP-DDQN — Semi-Markov Decision Process Double Deep Q-Network for adaptive traffic signal control.
Over the next 10 minutes, I will cover the traffic problem, related literature, our proposed method, our 20-seed paired evaluation, animated demonstrations of where our model works and where it fails, and future directions.
""")

    # =========================================================================
    # SLIDE 2: PROBLEM ("AND, BUT, THEREFORE") — AMBER SIGNAL
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, 2, "01 · Problem & Motivation", "Fixed Signals Waste Green Time—and Switching Loses 3 s of Flow", signal="amber")

    abt = [
        ("AND — Context", [
            ("Static plans ignore demand: ", "Fixed 25 s / 25 s cycles stay green on empty roads during rush hours."),
            ("Rigid intervals: ", "Green durations are stuck in fixed multiples (Liang et al., 2019)."),
        ]),
        ("BUT — Core Tension", [
            ("Unequal action lengths: ", "KEEP takes 5 s; SWITCH takes 3 s yellow + 5 s green = 8 s."),
            ("Unpriced yellow loss: ", "Ignoring unequal durations triggers excessive switching under surges."),
        ]),
        ("THEREFORE — Plan", [
            ("Duration-aware RL: ", "Discount transitions via a Semi-Markov Decision Process (Semi-MDP)."),
            ("Explicit switch cost: ", "Penalize accrued delay (incl. yellow), switches, and long waits."),
        ]),
    ]
    for i, (head, bullets) in enumerate(abt):
        cx = 0.65 + i * 4.10
        if i == 1:
            box_fill, box_line, h_col, lpt = AMBER_SOFT, SIG_AMBER, SIG_AMBER, 1.1
        elif i == 2:
            box_fill, box_line, h_col, lpt = GREEN_SOFT, SIG_GREEN, GREEN_DARK, 1.2
        else:
            box_fill, box_line, h_col, lpt = SOFT_BG, BORDER, INK, 0.9
        add_rect(s, cx, 1.38, 3.82, 3.05, fill=box_fill, line=box_line, line_pt=lpt, rounded=True)
        add_text(s, cx + 0.18, 1.54, 3.46, 0.34, head, size=13.5, bold=True, color=h_col)
        add_rect(s, cx + 0.18, 1.94, 3.46, 0.012, fill=BORDER, line=None)
        add_bullets(s, cx + 0.16, 2.10, 3.50, 2.20, bullets, size=12.5, space_after=12, ls=1.24)

    # Clear semantic traffic timing diagram at bottom
    add_rect(s, 0.65, 4.78, 12.03, 1.95, fill=WHITE, line=BORDER, line_pt=1.0, rounded=True)
    add_text(s, 0.90, 4.92, 11.5, 0.32, "Action Timing Asymmetry at Every Decision Point", size=13, bold=True, color=INK)

    # Row 1: KEEP = 5s (Signal Green)
    add_text(s, 0.90, 5.42, 1.90, 0.42, "KEEP  (5 s)", size=12.5, bold=True, color=GREEN_DARK, valign=MSO_ANCHOR.MIDDLE)
    add_rect(s, 2.90, 5.44, 4.30, 0.38, fill=SIG_GREEN, line=None, rounded=True)
    add_text(s, 2.95, 5.44, 4.20, 0.38, "+5 s Active Green  ·  discount γ¹·⁰", size=11.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_text(s, 7.45, 5.44, 4.90, 0.38, "Zero lost flow", size=12, bold=True, color=GREEN_DARK, valign=MSO_ANCHOR.MIDDLE)

    # Row 2: SWITCH = 3s Yellow (Signal Amber) + 5s Green (Green-outlined) = 8s
    add_text(s, 0.90, 6.04, 1.90, 0.42, "SWITCH  (8 s)", size=12.5, bold=True, color=SIG_AMBER, valign=MSO_ANCHOR.MIDDLE)
    add_rect(s, 2.90, 6.06, 2.58, 0.38, fill=SIG_AMBER, line=None, rounded=True)
    add_text(s, 2.92, 6.06, 2.54, 0.38, "3 s Yellow · 0 flow", size=11, bold=True, color=WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_rect(s, 5.56, 6.06, 4.30, 0.38, fill=GREEN_SOFT, line=SIG_GREEN, line_pt=1.3, rounded=True)
    add_text(s, 5.60, 6.06, 4.22, 0.38, "+5 s New Green  ·  discount γ¹·⁶", size=11.5, bold=True, color=GREEN_DARK, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_text(s, 10.05, 6.06, 2.50, 0.38, "60% longer step", size=12, bold=True, color=SIG_RED, valign=MSO_ANCHOR.MIDDLE)

    add_notes(s, """
[0:25–1:15 | Problem — And, But, Therefore]
AND: Most urban intersections still rely on fixed-time plans, giving 25 seconds north-south and 25 seconds east-west regardless of live demand. When directional rush hours or flow shifts hit, green light is wasted on empty lanes while queues grow on crossing streets.
BUT: In adaptive Reinforcement Learning (RL), keeping green and switching phases do not cost the same. Extending green lasts 5 seconds with continuous discharge. Switching phases lasts 8 seconds total — including 3 seconds of yellow clearance where zero vehicles pass. Existing controllers treat both as equal single steps, leading to over-switching during heavy surges.
THEREFORE: We formulate signal control as a Semi-Markov Decision Process (Semi-MDP) that discounts by real elapsed duration and explicitly prices waiting delay and switching overhead.
""")

    # =========================================================================
    # SLIDE 3: LITERATURE OVERVIEW
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, 3, "02 · Related Work", "Existing Signal Controllers Miss Duration-Aware Switching Costs")

    tbl_s = s.shapes.add_table(6, 4, Inches(0.65), Inches(1.36), Inches(12.03), Inches(4.55))
    tbl = tbl_s.table
    for i, w in enumerate([2.85, 2.80, 3.18, 3.20]):
        tbl.columns[i].width = Inches(w)

    for c, h in enumerate(["Method & Key Citations", "Approach", "Key Strength", "Limitation Addressed"]):
        style_cell(tbl.cell(0, c), h, size=11.5, bold=True, color=WHITE, bg=ACCENT, align=PP_ALIGN.LEFT)

    lit = [
        ("Fixed-Time & Max-Pressure\nVaraiya (2013)", "Static cycle / queue-pressure rule",
         "Simple, reliable; throughput-optimal below capacity", "Cannot learn multi-step switching trade-offs"),
        ("Tabular Q-Learning\nWatkins (1992); Abdulhai et al. (2003)", "Lookup table over binned queues",
         "Model-free adaptation to random arrivals", "Queue bins saturate in surges (10 ≈ 28 cars)"),
        ("IntelliLight\nWei et al. (KDD 2018)", "Vanilla DQN; binary keep/switch; L/D/W/C reward",
         "Explicit switch term; tested on Jinan data", "Vanilla DQN overestimation; fixed γ = 0.90"),
        ("3DQN\nLiang et al. (IEEE TVT 2019)", "Double Dueling DQN; cycle duration adjustments; ΔW",
         "Strong SUMO gains; value/advantage split", "Uniform γ = 0.95; no switch cost (adapted to keep/switch)"),
        ("Semi-MDP Options\nSutton, Precup & Singh (1999)", "Time-weighted discounting γ^(Δt/τ)",
         "Exact theory for unequal action lengths", "Our contribution: integrated into Double DQN"),
    ]
    for r_i, rv in enumerate(lit, start=1):
        bg = GREEN_SOFT if r_i == 5 else (WHITE if r_i % 2 == 1 else ALT_ROW)
        for c_i, val in enumerate(rv):
            style_cell(
                tbl.cell(r_i, c_i), val, size=10.8,
                bold=(c_i == 0 or r_i == 5),
                color=GREEN_DARK if (r_i == 5 and c_i in (0, 3)) else (INK if c_i == 0 else MUTED),
                bg=bg, align=PP_ALIGN.LEFT
            )

    add_text(
        s, 0.65, 6.18, 12.03, 0.65,
        "Controlled Adaptation: Core Reinforcement Learning (RL) algorithms and rewards of Q-Learning, IntelliLight (Deep Q-Network, DQN), and 3DQN (Simulation of Urban MObility, SUMO) are adapted onto the same 2-phase Highway Capacity Manual (HCM) benchmark with identical 10-D states and 450-episode budgets.",
        size=10.5, italic=True, color=MUTED, ls=1.22
    )

    add_notes(s, """
[1:15–2:05 | Related Work]
Our study builds on 13 references across classical control and reinforcement learning.
Fixed-time plans and Max-Pressure (Varaiya 2013) are reliable, and we borrow Max-Pressure's queue-pressure feature, but they cannot learn long-term switching trade-offs.
Abdulhai et al. (2003) applied tabular Q-learning, but queue binning loses precision during heavy spikes.
Deep controllers solved bin saturation: IntelliLight (Wei et al., KDD 2018) used vanilla DQN with binary keep/switch actions and a weighted L, D, W, C reward; 3DQN (Liang et al., IEEE TVT 2019) used a Double Dueling DQN in SUMO adjusting cycle phase durations with a waiting-time reduction reward.
In our controlled benchmark, we adapt the core algorithm and reward of IntelliLight and 3DQN onto the same binary keep/switch interface. Neither uses Semi-MDP duration-aware discounting from Sutton et al. (1999), which is the exact gap our SemiMDP-DDQN closes.
""")

    # =========================================================================
    # SLIDE 4: RESEARCH AIMS & WHY DOUBLE DQN
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, 4, "03 · Aims & Method Selection", "Three Research Aims and Why Double DQN Fits This Problem")

    # Left: Research Aims (ultra-clean, spacious)
    add_text(s, 0.65, 1.38, 5.7, 0.34, "Research Aims", size=15, bold=True, color=GREEN_DARK)
    add_bullets(s, 0.65, 1.88, 5.70, 3.20, [
        ("Cut waiting time ≥ 30%: ", "Outperform fixed timing under directional rush and shifting waves."),
        ("Stop surge over-switching: ", "Beat adapted Q-Learning, IntelliLight, and 3DQN on unseen surges."),
        ("Expose failure limits: ", "Find where learned policies fail, explain why, and identify needed safeguards."),
    ], size=14, space_after=16, ls=1.28)

    add_rect(s, 0.65, 5.30, 5.70, 1.38, fill=SOFT_BG, line=BORDER, line_pt=1.0, rounded=True)
    add_text(s, 0.88, 5.46, 5.25, 0.28, "System Output", size=12, bold=True, color=GREEN_DARK)
    add_text(
        s, 0.88, 5.80, 5.25, 0.78,
        "Reads 10-D state → outputs KEEP (+5 s green) or SWITCH (3 s yellow + 5 s green), capped at 60 s max green.",
        size=12.5, color=INK, ls=1.24
    )

    # Vertical hairline divider
    add_rect(s, 6.62, 1.38, 0.012, 5.30, fill=BORDER, line=None)

    # Right: Why Double DQN (minimal, crisp)
    add_text(s, 6.95, 1.38, 5.7, 0.34, "Why Off-Policy Double DQN?", size=15, bold=True, color=GREEN_DARK)
    add_bullets(s, 6.95, 1.88, 5.70, 4.80, [
        ("vs. Model-Based RL: ", "Needs no arrival dynamics model that degrades on sudden surges."),
        ("vs. PPO / SAC: ", "Avoids Proximal Policy Optimization (PPO) & Soft Actor-Critic (SAC) actor machinery for 2 actions."),
        ("vs. Vanilla DQN: ", "Decouples selection and evaluation to curb Q-value overestimation near switching margins."),
        ("vs. Dueling (3DQN): ", "Compact Multi-Layer Perceptron (MLP) gives lower validation variance in 450 episodes."),
    ], size=13.5, space_after=15, ls=1.26)

    add_notes(s, """
[2:05–2:50 | Research Aims & Why Double DQN]
We focus on three clear aims: cutting waiting time by at least 30% versus fixed timing, beating adapted RL baselines on unseen surges by stopping over-switching, and honestly identifying where learned controllers still fail.
Why Double DQN? Model-based RL loses accuracy when arrival rates shift suddenly. Policy-gradient and actor-critic methods like PPO and SAC introduce extra policy-optimization components that aren't needed for a simple binary keep-or-switch choice. Off-policy Double DQN directly estimates discrete action values, reuses past transitions efficiently via replay in 450 episodes, and suppresses vanilla DQN's Q-value overestimation.
""")

    # =========================================================================
    # SLIDE 5: PROPOSED METHOD (LARGE BOLD FLOWCHART)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, 5, "04 · Proposed Method — SemiMDP-DDQN", "Aligning State, Reward, and Discounting with Real Action Duration")

    # Large, clean bold B&W flowchart (our newly enlarged version!)
    add_picture_fit(s, FIG / "fig0_methodology_pipeline.png", 0.65, 1.24, 12.03, 3.65, border=True)

    # 3 super-clean minimal formula strips underneath
    strips = [
        ("1. Canonical 10-D State", "Green vs. Red queues, approaching cars, max/total wait, elapsed green, pressure."),
        ("2. Accrued-Delay Reward", "rₖ = −(1/50) ∑ q(τ)δτ − 0.5·I[switch] − 0.05·max(0, w_max−60)   (δτ = 0.5 s)."),
        ("3. Semi-MDP Target", "yₖ = rₖ + γ^(Δtₖ/5) Q_θ⁻(sₖ₊₁, argmax Q_θ)   (γ¹·⁰ KEEP vs. γ¹·⁶ SWITCH; lr = 10⁻³)."),
    ]
    for i, (st, sb) in enumerate(strips):
        sy = 5.08 + i * 0.62
        add_rect(s, 0.65, sy, 12.03, 0.52, fill=GREEN_SOFT if i == 2 else SOFT_BG,
                 line=SIG_GREEN if i == 2 else BORDER, line_pt=1.2 if i == 2 else 0.8, rounded=True)
        add_text(s, 0.85, sy + 0.06, 2.75, 0.40, st, size=11.5, bold=True, color=GREEN_DARK if i == 2 else INK, valign=MSO_ANCHOR.MIDDLE)
        add_text(s, 3.65, sy + 0.06, 8.85, 0.40, sb, size=11.0, color=INK, valign=MSO_ANCHOR.MIDDLE)

    add_notes(s, """
[2:50–3:45 | Proposed Method — SemiMDP-DDQN]
This flowchart summarizes the SemiMDP-DDQN loop.
First, the 10-dimensional state encodes queues, approaching vehicles, waiting times, elapsed green, and pressure relative to the currently green versus currently red direction — making the policy direction-independent.
Second, the 64-unit two-layer MLP evaluates Q(s, KEEP) and Q(s, SWITCH), executing either a 5-second green extension or an 8-second switch with a hard 60-second anti-starvation guard.
Third, the reward sums exact waiting vehicle-seconds across every 0.5-second sub-step — including yellow — divided by 50 to normalize to order one, plus a −0.5 switching cost and starvation penalty past 60 seconds.
Finally, the Double DQN update discounts future Q-values by gamma^(delta_t / 5) — weighting 5-second KEEP by gamma^1.0 and 8-second SWITCH by gamma^1.6 — trained with Adam at learning rate 10^-3 and soft target updates tau = 0.01.
""")

    # =========================================================================
    # SLIDE 6: EVALUATION PLAN & TARGETS
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, 6, "05 · Evaluation Plan", "Paired Benchmark: 20 Held-Out Seeds × 5 Scenarios (600 Episodes)")

    # Left: Simulator & Scenarios
    add_text(s, 0.65, 1.36, 5.7, 0.32, "Simulator & Fairness Safeguards", size=14.5, bold=True, color=GREEN_DARK)
    add_bullets(s, 0.65, 1.80, 5.70, 2.25, [
        ("HCM physics: ", "200 m lanes, 0.5 s steps, 1.6 s desired headway → measured 0.60 veh/s/lane (≈1.00 veh/s capacity)."),
        ("Paired arrivals: ", "Identical arrival streams on seeds 1000–1019 across all 6 controllers."),
        ("Zero-drop buffer: ", "Full lanes buffer cars upstream so waiting time is never dropped."),
    ], size=12.5, space_after=10, ls=1.22)

    add_text(s, 0.65, 4.22, 5.7, 0.32, "5 Ten-Minute Test Scenarios", size=14.5, bold=True, color=GREEN_DARK)
    add_bullets(s, 0.65, 4.64, 5.70, 2.25, [
        ("3 Seen regimes (new seeds): ", "Balanced, Asymmetric Rush, Dynamic Wave Shift."),
        ("Unseen Heavy Surge: ", "Intense directional spikes never seen in training."),
        ("Oversaturated (V/C > 1): ", "Volume-to-Capacity ratio > 1 (1.60 veh/s arrivals > ≈1.00 capacity)."),
    ], size=12.5, space_after=10, ls=1.22)

    add_rect(s, 6.62, 1.36, 0.012, 5.40, fill=BORDER, line=None)

    # Right: Metrics & 3 Quantitative Targets
    add_text(s, 6.95, 1.36, 5.7, 0.32, "Metrics & Statistical Tests", size=14.5, bold=True, color=GREEN_DARK)
    add_bullets(s, 6.95, 1.80, 5.70, 1.55, [
        ("Metrics: ", "Avg wait (± 95% Confidence Interval, CI), worst-case wait, clearance %, switches."),
        ("Significance: ", "Two-sided paired t-tests & Wilcoxon signed-rank tests (α = 0.05)."),
    ], size=12.5, space_after=10, ls=1.22)

    add_text(s, 6.95, 3.55, 5.7, 0.32, "Pre-Specified Quantitative Targets", size=14.5, bold=True, color=GREEN_DARK)
    targets = [
        ("Target 1", "Cut avg waiting time ≥ 30% vs. Fixed-Time on Asymmetric & Wave Shift."),
        ("Target 2", "Rank #1 on unseen Heavy Surge vs. Q-Learning, IntelliLight & 3DQN."),
        ("Target 3", "Keep ≥ 95% clearance and < 90 s max wait on all 4 operational regimes."),
    ]
    for i, (tl, td) in enumerate(targets):
        ty = 4.02 + i * 0.94
        add_rect(s, 6.95, ty, 5.73, 0.80, fill=GREEN_SOFT if i == 1 else SOFT_BG,
                 line=SIG_GREEN if i == 1 else BORDER, line_pt=1.1 if i == 1 else 0.9, rounded=True)
        add_text(s, 7.15, ty + 0.14, 1.15, 0.52, tl, size=12.5, bold=True, color=GREEN_DARK, valign=MSO_ANCHOR.MIDDLE)
        add_text(s, 8.32, ty + 0.10, 4.22, 0.60, td, size=12, color=INK, valign=MSO_ANCHOR.MIDDLE, ls=1.18)

    add_notes(s, """
[3:45–4:30 | Evaluation Plan]
Our 4-way simulator uses a 1.6-second desired headway, yielding a measured 0.60 vehicles per second per lane steady discharge and about 1.00 vehicle per second effective intersection capacity after start-up lag and yellow losses.
Every controller is frozen and evaluated across 20 held-out paired seeds and 5 scenarios — 600 episodes total — with zero vehicle dropping.
Three scenarios test seen traffic regimes on fresh seeds, while Heavy Surge and Oversaturated V/C > 1 are strictly unseen stress tests.
We report 95% confidence intervals plus paired t-tests and Wilcoxon signed-rank tests against our three pre-specified targets: at least 30% wait reduction, ranking first on unseen Heavy Surge, and keeping clearance at or above 95% with worst-case wait under 90 seconds.
""")

    # =========================================================================
    # SLIDE 7: MAIN RESULTS VS TARGETS
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, 7, "06 · Results vs. Targets", "All 3 Targets Met: #1 Overall (6.25 s) and #1 on Unseen Surge")

    # Minimal clean results table (top half)
    ts = s.shapes.add_table(7, 6, Inches(0.65), Inches(1.26), Inches(12.03), Inches(2.58))
    t = ts.table
    for i, w in enumerate([2.43, 1.75, 1.75, 1.80, 1.80, 2.50]):
        t.columns[i].width = Inches(w)

    for c, h in enumerate(["Scenario (20 Paired Seeds)", "Fixed-Time", "Q-Learning", "IntelliLight", "3DQN", "SemiMDP-DDQN (Ours)"]):
        style_cell(t.cell(0, c), h, size=10.2, bold=True, color=WHITE, bg=ACCENT)

    rows_data = [
        ("Balanced", "8.45 ± 0.28 s\n95.4% clr", "5.80 ± 0.20 s\n95.8% clr", "5.90 ± 0.21 s\n95.6% clr", "5.47 ± 0.22 s\n95.5% clr", "5.42 ± 0.18 s (−35.9%)\n25.9 s max · 95.8% clr"),
        ("Asymmetric", "23.20 ± 3.23 s\n87.1% clr", "4.69 ± 0.20 s\n95.6% clr", "4.73 ± 0.25 s\n95.7% clr", "4.60 ± 0.25 s\n95.6% clr", "4.48 ± 0.24 s (−80.7%)\n35.6 s max · 95.4% clr"),
        ("Wave Shift", "15.58 ± 1.01 s\n93.3% clr", "4.90 ± 0.29 s\n95.5% clr", "4.76 ± 0.24 s\n95.6% clr", "4.71 ± 0.26 s\n95.5% clr", "4.76 ± 0.19 s (−69.4%)\n36.0 s max · 95.5% clr"),
        ("Heavy Surge (Unseen)", "19.56 ± 1.57 s\n93.1% clr", "15.15 ± 1.60 s\n92.5% clr", "11.89 ± 1.42 s\n93.6% clr", "15.13 ± 2.13 s\n88.9% clr", "10.36 ± 1.04 s (−47.0%)\n53.3 s max · 96.3% clr"),
        ("Operational Mean (4)", "16.70 ± 1.07 s\n92.2% clr", "7.64 ± 0.45 s\n94.9% clr", "6.82 ± 0.43 s\n95.1% clr", "7.47 ± 0.63 s\n93.9% clr", "6.25 ± 0.34 s (−62.5%)\n37.7 s max · 95.8% clr"),
        ("Oversaturated (V/C > 1)", "57.99 ± 4.29 s\n72.5% clr", "58.73 ± 4.09 s\n77.4% clr", "99.89 ± 6.74 s\n44.9% clr", "78.90 ± 5.10 s\n58.1% clr", "87.04 ± 7.34 s (+50.1%)\n258.1 s max · 48.6% clr"),
    ]
    for ri, rv in enumerate(rows_data, start=1):
        for ci, val in enumerate(rv):
            is_mean = (ri == 5)
            is_ours = (ci == 5 and ri != 6)
            is_fail_ours = (ri == 6 and ci == 5)
            bg = RED_SOFT if is_fail_ours else (GREEN_SOFT if (is_ours or is_mean) else (WHITE if ri % 2 == 1 else ALT_ROW))
            is_b = (ci == 0) or is_mean or (ci == 5 and ri in (1, 2, 4, 5)) or (ci == 1 and ri == 6) or (ci == 4 and ri == 3)
            col = RED_DARK if is_fail_ours else (GREEN_DARK if (is_ours and is_b) else INK)
            style_cell(t.cell(ri, ci), val, size=8.8, bold=is_b, color=col, bg=bg,
                       align=PP_ALIGN.LEFT if ci == 0 else PP_ALIGN.CENTER)

    # Bottom: clean bar chart + 1 concise significance line
    add_picture_fit(s, FIG / "fig2_scenario_comparison.png", 0.65, 3.98, 12.03, 2.58, border=True)
    add_text(
        s, 0.65, 6.62, 12.03, 0.38,
        "✓ Target 1 (−80.7% / −69.4%, p < 0.001)  |  ✓ Target 2 (#1 Surge, p ≤ 0.0016)  |  ✓ Target 3 (Only controller ≥ 95% clr on all 4 regimes)",
        size=10.2, bold=True, color=GREEN_DARK, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE
    )

    add_notes(s, """
[4:30–5:35 | Results vs Targets]
Here are the 20-seed paired results with 95% confidence intervals and clearance rates.
All three targets were met or exceeded.
Target 1: SemiMDP-DDQN cuts waiting time by 80.7% on Asymmetric Rush and 69.4% on Wave Shift — both more than double our 30% target, at p < 0.001. On the seen scenarios, RL methods are within 0.5 seconds of each other, and 3DQN's slight edge on Wave Shift (4.71 vs 4.76 s, p = 0.66) is not statistically significant.
Target 2: On the unseen Heavy Surge, SemiMDP-DDQN achieves 10.36 seconds, significantly outperforming Fixed-Time, Q-Learning, and 3DQN at p < 0.001 and IntelliLight at p = 0.0016 (Wilcoxon p = 0.0023). Across all four operational scenarios combined, our 6.25-second mean beats every baseline at p < 0.001.
Target 3: SemiMDP-DDQN is the ONLY controller to maintain at least 95% clearance on all four operational regimes (96.3% on Heavy Surge vs. 88.9% for 3DQN).
Under Oversaturated V/C > 1, however, Fixed-Time beats all deep RL models — which we examine on Slide 11.
""")

    # =========================================================================
    # SLIDE 8: LIVE ANIMATED GIF 1 — ASYMMETRIC RUSH (WHERE IT WORKS)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, 8, "07 · Live Demo — Asymmetric Rush Hour", "Timing Switches to Live Demand Cuts Waiting Time by 80.7%")

    # Embedded looping GIF (starts at peak congestion t = 337 s so static PDF looks awesome too!)
    add_picture_fit(s, RES / "demo_asymmetric.gif", 0.65, 1.24, 12.03, 4.72, border=True)

    # 3 clean minimalist metric pills below
    stats8 = [
        ("28.3 s → 4.7 s", "Full-episode avg wait (seed 1000)"),
        ("36 → 4 queued", "N–S rush backlog cleared continuously"),
        ("18 vs. 12 switches", "Smarter timing — not fewer switches"),
    ]
    for i, (big, sub) in enumerate(stats8):
        sx = 0.65 + i * 4.10
        add_rect(s, sx, 6.10, 3.82, 0.82, fill=GREEN_SOFT if i == 0 else SOFT_BG,
                 line=SIG_GREEN if i == 0 else BORDER, line_pt=1.0, rounded=True)
        add_text(s, sx + 0.14, 6.16, 3.54, 0.36, big, size=15.5, bold=True, color=GREEN_DARK, align=PP_ALIGN.CENTER)
        add_text(s, sx + 0.14, 6.54, 3.54, 0.30, sub, size=10.5, color=MUTED, align=PP_ALIGN.CENTER)

    add_notes(s, """
[5:35–6:20 | Animated Demo 1 — Asymmetric Rush]
Let's watch our controller in action. This looping animation runs Fixed-Time on the left and SemiMDP-DDQN on the right on identical arrivals during Asymmetric Rush.
Fixed-Time gives 25 seconds to the nearly empty east-west cross street, building a red 36-car queue on north-south and overflowing into the entry buffer.
SemiMDP-DDQN extends north-south green while cars arrive and briefly serves east-west only when a small queue forms — keeping traffic flowing green and cutting the full-episode wait from 28.3 seconds down to 4.7 seconds.
Notice our controller actually switches more often here (18 vs. 12), showing the gain comes from matching green durations to live demand.
""")

    # =========================================================================
    # SLIDE 9: LIVE ANIMATED GIF 2 — DYNAMIC WAVE SHIFT
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, 9, "08 · Live Demo — Dynamic Wave Shift", "Adapting Immediately When Rush Hour Flips Direction (−69.4%)")

    add_picture_fit(s, RES / "demo_wave_shift.gif", 0.65, 1.24, 12.03, 4.72, border=True)

    stats9 = [
        ("15.7 s → 4.6 s", "Full-episode avg wait (seed 1000)"),
        ("Instant Reversal", "Follows N–S → E–W → N–S wave shifts"),
        ("Symmetric 10-D State", "One policy serves both orientations equally"),
    ]
    for i, (big, sub) in enumerate(stats9):
        sx = 0.65 + i * 4.10
        add_rect(s, sx, 6.10, 3.82, 0.82, fill=GREEN_SOFT if i == 0 else SOFT_BG,
                 line=SIG_GREEN if i == 0 else BORDER, line_pt=1.0, rounded=True)
        add_text(s, sx + 0.14, 6.16, 3.54, 0.36, big, size=15.5, bold=True, color=GREEN_DARK, align=PP_ALIGN.CENTER)
        add_text(s, sx + 0.14, 6.54, 3.54, 0.30, sub, size=10.5, color=MUTED, align=PP_ALIGN.CENTER)

    add_notes(s, """
[6:20–7:05 | Animated Demo 2 — Dynamic Wave Shift]
Here is the second live animation: Dynamic Wave Shift, right as rush hour flips suddenly from north-south to east-west.
Fixed-Time keeps running its rigid 25-second cycle, backing up yellow and red vehicles on both directions (15.7 seconds full-episode wait).
Because SemiMDP-DDQN reads a direction-independent green-vs-red state, it shifts priority to east-west immediately with zero directional bias, cutting episode wait to 4.6 seconds.
""")

    # =========================================================================
    # SLIDE 10: WHY IT WINS — TRAINING STABILITY & POLICY BOUNDARY
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, 10, "09 · Analysis — Why SemiMDP-DDQN Wins", "Stable Convergence and a Wider KEEP Basin Prevent Over-Switching")

    # Side-by-side crisp plots: Left = Learning Curves, Right = Policy Heatmap
    add_picture_fit(s, FIG / "fig1_learning_curves.png", 0.65, 1.26, 5.88, 3.75, border=True)
    add_picture_fit(s, FIG / "fig5_policy_heatmap.png", 6.80, 1.26, 5.88, 3.75, border=True)

    add_text(s, 0.65, 5.06, 5.88, 0.28, "Training & Validation Curves (lr = 10⁻³, 450 Episodes)", size=10, italic=True, color=LIGHT_TXT, align=PP_ALIGN.CENTER)
    add_text(s, 6.80, 5.06, 5.88, 0.28, "Learned Decision Boundary: SemiMDP-DDQN vs. 3DQN", size=10, italic=True, color=LIGHT_TXT, align=PP_ALIGN.CENTER)

    # Bottom concise 3-bullet explanation strip (clean soft gray, single accent)
    add_rect(s, 0.65, 5.42, 12.03, 1.50, fill=SOFT_BG, line=BORDER, line_pt=0.9, rounded=True)
    add_bullets(s, 0.88, 5.52, 11.60, 1.35, [
        ("Stable validation (left): ", "SemiMDP-DDQN stays in a tight 4.9–5.7 s band (best 4.90 s), while 3DQN spikes up to 10 s."),
        ("Why 3DQN over-switches on surges (right): ", "Keeps green only at ≥ 10 green cars & < 9 red cars → 39.3 switches (88.9% clr) vs. our 24.5 switches (96.3% clr)."),
        ("Ablations confirm each piece: ", "Tabular Q-Learning bins saturate at 15.15 s; Myopic (γ = 0) barely switches (10.5×) and starves lanes up to 97 s."),
    ], size=11.8, space_after=6, ls=1.20)

    add_notes(s, """
[7:05–8:05 | Analysis — Why It Wins]
Two diagnostics explain why SemiMDP-DDQN beats all baselines on unseen Heavy Surge.
On the left, validation curves show SemiMDP-DDQN converging smoothly inside a narrow 4.9 to 5.7 second band (best 4.90 seconds), whereas 3DQN exhibits spikes up to 10 seconds.
On the right, the learned policy heatmaps reveal the exact mechanism. Without a switching cost or Semi-MDP discounting, 3DQN only keeps green when the green-side queue is already 10 or more vehicles and the red queue is under 9 — causing 39.3 switches and dropping clearance to 88.9%.
SemiMDP-DDQN learns a much wider KEEP basin starting around 4 green-side vehicles and tolerating 13 to 17 red-side vehicles during surges, cutting switches to 24.5 and raising clearance to 96.3%.
Meanwhile, tabular Q-learning stalls at 15.15 seconds due to bin saturation, and our myopic gamma=0 ablation switches only 10.5 times, starving cross-traffic up to 97 seconds.
""")

    # =========================================================================
    # SLIDE 11: WHERE IT FAILS — OVERSATURATED V/C > 1 (RED SIGNAL)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, 11, "10 · Analysis — Where Models Fail", "Failure Boundary: Deep RL Over-Switches When V/C > 1", signal="red")

    # Left: Animated oversaturated GIF; Right: Failure & Queue Divergence chart
    add_picture_fit(s, RES / "demo_oversaturated.gif", 0.65, 1.26, 5.95, 3.75, border=True)
    add_picture_fit(s, FIG / "fig4_failure_analysis.png", 6.80, 1.26, 5.88, 3.75, border=True)

    add_text(s, 0.65, 5.06, 5.95, 0.28, "Live Oversaturated Demo (V/C > 1): Fixed 60.6 s vs. Ours 92.2 s", size=10, italic=True, color=LIGHT_TXT, align=PP_ALIGN.CENTER)
    add_text(s, 6.80, 5.06, 5.88, 0.28, "Heavy-Surge Ablation (Left) & V/C > 1 Queue Divergence (Right)", size=10, italic=True, color=LIGHT_TXT, align=PP_ALIGN.CENTER)

    add_rect(s, 0.65, 5.42, 12.03, 1.50, fill=RED_SOFT, line=SIG_RED, line_pt=1.1, rounded=True)
    add_bullets(s, 0.88, 5.50, 11.60, 1.38, [
        ("Shared Deep RL failure: ", "At 1.60 veh/s (> ≈1.00 capacity), Fixed-Time (57.99 s) beats 3DQN (78.9 s), Ours (87.0 s, p < 0.001), IntelliLight (99.9 s)."),
        ("Root cause: ", "All 4 lanes jam into the unseen upper-right SWITCH corner — burning scarce capacity on 3 s yellows (56 vs. 21 switches)."),
        ("Takeaway: ", "Above physical capacity, long stable cycles win — real deployment will require a saturation fallback rule."),
    ], size=11.2, space_after=5, ls=1.18)

    add_notes(s, """
[8:05–9:05 | Analysis — Failure Case at V/C > 1]
Just as important as showing where our model wins is showing where it fails.
On the left is our live animation under oversaturated demand (1.60 vehicles per second versus roughly 1.00 capacity), and on the right are the queue-growth curves over time.
Every deep RL model performs significantly worse than Fixed-Time's 57.99 seconds: 3DQN hits 78.9 seconds, our SemiMDP-DDQN hits 87.0 seconds with 56 switches, and IntelliLight hits 99.9 seconds.
When all four lanes saturate at once, every state enters the unseen upper-right 'both queues long' corner of the policy heatmap, triggering rapid switching that wastes precious discharge time on 3-second yellow intervals.
Because no signal plan can discharge more cars than physical capacity allows, long stable cycles win — proving why real deployment must pair RL with a saturation fallback detector.
""")

    # =========================================================================
    # SLIDE 12: CONCLUSION, LIMITATIONS & FUTURE WORK
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, 12, "11 · Conclusion & Future Work", "Duration-Aware Deep RL Works Under Surges—Next: Real-World Scale")

    # Left: Key Takeaways
    add_text(s, 0.65, 1.42, 5.65, 0.34, "Key Takeaways", size=15, bold=True, color=GREEN_DARK)
    add_bullets(s, 0.65, 1.94, 5.65, 3.60, [
        ("All 3 targets met: ", "Up to 80.7% less wait than Fixed-Time (p < 0.001)."),
        ("#1 unseen surge & operational mean: ", "10.36 s surge (96.3% clr, p ≤ 0.0016) and 6.25 s overall mean (p < 0.001)."),
        ("Mechanistic proof: ", "Semi-MDP γ^(Δt/5) + switch penalties carve a wider KEEP basin."),
        ("Honest boundary: ", "Exposed shared deep RL over-switching when V/C > 1."),
    ], size=13.5, space_after=15, ls=1.24)

    add_rect(s, 6.62, 1.42, 0.012, 4.15, fill=BORDER, line=None)

    # Right: Limitations & Future Work (explicit future tense)
    add_text(s, 6.95, 1.42, 5.70, 0.34, "Limitations & Future Work", size=15, bold=True, color=GREEN_DARK)
    add_bullets(s, 6.95, 1.94, 5.70, 3.60, [
        ("Oversaturation safety: ", "We will add a V/C > 1 detector falling back to long fixed cycles and oversaturated training episodes."),
        ("Continuous green timing: ", "We will evaluate continuous-action RL (PPO, SAC) to remove 5 s discrete granularity."),
        ("Real-world scale: ", "We will scale to 4-phase turning lanes and multi-intersection SUMO networks with Bangkok data."),
    ], size=13.5, space_after=16, ls=1.24)

    # Clean Asphalt Slate closing bar with subtle green top border
    add_rect(s, 0.65, 5.88, 12.03, 0.96, fill=ASPHALT, line=SIG_GREEN, line_pt=1.5, rounded=True)
    add_text(s, 0.95, 6.02, 7.2, 0.38, "Thank You — Questions?", size=20, bold=True, color=WHITE)
    add_text(
        s, 0.95, 6.44, 11.4, 0.30,
        "Ye Bhone Lin (69070701715)  ·  Department of Computer Engineering, KMUTT  ·  December 2026",
        size=11.5, color=RGBColor(0xCB, 0xD5, 0xE1)
    )

    add_notes(s, """
[9:05–10:00 | Conclusion & Future Work]
In conclusion, SemiMDP-DDQN integrates a direction-independent state, an accrued-delay switching-cost reward, and Semi-MDP duration-aware discounting into Double DQN.
It met every proposal target — cutting waiting time by up to 80.7% over Fixed-Time, ranking #1 overall at 6.25 seconds, and ranking #1 on unseen Heavy Surge at 10.36 seconds and 96.3% clearance with strong statistical significance.
Our analysis also honestly pinpointed where all deep RL controllers break down: oversaturated V/C > 1 demand.
Going forward, our roadmap will add an automatic saturation fallback rule, will evaluate continuous-action PPO or SAC to remove 5-second green multiples, and will scale to 4-phase turning lanes and multi-intersection SUMO corridors using real Bangkok traffic data.
Thank you very much for listening!
""")

    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    try:
        prs.save(str(OUT_PPTX))
        print(f"Saved Traffic-Themed PPTX: {OUT_PPTX} ({len(prs.slides)} slides)")
    except PermissionError as exc:
        print(f"Warning: could not overwrite {OUT_PPTX} ({exc})")
    prs.save(str(OUT_PPTX_TRAFFIC))
    print(f"Saved Traffic-Themed PPTX: {OUT_PPTX_TRAFFIC} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    build()
