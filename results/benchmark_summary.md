# SmartTrafficRL — Focused 20-Seed Benchmark (Closest Published RL Baselines)

## Balanced Normal Flow (`balanced`)

_Symmetric moderate arrival rates across all four approaches._

| Controller | Avg Wait (s) | vs Fixed | Max Wait (s) | Peak Queue | Throughput | Switches |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| FixedTime | 8.45 ± 0.60 | baseline | 31.2 | 16.1 | 337.9 (95.4%) | 21.0 |
| Q-Learning | 5.80 ± 0.42 | -31.3% | 32.0 | 11.7 | 339.3 (95.8%) | 33.5 |
| IntelliLight | 5.90 ± 0.45 | -30.2% | 29.9 | 12.1 | 338.6 (95.6%) | 28.4 |
| 3DQN | 5.47 ± 0.46 | -35.3% | 24.8 | 10.1 | 338.2 (95.5%) | 46.8 |
| SemiMDP-DDQN (Ours) | 5.42 ± 0.39 | -35.9% | 25.9 | 10.8 | 339.2 (95.8%) | 37.4 |
| DQN-Myopic | 8.06 ± 3.21 | -4.6% | 53.6 | 20.2 | 335.9 (94.9%) | 25.4 |

## Asymmetric Rush Hour (`asymmetric`)

_Heavy N-S arterial rush hour with light E-W cross-street traffic._

| Controller | Avg Wait (s) | vs Fixed | Max Wait (s) | Peak Queue | Throughput | Switches |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| FixedTime | 23.20 ± 6.90 | baseline | 75.5 | 46.0 | 354.0 (87.1%) | 21.0 |
| Q-Learning | 4.69 ± 0.43 | -79.8% | 52.9 | 13.2 | 389.3 (95.6%) | 27.8 |
| IntelliLight | 4.73 ± 0.53 | -79.6% | 39.2 | 12.9 | 389.6 (95.7%) | 24.6 |
| 3DQN | 4.60 ± 0.53 | -80.2% | 50.5 | 12.8 | 389.0 (95.6%) | 32.3 |
| SemiMDP-DDQN (Ours) | 4.48 ± 0.50 | -80.7% | 35.6 | 11.1 | 388.5 (95.4%) | 32.4 |
| DQN-Myopic | 11.74 ± 8.34 | -49.4% | 71.5 | 32.8 | 379.0 (93.2%) | 17.4 |

## Dynamic Wave Shift (`wave_shift`)

_Dominant demand shifts mid-episode from N-S rush to E-W rush and back._

| Controller | Avg Wait (s) | vs Fixed | Max Wait (s) | Peak Queue | Throughput | Switches |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| FixedTime | 15.58 ± 2.17 | baseline | 57.9 | 34.0 | 382.2 (93.3%) | 21.0 |
| Q-Learning | 4.90 ± 0.62 | -68.6% | 56.0 | 13.3 | 391.4 (95.5%) | 27.7 |
| IntelliLight | 4.76 ± 0.51 | -69.4% | 38.8 | 13.2 | 391.7 (95.6%) | 24.6 |
| 3DQN | 4.71 ± 0.56 | -69.8% | 47.4 | 13.1 | 391.4 (95.5%) | 33.3 |
| SemiMDP-DDQN (Ours) | 4.76 ± 0.41 | -69.4% | 36.0 | 12.1 | 391.2 (95.5%) | 33.2 |
| DQN-Myopic | 11.02 ± 6.34 | -29.3% | 71.7 | 35.2 | 381.2 (93.1%) | 16.9 |

## Unseen Heavy Surge (`heavy_surge`)

_Out-of-distribution pulsed heavy directional spikes never seen during training._

| Controller | Avg Wait (s) | vs Fixed | Max Wait (s) | Peak Queue | Throughput | Switches |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| FixedTime | 19.56 ± 3.34 | baseline | 77.9 | 45.3 | 483.4 (93.1%) | 21.0 |
| Q-Learning | 15.15 ± 3.42 | -22.5% | 76.9 | 35.5 | 480.3 (92.5%) | 31.9 |
| IntelliLight | 11.89 ± 3.03 | -39.2% | 50.2 | 27.1 | 485.5 (93.6%) | 28.2 |
| 3DQN | 15.13 ± 4.55 | -22.7% | 68.6 | 36.0 | 460.7 (88.9%) | 39.3 |
| SemiMDP-DDQN (Ours) | 10.36 ± 2.22 | -47.0% | 53.3 | 24.4 | 499.9 (96.3%) | 24.5 |
| DQN-Myopic | 27.36 ± 2.79 | +39.9% | 97.0 | 61.8 | 485.2 (93.5%) | 10.5 |

## Oversaturated Demand (V/C > 1) (`oversaturated`)

_Total arrival rate exceeds physical intersection discharge capacity (failure limit)._

| Controller | Avg Wait (s) | vs Fixed | Max Wait (s) | Peak Queue | Throughput | Switches |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| FixedTime | 57.99 ± 9.18 | baseline | 151.7 | 171.3 | 572.1 (72.5%) | 21.0 |
| Q-Learning | 58.73 ± 8.75 | +1.3% | 156.8 | 155.6 | 611.1 (77.4%) | 13.5 |
| IntelliLight | 99.89 ± 14.40 | +72.3% | 281.2 | 350.8 | 354.3 (44.9%) | 60.6 |
| 3DQN | 78.90 ± 10.89 | +36.1% | 226.1 | 259.6 | 458.4 (58.1%) | 43.4 |
| SemiMDP-DDQN (Ours) | 87.04 ± 15.68 | +50.1% | 258.1 | 322.0 | 383.1 (48.6%) | 56.0 |
| DQN-Myopic | 55.64 ± 7.73 | -4.1% | 153.6 | 144.0 | 620.3 (78.6%) | 9.5 |
