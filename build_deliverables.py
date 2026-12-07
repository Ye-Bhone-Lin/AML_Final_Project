#!/usr/bin/env python3
"""Generate publication-grade Proposal/Report PDF (<= 10 pages) and 16:9 Slides PDF.

Uses self-contained HTML/CSS with base64-embedded high-DPI figures and renders
via headless Google Chrome (--print-to-pdf), then verifies exact page counts
using pypdf.
"""

from __future__ import annotations

import base64
import subprocess
from pathlib import Path
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent
RES = ROOT / "results"
OUT = ROOT / "deliverables"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def img_b64(path: Path) -> str:
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{data}"


def build_report_html() -> str:
    f1 = img_b64(RES / "fig1_learning_curves.png")
    f2 = img_b64(RES / "fig2_scenario_comparison.png")
    f3 = img_b64(RES / "fig3_wave_shift_dynamics.png")
    f4 = img_b64(RES / "fig4_failure_analysis.png")
    f5 = img_b64(RES / "fig5_policy_heatmap.png")
    f6 = img_b64(RES / "fig6_literature_matrix.png")
    snap_asym = img_b64(RES / "demo_snapshot_asymmetric.png")
    snap_over = img_b64(RES / "demo_snapshot_oversaturated.png")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>SemiMDP-DDQN — AML Course Project Proposal &amp; Final Report</title>
<style>
  @page {{
    size: A4 portrait;
    margin: 15mm 16mm 16mm 16mm;
    @bottom-center {{
      content: "Page " counter(page) " of " counter(pages);
      font-family: "Times New Roman", Times, serif;
      font-size: 9pt;
      color: #475569;
    }}
  }}
  @page :first {{
    @bottom-center {{ content: none; }}
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: "Times New Roman", Times, Georgia, serif;
    font-size: 10.2pt;
    line-height: 1.42;
    color: #111827;
    margin: 0;
  }}
  .title-banner {{
    background: #ffffff;
    color: #111827;
    padding: 4px 0 12px 0;
    border-top: 3px solid #111827;
    border-bottom: 1.5px solid #111827;
    margin-bottom: 12px;
    text-align: center;
  }}
  .title-banner .kicker {{
    font-size: 9pt;
    text-transform: uppercase;
    letter-spacing: 0.9px;
    color: #374151;
    font-weight: 700;
    margin-bottom: 5px;
  }}
  .title-banner h1 {{
    font-size: 16pt;
    line-height: 1.24;
    margin: 0 0 8px 0;
    font-weight: 700;
  }}
  .title-banner .meta {{
    font-size: 9.5pt;
    color: #374151;
    display: flex;
    justify-content: center;
    flex-wrap: wrap;
    gap: 18px;
  }}
  .abstract-box {{
    background: #f9fafb;
    border-left: 3px solid #111827;
    padding: 9px 13px;
    margin-bottom: 11px;
    font-size: 9.6pt;
  }}
  h2 {{
    font-size: 12.2pt;
    color: #111827;
    border-bottom: 1px solid #9ca3af;
    padding-bottom: 2px;
    margin: 13px 0 7px 0;
    page-break-after: avoid;
  }}
  h3 {{
    font-size: 10.6pt;
    color: #1f2937;
    margin: 9px 0 4px 0;
    page-break-after: avoid;
  }}
  p {{ margin: 0 0 6.5px 0; text-align: justify; }}
  ul, ol {{ margin: 4px 0 7px 0; padding-left: 18px; }}
  li {{ margin-bottom: 3px; }}
  .gap-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
    margin: 7px 0 9px 0;
    break-inside: avoid;
  }}
  .gap-card {{
    background: #f9fafb;
    border: 1px solid #d1d5db;
    border-top: 2.5px solid #374151;
    border-radius: 4px;
    padding: 7px 9px;
    font-size: 9pt;
  }}
  .gap-card.ours {{
    border-top-color: #047857;
    background: #f0fdf4;
  }}
  .gap-card .g-title {{
    font-weight: 700;
    color: #111827;
    margin-bottom: 3px;
    font-size: 9.3pt;
  }}
  .eq-box {{
    background: #f9fafb;
    border: 1px solid #d1d5db;
    border-radius: 4px;
    padding: 7px 10px;
    margin: 6px 0 8px 0;
    font-family: "Times New Roman", Times, serif;
    font-size: 10.2pt;
    text-align: center;
    break-inside: avoid;
  }}
  .callout {{
    background: #f9fafb;
    border-left: 3px solid #1d4ed8;
    padding: 7px 11px;
    margin: 7px 0;
    font-size: 9.2pt;
    break-inside: avoid;
  }}
  .callout.warn {{
    background: #fef2f2;
    border-left-color: #b91c1c;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 7px 0 9px 0;
    font-size: 8.8pt;
    break-inside: avoid;
  }}
  th {{
    background: #1f2937;
    color: #ffffff;
    padding: 5.5px 6px;
    text-align: center;
    font-weight: 700;
  }}
  th:first-child, td:first-child {{ text-align: left; padding-left: 8px; }}
  td {{
    padding: 4.5px 6px;
    border-bottom: 1px solid #d1d5db;
    text-align: center;
  }}
  tr:nth-child(even) {{ background: #f9fafb; }}
  tr.highlight-row {{ background: #ecfdf5 !important; font-weight: 700; }}
  .best {{ color: #047857; font-weight: 700; }}
  .bad {{ color: #b91c1c; font-weight: 700; }}
  figure {{
    margin: 7px 0 9px 0;
    text-align: center;
    break-inside: avoid;
  }}
  figure img {{
    max-width: 100%;
    height: auto;
    border: 1px solid #d1d5db;
    border-radius: 3px;
  }}
  figcaption {{
    font-size: 8.6pt;
    color: #374151;
    margin-top: 3.5px;
    text-align: left;
  }}
  .two-col {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    break-inside: avoid;
  }}
  .ref-list {{
    font-size: 8.8pt;
    line-height: 1.36;
    padding-left: 18px;
  }}
  .ref-list li {{ margin-bottom: 3.5px; }}
  code {{
    font-family: "Times New Roman", Times, serif;
    font-style: italic;
    font-size: 9.8pt;
    background: transparent;
    padding: 0;
  }}
  .page-break {{ page-break-before: always; }}
</style>
</head>
<body>

<div class="title-banner">
  <div class="kicker">Applied Machine Learning (AML) &bull; Course Project Proposal &amp; Final Report</div>
  <h1>SemiMDP-DDQN: Addressing Variable-Duration Over-Switching in Adaptive Traffic Signal Control</h1>
  <div class="meta">
    <span><strong>Course:</strong> Applied Machine Learning (KMUTT)</span>
    <span><strong>Work Type:</strong> Individual Project</span>
    <span><strong>Submission Date:</strong> December 2026</span>
  </div>
</div>

<div class="abstract-box">
  <strong>Executive Summary:</strong> Pre-timed traffic signals waste green capacity whenever urban demand is asymmetric or shifts dynamically. While prior reinforcement learning (RL) controllers improve over static timers, tabular <code>Q-Learning</code> suffers from state-bin saturation under heavy surges, and uniform-step Deep RL methods (<code>IntelliLight</code>, <code>3DQN</code>) underestimate the 3 s yellow-clearance overhead of phase transitions. We introduce <strong>SemiMDP-DDQN</strong>, combining a symmetry-folded 10D canonical state, exact Semi-MDP variable-step discounting (&gamma;<sup>&Delta;t/5</sup>), and accrued vehicle-second delay with explicit switch and starvation shaping. Across 600 paired test episodes (20 unseen seeds &times; 5 regimes), <strong>SemiMDP-DDQN</strong> cuts waiting time by <strong>80.7%</strong> on Asymmetric Rush and <strong>69.4%</strong> on Dynamic Wave Shift, ranks <strong>#1 overall (6.26 s operational mean)</strong>, and beats <code>IntelliLight</code> (-12.9%), <code>3DQN</code> (-31.5%), and <code>Q-Learning</code> (-31.6%) on unseen heavy surges — while transparently exposing shared Deep RL over-switching under oversaturated demand (V/C &gt; 1).
</div>

<h2>1. Problem Statement &amp; Research Gaps</h2>
<p><strong>Practical Problem:</strong> Conventional pre-timed traffic lights (<code>FixedTime</code>, e.g., 25 s N&ndash;S / 25 s E&ndash;W) allocate rigid green splits that cannot adapt to directional commuter surges or mid-day flow reversals. Green seconds are wasted on empty cross-streets while queues build rapidly on major arterials, increasing commuter waiting time, fuel burn, and emissions.</p>

<p><strong>Specific Gaps in Prior RL Research:</strong> Rather than replicating existing traffic RL baselines, we identify and address three concrete limitations in prior methods:</p>
<div class="gap-grid">
  <div class="gap-card">
    <div class="g-title">Gap 1: Discretization Saturation</div>
    Tabular <code>Q-Learning</code> (Abdulhai et al., 2003) compresses continuous queues into coarse bins (e.g., 9+ cars in one bucket), blinding the agent to severe imbalances during heavy spikes.
  </div>
  <div class="gap-card">
    <div class="g-title">Gap 2: Uniform-Step Bias &amp; Over-Switching</div>
    <code>KEEP</code> (5 s) and <code>SWITCH</code> (3 s yellow + 5 s green = 8 s) have unequal durations. Fixed-&gamma; updates and unpenalized &Delta;W rewards (<code>3DQN</code>) trigger excessive switching under unseen surges.
  </div>
  <div class="gap-card ours">
    <div class="g-title">Gap 3 &amp; Our Fix: SemiMDP-DDQN</div>
    Canonical active-vs-opposite 10D state (halving directional redundancy) + exact Semi-MDP discounting (&gamma;<sup>&Delta;t/5</sup>) + accrued delay &amp; switch/starvation shaping with Double Q-learning.
  </div>
</div>

<p><strong>System Output:</strong> At each decision point, the controller observes the 10D continuous intersection state and outputs a binary control decision: <code>0 = KEEP</code> (extend active green by 5 s) or <code>1 = SWITCH</code> (execute mandatory 3 s yellow clearance + switch to perpendicular phase for 5 s minimum green, 8 s total), with a safety cap <code>MAX_GREEN = 60 s</code> preventing infinite lane starvation.</p>

<h2>2. Related Work (8 Peer-Reviewed Papers)</h2>
<ol class="ref-list">
  <li><strong>Watkins, C. J. C. H., &amp; Dayan, P. (1992).</strong> <em>Q-learning.</em> Machine Learning, 8(3&ndash;4), 279&ndash;292. DOI: 10.1007/BF00992698. &mdash; Establishes model-free off-policy temporal-difference control via tabular Q-value iteration.</li>
  <li><strong>Abdulhai, B., Pringle, R., &amp; Karakoulas, G. J. (2003).</strong> <em>Reinforcement learning for true adaptive traffic signal control.</em> J. Transp. Eng., 129(3), 278&ndash;285. DOI: 10.1061/(ASCE)0733-947X(2003)129:3(278). &mdash; Applies tabular Q-learning to an isolated 2-phase intersection under variable Poisson traffic (adapted as our <code>Q-Learning</code> baseline).</li>
  <li><strong>Varaiya, P. (2013).</strong> <em>Max pressure control of a network of signalized intersections.</em> Transportation Research Part C, 36, 177&ndash;195. DOI: 10.1016/j.trc.2013.08.014. &mdash; Proves queue-pressure balancing maximizes throughput under unsaturated demand.</li>
  <li><strong>Mnih, V., Kavukcuoglu, K., Silver, D., et al. (2015).</strong> <em>Human-level control through deep reinforcement learning.</em> Nature, 518(7540), 529&ndash;533. DOI: 10.1038/nature14236. &mdash; Introduces Deep Q-Networks (DQN) with experience replay and target networks for continuous state spaces.</li>
  <li><strong>van Hasselt, H., Guez, A., &amp; Silver, D. (2016).</strong> <em>Deep reinforcement learning with double Q-learning.</em> AAAI, 30(1), arXiv:1509.06461. &mdash; Decouples action selection (online net) from evaluation (target net) to remove Q-value overestimation bias.</li>
  <li><strong>Van der Pol, E., &amp; Oliehoek, F. A. (2016).</strong> <em>Coordinated deep reinforcement learners for traffic light control.</em> NeurIPS Workshop on Learning, Inference and Control of Multi-Agent Systems. &mdash; Early deep RL traffic control using continuous intersection state features and composite delay/switch rewards.</li>
  <li><strong>Wei, H., Zheng, G., Yao, H., &amp; Li, Z. (2018).</strong> <em>IntelliLight: A reinforcement learning approach for intelligent traffic light control.</em> ACM SIGKDD, 2496&ndash;2505. DOI: 10.1145/3219819.3220096. &mdash; Vanilla DQN with binary keep/switch actions and weighted queue, delay, waiting-time, and switch penalties (core algorithm &amp; reward adapted as <code>IntelliLight</code>).</li>
  <li><strong>Liang, X., Du, X., Wang, G., &amp; Han, Z. (2019).</strong> <em>A deep reinforcement learning network for traffic light cycle control.</em> IEEE Trans. Veh. Technol., 68(2), 1243&ndash;1253. DOI: 10.1109/TVT.2018.2890726 (arXiv:1803.11115). &mdash; Double Dueling Deep Q-Network (<code>3DQN</code>) adjusting cycle phase durations via waiting-time difference reward W<sub>t-1</sub> &minus; W<sub>t</sub> (core architecture &amp; reward adapted to keep/switch as <code>3DQN</code>).</li>
</ol>

<h2>3. Methodology</h2>

<h3>3.1 Deterministic HCM-Calibrated Simulator &amp; Controlled Scope</h3>
<p>We built a 4-way signalized intersection simulator (<code>env/traffic_env.py</code>) with 200 m approach lanes, 0.5 s physics sub-steps (<em>v</em><sub>max</sub> = 12 m/s, <em>a</em> = 2.2 m/s&sup2;, <em>b</em> = 4.5 m/s&sup2;, car length 4.5 m, min gap 2.5 m), and an HCM-motivated <strong>1.6 s desired time headway</strong>. This produces a measured steady saturation discharge of 0.60 veh/s/lane (~2,160 veh/hr/lane), and an effective intersection capacity of ~1.00 veh/s across an active opposing pair after start-up lag and 3 s yellow losses. Two engineering safeguards enforce rigorous fairness:</p>
<ul>
  <li><strong>Paired Common Random Numbers (CRN):</strong> Exact arrival schedules <code>(second, lane)</code> are pre-generated per <code>(scenario, seed)</code> so every controller handles identical traffic streams.</li>
  <li><strong>Overflow Entry Buffer:</strong> When a 200 m lane fills completely, arriving cars queue in an entry buffer and continue accruing waiting time rather than being dropped, guaranteeing honest accounting even when V/C &gt; 1.</li>
</ul>

<div class="callout">
  <strong>Controlled Adaptation Note (Transparency vs. Original Papers):</strong> Original <code>3DQN</code> (Liang et al., 2019) and real-world <code>IntelliLight</code> (Wei et al., 2018) evaluated multi-lane turning movements / 4-phase signals in SUMO (with CNN grid inputs or real Jinan counts). To perform a clean, controlled algorithmic comparison on a Mac CPU (~1 min/model) with live Three.js 3D Q-value inspection, we adapt each paper's <strong>core RL architecture and reward formulation</strong> onto a shared 2-phase straight-through HCM simulator with identical 10D state features and identical 450-episode training budgets.
</div>

<h3>3.2 Canonical State &amp; Proposed SemiMDP-DDQN Formulation</h3>
<p>To exploit 90&deg; rotational symmetry between N&ndash;S and E&ndash;W approaches (closing Gap 3), all Deep RL controllers observe a normalized 10D <strong>active-vs-opposite</strong> state vector: <code>[curr_queue, opp_queue, curr_approaching, opp_approaching, curr_max_wait, opp_max_wait, curr_sum_wait, opp_sum_wait, elapsed_green, queue_diff]</code>. Because summing stopped vehicles across every second of a macro-step equals exact accrued vehicle-seconds of delay (&Sigma;<sub>&tau;</sub> q(&tau;) = &Sigma;<sub>i</sub> &Delta;wait<sub>i</sub>), our Semi-MDP reward and Double-Q Bellman target over duration &Delta;t &isin; {{5 s, 8 s}} are:</p>

<div class="eq-box">
  r<sub>k</sub> = &minus;(accrued_wait<sub>k</sub> / 50.0) &minus; 0.5 &middot; <strong>1</strong>[switched] &minus; 0.05 &middot; max(0, max_wait &minus; 60)<br/>
  y<sub>k</sub> = r<sub>k</sub> + (1 &minus; d<sub>k</sub>) &middot; &gamma;<sup>&Delta;t<sub>k</sub> / 5</sup> &middot; Q<sub>&theta;&minus;</sub>(s<sub>k+1</sub>, argmax<sub>a'</sub> Q<sub>&theta;</sub>(s<sub>k+1</sub>, a'))
</div>

<p>All Deep RL models share identical hyperparameters: 64-unit hidden ReLU MLP, Adam (<code>lr = 1e-3</code>), Smooth L1 (Huber) loss with gradient clipping (5.0), 40,000-transition replay buffer (<code>batch_size = 64</code>), Polyak soft target updates (&tau; = 0.01), &epsilon;-greedy decay (1.0 &rarr; 0.04 over 270 episodes), and best validation checkpointing across 9 fixed validation runs (seeds 9001&ndash;9003).</p>

<table>
  <thead>
    <tr>
      <th>Controller</th>
      <th>Origin / Role</th>
      <th>Architecture</th>
      <th>Bellman Target &amp; Discount</th>
      <th>Reward Design</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>FixedTime</strong></td>
      <td>Simple Baseline</td>
      <td>Static 25 s / 25 s timer</td>
      <td>None</td>
      <td>None</td>
    </tr>
    <tr>
      <td><strong>Q-Learning</strong></td>
      <td>Abdulhai et al. (2003)</td>
      <td>5D Q-Table (576 &times; 2, bin cap 9+)</td>
      <td>Tabular TD, &gamma;<sup>&Delta;t/5</sup> (600 ep)</td>
      <td>Same accrued wait + switch/starv.</td>
    </tr>
    <tr>
      <td><strong>IntelliLight</strong></td>
      <td>Wei et al. (KDD 2018)</td>
      <td>Vanilla DQN (10&rarr;64&rarr;64&rarr;2)</td>
      <td>Single-net max, fixed &gamma;=0.90</td>
      <td>&minus;(0.25L + 0.25D + 0.25W + 0.50C)</td>
    </tr>
    <tr>
      <td><strong>3DQN</strong></td>
      <td>Liang et al. (TVT 2019)</td>
      <td>Dueling Double DQN (V + A)</td>
      <td>Double-Q, fixed &gamma;=0.95</td>
      <td>(W<sub>t&minus;1</sub> &minus; W<sub>t</sub>) / 50.0</td>
    </tr>
    <tr class="highlight-row">
      <td><strong>SemiMDP-DDQN (Ours)</strong></td>
      <td>Proposed Method</td>
      <td>Double DQN (10&rarr;64&rarr;64&rarr;2)</td>
      <td>Double-Q, Semi-MDP &gamma;<sup>&Delta;t/5</sup></td>
      <td>&minus;accrued_wait/50 &minus; 0.5C &minus; starv.</td>
    </tr>
    <tr>
      <td><strong>DQN-Myopic</strong></td>
      <td>Diagnostic Ablation</td>
      <td>Double DQN (10&rarr;64&rarr;64&rarr;2)</td>
      <td>Myopic horizon (&gamma;=0.0)</td>
      <td>&minus;accrued_wait/50 (no switch/starv.)</td>
    </tr>
  </tbody>
</table>

<h2>4. Evaluation Plan &amp; Quantitative Targets</h2>
<p>We evaluate frozen greedy policies (&epsilon; = 0) across <strong>20 held-out paired seeds (1000&ndash;1019) &times; 5 scenarios = 600 ten-minute episodes</strong>, measuring <em>Average Waiting Time (s)</em>, <em>Worst-Case Wait (s)</em>, <em>Peak Queue</em>, <em>Clearance Rate (%)</em>, and <em>Phase Switches</em> across all spawned vehicles:</p>
<ul>
  <li><strong>Seen Training Regimes (New Seeds):</strong> (1) <code>balanced</code> (0.16 veh/s all 4 lanes), (2) <code>asymmetric</code> (0.34/0.30 N&ndash;S vs. 0.07 E&ndash;W), (3) <code>wave_shift</code> (N&ndash;S rush &rarr; E&ndash;W rush at 200 s &rarr; N&ndash;S rush at 400 s).</li>
  <li><strong>Unseen Out-of-Distribution Stress Tests:</strong> (4) <code>heavy_surge</code> (pulsed spikes up to 0.42/0.40 veh/s never seen in training) and (5) <code>oversaturated</code> (0.40 veh/s on all 4 lanes = 1.60 veh/s &gt; ~1.00 veh/s capacity, i.e., V/C &gt; 1).</li>
</ul>

<div class="callout">
  <strong>Pre-Specified Quantitative Targets:</strong>
  (<strong>T1</strong>) Reduce average wait time by <strong>&ge; 30%</strong> vs. <code>FixedTime</code> on <code>asymmetric</code> and <code>wave_shift</code>;
  (<strong>T2</strong>) Outperform <code>Q-Learning</code>, <code>IntelliLight</code>, and <code>3DQN</code> on unseen <code>heavy_surge</code>;
  (<strong>T3</strong>) Maintain <strong>&ge; 95% clearance</strong> with zero lane starvation (<code>max_wait &lt; 90 s</code>) across all 4 operational regimes.
</div>

<h2>5. Experimental Results &amp; Discussion</h2>

<h3>5.1 Training Convergence &amp; 20-Seed Quantitative Benchmark</h3>
<figure>
  <img src="{f1}" alt="Learning Curves" />
  <figcaption><strong>Figure 1:</strong> Training moving-average waiting time (left) and deterministic validation waiting time across 3 regimes &times; 3 seeds (right). All Deep RL agents converge smoothly within ~200&ndash;300 episodes; <code>SemiMDP-DDQN (Ours)</code> achieves the lowest validation wait (4.90 s) vs. <code>IntelliLight</code> (5.06 s), <code>3DQN</code> (5.08 s), and <code>Q-Learning</code> (5.26 s).</figcaption>
</figure>

<table>
  <thead>
    <tr>
      <th>Scenario (20 Paired Seeds)</th>
      <th>FixedTime (25s)</th>
      <th>Q-Learning (2003)</th>
      <th>IntelliLight (2018)</th>
      <th>3DQN (2019)</th>
      <th>SemiMDP-DDQN (Ours)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Balanced Normal</strong></td>
      <td>8.45 &plusmn; 0.60 s</td>
      <td>5.80 s (-31.3%)</td>
      <td>5.90 s (-30.2%)</td>
      <td>5.47 s (-35.3%)</td>
      <td class="best">5.42 &plusmn; 0.39 s (-35.9%)</td>
    </tr>
    <tr>
      <td><strong>Asymmetric Rush</strong></td>
      <td>23.20 &plusmn; 6.90 s</td>
      <td>4.69 s (-79.8%)</td>
      <td>4.73 s (-79.6%)</td>
      <td>4.60 s (-80.2%)</td>
      <td class="best">4.48 &plusmn; 0.50 s (-80.7%)</td>
    </tr>
    <tr>
      <td><strong>Dynamic Wave Shift</strong></td>
      <td>15.58 &plusmn; 2.17 s</td>
      <td>4.90 s (-68.6%)</td>
      <td>4.76 s (-69.4%)</td>
      <td class="best">4.71 s (-69.8%)</td>
      <td>4.76 &plusmn; 0.41 s (-69.4%)</td>
    </tr>
    <tr>
      <td><strong>Unseen Heavy Surge</strong></td>
      <td>19.56 &plusmn; 3.34 s</td>
      <td>15.15 s (-22.5%)</td>
      <td>11.89 s (-39.2%)</td>
      <td>15.13 s (-22.7%)</td>
      <td class="best">10.36 &plusmn; 2.22 s (-47.0%)</td>
    </tr>
    <tr class="highlight-row">
      <td><strong>4-Scenario Operational Mean</strong></td>
      <td>16.70 s</td>
      <td>7.64 s</td>
      <td>6.82 s</td>
      <td>7.48 s</td>
      <td class="best">6.26 s (#1 Overall)</td>
    </tr>
    <tr>
      <td><strong>Oversaturated (V/C &gt; 1)</strong></td>
      <td class="best">57.99 &plusmn; 9.18 s</td>
      <td>58.73 s (+1.3%)</td>
      <td class="bad">99.89 s (+72.3%)</td>
      <td class="bad">78.90 s (+36.1%)</td>
      <td class="bad">87.04 &plusmn; 15.68 s (+50.1%)</td>
    </tr>
  </tbody>
</table>

<p><strong>Target Assessment:</strong> All three targets were met or exceeded. (<strong>T1 Exceeded</strong>) <code>SemiMDP-DDQN</code> reduced waiting time by <strong>80.7%</strong> on <code>asymmetric</code> and <strong>69.4%</strong> on <code>wave_shift</code> (target: &ge; 30%). (<strong>T2 Exceeded</strong>) On unseen <code>heavy_surge</code>, <code>SemiMDP-DDQN</code> achieved <strong>10.36 s</strong> (96.3% clearance, 24.5 switches), beating <code>IntelliLight</code> (-12.9%), <code>3DQN</code> (-31.5%), and <code>Q-Learning</code> (-31.6%), and finishing <strong>#1 overall (6.26 s)</strong>. (<strong>T3 Achieved</strong>) Clearance remained <strong>95.4%&ndash;96.3%</strong> with worst-case wait <strong>25.9&ndash;53.3 s (&lt; 90 s)</strong> across all four operational scenarios.</p>

<figure>
  <img src="{f6}" alt="Head-to-Head Literature Matrix" style="max-width: 90%;" />
  <figcaption><strong>Figure 2:</strong> Head-to-head benchmark matrix (mean waiting time &amp; % change vs. <code>FixedTime</code>). <code>SemiMDP-DDQN (Ours)</code> wins 3 of 4 operational scenarios outright and dominates out-of-distribution generalization on <code>heavy_surge</code>.</figcaption>
</figure>

<figure>
  <img src="{f2}" alt="Operational Scenario Comparison" />
  <figcaption><strong>Figure 3:</strong> 20-seed mean waiting time with standard-deviation bars (left) and peak total queue buildup (right) across the four operational scenarios. <code>SemiMDP-DDQN</code> maintains the lowest peak queue under Asymmetric Rush (11.1 vs. 46.0 cars) and Unseen Heavy Surge (24.4 vs. 45.3 cars).</figcaption>
</figure>

<figure>
  <img src="{f3}" alt="Dynamic Wave Shift Queue Dynamics" />
  <figcaption><strong>Figure 4:</strong> Second-by-second queue adaptation on <code>wave_shift</code> (seed 1000). When dominant demand reverses at t = 200 s (N&ndash;S &rarr; E&ndash;W) and t = 400 s (E&ndash;W &rarr; N&ndash;S), <code>FixedTime</code> spikes to 35 stopped cars while <code>SemiMDP-DDQN</code> adapts immediately, holding queues near 2&ndash;8 cars.</figcaption>
</figure>

<h3>5.2 Side-by-Side Visual Verification (and Three.js 3D Prototype)</h3>
<p>To verify control behavior qualitatively and support live presentation, we also built a synchronized <strong>Three.js 3D City Intersection Prototype</strong> (<code>web_3d/</code>) playing back real 600 s rollouts and live neural-network Q-values (<code>Q(KEEP)</code> vs. <code>Q(SWITCH)</code>) at 60 FPS, alongside 2D HD comparison clips (<code>results/*.mp4</code>).</p>

<div class="two-col">
  <figure>
    <img src="{snap_asym}" alt="Asymmetric Rush Snapshot" />
    <figcaption><strong>Figure 5a (Success):</strong> <code>asymmetric</code> at t = 350 s. <code>FixedTime</code> backs up 27 red/orange cars on N&ndash;S (20.5 s wait) while <code>SemiMDP-DDQN</code> flows emerald green (4.2 s wait, +38 more cars cleared).</figcaption>
  </figure>
  <figure>
    <img src="{snap_over}" alt="Oversaturated Failure Snapshot" />
    <figcaption><strong>Figure 5b (Failure):</strong> <code>oversaturated</code> (V/C &gt; 1) at t = 480 s. <code>SemiMDP-DDQN</code> switches 43 times vs. <code>FixedTime</code>'s 17, losing green capacity to yellow clearance (316 vs. 455 cars cleared).</figcaption>
  </figure>
</div>

<h2>6. Failure &amp; Policy Interpretability Analysis</h2>

<figure>
  <img src="{f5}" alt="Policy Decision Boundary Heatmap" style="max-width: 96%;" />
  <figcaption><strong>Figure 6 (Why SemiMDP-DDQN Solves Gap 2):</strong> Learned Q-value advantage <code>Q(SWITCH) &minus; Q(KEEP)</code> across (Active Green Queue vs. Waiting Red Queue) at elapsed green = 15 s. <strong>Left:</strong> <code>SemiMDP-DDQN</code> carves a broad blue <code>KEEP GREEN</code> stability zone up to Waiting = 15 cars, preventing unnecessary switches. <strong>Right:</strong> <code>3DQN</code> (&Delta;W reward, no switch cost) shrinks <code>KEEP GREEN</code> below Waiting = 8 and displays a strong red <code>SWITCH</code> zone across high-queue states.</figcaption>
</figure>

<figure>
  <img src="{f4}" alt="Two-Panel Failure Analysis" />
  <figcaption><strong>Figure 7 (Where Models Fail &amp; Why):</strong> <strong>Left:</strong> On unseen <code>heavy_surge</code>, <code>DQN-Myopic</code> (&gamma; = 0) refuses to switch (10.5 switches &rarr; 97 s starvation), <code>Q-Learning</code> saturates its 9+ bin (15.15 s), and <code>3DQN</code> over-switches (39.3 switches &rarr; 15.13 s), whereas <code>SemiMDP-DDQN</code> holds 24.5 switches (10.36 s). <strong>Right:</strong> Under <code>oversaturated</code> demand (V/C &gt; 1), all three Deep RL models degrade below <code>FixedTime</code>.</figcaption>
</figure>

<div class="callout warn">
  <strong>Four Concrete Failure Mechanisms Verified Experimentally:</strong>
  <ol style="margin:4px 0 0 0;">
    <li><strong>Unpenalized Over-Switching (<code>3DQN</code> on <code>heavy_surge</code>):</strong> Lacking an explicit switch cost and Semi-MDP discount, <code>3DQN</code> executes <strong>39.3 switches</strong> (vs. our <strong>24.5</strong>), forfeiting ~44 s of extra yellow clearance and dropping clearance from 96.3% to 88.9%.</li>
    <li><strong>State-Discretization Bottleneck (<code>Q-Learning</code> on <code>heavy_surge</code>):</strong> Once queues exceed 9 vehicles, <code>Q-Learning</code>'s top bin saturates (10 vs. 28 cars map to the same table cell), inflating wait time to <strong>15.15 s</strong> (+46% over ours).</li>
    <li><strong>Myopic Horizon Failure (<code>DQN-Myopic</code>, &gamma; = 0):</strong> Ignoring future rewards makes the immediate 3 s yellow pause always appear costly, causing only <strong>10.5 switches</strong> and severe cross-street starvation (<strong>97.0 s</strong> max wait, <strong>27.36 s</strong> mean).</li>
    <li><strong>Out-of-Distribution Oversaturation (All Deep RL on V/C &gt; 1):</strong> When total arrivals (1.60 veh/s) permanently exceed capacity (~1.00 veh/s), both approaches saturate (&gt;25 cars) simultaneously, pushing all Deep RL policies into the red upper-right <code>SWITCH</code> corner of Figure 6 (<code>IntelliLight</code>: 60.6 switches / 99.89 s; <code>SemiMDP-DDQN</code>: 56.0 / 87.04 s; <code>3DQN</code>: 43.4 / 78.90 s) vs. <code>FixedTime</code> (21.0 switches / <strong>57.99 s</strong>).</li>
  </ol>
</div>

<h2>7. Conclusion, Limitations &amp; Future Work</h2>
<p><strong>Conclusion:</strong> By directly addressing tabular bin saturation (Gap 1), uniform-step MDP bias / unpenalized switching (Gap 2), and directional symmetry redundancy (Gap 3), <strong>SemiMDP-DDQN</strong> achieves the <strong>#1 lowest overall operational waiting time (6.26 s)</strong> and <strong>#1 unseen heavy-surge generalization (10.36 s, &minus;47.0% vs. <code>FixedTime</code>)</strong> against adapted <code>Q-Learning</code>, <code>IntelliLight</code>, and <code>3DQN</code> baselines across 600 paired test episodes.</p>

<p><strong>Key Limitations &amp; Future Work:</strong></p>
<ul>
  <li><strong>Oversaturation Capacity Guardrail:</strong> Adding a lightweight saturation detector that falls back to long fixed/Webster cycles whenever all four approaches saturate simultaneously (or including V/C &gt; 1 episodes during training) will directly eliminate the over-switching failure observed in Figure 7.</li>
  <li><strong>Discrete 5 s Extension Granularity:</strong> Because DQN requires discrete actions, green durations are multiples of 5 s; adopting continuous-action RL (e.g., PPO or SAC) would allow exact continuous green-time control.</li>
  <li><strong>Multi-Lane Turning, Network Scale &amp; Real Data:</strong> Extending from a 2-phase straight-through HCM simulator to 4-phase protected left/right turning lanes, multi-intersection arterial coordination in <strong>SUMO</strong>, noisy real-world loop/camera detectors, and recorded city traffic datasets (e.g., Bangkok or Jinan logs).</li>
</ul>

</body>
</html>"""


def build_slides_html() -> str:
    f1 = img_b64(RES / "fig1_learning_curves.png")
    f2 = img_b64(RES / "fig2_scenario_comparison.png")
    f3 = img_b64(RES / "fig3_wave_shift_dynamics.png")
    f4 = img_b64(RES / "fig4_failure_analysis.png")
    f5 = img_b64(RES / "fig5_policy_heatmap.png")
    f6 = img_b64(RES / "fig6_literature_matrix.png")
    snap_asym = img_b64(RES / "demo_snapshot_asymmetric.png")
    snap_wave = img_b64(RES / "demo_snapshot_wave_shift.png")
    snap_over = img_b64(RES / "demo_snapshot_oversaturated.png")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>SemiMDP-DDQN — AML 10-Minute Presentation Slides</title>
<style>
  @page {{
    size: 13.333in 7.5in;
    margin: 0;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: Arial, Helvetica, sans-serif;
    background: #0f172a;
    color: #0f172a;
  }}
  .slide {{
    width: 13.333in;
    height: 7.5in;
    position: relative;
    overflow: hidden;
    page-break-after: always;
    background: #ffffff;
    display: flex;
    flex-direction: column;
    padding: 0.48in 0.62in 0.42in 0.62in;
  }}
  .slide:last-child {{ page-break-after: auto; }}
  .slide.dark {{
    background: linear-gradient(135deg, #070d1a 0%, #0f172a 55%, #064e3b 100%);
    color: #ffffff;
  }}
  .hdr {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    border-bottom: 3px solid #10b981;
    padding-bottom: 8px;
    margin-bottom: 18px;
  }}
  .hdr h2 {{
    font-size: 25pt;
    font-weight: 800;
    color: #0f172a;
    letter-spacing: -0.3px;
  }}
  .hdr .tag {{
    font-size: 11pt;
    font-weight: 700;
    color: #047857;
    background: #ecfdf5;
    border: 1px solid #a7f3d0;
    padding: 4px 12px;
    border-radius: 999px;
  }}
  .ftr {{
    position: absolute;
    bottom: 0.22in;
    left: 0.62in;
    right: 0.62in;
    display: flex;
    justify-content: space-between;
    font-size: 9.5pt;
    color: #64748b;
  }}
  .slide.dark .ftr {{ color: #94a3b8; }}
  .content {{
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }}
  .grid-2 {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 22px;
    align-items: center;
  }}
  .grid-3 {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 18px;
  }}
  .card {{
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-top: 4px solid #0284c7;
    border-radius: 12px;
    padding: 16px 18px;
  }}
  .card.emerald {{
    background: #ecfdf5;
    border-color: #a7f3d0;
    border-top-color: #10b981;
  }}
  .card.red {{
    background: #fef2f2;
    border-color: #fecaca;
    border-top-color: #dc2626;
  }}
  .card h3 {{
    font-size: 14.5pt;
    margin-bottom: 8px;
    color: #0f172a;
  }}
  .card p, .card li {{
    font-size: 11.8pt;
    line-height: 1.42;
    color: #334155;
  }}
  ul {{ padding-left: 20px; }}
  li {{ margin-bottom: 6px; }}
  .kpi-row {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 14px;
    margin-bottom: 14px;
  }}
  .kpi {{
    background: #0f172a;
    color: #ffffff;
    border-radius: 10px;
    padding: 12px 14px;
    text-align: center;
  }}
  .kpi .num {{
    font-size: 24pt;
    font-weight: 800;
    color: #34d399;
  }}
  .kpi .lbl {{
    font-size: 9.8pt;
    color: #cbd5e1;
    margin-top: 2px;
  }}
  .eq {{
    background: #f1f5f9;
    border: 1.5px solid #94a3b8;
    border-radius: 10px;
    padding: 12px 16px;
    font-family: "Times New Roman", Times, serif;
    font-size: 14pt;
    text-align: center;
    margin: 10px 0;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 10.8pt;
  }}
  th {{
    background: #0f172a;
    color: #ffffff;
    padding: 8px 10px;
    text-align: left;
  }}
  td {{
    padding: 8px 10px;
    border-bottom: 1px solid #e2e8f0;
  }}
  tr:nth-child(even) {{ background: #f8fafc; }}
  tr.ours {{ background: #ecfdf5 !important; font-weight: 700; }}
  .img-fit {{
    width: 100%;
    max-height: 5.15in;
    object-fit: contain;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
  }}
  .note-bar {{
    background: #eff6ff;
    border-left: 4px solid #2563eb;
    padding: 10px 14px;
    border-radius: 0 8px 8px 0;
    font-size: 11.2pt;
    color: #1e3a8a;
    margin-top: 12px;
  }}
  code {{
    font-family: Arial, Helvetica, sans-serif;
    font-weight: 700;
    background: transparent;
    padding: 0;
    font-size: inherit;
  }}
</style>
</head>
<body>

<!-- SLIDE 1: TITLE -->
<section class="slide dark">
  <div style="margin:auto 0;">
    <div style="font-size:12pt;font-weight:700;letter-spacing:2px;color:#34d399;text-transform:uppercase;margin-bottom:14px;">
      Applied Machine Learning (AML) &bull; Final Course Project
    </div>
    <h1 style="font-size:38pt;line-height:1.15;font-weight:800;margin-bottom:18px;max-width:11.2in;">
      SemiMDP-DDQN: Addressing Variable-Duration Over-Switching in Adaptive Traffic Signal Control
    </h1>
    <p style="font-size:16pt;color:#cbd5e1;max-width:10in;line-height:1.45;margin-bottom:34px;">
      A controlled 20-seed Reinforcement Learning study comparing FixedTime, Q-Learning (2003), IntelliLight (2018), 3DQN (2019), and SemiMDP-DDQN (Ours) with an interactive Three.js 3D prototype.
    </p>
    <div style="display:flex;gap:28px;font-size:12.5pt;color:#94a3b8;">
      <span><strong style="color:#ffffff;">Course:</strong> Applied Machine Learning (KMUTT)</span>
      <span><strong style="color:#ffffff;">Format:</strong> Individual Research Project</span>
      <span><strong style="color:#ffffff;">Date:</strong> December 2026</span>
    </div>
  </div>
  <div class="ftr"><span>SmartTrafficRL &bull; SemiMDP-DDQN</span><span>Slide 1 / 12 &bull; 0:00&ndash;0:20</span></div>
</section>

<!-- SLIDE 2: PROBLEM & RESEARCH GAPS -->
<section class="slide">
  <div class="hdr"><h2>1. Problem Statement &amp; Research Gaps</h2><span class="tag">Motivation &amp; Novelty</span></div>
  <div class="content">
    <p style="font-size:13.5pt;margin-bottom:16px;color:#1e293b;">
      <strong>Practical Problem:</strong> Pre-timed traffic signals (<code>FixedTime</code> 25s/25s) cannot adapt to directional rush hours or sudden demand shifts, wasting green capacity on empty lanes. <strong>System Output:</strong> Real-time binary phase action <code>KEEP (+5s)</code> vs. <code>SWITCH (3s yellow + 5s green)</code>.
    </p>
    <div class="grid-3">
      <div class="card red">
        <h3>Gap 1: Bin Saturation</h3>
        <p>Tabular <code>Q-Learning</code> (Abdulhai 2003) buckets queues at <strong>9+ cars</strong> — going blind to severe imbalances (10 vs. 28 cars) during surges.</p>
      </div>
      <div class="card red">
        <h3>Gap 2: Uniform-Step Bias</h3>
        <p><code>KEEP</code> (5 s) &ne; <code>SWITCH</code> (8 s). Fixed-&gamma; updates &amp; unpenalized &Delta;W rewards (<code>3DQN</code>) underestimate 3 s yellow loss &rarr; <strong>over-switching</strong> on unseen surges.</p>
      </div>
      <div class="card emerald">
        <h3>Our Fix: SemiMDP-DDQN</h3>
        <ul>
          <li><strong>10D Canonical State</strong> (curr vs. opp symmetry)</li>
          <li><strong>Exact Semi-MDP &gamma;<sup>&Delta;t/5</sup></strong> discounting</li>
          <li><strong>Accrued delay + switch &amp; starvation</strong> penalties + Double-Q</li>
        </ul>
      </div>
    </div>
    <div class="note-bar">
      <strong>Core Research Question:</strong> Does explicitly modeling variable switch duration (&Delta;t &isin; {{5s, 8s}}) and switching cost improve out-of-distribution generalization over prior Deep RL traffic baselines?
    </div>
  </div>
  <div class="ftr"><span>SmartTrafficRL &bull; Problem &amp; Gaps</span><span>Slide 2 / 12 &bull; 0:20&ndash;1:15</span></div>
</section>

<!-- SLIDE 3: LITERATURE REVIEW -->
<section class="slide">
  <div class="hdr"><h2>2. Related Work (8 Peer-Reviewed Papers)</h2><span class="tag">Literature Review</span></div>
  <div class="content">
    <table>
      <thead>
        <tr><th style="width:24%;">Paper / Venue</th><th style="width:22%;">Core Contribution</th><th style="width:54%;">Connection to Our Study</th></tr>
      </thead>
      <tbody>
        <tr><td><strong>Watkins &amp; Dayan (1992)</strong><br/><em>Machine Learning</em></td><td>Tabular Q-Learning</td><td>Foundation of off-policy temporal-difference control.</td></tr>
        <tr><td><strong>Abdulhai et al. (2003)</strong><br/><em>J. Transp. Eng.</em></td><td>Traffic <code>Q-Learning</code></td><td><strong>Adapted Baseline #1:</strong> Discretized 2-phase intersection Q-table.</td></tr>
        <tr><td><strong>Varaiya (2013)</strong><br/><em>Transp. Res. Part C</em></td><td>Max-Pressure Control</td><td>Proves queue-pressure balancing maximizes unsaturated throughput.</td></tr>
        <tr><td><strong>Mnih et al. (2015)</strong><br/><em>Nature</em></td><td>Deep Q-Network (DQN)</td><td>Neural Q-approximation + Replay Buffer + Target Network.</td></tr>
        <tr><td><strong>van Hasselt et al. (2016)</strong><br/><em>AAAI</em></td><td>Double DQN</td><td>Decouples action selection &amp; evaluation &rarr; stops Q overestimation.</td></tr>
        <tr><td><strong>Van der Pol &amp; Oliehoek (2016)</strong><br/><em>NeurIPS Workshop</em></td><td>Continuous-State Traffic DQN</td><td>Continuous intersection features + composite delay/switch reward.</td></tr>
        <tr><td><strong>Wei et al. (2018)</strong><br/><em>ACM SIGKDD</em></td><td><code>IntelliLight</code></td><td><strong>Adapted Baseline #2:</strong> Binary KEEP/SWITCH + weighted L/D/W/C Vanilla DQN.</td></tr>
        <tr><td><strong>Liang et al. (2019)</strong><br/><em>IEEE TVT</em></td><td><code>3DQN</code> (Double Dueling)</td><td><strong>Adapted Baseline #3:</strong> Cycle duration adjustments + &Delta;W reward (adapted to keep/switch).</td></tr>
      </tbody>
    </table>
  </div>
  <div class="ftr"><span>SmartTrafficRL &bull; Literature</span><span>Slide 3 / 12 &bull; 1:15&ndash;2:30</span></div>
</section>

<!-- SLIDE 4: SIMULATOR & FAIR EVALUATION PROTOCOL -->
<section class="slide">
  <div class="hdr"><h2>3. HCM Simulator &amp; Fair Evaluation Protocol</h2><span class="tag">Sound Evaluation</span></div>
  <div class="content">
    <div class="grid-2">
      <div class="card">
        <h3>4-Way HCM Physics Engine</h3>
        <ul>
          <li><strong>200 m lanes, 0.5 s physics sub-steps</strong> with realistic acceleration (2.2 m/s&sup2;) &amp; braking (4.5 m/s&sup2;).</li>
          <li><strong>HCM 1.6 s Desired Headway:</strong> Measured 0.60 veh/s/lane steady discharge (~1.00 veh/s effective capacity after start-up &amp; yellow).</li>
          <li><strong>Paired CRN (20 Held-Out Seeds 1000&ndash;1019):</strong> Identical pre-generated car arrivals across every controller.</li>
          <li><strong>Overflow Entry Buffer:</strong> Zero car dropping — waiting time stays 100% honest even at V/C &gt; 1.</li>
        </ul>
      </div>
      <div class="card emerald">
        <h3>5 Test Scenarios &amp; 3 Targets</h3>
        <ul>
          <li><strong>Seen Regimes (New Seeds):</strong> <code>balanced</code>, <code>asymmetric</code> rush, <code>wave_shift</code> (mid-episode reversal).</li>
          <li><strong>Unseen OOD Tests:</strong> <code>heavy_surge</code> (intense spikes) &amp; <code>oversaturated</code> (1.60 veh/s &gt; capacity, V/C &gt; 1).</li>
          <li><strong>Target 1:</strong> &ge; 30% wait reduction vs. <code>FixedTime</code> on rush &amp; wave-shift.</li>
          <li><strong>Target 2:</strong> Beat <code>Q-Learning</code>, <code>IntelliLight</code> &amp; <code>3DQN</code> on unseen <code>heavy_surge</code>.</li>
          <li><strong>Target 3:</strong> &ge; 95% clearance &amp; <code>max_wait &lt; 90 s</code>.</li>
        </ul>
      </div>
    </div>
    <div class="note-bar">
      <strong>Controlled Adaptation Scope:</strong> Original <code>3DQN</code> and real-world <code>IntelliLight</code> also modeled 4-phase turning lanes in SUMO; we adapted their core RL algorithms &amp; rewards onto a unified 2-phase HCM benchmark with identical 10D inputs &amp; 450-episode budgets for a strictly fair algorithmic comparison.
    </div>
  </div>
  <div class="ftr"><span>SmartTrafficRL &bull; Environment &amp; Evaluation</span><span>Slide 4 / 12 &bull; 2:30&ndash;3:30</span></div>
</section>

<!-- SLIDE 5: PROPOSED METHOD (SemiMDP-DDQN) -->
<section class="slide">
  <div class="hdr"><h2>4. Proposed Method: SemiMDP-DDQN</h2><span class="tag">Methodology</span></div>
  <div class="content">
    <div class="grid-2" style="margin-bottom:10px;">
      <div class="card">
        <h3>Canonical 10D State (Symmetry Folding)</h3>
        <p style="margin-bottom:6px;">Relative to <strong>current green (curr)</strong> vs. <strong>red (opp)</strong> approaches:</p>
        <ul>
          <li><code>curr / opp</code> stopped queues &amp; approaching counts</li>
          <li><code>curr / opp</code> max wait &amp; cumulative wait</li>
          <li><code>elapsed_green</code> &amp; signed <code>queue_diff</code></li>
        </ul>
      </div>
      <div class="card emerald">
        <h3>Why Semi-MDP + Double-Q?</h3>
        <ul>
          <li><code>KEEP</code> = 5 s (&gamma;<sup>1.0</sup>=0.95) vs. <code>SWITCH</code> = 8 s (&gamma;<sup>1.6</sup>=0.921).</li>
          <li>Exact accrued waiting time: &Sigma;<sub>&tau;</sub> q(&tau;) = &Sigma;<sub>i</sub> &Delta;wait<sub>i</sub>.</li>
          <li>Double-Q stops overestimation; Polyak &tau;=0.01 + Smooth L1 + 40k replay stabilize training.</li>
        </ul>
      </div>
    </div>
    <div class="eq">
      r<sub>k</sub> = &minus;(accrued_wait<sub>k</sub> / 50) &minus; 0.5 &middot; <strong>1</strong>[switched] &minus; 0.05 &middot; max(0, max_wait &minus; 60)
      &nbsp;&nbsp;|&nbsp;&nbsp;
      y<sub>k</sub> = r<sub>k</sub> + (1&minus;d)&gamma;<sup>&Delta;t/5</sup> Q<sub>&theta;&minus;</sub>(s', argmax<sub>a'</sub> Q<sub>&theta;</sub>(s', a'))
    </div>
    <table style="margin-top:6px;">
      <thead>
        <tr><th>Model</th><th>Network</th><th>Target &amp; Discount</th><th>Reward Formula</th></tr>
      </thead>
      <tbody>
        <tr><td><strong>IntelliLight</strong> (Wei 2018)</td><td>MLP (10&rarr;64&rarr;64&rarr;2)</td><td>Vanilla DQN, fixed &gamma;=0.90</td><td>&minus;(0.25L + 0.25D + 0.25W + 0.50C)</td></tr>
        <tr><td><strong>3DQN</strong> (Liang 2019)</td><td>Dueling MLP (V + A)</td><td>Double DQN, fixed &gamma;=0.95</td><td>(W<sub>t&minus;1</sub> &minus; W<sub>t</sub>) / 50</td></tr>
        <tr class="ours"><td><strong>SemiMDP-DDQN (Ours)</strong></td><td>MLP (10&rarr;64&rarr;64&rarr;2)</td><td>Double DQN, Semi-MDP &gamma;<sup>&Delta;t/5</sup></td><td>&minus;accrued_wait/50 &minus; 0.5C &minus; starv.</td></tr>
      </tbody>
    </table>
  </div>
  <div class="ftr"><span>SmartTrafficRL &bull; Methodology</span><span>Slide 5 / 12 &bull; 3:30&ndash;4:30</span></div>
</section>

<!-- SLIDE 6: LIVE 3D PROTOTYPE & VISUAL DEMO -->
<section class="slide">
  <div class="hdr"><h2>5. Live Demo: Three.js 3D Prototype &amp; Visual Runs</h2><span class="tag">Interactive 3D Demo</span></div>
  <div class="content">
    <div class="grid-2">
      <div style="text-align:center;">
        <img src="{snap_asym}" style="width:100%;border-radius:8px;border:1px solid #cbd5e1;" />
        <p style="font-size:10.5pt;color:#475569;margin-top:6px;"><strong>Asymmetric Rush (t=350s):</strong> FixedTime clogs N&ndash;S solid red (20.5s) vs. SemiMDP-DDQN emerald green (4.2s).</p>
      </div>
      <div style="text-align:center;">
        <img src="{snap_wave}" style="width:100%;border-radius:8px;border:1px solid #cbd5e1;" />
        <p style="font-size:10.5pt;color:#475569;margin-top:6px;"><strong>Dynamic Wave Shift (t=340s):</strong> FixedTime holds N&ndash;S green on an empty road (17.4s) while SemiMDP-DDQN clears E&ndash;W (3.6s).</p>
      </div>
    </div>
    <div class="note-bar" style="margin-top:14px;">
      <strong>Three.js 3D City Prototype (<code>./run_3d.sh &rarr; http://localhost:8765</code>):</strong> Synchronized dual-viewport 60 FPS WebGL city replaying real trained PyTorch checkpoints with live <code>Q(KEEP)</code> vs. <code>Q(SWITCH)</code> bars, Day/Night lighting, Wait-Time Heatmap, and camera presets. <em>[Switch to live 3D screen recording here!]</em>
    </div>
  </div>
  <div class="ftr"><span>SmartTrafficRL &bull; Live Demo</span><span>Slide 6 / 12 &bull; 4:30&ndash;5:45</span></div>
</section>

<!-- SLIDE 7: LEARNING CURVES & TARGET SCORECARD -->
<section class="slide">
  <div class="hdr"><h2>6. Training Convergence &amp; Target Assessment</h2><span class="tag">Performance vs. Targets</span></div>
  <div class="content">
    <div class="kpi-row">
      <div class="kpi"><div class="num">&minus;80.7%</div><div class="lbl">Asymmetric Wait (T1: &ge;30% &#10003;)</div></div>
      <div class="kpi"><div class="num">&minus;69.4%</div><div class="lbl">Wave-Shift Wait (T1: &ge;30% &#10003;)</div></div>
      <div class="kpi"><div class="num">10.36 s</div><div class="lbl">#1 Unseen Heavy Surge (T2 &#10003;)</div></div>
      <div class="kpi"><div class="num">95.4&ndash;96.3%</div><div class="lbl">Clearance &amp; MaxWait &lt;54s (T3 &#10003;)</div></div>
    </div>
    <div style="text-align:center;">
      <img src="{f1}" class="img-fit" style="max-height:4.25in;" />
    </div>
  </div>
  <div class="ftr"><span>SmartTrafficRL &bull; Convergence &amp; Targets</span><span>Slide 7 / 12 &bull; 5:45&ndash;6:30</span></div>
</section>

<!-- SLIDE 8: HEAD-TO-HEAD LITERATURE MATRIX -->
<section class="slide">
  <div class="hdr"><h2>7. Head-to-Head Results Across All 5 Scenarios (20 Seeds)</h2><span class="tag">Core Benchmark</span></div>
  <div class="content" style="align-items:center;">
    <img src="{f6}" class="img-fit" style="max-height:4.75in;" />
    <div class="note-bar" style="width:100%;">
      <strong>Takeaway:</strong> <code>SemiMDP-DDQN (Ours)</code> ranks <strong>#1 overall across operational scenarios (6.26 s mean)</strong> vs. <code>IntelliLight</code> (6.82 s), <code>3DQN</code> (7.48 s), <code>Q-Learning</code> (7.64 s), and <code>FixedTime</code> (16.70 s) — winning by the widest margin on unseen <code>heavy_surge</code> (<strong>&minus;31.5% vs. 3DQN</strong>, <strong>&minus;12.9% vs. IntelliLight</strong>).
    </div>
  </div>
  <div class="ftr"><span>SmartTrafficRL &bull; Summary Matrix</span><span>Slide 8 / 12 &bull; 6:30&ndash;7:15</span></div>
</section>

<!-- SLIDE 9: OPERATIONAL SCENARIOS & WAVE-SHIFT DYNAMICS -->
<section class="slide">
  <div class="hdr"><h2>8. Queue Reduction &amp; Real-Time Wave Adaptation</h2><span class="tag">Detailed Metrics</span></div>
  <div class="content">
    <div class="grid-2">
      <div style="text-align:center;">
        <img src="{f2}" style="width:100%;max-height:4.7in;object-fit:contain;border:1px solid #e2e8f0;border-radius:8px;" />
        <p style="font-size:10.5pt;color:#475569;margin-top:6px;">Lowest average wait &amp; lowest peak queue buildup across 20 seeds.</p>
      </div>
      <div style="text-align:center;">
        <img src="{f3}" style="width:100%;max-height:4.7in;object-fit:contain;border:1px solid #e2e8f0;border-radius:8px;" />
        <p style="font-size:10.5pt;color:#475569;margin-top:6px;">Immediate tracking of sudden demand shifts at t=200s &amp; t=400s.</p>
      </div>
    </div>
  </div>
  <div class="ftr"><span>SmartTrafficRL &bull; Dynamics</span><span>Slide 9 / 12 &bull; 7:15&ndash;7:50</span></div>
</section>

<!-- SLIDE 10: POLICY INTERPRETABILITY (WHY OUR SOLUTION WORKS) -->
<section class="slide">
  <div class="hdr"><h2>9. Why SemiMDP-DDQN Solves Gap 2: Inside the Policy</h2><span class="tag">Interpretability Analysis</span></div>
  <div class="content" style="align-items:center;">
    <img src="{f5}" class="img-fit" style="max-height:4.65in;" />
    <div class="note-bar" style="width:100%;">
      <strong>Mechanism Revealed:</strong> <code>SemiMDP-DDQN</code> learns a wide blue <code>KEEP GREEN</code> stability zone (up to Waiting=15), executing only <strong>24.5 switches</strong> on <code>heavy_surge</code> (96.3% clearance). <code>3DQN</code> lacks switch/Semi-MDP cost &rarr; narrower KEEP zone &rarr; <strong>39.3 switches</strong> (88.9% clearance, +46% higher wait).
    </div>
  </div>
  <div class="ftr"><span>SmartTrafficRL &bull; Policy Boundary</span><span>Slide 10 / 12 &bull; 7:50&ndash;8:35</span></div>
</section>

<!-- SLIDE 11: FAILURE ANALYSIS -->
<section class="slide">
  <div class="hdr"><h2>10. Failure Analysis: Where RL Fails &amp; Why</h2><span class="tag">Failure Modes</span></div>
  <div class="content">
    <img src="{f4}" class="img-fit" style="max-height:3.85in;margin-bottom:10px;" />
    <div class="grid-3">
      <div class="card red" style="padding:10px 12px;">
        <h3 style="font-size:12pt;">1. Myopic Horizon (&gamma;=0)</h3>
        <p style="font-size:10.2pt;"><code>DQN-Myopic</code> avoids the 3 s yellow pause &rarr; only <strong>10.5 switches</strong> &rarr; cross-street starves to <strong>97 s max wait</strong> (27.36 s avg).</p>
      </div>
      <div class="card red" style="padding:10px 12px;">
        <h3 style="font-size:12pt;">2. Tabular Bin Cap (9+)</h3>
        <p style="font-size:10.2pt;"><code>Q-Learning</code> collapses 10 and 28 waiting cars into bin 3 during <code>heavy_surge</code> &rarr; degrades to <strong>15.15 s</strong> (+46% vs. ours).</p>
      </div>
      <div class="card red" style="padding:10px 12px;">
        <h3 style="font-size:12pt;">3. Oversaturated (V/C &gt; 1)</h3>
        <p style="font-size:10.2pt;">All 3 Deep RL models hit the upper-right red <code>SWITCH</code> corner simultaneously (43&ndash;61 switches) &rarr; lose to <code>FixedTime</code> (<strong>57.99 s</strong>).</p>
      </div>
    </div>
  </div>
  <div class="ftr"><span>SmartTrafficRL &bull; Failure Analysis</span><span>Slide 11 / 12 &bull; 8:35&ndash;9:20</span></div>
</section>

<!-- SLIDE 12: CONCLUSION, LIMITATIONS & FUTURE WORK -->
<section class="slide">
  <div class="hdr"><h2>11. Conclusion, Limitations &amp; Future Work</h2><span class="tag">Wrap-Up</span></div>
  <div class="content">
    <div class="grid-2">
      <div class="card emerald">
        <h3>Key Conclusions</h3>
        <ul>
          <li><strong>Gaps 1&ndash;3 Solved:</strong> Canonical 10D state + Semi-MDP &gamma;<sup>&Delta;t/5</sup> + accrued-delay &amp; switch shaping prevent surge over-switching.</li>
          <li><strong>All 3 Targets Exceeded:</strong> &minus;80.7% on rush hour, &minus;69.4% on wave shift, <strong>#1 unseen surge (10.36 s)</strong>, and <strong>#1 overall mean (6.26 s)</strong>.</li>
          <li><strong>Transparent &amp; Interactive:</strong> Verified across 600 paired CRN episodes, policy heatmaps, and a live 3D Three.js prototype.</li>
        </ul>
      </div>
      <div class="card">
        <h3>Limitations &amp; Future Work</h3>
        <ul>
          <li><strong>Oversaturation Guardrail:</strong> Detect V/C &gt; 1 saturation and fall back to long fixed/Webster cycles (or include V/C &gt; 1 in training).</li>
          <li><strong>Continuous Green Durations:</strong> Move beyond 5 s discrete steps using continuous-action RL (PPO / SAC).</li>
          <li><strong>Multi-Lane Turning &amp; SUMO:</strong> Extend to 4-phase left/right turns, coordinated multi-intersection corridors, noisy sensors, and real Bangkok/Jinan traffic logs.</li>
        </ul>
      </div>
    </div>
    <div style="text-align:center;margin-top:24px;font-size:16pt;font-weight:700;color:#0f172a;">
      Thank You! &mdash; Questions &amp; Live 3D Demo Available
    </div>
  </div>
  <div class="ftr"><span>SmartTrafficRL &bull; Conclusion</span><span>Slide 12 / 12 &bull; 9:20&ndash;10:00</span></div>
</section>

</body>
</html>"""


def render_pdf(html_path: Path, pdf_path: Path) -> int:
    profile_dir = Path("/tmp/chrome_pdf_profile")
    profile_dir.mkdir(parents=True, exist_ok=True)
    cmd = [
        CHROME,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--disable-crash-reporter",
        f"--user-data-dir={profile_dir}",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        html_path.as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0 or not pdf_path.exists():
        raise RuntimeError(f"Chrome PDF export failed ({res.returncode}): {res.stderr}")
    reader = PdfReader(str(pdf_path))
    return len(reader.pages)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)

    report_html = OUT / "_report.html"
    report_pdf = OUT / "AML_Project_Proposal_Report.pdf"
    report_html.write_text(build_report_html(), encoding="utf-8")
    n_rep = render_pdf(report_html, report_pdf)
    print(f"Generated Report PDF: {report_pdf} ({n_rep} pages, limit <= 10)")

    slides_html = OUT / "_slides.html"
    slides_pdf = OUT / "AML_Project_Presentation_Slides.pdf"
    slides_html.write_text(build_slides_html(), encoding="utf-8")
    n_sld = render_pdf(slides_html, slides_pdf)
    print(f"Generated Slides PDF: {slides_pdf} ({n_sld} slides)")

    # Clean up temporary intermediate HTML files
    report_html.unlink(missing_ok=True)
    slides_html.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
