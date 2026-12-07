# SmartTrafficRL — Adaptive Traffic Signal Control: Published Baselines vs. Semi-MDP Double DQN

An applied machine learning research project comparing **classical traffic engineering**, **published non-RL adaptive methods**, **published Deep RL papers**, and **our proposed Semi-MDP Double DQN** on a deterministic 4-way signalized intersection simulator (20 held-out paired seeds × 5 scenarios).

## Controllers Benchmarked (12 Total)

### Classical & Published Non-RL Baselines
1. **`Fixed-25s`** — Static 25 s / 25 s pre-timed signal.
2. **`Webster-1958`** — Webster's optimal cycle length & proportional green-split formula (*Webster, 1958*).
3. **`SOTL-2013`** — Self-Organizing Traffic Lights with $\kappa/\theta$ red-integral & platoon guard (*Cools, Gershenson & D'Hooghe, 2013*).
4. **`MaxPressure-2013`** — Decentralized Max-Pressure control (*Varaiya, 2013*).
5. **`Reactive-Actuated`** — Simple rule-based threshold heuristic (AML Reactive Control equivalent).

### Published Reinforcement Learning Baselines (Same 450-ep Budget & State Features)
6. **`Tabular-Q`** — Discretized 5D Q-Table (*Watkins & Dayan, 1992; Abdulhai et al., 2003*).
7. **`IntelliLight-2018`** — Vanilla DQN + composite queue/delay/wait/switch reward (*Wei et al., KDD 2018*).
8. **`PressLight-2019`** — Vanilla DQN + negative intersection pressure reward (*Wei et al., KDD 2019*).
9. **`Liang-DuelingDDQN`** — Dueling Double DQN + waiting-time difference $\Delta W$ reward (*Liang et al., IEEE TVT 2019*).

### Proposed Method & Diagnostic Ablations
10. **`Double-DQN (Ours)`** — Canonical 10D Semi-MDP Double DQN ($\gamma^{\Delta t/5}$) + exact accrued vehicle-second delay + switch & starvation shaping.
11. **`DQN-Narrow`** — Distribution-shift ablation trained only on `balanced` traffic.
12. **`DQN-Myopic`** — Short-horizon ablation ($\gamma = 0$, unshaped reward).

## Quick Commands

```bash
# 1. Train all 7 RL models from scratch (or add --only-literature for published RL only)
python3 train.py

# 2. Run 20-seed paired benchmark (1,200 episodes) & generate all 6 publication plots
python3 evaluate.py

# 3. Export HD side-by-side MP4 demo videos & PNG snapshots
python3 visualize.py
python3 visualize.py --scenario wave_shift --left webster --right dqn

# 4. Launch an interactive live side-by-side window
python3 visualize.py --scenario wave_shift --left maxpressure --right dqn --interactive
```
