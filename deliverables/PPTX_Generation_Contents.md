# PPTX Generation Blueprint — SemiMDP-DDQN Final Presentation

This file has everything needed to build the 12-slide PowerPoint: the design brief, the theme, the asset list, the exact text for every slide, the Presenter Notes, and the references. You can give it to any slide tool (PowerPoint Designer, Canva, Gamma, Google Slides, or an AI model), or use it to edit the deck by hand.

---

## 1. Master Prompt (copy and paste into a slide generator)

> Create a **12-slide, 16:9 widescreen (13.333 × 7.5 in / 1920 × 1080 px)** academic presentation for a **10-minute** final project talk in *Applied Machine Learning* at King Mongkut's University of Technology Thonburi (KMUTT).
>
> **Topic:** SemiMDP-DDQN — Duration-Aware Deep Reinforcement Learning for Adaptive Traffic Signal Control.
>
> **Narrative:** Use an "And, But, Therefore" story arc: problem → literature gap → method → sound evaluation vs. baselines → performance vs. targets → where the model works and where it fails (with examples) → conclusion, limitations, future work.
>
> **Writing rules:**
> - One main idea per slide. Use a short headline that states the takeaway.
> - 2–4 short bullets per slide. No paragraphs.
> - Active, plain academic English. Spell out every acronym the first time it appears.
> - Use future tense for planned work ("will add", "will evaluate", "will scale").
> - Copy every number exactly as written in this file.
> - Do not mention Three.js, WebGL, or any 3D web prototype.
>
> **Visual theme — "Smart Urban Traffic & Signal Control":** clean, restrained, high-contrast academic look. White and light-gray slides, Asphalt Slate charcoal headers, thin dashed road-lane dividers, and a small 3-lens traffic-light badge. Red, amber, and green are used **only** for their traffic meaning (green = flow / wins, amber = yellow clearance / caution, red = queues / failure). No rainbow cards, no dark neon backgrounds, no stock photos. Use Arial throughout.
>
> Put the supplied figures and animations on the slides listed below. Add the Presenter Notes to each slide.

---

## 2. Visual Theme Specification

### 2.1 Typography (Arial only)

| Element | Size | Weight | Color |
|---|---|---|---|
| Title slide main title | 28–30 pt | Bold | `#1E293B` |
| Slide headline | 21–23 pt | Bold | `#1E293B` |
| Section label (above headline, ALL CAPS) | 10 pt | Bold | Signal color of that slide |
| Body bullets | 13–15 pt | Regular, bold lead-in | `#1E293B` / `#475569` |
| Tables | 9–11 pt | Regular, bold header | `#1E293B` |
| Figure captions / footer | 9.5–10 pt | Italic / Regular | `#64748B` |

### 2.2 Color Palette

| Role | Hex | Use |
|---|---|---|
| Canvas | `#FFFFFF` | Slide background |
| Card surface (road-mist) | `#F4F6F8` | Neutral cards and boxes |
| Table alternate row | `#F1F5F9` | Zebra rows |
| Hairline border | `#CBD5E1` | Card borders, dividers |
| Asphalt Slate (primary) | `#1E293B` | Top road bar, headlines, table headers |
| Secondary text | `#475569` | Bullet body text |
| Muted text | `#64748B` | Footer, captions |
| **Signal Green** | `#16A34A` / dark `#15803D` / soft `#F0FDF4` | KEEP (+5 s green), our wins, met targets |
| **Signal Amber** | `#D97706` / dash `#F59E0B` / soft `#FFFBEB` | 3 s yellow clearance, "BUT" tension |
| **Signal Red** | `#DC2626` / dark `#B91C1C` / soft `#FEF2F2` | Queues, V/C > 1 failure |
| Inactive signal lens | `#475569` | Unlit lenses in the badge |

### 2.3 Recurring Slide Chrome (Slides 2–12)

- **Top road bar:** full-width Asphalt Slate `#1E293B` strip, 0.095 in tall, with a thin dashed amber (`#F59E0B`) center-lane line.
- **Traffic signal badge (top-right):** small dark rounded box with three circles (Red, Amber, Green). Only one lens is lit:
  - **Amber:** Slide 2 (problem / yellow loss)
  - **Red:** Slide 11 (failure)
  - **Green:** all other slides
- **Section label:** for example `01 · PROBLEM & MOTIVATION`, in the lit signal color.
- **Headline** under the label, then a thin dashed gray (`#CBD5E1`) lane divider.
- **Footer:** `KMUTT · Computer Engineering | Applied Machine Learning | SemiMDP-DDQN` on the left, slide number `n / 12` on the right.

### 2.4 Title Slide Motif

- Left edge: vertical Asphalt Slate road stripe (0.34 in) with white dashed center-lane marks.
- Top-right: vertical 3-lens traffic light, green lens lit.
- KMUTT emblem at the top-left, next to the university name.

---

## 3. Project Metadata

| Field | Value |
|---|---|
| Title | SemiMDP-DDQN: Duration-Aware Deep Reinforcement Learning for Adaptive Traffic Signal Control |
| Subtitle | Semi-Markov Decision Process Double Deep Q-Network for Variable-Duration Surges |
| University | King Mongkut's University of Technology Thonburi (KMUTT) |
| Faculty / Department | Faculty of Engineering · Department of Computer Engineering |
| Course | Applied Machine Learning — Final Project Presentation |
| Student | Ye Bhone Lin (Student ID: 69070701715) |
| Instructor | Asst. Prof. Dr. Jumpol Polvichai |
| Date | December 2026 |

---

## 4. Visual Asset Inventory

Base folder: `/Users/yebhonelin/Documents/KMUTT_Assignments/MachineLearning/SmartTrafficRL/`

| # | File (relative to base) | Size (px) | Slide | What it shows |
|---|---|---|---|---|
| 1 | `results/kmutt_logo.png` | 204 × 204 | 1 | Official KMUTT circular emblem |
| 2 | `latex_proposal/figures/fig0_methodology_pipeline.png` | 3413 × 1328 | 5 | Black-and-white method flowchart: state → Q-network → KEEP/SWITCH → reward & Semi-MDP update → loop |
| 3 | `latex_proposal/figures/fig2_scenario_comparison.png` | 3058 × 1100 | 7 | Two panels: average wait (left) and peak queue (right) for 4 operational scenarios × 5 controllers, 20 seeds |
| 4 | `results/demo_asymmetric.gif` (fallback `results/demo_snapshot_asymmetric.png` 2196 × 1152; video `results/demo_asymmetric_fixed_vs_dqn.mp4`) | 1040 × 546 | 8 | Side-by-side intersection: Fixed-Time (left) vs. SemiMDP-DDQN (right), Asymmetric Rush |
| 5 | `results/demo_wave_shift.gif` (fallback `results/demo_snapshot_wave_shift.png`; video `results/demo_wave_shift_fixed_vs_dqn.mp4`) | 1040 × 546 | 9 | Side-by-side intersection during the N–S → E–W rush reversal |
| 6 | `latex_proposal/figures/fig1_learning_curves.png` | 2794 × 990 | 10 (left) | Training (left panel) and validation (right panel) average wait vs. episode for all RL controllers |
| 7 | `latex_proposal/figures/fig5_policy_heatmap.png` | 2747 × 1166 | 10 (right) | KEEP/SWITCH decision maps: SemiMDP-DDQN (left) vs. 3DQN (right) over green-side and red-side queue |
| 8 | `results/demo_oversaturated.gif` (fallback `results/demo_snapshot_oversaturated.png`; video `results/demo_failure_oversaturated.mp4`) | 1040 × 546 | 11 (left) | Side-by-side intersection at V/C > 1, all approaches jammed |
| 9 | `latex_proposal/figures/fig4_failure_analysis.png` | 2882 × 1034 | 11 (right) | Left: Heavy-Surge ablation bars. Right: queue growth over time at V/C > 1 |
| opt | `results/fig3_wave_shift_dynamics.png` | 2574 × 1034 | Backup | Queue and phase timeline during the wave shift |
| opt | `results/fig6_literature_matrix.png` | 2288 × 946 | Backup | Literature feature matrix (alternative to the Slide 3 table) |

> [!NOTE]
> The GIFs loop in PowerPoint during Slide Show. Canva's upload API rejects GIF/MP4 from agents. If you build in Canva, use the PNG snapshots, or drag the GIFs into Canva's Uploads panel by hand.

---

## 5. Slide-by-Slide Content

### Slide 1 — Title
- **Signal:** Green · **Time:** 0:00–0:25 · **Layout:** Title slide (left road stripe, emblem at top-left, traffic light at top-right)
- **Asset:** `kmutt_logo.png`

**On-slide text**
- King Mongkut's University of Technology Thonburi (KMUTT)
- Faculty of Engineering · Department of Computer Engineering
- Applied Machine Learning — Final Project Presentation *(green)*
- **SemiMDP-DDQN: Duration-Aware Deep Reinforcement Learning for Adaptive Traffic Signal Control**
- Semi-Markov Decision Process Double Deep Q-Network for Variable-Duration Surges
- Ye Bhone Lin (Student ID: 69070701715)
- Instructor: Asst. Prof. Dr. Jumpol Polvichai
- December 2026

**Presenter Notes**
> Good day Asst. Prof. Dr. Jumpol. I am Ye Bhone Lin, student ID 69070701715, from the Department of Computer Engineering at KMUTT. Today I present my Applied Machine Learning project: SemiMDP-DDQN, a Semi-Markov Decision Process Double Deep Q-Network for adaptive traffic signal control. In the next 10 minutes I will cover the traffic problem, related work, our method, our 20-seed paired evaluation, demonstrations of where the model works and where it fails, and future work.

---

### Slide 2 — Problem & Motivation
- **Section label:** `01 · PROBLEM & MOTIVATION` · **Signal:** Amber · **Time:** 0:25–1:15
- **Layout:** Three cards in a row (AND gray, BUT amber, THEREFORE green), with a timing diagram below.

**Headline:** Fixed Signals Waste Green Time—and Switching Loses 3 s of Flow

| AND — Context *(neutral card)* | BUT — Core Tension *(amber card)* | THEREFORE — Plan *(green card)* |
|---|---|---|
| **Static plans ignore demand:** Fixed 25 s / 25 s cycles stay green on empty roads during rush hours. | **Unequal action lengths:** KEEP takes 5 s; SWITCH takes 3 s yellow + 5 s green = 8 s. | **Duration-aware RL:** Discount transitions using a Semi-Markov Decision Process (Semi-MDP). |
| **Rigid intervals:** Green durations are stuck in fixed multiples (Liang et al., 2019). | **Unpriced yellow loss:** Ignoring unequal durations causes over-switching under surges. | **Explicit switch cost:** Penalize accrued delay (including yellow), switches, and long waits. |

**Timing diagram: "Action Timing Asymmetry at Every Decision Point"**

| Action | Bar 1 | Bar 2 | Note |
|---|---|---|---|
| **KEEP (5 s)** *(green label)* | Solid green: `+5 s Active Green · discount γ^1.0` | — | Zero lost flow *(green)* |
| **SWITCH (8 s)** *(amber label)* | Solid amber: `3 s Yellow · 0 flow` | Green outline: `+5 s New Green · discount γ^1.6` | 60% longer step *(red)* |

**Presenter Notes**
> AND: Most urban intersections still use fixed-time plans, 25 seconds north-south and 25 seconds east-west, whatever the live demand. In directional rush hours, green time is wasted on empty lanes while queues grow on the crossing street.
> BUT: In Reinforcement Learning (RL), keeping green and switching phases do not cost the same. Extending green lasts 5 seconds with continuous discharge. Switching lasts 8 seconds in total, including 3 seconds of yellow when no vehicles pass. Existing controllers treat both as one equal step, which leads to over-switching in heavy surges.
> THEREFORE: We model signal control as a Semi-Markov Decision Process (Semi-MDP) that discounts by real elapsed time and explicitly prices waiting delay and switching overhead.

---

### Slide 3 — Related Work
- **Section label:** `02 · RELATED WORK` · **Signal:** Green · **Time:** 1:15–2:05
- **Layout:** Full-width comparison table (Asphalt Slate header row; last row highlighted green), with a short italic note below.

**Headline:** Existing Signal Controllers Miss Duration-Aware Switching Costs

| Method & Key Citations | Approach | Key Strength | Limitation Addressed |
|---|---|---|---|
| **Fixed-Time & Max-Pressure** — Varaiya (2013) | Static cycle / queue-pressure rule | Simple and reliable; throughput-optimal below capacity | Cannot learn multi-step switching trade-offs |
| **Tabular Q-Learning** — Watkins & Dayan (1992); Abdulhai et al. (2003) | Lookup table over binned queues | Model-free adaptation to random arrivals | Queue bins saturate in surges (bin 10 ≈ 28 cars) |
| **IntelliLight** — Wei et al. (KDD 2018) | Vanilla Deep Q-Network (DQN); binary keep/switch; weighted L/D/W/C reward | Explicit switch term; tested on real Jinan data | Vanilla DQN overestimation; fixed γ = 0.90 |
| **3DQN** — Liang et al. (IEEE TVT 2019) | Double Dueling DQN; adjusts phase durations within a cycle; ΔW reward | Strong SUMO gains; value/advantage split | Uniform γ = 0.95; no switch cost (adapted here to keep/switch) |
| **Semi-MDP Options** — Sutton, Precup & Singh (1999) | Time-weighted discounting γ^(Δt/τ) | Exact theory for unequal action lengths | **Our contribution: built into Double DQN** |

**Note below the table (italic, 10.5 pt):**
*Controlled adaptation: We re-implement the core algorithm and reward of Q-Learning, IntelliLight, and 3DQN on the same 2-phase Highway Capacity Manual (HCM) simulator, with identical 10-D states and 450-episode training budgets.*

**Symbols (for speaker or footnote):** L = total queue length, D = total delay, W = total waiting time, C = phase-change indicator (IntelliLight reward); ΔW = W_{t−1} − W_t, the drop in cumulative waiting time between decisions (3DQN reward). SUMO = Simulation of Urban MObility.

**Presenter Notes**
> Our study builds on 13 references from classical control and reinforcement learning. Fixed-time plans and Max-Pressure (Varaiya, 2013) are reliable, and we reuse Max-Pressure's queue-pressure feature, but they cannot learn long-term switching trade-offs. Abdulhai et al. (2003) used tabular Q-learning, but binned queues lose precision in heavy spikes. Deep controllers fixed bin saturation. IntelliLight (Wei et al., KDD 2018) used a vanilla DQN with keep/switch actions and a weighted reward of queue length, delay, waiting time, and phase changes. 3DQN (Liang et al., IEEE TVT 2019) used a Double Dueling DQN in SUMO that adjusts phase durations within a cycle, with a waiting-time-reduction reward. In our controlled benchmark, we adapt both onto the same keep/switch interface. Neither uses the Semi-MDP duration-aware discounting of Sutton et al. (1999). That is the gap SemiMDP-DDQN closes.

---

### Slide 4 — Research Aims & Why Double DQN
- **Section label:** `03 · AIMS & METHOD SELECTION` · **Signal:** Green · **Time:** 2:05–2:50
- **Layout:** Two columns split by a thin vertical line. Left: aims plus a "System Output" box. Right: method justification.

**Headline:** Three Research Aims and Why Double DQN Fits This Problem

**Left — Research Aims**
- **Cut waiting time ≥ 30%:** Outperform fixed timing under directional rush and shifting waves.
- **Stop surge over-switching:** Beat adapted Q-Learning, IntelliLight, and 3DQN on unseen surges.
- **Expose failure limits:** Find where learned policies fail, explain why, and identify the safeguards needed.

**System Output box:** Reads the 10-D state → outputs KEEP (+5 s green) or SWITCH (3 s yellow + 5 s green), capped at 60 s maximum green.

**Right — Why Off-Policy Double DQN?**
- **vs. Model-Based RL:** Needs no arrival-dynamics model, which degrades on sudden surges.
- **vs. PPO / SAC:** Avoids the extra actor machinery of Proximal Policy Optimization (PPO) and Soft Actor-Critic (SAC) for only 2 actions.
- **vs. Vanilla DQN:** Separates action selection from evaluation to curb Q-value overestimation near switching margins.
- **vs. Dueling (3DQN):** A compact Multi-Layer Perceptron (MLP) gives lower validation variance in 450 episodes.

**Presenter Notes**
> We have three aims: cut waiting time by at least 30% compared with fixed timing, beat adapted RL baselines on unseen surges by stopping over-switching, and honestly identify where learned controllers still fail. Why Double DQN? Model-based RL loses accuracy when arrival rates change suddenly. PPO and SAC add policy-optimization components we do not need for a simple keep-or-switch choice. Off-policy Double DQN estimates discrete action values directly, reuses past transitions through a replay buffer within 450 episodes, and reduces the Q-value overestimation of vanilla DQN.

---

### Slide 5 — Proposed Method: SemiMDP-DDQN
- **Section label:** `04 · PROPOSED METHOD — SEMIMDP-DDQN` · **Signal:** Green · **Time:** 2:50–3:45
- **Layout:** Large flowchart across the top (full width), with three formula strips below. The third strip is highlighted green.
- **Asset:** `fig0_methodology_pipeline.png`

**Headline:** Aligning State, Reward, and Discounting with Real Action Duration

| Strip | Content |
|---|---|
| **1. Canonical 10-D State** | Green-side vs. red-side queues, approaching cars, max/total wait, elapsed green, and queue pressure (direction-independent). |
| **2. Accrued-Delay Reward** | r_k = −(1/50) Σ q(τ)·δτ − 0.5·𝟙[switch] − 0.05·max(0, w_max − 60), with δτ = 0.5 s (yellow included). |
| **3. Semi-MDP Target** *(green)* | y_k = r_k + γ^(Δt_k/5) · Q_θ⁻(s_{k+1}, argmax_a′ Q_θ(s_{k+1}, a′)) — γ^1.0 for KEEP vs. γ^1.6 for SWITCH; learning rate = 10⁻³. |

**Equations (LaTeX, if your tool supports it)**

$$r_k = -\frac{1}{50}\sum_{\tau \in [t_k,\,t_k+\Delta t_k)} q(\tau)\,\delta\tau \;-\; 0.5\,\mathbb{1}[a_k=\text{SWITCH}] \;-\; 0.05\,\max(0,\,w_{\max}-60)$$

$$y_k = r_k + \gamma^{\Delta t_k/5}\; Q_{\theta^-}\!\left(s_{k+1},\, \arg\max_{a'} Q_\theta(s_{k+1},a')\right)$$

**Hyperparameters (speaker detail):** 2 × 64-unit MLP, Adam with learning rate 10⁻³, soft target update τ = 0.01, 40k replay buffer, 450 training episodes, 60 s max-green guard. The /50 scale brings the reward to order one.

**Presenter Notes**
> This flowchart shows the SemiMDP-DDQN loop. First, the 10-dimensional state encodes queues, approaching vehicles, waiting times, elapsed green, and pressure for the green direction versus the red direction, so the policy does not depend on direction. Second, a two-layer, 64-unit MLP evaluates Q of KEEP and Q of SWITCH, and runs either a 5-second extension or an 8-second switch, with a hard 60-second anti-starvation guard. Third, the reward sums waiting vehicle-seconds over every 0.5-second sub-step, including yellow, divided by 50 to bring it to order one, plus a −0.5 switching cost and a starvation penalty after 60 seconds. Finally, the Double DQN update discounts future values by gamma to the power delta-t over 5, so a 5-second KEEP uses gamma^1.0 and an 8-second SWITCH uses gamma^1.6. We train with Adam at learning rate 10⁻³ and soft target updates with tau = 0.01.

---

### Slide 6 — Evaluation Plan & Targets
- **Section label:** `05 · EVALUATION PLAN` · **Signal:** Green · **Time:** 3:45–4:30
- **Layout:** Two columns. Left: simulator and scenarios. Right: metrics plus three stacked target cards (Target 2 highlighted green).

**Headline:** Paired Benchmark: 20 Held-Out Seeds × 5 Scenarios (600 Episodes)

**Left — Simulator & Fairness Safeguards**
- **HCM physics:** 200 m lanes, 0.5 s steps, 1.6 s desired headway → measured 0.60 veh/s/lane steady discharge (≈ 1.00 veh/s intersection capacity).
- **Paired arrivals:** Identical arrival streams on seeds 1000–1019 for all 6 controllers.
- **Zero-drop buffer:** Full lanes hold cars upstream, so waiting time is never lost.

**Left — 5 Ten-Minute Test Scenarios**
- **3 seen regimes (new seeds):** Balanced, Asymmetric Rush, Dynamic Wave Shift.
- **Unseen Heavy Surge:** Intense directional spikes never seen in training.
- **Oversaturated (V/C > 1):** Volume-to-Capacity ratio above 1 (1.60 veh/s arrivals > ≈ 1.00 veh/s capacity).

**Right — Metrics & Statistical Tests**
- **Metrics:** Average wait (± 95% Confidence Interval, CI), worst-case wait, clearance %, peak queue, switches.
- **Significance:** Two-sided paired t-tests and Wilcoxon signed-rank tests (α = 0.05, df = 19).

**Right — Pre-Specified Quantitative Targets**

| Target | Definition |
|---|---|
| **Target 1** | Cut average waiting time ≥ 30% vs. Fixed-Time on Asymmetric and Wave Shift. |
| **Target 2** *(green card)* | Rank #1 on unseen Heavy Surge vs. Q-Learning, IntelliLight, and 3DQN. |
| **Target 3** | Keep ≥ 95% clearance and < 90 s max wait on all 4 operational regimes. |

**Presenter Notes**
> Our four-way simulator uses a 1.6-second desired headway, which gives a measured steady discharge of 0.60 vehicles per second per lane, and about 1.00 vehicle per second of effective intersection capacity after start-up lag and yellow losses. Every controller is frozen and tested on 20 held-out paired seeds and 5 scenarios, 600 episodes in total, with no vehicles dropped. Three scenarios test seen traffic regimes on new seeds. Heavy Surge and Oversaturated V/C > 1 are unseen stress tests. We report 95% confidence intervals with paired t-tests and Wilcoxon signed-rank tests against three pre-specified targets: at least 30% less waiting, first place on unseen Heavy Surge, and at least 95% clearance with worst-case wait under 90 seconds.

---

### Slide 7 — Results vs. Targets
- **Section label:** `06 · RESULTS VS. TARGETS` · **Signal:** Green · **Time:** 4:30–5:35
- **Layout:** Results table on the top half, `fig2` chart on the bottom half, and a single green checkmark line at the bottom.
- **Asset:** `fig2_scenario_comparison.png`

**Headline:** All 3 Targets Met: #1 Overall (6.25 s) and #1 on Unseen Surge

**Results table — average wait ± 95% CI, clearance (20 paired seeds)**
*(Highlight the "Ours" column and the Operational Mean row in soft green; highlight the Oversaturated "Ours" cell in soft red.)*

| Scenario | Fixed-Time | Q-Learning | IntelliLight | 3DQN | SemiMDP-DDQN (Ours) |
|---|---|---|---|---|---|
| Balanced | 8.45 ± 0.28 s · 95.4% | 5.80 ± 0.20 s · 95.8% | 5.90 ± 0.21 s · 95.6% | 5.47 ± 0.22 s · 95.5% | **5.42 ± 0.18 s (−35.9%)** · 25.9 s max · 95.8% |
| Asymmetric | 23.20 ± 3.23 s · 87.1% | 4.69 ± 0.20 s · 95.6% | 4.73 ± 0.25 s · 95.7% | 4.60 ± 0.25 s · 95.6% | **4.48 ± 0.24 s (−80.7%)** · 35.6 s max · 95.4% |
| Wave Shift | 15.58 ± 1.01 s · 93.3% | 4.90 ± 0.29 s · 95.5% | 4.76 ± 0.24 s · 95.6% | **4.71 ± 0.26 s** · 95.5% | 4.76 ± 0.19 s (−69.4%) · 36.0 s max · 95.5% |
| Heavy Surge (Unseen) | 19.56 ± 1.57 s · 93.1% | 15.15 ± 1.60 s · 92.5% | 11.89 ± 1.42 s · 93.6% | 15.13 ± 2.13 s · 88.9% | **10.36 ± 1.04 s (−47.0%)** · 53.3 s max · 96.3% |
| **Operational Mean (4)** | 16.70 ± 1.07 s · 92.2% | 7.64 ± 0.45 s · 94.9% | 6.82 ± 0.43 s · 95.1% | 7.47 ± 0.63 s · 93.9% | **6.25 ± 0.34 s (−62.5%)** · 37.7 s max · 95.8% |
| Oversaturated (V/C > 1) | **57.99 ± 4.29 s** · 72.5% | 58.73 ± 4.09 s · 77.4% | 99.89 ± 6.74 s · 44.9% | 78.90 ± 5.10 s · 58.1% | 87.04 ± 7.34 s (+50.1%) · 258.1 s max · 48.6% |

**Bottom line (green, bold, centered):**
✓ Target 1 (−80.7% / −69.4%, p < 0.001) | ✓ Target 2 (#1 Surge, p ≤ 0.0016) | ✓ Target 3 (Only controller ≥ 95% clr on all 4 regimes)

**Key statistics for the speaker**
- Seen scenarios: all RL controllers are within **0.5 s** of each other (largest gap 0.48 s, IntelliLight 5.90 vs. ours 5.42 on Balanced).
- Wave Shift: 3DQN 4.71 s vs. ours 4.76 s, **p = 0.66 (statistical tie)**.
- Heavy Surge: ours beats Fixed, Q-Learning, and 3DQN at **p < 0.001**, and IntelliLight at **paired t p = 0.0016, Wilcoxon p = 0.0023**.
- Operational mean: **6.25 ± 0.34 s, p < 0.001 vs. every baseline**.

**Presenter Notes**
> Here are the 20-seed paired results with 95% confidence intervals and clearance rates. All three targets were met. Target 1: SemiMDP-DDQN cuts waiting time by 80.7% on Asymmetric Rush and 69.4% on Wave Shift, both well above our 30% target, at p < 0.001. On the seen scenarios, the RL methods are within half a second of each other, and 3DQN's small edge on Wave Shift, 4.71 versus 4.76 seconds, is not significant (p = 0.66). Target 2: On unseen Heavy Surge, SemiMDP-DDQN reaches 10.36 seconds. It beats Fixed-Time, Q-Learning, and 3DQN at p < 0.001, and IntelliLight at p = 0.0016 (Wilcoxon p = 0.0023). Across all four operational scenarios, our 6.25-second mean beats every baseline at p < 0.001. Target 3: SemiMDP-DDQN is the only controller that keeps at least 95% clearance on all four operational regimes, with 96.3% on Heavy Surge versus 88.9% for 3DQN. Under Oversaturated V/C > 1, however, Fixed-Time beats all deep RL models. We look at that on Slide 11.

---

### Slide 8 — Live Demo 1: Asymmetric Rush Hour
- **Section label:** `07 · LIVE DEMO — ASYMMETRIC RUSH HOUR` · **Signal:** Green · **Time:** 5:35–6:20
- **Layout:** Large animation (full width, about 4.7 in tall), with three metric pills below (the first pill is green).
- **Asset:** `demo_asymmetric.gif` (or the PNG snapshot)

**Headline:** Timing Switches to Live Demand Cuts Waiting Time by 80.7%

| Metric pill | Caption |
|---|---|
| **28.3 s → 4.7 s** | Full-episode average wait (seed 1000) |
| **36 → 4 queued** | N–S rush backlog cleared continuously |
| **18 vs. 12 switches** | Smarter timing, not fewer switches |

**Presenter Notes**
> This looping animation shows Fixed-Time on the left and SemiMDP-DDQN on the right, on identical arrivals during Asymmetric Rush. Fixed-Time gives 25 seconds to the nearly empty east-west street, so a 36-car queue builds on north-south and spills into the entry buffer. SemiMDP-DDQN extends north-south green while cars keep arriving, and serves east-west only briefly when a small queue forms. This cuts the full-episode wait from 28.3 seconds to 4.7 seconds. Notice that our controller actually switches more often here, 18 versus 12 times. The gain comes from matching green time to live demand.

---

### Slide 9 — Live Demo 2: Dynamic Wave Shift
- **Section label:** `08 · LIVE DEMO — DYNAMIC WAVE SHIFT` · **Signal:** Green · **Time:** 6:20–7:05
- **Layout:** Same as Slide 8.
- **Asset:** `demo_wave_shift.gif` (or the PNG snapshot)

**Headline:** Adapting Immediately When Rush Hour Flips Direction (−69.4%)

| Metric pill | Caption |
|---|---|
| **15.7 s → 4.6 s** | Full-episode average wait (seed 1000) |
| **Instant Reversal** | Follows N–S → E–W → N–S wave shifts |
| **Symmetric 10-D State** | One policy serves both directions equally |

**Presenter Notes**
> This second animation shows Dynamic Wave Shift, at the moment rush hour flips from north-south to east-west. Fixed-Time keeps its rigid 25-second cycle, and queues build in both directions, with a full-episode wait of 15.7 seconds. Because SemiMDP-DDQN reads a direction-independent green-versus-red state, it shifts priority to east-west immediately, with no directional bias, and cuts the episode wait to 4.6 seconds.

---

### Slide 10 — Analysis: Why SemiMDP-DDQN Wins
- **Section label:** `09 · ANALYSIS — WHY SEMIMDP-DDQN WINS` · **Signal:** Green · **Time:** 7:05–8:05
- **Layout:** Two figures side by side with italic captions, and a 3-bullet explanation box below.
- **Assets:** `fig1_learning_curves.png` (left), `fig5_policy_heatmap.png` (right)

**Headline:** Stable Convergence and a Wider KEEP Basin Prevent Over-Switching

**Captions:**
- Left: *Training & Validation Curves (learning rate = 10⁻³, 450 Episodes)*
- Right: *Learned Decision Boundary: SemiMDP-DDQN vs. 3DQN*

**Explanation box**
- **Stable validation (left):** SemiMDP-DDQN stays in a tight 4.9–5.7 s band (best 4.90 s), while 3DQN spikes up to 10 s.
- **Why 3DQN over-switches on surges (right):** It keeps green only when the green-side queue is ≥ 10 cars and the red-side queue is < 9 cars → 39.3 switches (88.9% clearance), vs. our 24.5 switches (96.3% clearance).
- **Ablations confirm each piece:** Tabular Q-Learning bins saturate at 15.15 s. Myopic DQN (γ = 0) barely switches (10.5 switches; 27.36 ± 1.30 s) and starves lanes for up to 97.0 s.

**Presenter Notes**
> Two diagnostics explain why SemiMDP-DDQN beats all baselines on unseen Heavy Surge. On the left, the validation curves show SemiMDP-DDQN converging smoothly within a 4.9 to 5.7-second band, best 4.90 seconds, while 3DQN spikes up to 10 seconds. On the right, the policy heatmaps show the mechanism. Without a switching cost or Semi-MDP discounting, 3DQN keeps green only when the green-side queue already has 10 or more vehicles and the red side has fewer than 9. That causes 39.3 switches and drops clearance to 88.9%. SemiMDP-DDQN learns a much wider KEEP region, starting from about 4 green-side vehicles and tolerating 13 to 17 red-side vehicles in surges. That cuts switches to 24.5 and raises clearance to 96.3%. Meanwhile, tabular Q-learning stalls at 15.15 seconds because its bins saturate, and our myopic gamma = 0 ablation switches only 10.5 times, starving cross traffic for up to 97 seconds.

---

### Slide 11 — Analysis: Where Models Fail (V/C > 1)
- **Section label:** `10 · ANALYSIS — WHERE MODELS FAIL` · **Signal:** Red · **Time:** 8:05–9:05
- **Layout:** Animation on the left, failure chart on the right, captions, and a red-bordered soft-red explanation box below.
- **Assets:** `demo_oversaturated.gif` (left), `fig4_failure_analysis.png` (right)

**Headline:** Failure Boundary: Deep RL Over-Switches When V/C > 1

**Captions:**
- Left: *Live Oversaturated Demo (V/C > 1): Fixed 60.6 s vs. Ours 92.2 s (seed 1000)*
- Right: *Heavy-Surge Ablation (Left) & V/C > 1 Queue Divergence (Right)*

**Red explanation box**
- **Shared deep RL failure:** At 1.60 veh/s (> ≈ 1.00 capacity), Fixed-Time (57.99 s) beats 3DQN (78.9 s), ours (87.0 s, p < 0.001), and IntelliLight (99.9 s).
- **Root cause:** All 4 lanes jam into the unseen upper-right SWITCH corner of the policy map, burning scarce capacity on 3 s yellows (56 vs. 21 switches).
- **Takeaway:** Above physical capacity, long stable cycles win. Real deployment will need a saturation fallback rule.

**Presenter Notes**
> Showing where our model fails matters as much as showing where it wins. On the left is the animation under oversaturated demand, 1.60 vehicles per second against roughly 1.00 of capacity. On the right is queue growth over time. Every deep RL model does significantly worse than Fixed-Time's 57.99 seconds: 3DQN reaches 78.9 seconds, our SemiMDP-DDQN 87.0 seconds with 56 switches, and IntelliLight 99.9 seconds. When all four approaches saturate at once, every state falls into the unseen upper-right "both queues long" corner of the policy map. That triggers rapid switching, which wastes discharge time on 3-second yellows. Because no signal plan can discharge more cars than the physical capacity allows, long stable cycles win. This is why a real deployment must pair RL with a saturation fallback detector.

---

### Slide 12 — Conclusion & Future Work
- **Section label:** `11 · CONCLUSION & FUTURE WORK` · **Signal:** Green · **Time:** 9:05–10:00
- **Layout:** Two columns split by a thin line, with a full-width Asphalt Slate closing banner (thin green border) at the bottom.

**Headline:** Duration-Aware Deep RL Works Under Surges—Next: Real-World Scale

**Left — Key Takeaways**
- **All 3 targets met:** Up to 80.7% less waiting than Fixed-Time (p < 0.001).
- **#1 on unseen surge & operational mean:** 10.36 s on surge (96.3% clearance, p ≤ 0.0016) and a 6.25 s overall mean (p < 0.001).
- **Mechanistic evidence:** Semi-MDP γ^(Δt/5) discounting plus switch penalties create a wider KEEP basin.
- **Honest boundary:** Exposed shared deep RL over-switching when V/C > 1.

**Right — Limitations & Future Work**
- **Oversaturation safety:** We will add a V/C > 1 detector that falls back to long fixed cycles, and add oversaturated training episodes.
- **Continuous green timing:** We will evaluate continuous-action RL (PPO, SAC) to remove the 5 s discrete step.
- **Real-world scale:** We will scale to 4-phase turning lanes and multi-intersection SUMO networks using Bangkok detector data.

**Closing banner (white text on `#1E293B`):**
- **Thank You — Questions?**
- Ye Bhone Lin (69070701715) · Department of Computer Engineering, KMUTT · December 2026

**Presenter Notes**
> In conclusion, SemiMDP-DDQN combines a direction-independent state, an accrued-delay reward with a switching cost, and Semi-MDP duration-aware discounting in Double DQN. It met every proposal target: up to 80.7% less waiting than Fixed-Time, first overall at 6.25 seconds, and first on unseen Heavy Surge at 10.36 seconds with 96.3% clearance, all with strong statistical significance. Our analysis also showed honestly where all deep RL controllers break down: oversaturated V/C > 1 demand. Next, we will add an automatic saturation fallback rule, evaluate continuous-action PPO or SAC to remove the 5-second green steps, and scale to 4-phase turning lanes and multi-intersection SUMO corridors using real Bangkok traffic data. Thank you very much for listening.

---

## 6. Timing Summary (10 minutes)

| Slide | Topic | Time |
|---|---|---|
| 1 | Title | 0:00–0:25 |
| 2 | Problem & Motivation | 0:25–1:15 |
| 3 | Related Work | 1:15–2:05 |
| 4 | Aims & Why Double DQN | 2:05–2:50 |
| 5 | Proposed Method | 2:50–3:45 |
| 6 | Evaluation Plan & Targets | 3:45–4:30 |
| 7 | Results vs. Targets | 4:30–5:35 |
| 8 | Demo: Asymmetric Rush | 5:35–6:20 |
| 9 | Demo: Wave Shift | 6:20–7:05 |
| 10 | Why It Wins | 7:05–8:05 |
| 11 | Where It Fails (V/C > 1) | 8:05–9:05 |
| 12 | Conclusion & Future Work | 9:05–10:00 |

**Grading-criteria coverage:** Literature → Slide 3 · Performance vs. Target → Slides 6–7 · Sound Evaluation vs. Baseline → Slides 6–7 · Analysis (works / fails / why, with examples) → Slides 8–11 · Conclusion, Limitations & Future Work → Slide 12.

---

## 7. References (IEEE style)

1. C. J. C. H. Watkins and P. Dayan, "Q-learning," *Machine Learning*, vol. 8, no. 3–4, pp. 279–292, 1992, doi: 10.1007/BF00992698.
2. R. S. Sutton, D. Precup, and S. Singh, "Between MDPs and semi-MDPs: A framework for temporal abstraction in reinforcement learning," *Artificial Intelligence*, vol. 112, no. 1–2, pp. 181–211, 1999, doi: 10.1016/S0004-3702(99)00052-1.
3. B. Abdulhai, R. Pringle, and G. J. Karakoulas, "Reinforcement learning for true adaptive traffic signal control," *J. Transp. Eng.*, vol. 129, no. 3, pp. 278–285, May 2003, doi: 10.1061/(ASCE)0733-947X(2003)129:3(278).
4. Transportation Research Board, *Highway Capacity Manual (HCM 2010)*. Washington, DC, USA: National Research Council, 2010.
5. P. Varaiya, "Max pressure control of a network of signalized intersections," *Transp. Res. Part C: Emerging Technologies*, vol. 36, pp. 177–195, 2013, doi: 10.1016/j.trc.2013.08.014.
6. V. Mnih *et al.*, "Human-level control through deep reinforcement learning," *Nature*, vol. 518, no. 7540, pp. 529–533, 2015, doi: 10.1038/nature14236.
7. H. van Hasselt, A. Guez, and D. Silver, "Deep reinforcement learning with double Q-learning," in *Proc. AAAI Conf. Artif. Intell.*, vol. 30, no. 1, pp. 2094–2100, 2016, doi: 10.1609/aaai.v30i1.10295.
8. Z. Wang, T. Schaul, M. Hessel, H. van Hasselt, M. Lanctot, and N. de Freitas, "Dueling network architectures for deep reinforcement learning," in *Proc. 33rd Int. Conf. Mach. Learn. (ICML)*, PMLR vol. 48, pp. 1995–2003, 2016.
9. E. van der Pol and F. A. Oliehoek, "Coordinated deep reinforcement learners for traffic light control," in *NIPS Workshop on Learning, Inference and Control of Multi-Agent Systems*, 2016.
10. J. Schulman, F. Wolski, P. Dhariwal, A. Radford, and O. Klimov, "Proximal policy optimization algorithms," arXiv:1707.06347, 2017.
11. T. Haarnoja, A. Zhou, P. Abbeel, and S. Levine, "Soft actor-critic: Off-policy maximum entropy deep reinforcement learning with a stochastic actor," in *Proc. 35th Int. Conf. Mach. Learn. (ICML)*, PMLR vol. 80, pp. 1861–1870, 2018.
12. H. Wei, G. Zheng, H. Yao, and Z. Li, "IntelliLight: A reinforcement learning approach for intelligent traffic light control," in *Proc. 24th ACM SIGKDD Int. Conf. Knowl. Discov. Data Min. (KDD)*, pp. 2496–2505, 2018, doi: 10.1145/3219819.3220096.
13. X. Liang, X. Du, G. Wang, and Z. Han, "A deep reinforcement learning network for traffic light cycle control," *IEEE Trans. Veh. Technol.*, vol. 68, no. 2, pp. 1243–1253, 2019, doi: 10.1109/TVT.2018.2890726.
