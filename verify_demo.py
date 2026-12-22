"""Verification script for GeoTSO numerical test records (standard library only)."""
from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path
from statistics import mean

DATA_DIR = Path(__file__).resolve().parent / "data"

METHOD_LABELS = {
    "ST_4member": "ST-ESKF (3-route base)",
    "L_D2B_NoHead": "GeoTSO (No Heading)",
    "L_OOF_Sel": "GeoTSO (Ours)",
    "Ctrl2_Unisolated_OOF_Sel": "Unisolated (MLP)",
    "LS_PinV": "Janus Pseudoinverse (ZOH)",
    "ST_outer4": "ST-ESKF (4-slice ref.)",
    "F_OOF_Sel": "MLP Channel Inputs",
}

BREMEN_ROUTES = ("B01", "B02", "B03", "B04", "B07")
SEAWARD_ROUTES = (
    "patch_test",
    "simulated_auv",
    "large_area",
    "wiggles_bank",
    "north_river_confluence",
)


def read_csv(name: str) -> list[dict[str, str]]:
    with (DATA_DIR / name).open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def verify_routes() -> None:
    rows = read_csv("routes.csv")
    table: dict[tuple[str, str], dict[str, float]] = {}
    for r in rows:
        table[(r["method"], r["outer"])] = {
            "vel_rmse": float(r["vel_rmse"]),
            "si_ate": float(r["si_ate"]),
            "si_endpoint": float(r["si_endpoint"]),
        }

    all_routes = BREMEN_ROUTES + SEAWARD_ROUTES
    print("=== 1. Bremen & Seaward Native Three-Seed Summary ===")
    print(f"{'Method':<26} {'All-10 Vel':>11} {'All-10 Endpt':>13} {'All-10 SI-ATE':>14}")
    print("-" * 68)
    for key in ("ST_4member", "L_D2B_NoHead", "L_OOF_Sel"):
        vel = mean(table[(key, rt)]["vel_rmse"] for rt in all_routes)
        end = mean(table[(key, rt)]["si_endpoint"] for rt in all_routes)
        ate = mean(table[(key, rt)]["si_ate"] for rt in all_routes)
        print(f"{METHOD_LABELS[key]:<26} {vel:>11.4f} {end:>13.2f} {ate:>14.2f}")

    for metric, label, fmt in (
        ("vel_rmse", "Velocity RMSE (m/s)", ".4f"),
        ("si_endpoint", "SI-Endpoint (m)", ".2f"),
        ("si_ate", "SI-ATE (m)", ".2f"),
    ):
        st_vals = [table[("ST_4member", rt)][metric] for rt in all_routes]
        gt_vals = [table[("L_OOF_Sel", rt)][metric] for rt in all_routes]
        wins = sum(g < s for g, s in zip(gt_vals, st_vals))
        m_st, m_gt = mean(st_vals), mean(gt_vals)
        pct = 100.0 * (m_gt / m_st - 1.0)
        print(f"  Delta {label:<22}: {m_st:{fmt}} -> {m_gt:{fmt}} ({pct:+.1f}%, {wins}/10 routes improved)")
    print()


def verify_recovery() -> None:
    rows = read_csv("recovery.csv")
    by_method: dict[str, list[float]] = defaultdict(list)
    for r in rows:
        by_method[r["method"]].append(float(r["rec_time_state_s"]))

    print("=== 2. Single-Beam Fault Recovery (480 Trials per Method) ===")
    for key in ("ST_4member", "L_OOF_Sel", "Ctrl2_Unisolated_OOF_Sel"):
        vals = by_method[key]
        print(f"  {METHOD_LABELS[key]:<26}: {mean(vals):.3f} s  (n={len(vals)} routes)")
    print()


def verify_snapir() -> None:
    rows = read_csv("snapir.csv")
    grouped: dict[tuple[str, str, str], list[float]] = defaultdict(list)
    for r in rows:
        grouped[(r["protocol"], r["regime"], r["method"])].append(float(r["vrmse"]))

    print("=== 3. Haifa Snapir External Benchmark (3-Seed Mean Velocity RMSE, m/s) ===")
    for proto in ("paper", "code"):
        print(f"  Protocol: {proto}")
        print(f"    {'Method':<28} {'Native':>10} {'Outage2':>10} {'Outage5':>10}")
        for key in ("LS_PinV", "ST_4member", "L_OOF_Sel"):
            nat = mean(grouped[(proto, "native", key)])
            o2 = mean(grouped[(proto, "outage2", key)])
            o5 = mean(grouped[(proto, "outage5", key)])
            print(f"    {METHOD_LABELS[key]:<28} {nat:>10.4f} {o2:>10.4f} {o5:>10.4f}")
    print()


if __name__ == "__main__":
    verify_routes()
    verify_recovery()
    verify_snapir()
