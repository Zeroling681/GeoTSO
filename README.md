# GeoTSO

**GeoTSO: A Geometric Time-Scale Observer for Velocity and Trajectory Estimation in Doppler–Inertial Navigation**

Xintong Jiang, Shu Zhang\*, Yakun Ju, Jinghao Sun, Junyu Dong  
*Faculty of Information Science and Engineering, Ocean University of China, Qingdao 266404, China*  
\*Corresponding author: `zhangshu@ouc.edu.cn`

---

This repository provides an evaluation demo and numerical test records for verifying the reported performance of **GeoTSO** without requiring external dependencies or training runs.

![GeoTSO End-to-End Pipeline](assets/fig_architecture.png)

## Quick Start

Run the verification script with Python 3 (standard library only):

```bash
python verify_demo.py
```

The script loads the frozen numerical test records under `data/` and reproduces the summary metrics reported in the paper:

- **Bremen MSS & Seaward POS (10 routes, 3 seeds, Native regime)**
  - Mean velocity RMSE: `0.0591 -> 0.0302 m/s` (`-48.9%`, `10/10` routes improved)
  - Mean endpoint position error: `39.73 -> 25.69 m` (`-35.4%`, `9/10` routes improved)
  - Mean SI-ATE: `27.80 -> 19.46 m` (`7/10` routes improved)
- **Single-beam fault recovery (480 trials per method)**
  - `ST-ESKF` (Stage-1 frontend): `1.000 s`
  - `GeoTSO (Ours)`: `1.617 s` (zero slow-state fault leakage)
  - `Unisolated (MLP)`: `2.057 s`
- **Haifa Snapir external benchmark (3-seed mean velocity RMSE, m/s)**
  - Paper noise protocol: `0.1336 -> 0.1313` (Native), `0.3019 -> 0.2635` (Outage2), `0.3557 -> 0.3273` (Outage5)
  - Code noise protocol: `0.0208 -> 0.0177` (Native), `0.2791 -> 0.2627` (Outage2), `0.3446 -> 0.3302` (Outage5)

## Repository Contents

```text
GeoTSO/
├── assets/
│   └── fig_architecture.png   # Overview pipeline figure
├── data/
│   ├── routes.csv             # Per-route 3-seed Native metrics (Bremen & Seaward)
│   ├── recovery.csv           # Per-route fault recovery times (480 trials/method)
│   └── snapir.csv             # External Haifa Snapir 3-seed velocity metrics
├── verify_demo.py             # Standard-library verification script
├── LICENSE
└── README.md
```

## Public Datasets

Raw sensor datasets used in this study are publicly available from their respective providers:

- **Bremen MSS**: https://robotics.constructor.university/bremen-mss-datasets/
- **Seaward POS**: https://seaward.science/data/pos/
- **Haifa Snapir (BeamsNet)**: https://github.com/ansfl/BeamsNet

## Code Availability

This repository intentionally hosts only the evaluation demo and numerical verification records. The full training and analysis source code is available from the corresponding author (`zhangshu@ouc.edu.cn`) upon reasonable request.

## License

The evaluation demo script and documentation in this repository are released under the [MIT License](LICENSE).
