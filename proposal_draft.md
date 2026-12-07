# SemiMDP-DDQN: Addressing Variable-Duration Over-Switching in Adaptive Traffic Signal Control
**AML Course Project Proposal & Final Results Report**
*(Aligned with `aml_project_grading.pdf` — Individual Work)*

---

## 1. Problem Statement & Research Gap

### 1.1 Practical Urban Traffic Problem
Conventional pre-timed traffic signals (`FixedTime`, e.g., static 25 s N–S / 25 s E–W cycles) cannot adapt to directional rush hours or sudden mid-day shifts in traffic flow. As a result, green phases are wasted on empty lanes while long vehicle queues accumulate on perpendicular approaches, inflating commuter delay, fuel consumption, and emissions.

### 1.2 Specific Gaps in Existing Traffic RL Work
Although reinforcement learning (RL) has been widely explored for adaptive traffic signal control, prior methods exhibit **three distinct methodological gaps** when deployed beyond stationary moderate traffic:
1. **Gap 1 — State-Discretization Saturation in Tabular RL (`Q-Learning`, Abdulhai et al., 2003):** Tabular Q-tables require coarse binning of continuous sensor counts (e.g., collapsing all queues $\ge 9$ cars into a single state bucket), blinding the controller to severe queue imbalances during intense spikes.
2. **Gap 2 — Uniform-Step MDP Bias & Unpenalized Switching in Prior Deep RL (`IntelliLight`, Wei et al., 2018; `3DQN`, Liang et al., 2019):** At real intersections, keeping the current green light (`KEEP`, 5 s) and changing phases (`SWITCH`, 3 s yellow clearance + 5 s minimum new green = 8 s) have **unequal durations**, and every switch forfeits 3 s of discharge capacity. Treating both actions with uniform fixed-step discounting ($\gamma$) or using pure waiting-time difference rewards ($\Delta W$ without explicit switching cost, as in `3DQN`) underestimates switching overhead — triggering **excessive phase switching** and degraded throughput under unseen heavy traffic surges.
3. **Gap 3 — Directional Symmetry Redundancy:** Feeding raw N/S/E/W lane counts forces neural networks to learn identical signal physics twice across orthogonal directions, wasting training episodes and risking directional bias.

### 1.3 Proposed Solution & System Output
To close these gaps directly (rather than replicating existing architectures), we propose **`SemiMDP-DDQN`**, which integrates three targeted design choices:
* **Canonical 10D Active-vs-Opposite State:** Encodes queues, approaching vehicles, waiting times, elapsed green, and pressure relative to the *currently green* vs. *currently red* approaches — exploiting 90° symmetry while preserving continuous precision up to extreme surges.
* **Exact Semi-MDP Variable-Step Discounting ($\gamma_{\text{eff}} = \gamma^{\Delta t / 5}$):** Properly weights 5 s `KEEP` transitions ($\gamma^{1.0}$) against 8 s `SWITCH` transitions ($\gamma^{1.6}$).
* **Accrued Vehicle-Second Delay + Explicit Switch & Starvation Shaping with Double Q-Learning:** Charges exact cumulative waiting vehicle-seconds accrued over the full macro-step (including all 3 s of yellow clearance), plus switch (`-0.5`) and anti-starvation (`>60 s`) penalties, stabilized via Double Q-learning targets.

**System Output:** At every decision point, the controller reads the 10D continuous intersection state and outputs a binary signal action: `0 = KEEP` (+5 s active green) or `1 = SWITCH` (3 s yellow + 5 s perpendicular green), bounded by a hard `MAX_GREEN = 60 s` anti-starvation guard.

---

## 2. Related Work (8 Peer-Reviewed Citations)

1. **Watkins, C. J. C. H., & Dayan, P. (1992).** *Q-learning.* Machine Learning, 8(3–4), 279–292. DOI: 10.1007/BF00992698. — Introduces model-free temporal-difference control via tabular Q-value iteration.
2. **Abdulhai, B., Pringle, R., & Karakoulas, G. J. (2003).** *Reinforcement learning for true adaptive traffic signal control.* Journal of Transportation Engineering, 129(3), 278–285. DOI: 10.1061/(ASCE)0733-947X(2003)129:3(278). — Classic isolated-intersection traffic RL milestone using discretized Q-tables under variable Poisson arrivals (**adapted as our `Q-Learning` baseline**).
3. **Varaiya, P. (2013).** *Max pressure control of a network of signalized intersections.* Transportation Research Part C, 36, 177–195. DOI: 10.1016/j.trc.2013.08.014. — Proves queue-pressure balancing maximizes throughput under unsaturated demand.
4. **Mnih, V., Kavukcuoglu, K., Silver, D., et al. (2015).** *Human-level control through deep reinforcement learning.* Nature, 518(7540), 529–533. DOI: 10.1038/nature14236. — Introduces Deep Q-Networks (DQN) with experience replay and target networks.
5. **van Hasselt, H., Guez, A., & Silver, D. (2016).** *Deep reinforcement learning with double Q-learning.* AAAI, 30(1), arXiv:1509.06461. — Decouples action selection (online network) from evaluation (target network) to eliminate Q-value overestimation.
6. **Van der Pol, E., & Oliehoek, F. A. (2016).** *Coordinated deep reinforcement learners for traffic light control.* NeurIPS Workshop on Learning, Inference and Control of Multi-Agent Systems. — Early DQN traffic signal control combining continuous features with composite delay and switching rewards.
7. **Wei, H., Zheng, G., Yao, H., & Li, Z. (2018).** *IntelliLight: A reinforcement learning approach for intelligent traffic light control.* ACM SIGKDD (KDD), 2496–2505. DOI: 10.1145/3219819.3220096. — Vanilla DQN using binary `KEEP`/`SWITCH` actions and a weighted queue/delay/wait/switch reward (**core algorithm & reward adapted as `IntelliLight`**).
8. **Liang, X., Du, X., Wang, G., & Han, Z. (2019).** *A deep reinforcement learning network for traffic light cycle control.* IEEE Transactions on Vehicular Technology, 68(2), 1243–1253. DOI: 10.1109/TVT.2018.2890726 (arXiv:1803.11115). — Double Dueling Deep Q-Network (`3DQN`) trained with consecutive waiting-time difference reward $r_t = W_{t-1} - W_t$ (**core architecture & reward adapted as `3DQN`**).

---

## 3. Methodology

### 3.1 Deterministic HCM-Calibrated Simulator & Controlled Scope
We built a deterministic 4-way signalized intersection simulator (`env/traffic_env.py`) with 200 m approach lanes, 0.5 s kinematic physics sub-steps (`max_speed = 12 m/s`, `accel = 2.2 m/s²`, `decel = 4.5 m/s²`), and a Highway Capacity Manual (HCM)-calibrated **1.6 s driver time headway** (yielding realistic ~0.50 veh/s/lane ≈ 1,800 veh/hr/lane saturation discharge flow). Two safeguards ensure rigorous benchmarking:
* **Paired Common Random Numbers (CRN):** Exact vehicle arrival timestamps and lanes are pre-generated per `(scenario, seed)`, guaranteeing every controller faces identical traffic streams.
* **Overflow Entry Buffer:** Arriving vehicles wait in an entry buffer (accruing waiting time) whenever a 200 m lane fills completely, ensuring zero-drop delay accounting.

**Controlled Adaptation Note:** While the original `3DQN` (Liang et al., 2019) and real-world `IntelliLight` (Wei et al., 2018) evaluations used SUMO with multi-lane turning movements and 4-phase plans (or CNN grid states), our study adapts each paper's **core RL architecture and reward formulation** onto a unified 2-phase straight-through HCM benchmark with identical 10D state inputs and identical 450-episode training budgets. This isolates algorithmic and reward-design effects cleanly while enabling fast CPU training (~1 min/model) and direct live Q-value visualization in Three.js.

### 3.2 Compared Controllers & Proposed `SemiMDP-DDQN`
All Deep RL models share a 64-unit hidden MLP, Adam (`lr = 1e-3`), Smooth L1 loss, 40k replay buffer (`batch_size = 64`), Polyak soft target updates ($\tau = 0.01$), $\epsilon$-greedy decay (`1.0 → 0.04` over 270 episodes), and validation checkpointing on 9 fixed runs (`VAL_SEEDS = 9001–9003`):

1. **`FixedTime` (Simple Baseline):** Static pre-timed 25 s N–S / 25 s E–W cycle.
2. **`Q-Learning` (Abdulhai et al., 2003):** Discretized 5D Q-table (`576 × 2`, queue bin saturating at `9+` cars), 600 training episodes.
3. **`IntelliLight` (Wei et al., KDD 2018):** Vanilla DQN (single-estimator max target, fixed $\gamma = 0.90$) with composite reward $r = -(0.25 L + 0.25 D + 0.25 W + 0.50 C)$.
4. **`3DQN` (Liang et al., IEEE TVT 2019):** Double Dueling DQN ($Q = V(s) + A(s,a) - \bar{A}$, fixed $\gamma = 0.95$) with waiting-time difference reward $r = (W_{t-1} - W_t)/50$.
5. **`SemiMDP-DDQN (Ours)` — Proposed Method:** Double DQN ($a^* = \arg\max Q_\theta(s', a')$, evaluated by $Q_{\theta^-}(s', a^*)$) with **exact Semi-MDP discounting $\gamma_{\text{eff}} = 0.95^{\Delta t/5}$** and exact accrued waiting vehicle-seconds ($\sum_\tau q(\tau) = \sum_i \Delta\text{wait}_i$):
   $$r_k = -\frac{\text{accrued\_wait}_k}{50.0} - 0.5\,\mathbb{I}[\text{switched}] - 0.05\max(0, \text{max\_wait} - 60)$$
6. **`DQN-Myopic` (Diagnostic Ablation):** Identical network with $\gamma = 0$ and zero switch/starvation terms to isolate the necessity of multi-step RL lookahead.

---

## 4. Evaluation Plan & Quantitative Targets

All models are evaluated with frozen greedy policies ($\epsilon = 0$) across **20 held-out paired seeds (`1000–1019`) × 5 scenarios = 600 ten-minute episodes**:
* **Seen Regimes (New Seeds):** `balanced` (`0.16/s` symmetric), `asymmetric` (`0.34/0.30` N–S vs. `0.07` E–W), and `wave_shift` (N–S rush → E–W rush → N–S rush).
* **Unseen Out-of-Distribution Tests:** `heavy_surge` (pulsed directional spikes up to `0.42/0.40`, never seen in training) and `oversaturated` (`0.40/s` all 4 lanes = `1.60/s` > `~1.00/s` physical capacity, i.e., $V/C > 1$).

**Metrics (Mean ± Std across 20 seeds):** Average Vehicle Waiting Time (s), Worst-Case Wait Time (s), Peak Queue Length, Clearance Rate (%), and Phase Switch Count.

**Pre-Specified Quantitative Targets:**
* **Target 1:** Reduce average waiting time by **≥ 30%** vs. `FixedTime` on `asymmetric` and `wave_shift`.
* **Target 2:** Outperform `Q-Learning`, `IntelliLight`, and `3DQN` on the unseen `heavy_surge` generalization stress test — proving our Semi-MDP + switch-cost design resolves Gaps 1 & 2.
* **Target 3:** Maintain **≥ 95% clearance rate** with zero lane starvation (`max_wait < 90 s`) across all 4 operational regimes.

---

## 5. Results & Discussion

### 5.1 20-Seed Paired Benchmark Summary (Mean Avg Wait Time & % vs. FixedTime)

| Scenario | `FixedTime` (25s) | `Q-Learning` (2003) | `IntelliLight` (2018) | `3DQN` (2019) | **`SemiMDP-DDQN (Ours)`** |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Balanced Normal** | 8.45 ± 0.60 s | 5.80 s (-31.3%) | 5.90 s (-30.2%) | 5.47 s (-35.3%) | **5.42 s (-35.9%)** |
| **Asymmetric Rush** | 23.20 ± 6.90 s | 4.69 s (-79.8%) | 4.73 s (-79.6%) | 4.60 s (-80.2%) | **4.48 s (-80.7%)** |
| **Dynamic Wave Shift** | 15.58 ± 2.17 s | 4.90 s (-68.6%) | 4.76 s (-69.4%) | **4.71 s (-69.8%)** | 4.76 s (-69.4%) |
| **Unseen Heavy Surge** | 19.56 ± 3.34 s | 15.15 s (-22.5%) | 11.89 s (-39.2%) | 15.13 s (-22.7%) | **10.36 s (-47.0%)** |
| **4-Scenario Mean** | 16.70 s | 7.64 s | 6.82 s | 7.48 s | **6.26 s (#1)** |
| **Oversaturated ($V/C > 1$)** | **57.99 s** | 58.73 s (+1.3%) | 99.89 s (+72.3%) | 78.90 s (+36.1%) | 87.04 s (+50.1%) |

*(Supporting figures: `fig1_learning_curves.png` through `fig6_literature_matrix.png`.)*

### 5.2 Target Assessment
* **Target 1 — EXCEEDED:** `SemiMDP-DDQN (Ours)` reduces waiting time by **80.7%** on `asymmetric` (`23.20 s → 4.48 s`) and **69.4%** on `wave_shift` (`15.58 s → 4.76 s`), more than doubling our 30% goal.
* **Target 2 — EXCEEDED (#1 Overall):** On the unseen `heavy_surge` stress test, `SemiMDP-DDQN (Ours)` achieves **10.36 s** (`96.3%` clearance, `24.5` switches) — outperforming `IntelliLight` (`11.89 s`, -12.9%), `3DQN` (`15.13 s`, -31.5%), and `Q-Learning` (`15.15 s`, -31.6%), and ranking **#1 overall (`6.26 s`)** across all 4 operational regimes.
* **Target 3 — ACHIEVED:** Clearance stays **95.4%–96.3%** and worst-case wait stays **25.9 s–53.3 s (< 90 s)** across all 4 operational scenarios.

### 5.3 Deep Analysis: How Our Gaps Were Solved — and Where Models Still Fail
1. **Solving Gap 2 (`SemiMDP-DDQN` vs. `3DQN` & `IntelliLight` on `heavy_surge`):** Policy boundary inspection (`fig5_policy_heatmap.png`) visually proves the mechanism: because `3DQN` uses a pure $\Delta W$ reward without explicit switching cost or Semi-MDP discounting, its `KEEP GREEN` basin shrinks (`Waiting < 8`), triggering **39.3 switches** on `heavy_surge` (losing ~118 s to yellow clearance; clearance drops to `88.9%`). Our exact accrued-delay + switch-penalty Semi-MDP design carves a wide `KEEP GREEN` stability basin (**24.5 switches**, `96.3%` clearance, `10.36 s` wait).
2. **Solving Gap 1 (`Q-Learning` Bin Saturation, `15.15 s`):** Once surges push queues above 9 vehicles, `Q-Learning`'s top bucket saturates (`bin = 3` for 10 vs. 28 cars), whereas our continuous 10D representation resolves exact queue ratios smoothly.
3. **Diagnostic Ablation — Myopic Failure (`DQN-Myopic`, $\gamma = 0$):** Without future discounting, paying the immediate 3 s yellow cost always looks negative, so `DQN-Myopic` barely switches (`10.5` times on `heavy_surge`), starving cross-traffic (`27.36 s` avg wait, `97.0 s` max wait).
4. **Unresolved Failure Boundary — Oversaturated Demand ($V/C > 1$):** When total arrivals (`1.60/s`) permanently exceed discharge capacity (`~1.00/s`), **all three Deep RL models degrade below `FixedTime` (`57.99 s`)**: `IntelliLight` (`99.89 s`, 60.6 switches), `SemiMDP-DDQN` (`87.04 s`, 56.0 switches), and `3DQN` (`78.90 s`, 43.4 switches). Because both directions simultaneously saturate (`>25` cars), they enter the red upper-right `SWITCH` corner of `fig5`, wasting scarce capacity on yellow clearance.

---

## 6. Conclusion, Limitations & Future Work

**Conclusion:** By explicitly closing the tabular discretization gap and the uniform-step / unpenalized-switching gap via **`SemiMDP-DDQN`**, our controller achieves the **#1 lowest operational waiting time (`6.26 s`)** and **#1 unseen heavy-surge generalization (`10.36 s`, -47.0% vs. `FixedTime`)** against adapted `Q-Learning`, `IntelliLight`, and `3DQN` baselines — demonstrated interactively in a synchronized Three.js 3D city prototype.

**Limitations & Future Work:**
* **Oversaturation Guardrail ($V/C > 1$):** Adding a saturation detector that shifts to long fixed cycles when all approaches exceed capacity simultaneously (or training with oversaturated episodes) will eliminate OOD over-switching.
* **Discrete 5 s Action Granularity:** Because DQN uses discrete actions, green durations are multiples of 5 s; continuous-action RL (e.g., PPO or SAC) can predict exact continuous green durations.
* **Multi-Lane Turning, Network Scale & Real Data:** Extending from a 2-phase straight-through HCM simulator to 4-phase turning lanes, coordinated multi-intersection corridors in **SUMO**, noisy real-world detectors, and recorded urban traffic logs (e.g., Bangkok or Jinan datasets).
