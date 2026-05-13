#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from wsn_ml_adaptive.ml_model import oracle_interval


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build ML training dataset from parsed Cooja/Contiki CSV"
    )
    parser.add_argument("input", type=Path, help="Parsed CSV (from parse_contiki_logs.py)")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/processed/training_data_from_contiki.csv"),
    )
    parser.add_argument("--min-interval", type=int, default=4)
    parser.add_argument("--max-interval", type=int, default=20)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    rng = np.random.default_rng(args.seed)

    df = pd.read_csv(args.input)
    if df.empty:
        raise SystemExit("Input CSV is empty")

    # Node-level residual energy proxy from cumulative energy
    df = df.sort_values(["node", "step"]).copy()
    node_max = df.groupby("node")["energy_mj"].transform("max").replace(0, 1.0)
    df["residual_energy_ratio"] = 1.0 - (df["energy_mj"] / node_max).clip(0.0, 1.0)

    # Event activity proxy in [0,1]
    event_map = {
        "tx_request": 1.0,
        "rx_request": 0.7,
        "tx_response": 0.8,
        "rx_response": 0.9,
        "txrx_stats": 0.5,
        "other": 0.3,
    }
    df["event_strength"] = df["event"].map(event_map).fillna(0.3)

    # Ensure expected feature columns exist
    for col in ["queue_ratio", "loss_prob", "delay_ms"]:
        if col not in df.columns:
            df[col] = 0.0

    df["oracle_interval"] = df.apply(
        lambda r: oracle_interval(
            event_strength=float(r["event_strength"]),
            queue_ratio=float(r["queue_ratio"]),
            loss_prob=float(r["loss_prob"]),
            residual_energy_ratio=float(r["residual_energy_ratio"]),
            min_interval=args.min_interval,
            max_interval=args.max_interval,
        ),
        axis=1,
    )

    # Make target policy closer to real deployments:
    # 1) use rolling network stress (temporal effect),
    # 2) add hidden interference phases (unobserved variable),
    # 3) add small decision noise.
    df["stress"] = (
        0.45 * df["queue_ratio"].clip(0.0, 1.0)
        + 0.35 * df["loss_prob"].clip(0.0, 1.0)
        + 0.20 * (df["delay_ms"] / (df["delay_ms"].quantile(0.95) + 1e-9)).clip(0.0, 1.0)
    )
    df["stress_roll"] = (
        df.sort_values(["node", "step"])
        .groupby("node")["stress"]
        .transform(lambda s: s.rolling(window=12, min_periods=1).mean())
    )
    phase = np.sin((df["step"].astype(float) / 9000.0) * 2 * np.pi)  # hidden channel state
    hidden_penalty = np.where(phase > 0.65, 2.0, 0.0)
    stochastic = rng.normal(0.0, 0.9, size=len(df))

    df["oracle_interval"] = np.clip(
        np.rint(
            0.55 * df["oracle_interval"]
            + 0.45
            * (
                args.max_interval
                - 8.5 * df["event_strength"]
                + 7.0 * df["stress_roll"]
                + 2.5 * (1.0 - df["residual_energy_ratio"])
                + hidden_penalty
                + stochastic
            )
        ),
        args.min_interval,
        args.max_interval,
    )

    out = df[
        [
            "event_strength",
            "queue_ratio",
            "loss_prob",
            "delay_ms",
            "residual_energy_ratio",
            "oracle_interval",
        ]
    ].copy()

    out = out.replace([np.inf, -np.inf], np.nan).dropna()
    out["oracle_interval"] = out["oracle_interval"].round().astype(int)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(args.output, index=False)
    print(f"Saved {len(out)} training rows -> {args.output}")


if __name__ == "__main__":
    main()
